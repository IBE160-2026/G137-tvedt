"""20 samtidige testbrukarar mot ei køyrande MinMat (story 6.3).

Køyring (frå repo-rota):
    .venv/Scripts/python -m scripts.testbrukarar --url http://127.0.0.1:8780 --ut testresultat

Kvar brukar NN (01-20) registrerer seg, lastar opp testdata/kvitteringar/NN/bilde.jpg,
rettar usikre linjer til fasit.csv, godkjenner, kontrollerer lageret, set ei grense,
sender 3-5 forbruksmeldingar frå ei liste på 40 formuleringar, sjekkar innboksen (F4),
prøver ID-ar frå ein annan brukar (F8) og loggar ut. Alle 20 køyrer samtidig i kvar sin
tråd med eigen klient og eigne kapslar. Skriptet endrar ikkje appen. Det skriv
`brukar-NN.md` til --ut og ein markdown-samanstilling til stdout (og --samanstilling).
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import httpx

ROT = Path(__file__).resolve().parent.parent
KV_MAPPE = ROT / "testdata" / "kvitteringar"
ANTAL = 20
PASSORD = "testpassord123"
OK, AVVIK, FEIL = "OK", "AVVIK", "FEIL"
RANG = {OK: 0, AVVIK: 1, FEIL: 2}
STEG = [
    "Registrering",
    "Opplasting",
    "Godkjenning",
    "Lagerkontroll",
    "Grense",
    "Forbruk",
    "Innboks (F4)",
    "Andre sine ID-ar (F8)",
    "Utlogging",
]

# ---------------------------------------------------------------- hjelparar


def til_milli(tekst: str | float | int) -> int:
    s = str(tekst).strip().replace(",", ".")
    return int((Decimal(s) * 1000).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def tal(milli: int) -> str:
    """Same format som appen: 1500 -> «1,5»."""
    heil, rest = divmod(abs(milli), 1000)
    ut = str(heil) if rest == 0 else f"{heil},{str(rest).rjust(3, '0').rstrip('0')}"
    return ("-" if milli < 0 else "") + ut


def tekst_til_milli(tekst: str) -> int | None:
    m = re.search(r"-?\d+(?:[.,]\d+)?", tekst or "")
    return til_milli(m.group(0)) if m else None


def rydd(s: str) -> str:
    s = re.sub(r'<span class="ikon[^"]*"[^>]*>.*?</span>', "", s or "", flags=re.S)  # ikon er pynt (design)
    return html.unescape(re.sub(r"<[^>]+>", " ", s)).replace("\xa0", " ").strip()


def kort(s: str, n: int = 160) -> str:
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def flash_av(side: str) -> list[str]:
    return [rydd(m) for m in re.findall(r'<p class="statuslinje" role="status">(.*?)</p>', side, re.S)]


def parse_lager(side: str) -> dict[int, dict]:
    ut: dict[int, dict] = {}
    for m in re.finditer(
        r'<a class="varelinje" href="/vare/(\d+)">(.*?)</a>', side, re.S
    ):
        namn = re.search(r'varelinje__namn">(.*?)</span>', m.group(2), re.S)
        mengd = re.search(r'<span class="mengd">(.*?)</span>', m.group(2), re.S)
        ut[int(m.group(1))] = {
            "namn": rydd(namn.group(1)) if namn else "?",
            "mengd": rydd(mengd.group(1)) if mengd else "",
            "milli": tekst_til_milli(rydd(mengd.group(1))) if mengd else None,
            "lita": "merke--lita" in m.group(2),
        }
    return ut


def parse_linjer(side: str) -> list[dict]:
    linjer = []
    for m in re.finditer(r'<tr id="linje-(\d+)">(.*?)</tr>', side, re.S):
        rad = m.group(2)
        tekst = re.search(r"«(.*?)»", rad, re.S)
        valt = re.search(r'<option value="([^"]+)" selected>', rad)
        mengd_inn = re.search(r'name="mengd"[^>]*value="([^"]*)"', rad)
        vare_celle = re.search(r'<td data-namn="Vare">(.*?)</td>', rad, re.S)
        mengd_celle = re.search(r'<td data-namn="Mengd" class="mengd">(.*?)</td>', rad, re.S)
        if "merke--usikker" in rad:
            status = "usikker"
        elif "forkasta</span>" in rad:
            status = "forkasta"
        else:
            status = "ok"
        linjer.append(
            {
                "id": int(m.group(1)),
                "tekst": html.unescape(tekst.group(1)) if tekst else "",
                "katalog": valt.group(1) if valt else None,
                "mengd_inn": mengd_inn.group(1) if mengd_inn else None,
                "vare_celle": rydd(vare_celle.group(1)) if vare_celle else None,
                "mengd_celle": rydd(mengd_celle.group(1)) if mengd_celle else None,
                "status": status,
            }
        )
    return sorted(linjer, key=lambda l: l["id"])


def parse_innboks(side: str) -> list[tuple[int, str]]:
    return [(int(i), rydd(e)) for i, e in re.findall(r'<h2><a href="/innboks/(\d+)">(.*?)</a></h2>', side, re.S)]


def parse_vare(side: str) -> dict:
    b = re.search(r'name="beholdning"[^>]*value="([^"]*)"', side)
    g = re.search(r'name="grense"[^>]*value="([^"]*)"', side)
    return {"beholdning": b.group(1) if b else None, "grense": g.group(1) if g else None, "lita": "merke--lita" in side}


# ------------------------------------------------------ 40 formuleringar


class Kontekst:
    def __init__(self, varer: list[dict], nn: int):
        self.varer = varer  # [{id, namn, eining, milli}], sortert på namn
        self.nn = nn

    def v(self, eining: str | None = None, k: int = 0) -> dict:
        kand = [v for v in self.varer if eining is None or v["eining"] == eining] or self.varer
        return kand[(self.nn + k) % len(kand)]

    def n(self, eining: str | None = None, k: int = 0) -> tuple[str, dict]:
        v = self.v(eining, k)
        return v["namn"].lower(), v


def _t(kat: str, forventa: str | None, fn):
    return {"kat": kat, "forventa": forventa, "fn": fn}


def _b(fn_tekst, eining=None, k=0):
    """Formulering bygd frå eit varenamn: fn_tekst(namn) -> tekst."""

    def bygg(c: Kontekst):
        namn, v = c.n(eining, k)
        return fn_tekst(namn), v

    bygg.eining = eining
    return bygg


FORMULERINGAR = [
    # --- støtta mønster (0 er alltid første melding og går mot vara som får grensa)
    _t("støtta", "forstått", None),  # 0: bygd spesielt, sjå mål_melding
    _t("støtta", "forstått", _b(lambda n: f"åt 1 {n}", "stk")),
    _t("støtta", "forstått", _b(lambda n: f"drakk opp {n}", "l")),
    _t("støtta", "forstått", _b(lambda n: f"{n} er tomt", "kg")),
    _t("støtta", "forstått", _b(lambda n: f"brukte 200 g {n}", "kg")),
    _t("støtta", "forstått", _b(lambda n: f"brukte 3 dl {n}", "l")),
    _t("støtta", "forstått", _b(lambda n: f"spiste 2 {n}", "stk")),
    _t("støtta", "forstått", _b(lambda n: f"ferdig med {n}")),
    _t("støtta", "forstått", _b(lambda n: f"eg brukte 1 {n}", "stk")),
    _t("støtta", "forstått", _b(lambda n: f"brukte to {n}", "stk")),
    _t("støtta", "forstått", _b(lambda n: f"brukte ein {n}", "stk")),
    _t("støtta", "forstått", _b(lambda n: f"tom for {n}")),
    _t("støtta", "forstått", _b(lambda n: f"{n} er ferdig")),
    _t("støtta", "forstått", _b(lambda n: f"{n} er brukt opp")),
    _t("støtta", "forstått", _b(lambda n: f"brukte 0,5 l {n}", "l")),
    _t("støtta", "forstått", _b(lambda n: f"brukte 50 g {n}", "kg")),
    _t("støtta", "stadfesting", _b(lambda n: f"brukte litt {n}")),
    _t("støtta", "stadfesting", _b(lambda n: f"åt litt {n}")),
    _t("støtta", "forstått", _b(lambda n: f"brukte 1 pakke {n}", "pakke")),
    _t("støtta", "stadfesting", _b(lambda n: f"brukte 2 kg {n}", "stk")),  # feil eining
    # --- utanfor mønstra, nynorsk og bokmål
    _t("utanfor", None, _b(lambda n: f"tok litt {n}", "kg")),
    _t("utanfor", None, _b(lambda n: f"kokte 3 {n}", "stk")),
    _t("utanfor", None, lambda c: ("ferdig med brødet", None)),
    _t("utanfor", None, _b(lambda n: f"brukt 2 {n}", "stk")),
    _t("utanfor", None, _b(lambda n: f"bakte 2 {n}", "stk")),
    _t("utanfor", None, _b(lambda n: f"laga 3 {n}", "stk")),
    _t("utanfor", None, _b(lambda n: f"jeg brukte 2 {n}", "stk")),
    _t("utanfor", None, _b(lambda n: f"spiste opp {n}")),
    _t("utanfor", None, _b(lambda n: f"har brukt 2 {n}", "stk")),
    _t("utanfor", None, _b(lambda n: f"{n} tok slutt")),
    _t("utanfor", None, _b(lambda n: f"la 2 {n} i gryta", "stk")),
    _t("utanfor", None, _b(lambda n: f"brukte 2 {n} til middag", "stk")),
    _t("utanfor", None, _b(lambda n: f"mamma drakk 2 dl {n}", "l")),
    _t("utanfor", None, _b(lambda n: f"tok 3 {n} frå kjøleskapet", "stk")),
    _t("utanfor", None, _b(lambda n: f"eg trengde 200 g {n}", "kg")),
    _t("utanfor", None, _b(lambda n: f"brukte 1,5 liter {n}", "l")),
    _t("utanfor", None, _b(lambda n: f"kasta {n}")),
    _t("utanfor", None, _b(lambda n: f"brukte noko {n}")),
    _t("utanfor", None, _b(lambda n: f"øydela 2 {n}", "stk")),
    _t("utanfor", None, _b(lambda n: f"drakk 2 glas {n}", "l")),
]
assert len(FORMULERINGAR) == 40


def mal_melding(v: dict) -> str:
    """Formulering 0: liten, støtta mengd mot målvara (gir ein trekk på 1 g, 1 dl eller 1 stk)."""
    namn = v["namn"].lower()
    if v["eining"] == "kg":
        return f"brukte 1 g {namn}"
    if v["eining"] == "l":
        return f"brukte 1 dl {namn}"
    return f"brukte 1 {namn}"


def formulering_tekst(idx: int, c: Kontekst, mal: dict) -> tuple[str, dict | None]:
    if idx == 0:
        return mal_melding(mal), mal
    return FORMULERINGAR[idx]["fn"](c)


# ---------------------------------------------------------- brukarstate


@dataclass
class Brukar:
    nn: int
    url: str
    epost: str = ""
    steg: dict[str, list[tuple[str, str, str]]] = field(default_factory=dict)
    meldingar: list[dict] = field(default_factory=list)
    vare_ider: list[int] = field(default_factory=list)
    kv_id: int | None = None
    epost_id: int | None = None
    mal: dict | None = None
    varer: list[dict] = field(default_factory=list)
    kommentar: list[str] = field(default_factory=list)
    f8: list[dict] = field(default_factory=list)
    tid: float = 0.0
    klient: httpx.Client | None = None
    id_namn: dict = field(default_factory=dict)

    def reg(self, steg: str, status: str, http: str | int, bevis: str) -> None:
        self.steg.setdefault(steg, []).append((status, str(http), kort(bevis, 300)))

    def stat(self, steg: str) -> str:
        r = self.steg.get(steg)
        if not r:
            return "–"
        return max((s for s, _, _ in r), key=lambda s: RANG[s])


class Bro:
    """Barrierar slik at alle brukarane når same fase samtidig. Held også ID-ar til F8."""

    def __init__(self, n: int):
        self.b = {nm: threading.Barrier(n, timeout=420) for nm in ("start", "opplasting", "forbruk", "f8", "slutt")}
        self.ider: dict[int, dict] = {}
        self.lås = threading.Lock()

    def vent(self, namn: str) -> None:
        try:
            self.b[namn].wait()
        except threading.BrokenBarrierError:
            pass


# ------------------------------------------------------------- køyring


def hent(b: Brukar, sti: str, **kw) -> httpx.Response:
    return b.klient.get(sti, **kw)


def post(b: Brukar, sti: str, **kw) -> httpx.Response:
    return b.klient.post(sti, **kw)


def sjekk_5xx(b: Brukar, steg: str, r: httpx.Response, kva: str) -> bool:
    if r.status_code >= 500:
        b.reg(steg, FEIL, r.status_code, f"{kva}: tenarfeil. {kort(rydd(r.text), 120)}")
        return True
    return False


def steg_registrer(b: Brukar) -> bool:
    r = post(b, "/registrer", data={"epost": b.epost, "passord": PASSORD})
    if sjekk_5xx(b, STEG[0], r, "POST /registrer"):
        return False
    if r.status_code == 303 and r.headers.get("location") == "/lager":
        g = hent(b, "/lager")
        b.reg(STEG[0], OK, f"303 → {g.status_code}", f"Konto {b.epost}, sendt til /lager. Flash: {flash_av(g.text)}")
        return g.status_code == 200
    b.reg(STEG[0], FEIL, r.status_code, f"Venta 303 til /lager. Fekk: {kort(rydd(r.text))}")
    return False


def steg_opplasting(b: Brukar) -> bool:
    nn = f"{b.nn:02d}"
    bilde = (KV_MAPPE / nn / "bilde.jpg").read_bytes()
    g = hent(b, "/skann")
    if g.status_code != 200:
        b.reg(STEG[1], FEIL, g.status_code, "GET /skann gav ikkje 200")
        return False
    r = post(b, "/skann", files={"fil": ("bilde.jpg", bilde, "image/jpeg")})
    if sjekk_5xx(b, STEG[1], r, "POST /skann"):
        return False
    m = re.fullmatch(r"/kvittering/(\d+)", r.headers.get("location", ""))
    if r.status_code == 303 and m:
        b.kv_id = int(m.group(1))
        b.reg(STEG[1], OK, 303, f"Kvittering {b.kv_id} oppretta frå testdata/kvitteringar/{nn}/bilde.jpg ({len(bilde)} byte)")
        return True
    b.reg(STEG[1], FEIL, r.status_code, f"Venta 303 til /kvittering/ID. Fekk {r.headers.get('location')}: {kort(rydd(r.text))}")
    return False


def last_fasit(nn: str) -> list[dict]:
    with (KV_MAPPE / nn / "fasit.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def steg_godkjenn(b: Brukar) -> bool:
    nn = f"{b.nn:02d}"
    fasit = last_fasit(nn)
    sti = f"/kvittering/{b.kv_id}"
    g = hent(b, sti)
    if sjekk_5xx(b, STEG[2], g, "GET kvittering") or g.status_code != 200:
        b.reg(STEG[2], FEIL, g.status_code, "Kunne ikkje opne godkjenningsskjermen")
        return False
    linjer = parse_linjer(g.text)
    katalog_ider = set(re.findall(r'<option value="([^"]+)"', g.text)) - {""}
    b.id_namn = {i: re.sub(r"\s*\([^()]*\)\s*$", "", html.unescape(n)) for i, n in
                 re.findall(r'<option value="([^"]+)"[^>]*>(.*?)</option>', g.text) if i}
    if len(linjer) != len(fasit):
        b.reg(STEG[2], AVVIK, 200, f"Skjermen har {len(linjer)} linjer, fasit har {len(fasit)}. Matcher på rekkjefølgje.")
    retta = forkasta = klare_ok = 0
    avvik_klare: list[str] = []
    feil_handl = False
    for l, f in zip(linjer, fasit):
        er_forkast = f["id"] == "forkast"
        if not er_forkast and f["id"] not in katalog_ider:
            b.reg(STEG[2], AVVIK, "–", f"Fasit-id «{f['id']}» finst ikkje i katalogen (linje {f['linje']}). Linja blir forkasta.")
            er_forkast = True
        if er_forkast:
            if l["status"] != "forkasta":
                r = post(b, f"{sti}/linje/{l['id']}/forkast")
                if sjekk_5xx(b, STEG[2], r, f"forkast linje {l['id']}"):
                    feil_handl = True
                    continue
                if r.status_code != 303:
                    b.reg(STEG[2], FEIL, r.status_code, f"Forkast av «{l['tekst']}» gav ikkje 303")
                    feil_handl = True
                else:
                    forkasta += 1
            continue
        if l["status"] == "forkasta":
            avvik_klare.append(f"«{l['tekst']}» forkasta av appen, fasit: {f['id']}")
            continue
        if l["status"] == "usikker":
            r = post(b, f"{sti}/linje/{l['id']}/rett", data={"katalogvare_id": f["id"], "mengd": f["mengd"]})
            if sjekk_5xx(b, STEG[2], r, f"rett linje {l['id']}"):
                feil_handl = True
                continue
            if r.status_code != 303:
                b.reg(STEG[2], FEIL, r.status_code, f"Retting av «{l['tekst']}» gav ikkje 303")
                feil_handl = True
            else:
                retta += 1
        else:
            klare_ok += 1
            fm = til_milli(f["mengd"])
            app_m = tekst_til_milli(l["mengd_inn"] or "")
            if l["katalog"] != f["id"] or app_m != fm:
                avvik_klare.append(
                    f"«{l['tekst']}»: app {l['katalog']} {l['mengd_inn']}, fasit {f['id']} {f['mengd']}"
                )
    # kontroller at ingen usikre er att
    g2 = hent(b, sti)
    att = [l for l in parse_linjer(g2.text) if l["status"] == "usikker"]
    if att:
        b.reg(STEG[2], FEIL, g2.status_code, f"{len(att)} linjer er framleis usikre: {[l['tekst'] for l in att]}")
        return False
    if feil_handl:
        return False
    b.reg(STEG[2], OK, 303, f"{retta} usikre linjer retta til fasit, {forkasta} forkasta, {klare_ok} klare linjer uendra")
    if avvik_klare:
        b.reg(
            STEG[2],
            AVVIK,
            "–",
            f"{len(avvik_klare)} av appen sine forslag (ikkje usikre) avvik frå fasit: " + "; ".join(avvik_klare),
        )
    b.kommentar.append(f"fasit_avvik_klare={len(avvik_klare)}")
    r = post(b, f"{sti}/godkjenn")
    if sjekk_5xx(b, STEG[2], r, "godkjenn"):
        return False
    if r.status_code == 303 and r.headers.get("location") == "/lager":
        g3 = hent(b, "/lager")
        b.reg(STEG[2], OK, 303, f"Kvitteringa godkjend. Flash: {flash_av(g3.text)}")
        return True
    b.reg(STEG[2], FEIL, r.status_code, f"Godkjenning gav ikkje 303 til /lager (location {r.headers.get('location')})")
    return False


def steg_lager(b: Brukar) -> bool:
    nn = f"{b.nn:02d}"
    fasit = last_fasit(nn)
    kvp = hent(b, f"/kvittering/{b.kv_id}")
    if kvp.status_code != 200:
        b.reg(STEG[3], FEIL, kvp.status_code, "Kan ikkje opne den godkjende kvitteringa")
        return False
    forventa: dict[str, int] = {}
    for l in parse_linjer(kvp.text):
        if l["status"] == "forkasta":
            continue
        m = tekst_til_milli(l["mengd_celle"] or "")
        if l["vare_celle"] in (None, "–") or m is None:
            continue
        forventa[l["vare_celle"]] = forventa.get(l["vare_celle"], 0) + m
    lg = hent(b, "/lager")
    if sjekk_5xx(b, STEG[3], lg, "GET /lager") or lg.status_code != 200:
        return False
    lager = parse_lager(lg.text)
    b.varer = [
        {"id": i, "namn": v["namn"], "eining": (v["mengd"].split()[-1] if v["mengd"] else ""), "milli": v["milli"]}
        for i, v in sorted(lager.items(), key=lambda x: x[1]["namn"])
    ]
    b.vare_ider = [v["id"] for v in b.varer]
    faktisk = {v["namn"]: v["milli"] for v in lager.values()}
    diff = []
    for namn, m in forventa.items():
        if faktisk.get(namn) != m:
            diff.append(f"{namn}: lager {faktisk.get(namn)} vs godkjende linjer {m} (milli)")
    for namn in faktisk.keys() - forventa.keys():
        diff.append(f"{namn} er i lageret men ikkje på godkjende linjer")
    # kontroll mot /vare/{id}
    vare_feil = []
    for i, v in lager.items():
        vp = hent(b, f"/vare/{i}")
        if sjekk_5xx(b, STEG[3], vp, f"GET /vare/{i}"):
            return False
        p = parse_vare(vp.text)
        if vp.status_code != 200 or p["beholdning"] is None or til_milli(p["beholdning"]) != faktisk[v["namn"]]:
            vare_feil.append(f"/vare/{i} ({v['namn']}): {p['beholdning']} vs lager {v['mengd']}")
    ok = True
    if diff or vare_feil:
        b.reg(STEG[3], FEIL, 200, "Lager stemmer ikkje med godkjende linjer: " + "; ".join(diff + vare_feil))
        ok = False
    else:
        b.reg(STEG[3], OK, 200, f"{len(lager)} varer i /lager og /vare/ID stemmer med summen av godkjende linjer")
    # mot fasit
    id_namn = b.id_namn
    fas_namn: dict[str, int] = {}
    for f in fasit:
        if f["id"] != "forkast":
            n = id_namn.get(f["id"], f["vare"])
            fas_namn[n] = fas_namn.get(n, 0) + til_milli(f["mengd"])
    d2 = []
    for namn, m in fas_namn.items():
        if faktisk.get(namn) != m:
            d2.append(f"{namn}: lager {faktisk.get(namn)} vs fasit {m}")
    for namn in faktisk.keys() - fas_namn.keys():
        d2.append(f"{namn} er i lageret men ikkje i fasit")
    if d2:
        b.reg(STEG[3], AVVIK, 200, "Lageret avvik frå fasit (milli): " + "; ".join(d2))
    return ok


def steg_grense(b: Brukar) -> bool:
    kand = [v for v in b.varer if v["milli"] and v["milli"] >= 1000]
    if not kand:
        kand = [v for v in b.varer if v["milli"] and v["milli"] >= 2]
    if not kand:
        b.reg(STEG[4], FEIL, "–", "Ingen vare med beholdning å setje grense på")
        return False
    mal = kand[(b.nn - 1) % len(kand)]
    b.mal = mal
    grense = tal(mal["milli"] - 1)  # éi tusendel under: kvart forbruk gjer vara lita
    r = post(b, f"/vare/{mal['id']}", data={"beholdning": tal(mal["milli"]), "grense": grense})
    if sjekk_5xx(b, STEG[4], r, "POST /vare"):
        return False
    if r.status_code != 303:
        b.reg(STEG[4], FEIL, r.status_code, f"Venta 303. Fekk {kort(rydd(r.text))}")
        return False
    g = hent(b, f"/vare/{mal['id']}")
    p = parse_vare(g.text)
    if p["grense"] is None or til_milli(p["grense"]) != mal["milli"] - 1 or p["lita"]:
        b.reg(STEG[4], FEIL, g.status_code, f"Grense blei ikkje lagra rett eller vara er alt lita: {p}")
        return False
    b.reg(STEG[4], OK, 303, f"{mal['namn']}: beholdning {tal(mal['milli'])} {mal['eining']}, grense {grense}. Ikkje lita enno.")
    return True


def lager_no(b: Brukar) -> dict[int, dict]:
    return parse_lager(hent(b, "/lager").text)


def send_melding(b: Brukar, idx: int, tekst: str, tenkt: dict | None) -> dict:
    inn = {"nr": idx, "kat": FORMULERINGAR[idx]["kat"], "forventa": FORMULERINGAR[idx]["forventa"], "tekst": tekst,
           "tenkt": tenkt["namn"] if tenkt else None}
    for_ = lager_no(b)
    r = post(b, "/forbruk", data={"tekst": tekst})
    inn["http"] = r.status_code
    if r.status_code >= 500:
        inn.update(utfall="FEIL (tenarfeil)", bevis=kort(rydd(r.text), 120))
        return inn
    if r.status_code == 303:
        g = hent(b, r.headers["location"])
        inn["flash"] = flash_av(g.text)
        etter = lager_no(b)
        endra = [
            (for_[i]["namn"], for_[i]["mengd"], etter[i]["mengd"]) for i in etter if i in for_ and for_[i]["milli"] != etter[i]["milli"]
        ]
        inn["endra"] = endra
        if endra or any("alt 0" in f for f in inn["flash"]):
            inn["utfall"] = "forstått"
        else:
            inn["utfall"] = "forstått (ingen endring)"
        inn["bevis"] = "; ".join(inn["flash"]) or "(ingen melding)"
        return inn
    if "stadfesting__grunn" in r.text:
        grunn = rydd(re.search(r'stadfesting__grunn"[^>]*>(.*?)</p>', r.text, re.S).group(1))
        valt = re.search(r'<option value="(\d+)" selected>', r.text)
        mengd = re.search(r'id="mengd" name="mengd"[^>]*value="([^"]*)"', r.text)
        null = 'name="sett_til_null" value="true"' in r.text
        vare_id = int(valt.group(1)) if valt else (tenkt["id"] if tenkt else None)
        inn.update(utfall="stadfesting", grunn=grunn, forhandsvalt=bool(valt), stadfest_mengd=mengd.group(1) if mengd else None)
        if vare_id is None:
            inn["bevis"] = f"{grunn} (ingen vare å stadfeste mot)"
            return inn
        data = {"tekst": tekst, "vare_id": str(vare_id)}
        if null:
            data["sett_til_null"] = "true"
        else:
            data["mengd"] = (mengd.group(1) if mengd and mengd.group(1) else "1")
        r2 = post(b, "/forbruk/stadfest", data=data)
        inn["stadfest_http"] = r2.status_code
        if r2.status_code >= 500:
            inn["utfall"] = "FEIL (tenarfeil ved stadfesting)"
        elif r2.status_code == 303:
            inn["flash"] = flash_av(hent(b, r2.headers["location"]).text)
        else:
            inn["flash"] = [f"stadfesting avvist {r2.status_code}"]
        inn["bevis"] = f"{grunn} → stadfesta vare {vare_id}: {'; '.join(inn.get('flash', []))}"
        return inn
    feil = re.search(r'class="feltfeil"[^>]*>(.*?)</p>', r.text, re.S)
    feiltekst = rydd(feil.group(1)) if feil else kort(rydd(r.text), 100)
    if "forstod ikkje" in feiltekst.lower():
        inn["utfall"] = "ikkje forstått"
    else:
        inn["utfall"] = "avvist"
    inn["bevis"] = feiltekst
    return inn


def steg_forbruk(b: Brukar) -> bool:
    if not b.mal:
        b.reg(STEG[5], FEIL, "–", "Hoppa over: ingen målvare frå steg 5")
        return False
    ctx = Kontekst(b.varer, b.nn)
    antal = 3 + (b.nn % 3)  # 3, 4 eller 5
    for_ = sum(2 + (k % 3) for k in range(1, b.nn))  # førre brukarar sine ekstra meldingar
    val = [0] + [1 + (for_ + j) % 39 for j in range(antal - 1)]  # sekvensielt: alle 40 blir brukte
    kan_ikkje = False
    for idx in val:
        tekst, tenkt = formulering_tekst(idx, ctx, b.mal)
        try:
            m = send_melding(b, idx, tekst, tenkt)
        except Exception as e:  # noqa: BLE001
            m = {"nr": idx, "kat": FORMULERINGAR[idx]["kat"], "forventa": FORMULERINGAR[idx]["forventa"],
                 "tekst": tekst, "tenkt": tenkt["namn"] if tenkt else None, "http": "–",
                 "utfall": f"FEIL ({type(e).__name__})", "bevis": str(e)}
        b.meldingar.append(m)
        status, merknad = OK, ""
        krav = getattr(FORMULERINGAR[idx]["fn"], "eining", None)
        if krav and tenkt and tenkt["eining"] != krav and m["forventa"] == "forstått":
            m["forventa"] = None  # vara har ikkje venta eining (t.d. ingen pakke-vare i lageret)
        if m["utfall"].startswith("FEIL"):
            status = FEIL
        elif m["forventa"] == "forstått" and not m["utfall"].startswith("forstått"):
            status, merknad = AVVIK, f" (venta «forstått», fekk «{m['utfall']}»)"
        elif m["forventa"] == "stadfesting" and m["utfall"] != "stadfesting":
            status, merknad = AVVIK, f" (venta «stadfesting», fekk «{m['utfall']}»)"
        elif m["utfall"].startswith("forstått") and m.get("endra") is not None and m["tenkt"]:
            namn_endra = {e[0] for e in m["endra"]}
            if namn_endra and m["tenkt"] not in namn_endra:
                status, merknad = AVVIK, f" (endra {sorted(namn_endra)}, meint {m['tenkt']})"
            elif not namn_endra and m["utfall"] == "forstått (ingen endring)" and not any("alt 0" in f for f in m.get("flash", [])):
                status, merknad = AVVIK, " (ingen endring i lageret)"
        m["status"] = status
        b.reg(STEG[5], status, m["http"], f"«{tekst}» → {m['utfall']}: {m['bevis']}{merknad}")
    return True


def steg_innboks(b: Brukar) -> bool:
    if not b.mal:
        b.reg(STEG[6], FEIL, "–", "Hoppa over: ingen målvare")
        return False
    r = hent(b, "/innboks")
    if sjekk_5xx(b, STEG[6], r, "GET /innboks"):
        return False
    epostar = parse_innboks(r.text)
    emne = f"MinMat: {b.mal['namn']} er lita"
    treff = [e for e in epostar if e[1] == emne]
    if epostar:
        b.epost_id = epostar[0][0]
    if treff:
        b.epost_id = treff[0][0]
    andre = [e[1] for e in epostar if e[1] != emne]
    if len(treff) == 1:
        b.reg(STEG[7 - 1], OK, 200, f"Nøyaktig éin e-post «{emne}» (av {len(epostar)} i innboksen)" + (f". Andre: {andre}" if andre else ""))
        return True
    b.reg(STEG[6], FEIL, 200, f"Venta 1 e-post «{emne}», fann {len(treff)} (innboks: {[e[1] for e in epostar]})")
    return False


def steg_f8(b: Brukar, bro: Bro) -> bool:
    with bro.lås:
        bro.ider[b.nn] = {"vare": b.vare_ider[0] if b.vare_ider else None, "kv": b.kv_id, "epost": b.epost_id}
    bro.vent("f8")
    andre = [(b.nn % ANTAL) + 1, ((b.nn - 2) % ANTAL) + 1]
    ok = True
    # kontroll: eigne ID-ar gir 200 (så 404 ikkje er eit generelt sammenbrot)
    eigne = {"vare": f"/vare/{b.vare_ider[0]}" if b.vare_ider else None,
             "kvittering": f"/kvittering/{b.kv_id}", "innboks": f"/innboks/{b.epost_id}" if b.epost_id else None}
    for kva, sti in eigne.items():
        if sti is None:
            continue
        r = hent(b, sti)
        if r.status_code != 200:
            b.reg(STEG[7], FEIL, r.status_code, f"Kontroll: eigen {sti} gav {r.status_code}, venta 200")
            ok = False
    for o in andre:
        ids = bro.ider.get(o)
        if not ids:
            b.reg(STEG[7], FEIL, "–", f"Brukar {o:02d} leverte ingen ID-ar")
            ok = False
            continue
        for kva, sti in (("vare", f"/vare/{ids['vare']}"), ("kvittering", f"/kvittering/{ids['kv']}"),
                         ("innboks", f"/innboks/{ids['epost']}")):
            if ids[{"vare": "vare", "kvittering": "kv", "innboks": "epost"}[kva]] is None:
                b.reg(STEG[7], AVVIK, "–", f"Brukar {o:02d} har ingen {kva}-ID å prøve")
                continue
            r = hent(b, sti)
            lekk = ""
            if r.status_code == 200:
                lekk = " Sida blei vist!"
            status = OK if r.status_code == 404 else FEIL
            if status == FEIL:
                ok = False
            b.f8.append({"mot": o, "sti": sti, "http": r.status_code})
            b.reg(STEG[7], status, r.status_code, f"GET {sti} (brukar {o:02d}): venta 404.{lekk}")
    return ok


def steg_utlogging(b: Brukar) -> bool:
    r = post(b, "/logg-ut")
    if sjekk_5xx(b, STEG[8], r, "POST /logg-ut"):
        return False
    g = hent(b, "/lager")
    if r.status_code == 303 and g.status_code in (303, 401, 403) or (g.status_code == 200 and "Logg inn" in g.text and "Lager</h1>" not in g.text):
        b.reg(STEG[8], OK, f"{r.status_code}, så /lager {g.status_code}", "Utlogga. /lager krev ny innlogging")
        return True
    b.reg(STEG[8], FEIL, f"{r.status_code}, så /lager {g.status_code}", f"Etter utlogging er /lager framleis tilgjengeleg: {kort(rydd(g.text), 100)}")
    return False


VERIFISER: bool | str = True  # sett frå --cacert (HTTPS-7)


def køyr_brukar(nn: int, url: str, bro: Bro) -> Brukar:
    b = Brukar(nn=nn, url=url)
    b.epost = f"testbrukar{nn:02d}-{secrets.token_hex(4)}@minmat.test"
    b.klient = httpx.Client(base_url=url, timeout=90, follow_redirects=False, verify=VERIFISER)
    t0 = time.time()
    try:
        bro.vent("start")
        ok = _trygt(b, steg_registrer, STEG[0])
        bro.vent("opplasting")
        ok = ok and _trygt(b, steg_opplasting, STEG[1])
        ok = ok and _trygt(b, steg_godkjenn, STEG[2])
        ok = ok and _trygt(b, steg_lager, STEG[3])
        if ok:
            ok = _trygt(b, steg_grense, STEG[4])
        else:
            for s in STEG[3:7]:
                if s not in b.steg:
                    b.reg(s, FEIL, "–", "Hoppa over fordi eit tidlegare steg feila")
        bro.vent("forbruk")
        if ok:
            _trygt(b, steg_forbruk, STEG[5])
            _trygt(b, steg_innboks, STEG[6])
        _trygt(b, lambda x: steg_f8(x, bro), STEG[7])
        bro.vent("slutt")
        _trygt(b, steg_utlogging, STEG[8])
    finally:
        b.tid = time.time() - t0
        b.klient.close()
    return b


def _trygt(b: Brukar, fn, steg: str) -> bool:
    try:
        return bool(fn(b))
    except Exception as e:  # noqa: BLE001
        b.reg(steg, FEIL, "–", f"Unntak i skriptet: {type(e).__name__}: {e}")
        return False


# ---------------------------------------------------------------- rapport


def skriv_rapport(b: Brukar, ut: Path) -> None:
    lin = [f"# Brukar {b.nn:02d}", "", f"E-post: `{b.epost}`. Tid: {b.tid:.1f} s.", ""]
    lin += ["| Steg | Resultat |", "|---|---|"] + [f"| {s} | {b.stat(s)} |" for s in STEG] + [""]
    for s in STEG:
        lin.append(f"## {s}: {b.stat(s)}")
        for st, http, bevis in b.steg.get(s, []):
            lin.append(f"- **{st}** (HTTP {http}) {bevis}")
        lin.append("")
    if b.meldingar:
        lin += ["## Forbruksmeldingar", "", "| # | Formulering | Type | Utfall | Svar frå appen |", "|---|---|---|---|---|"]
        for m in b.meldingar:
            lin.append(f"| {m['nr'] + 1} | «{m['tekst']}» | {m['kat']} | {m['utfall']} | {kort(m['bevis'], 140).replace('|', '/')} |")
        lin.append("")
    (ut / f"brukar-{b.nn:02d}.md").write_text("\n".join(lin), encoding="utf-8")


def samanstilling(brukarar: list[Brukar]) -> str:
    u = ["### Brukar × steg", "", "| Brukar | " + " | ".join(f"{i + 1}" for i in range(len(STEG))) + " | Tid (s) |",
         "|---|" + "---|" * (len(STEG) + 1)]
    for b in brukarar:
        u.append(f"| {b.nn:02d} | " + " | ".join(b.stat(s) for s in STEG) + f" | {b.tid:.0f} |")
    u += ["", "Steg: " + "; ".join(f"{i + 1} = {s}" for i, s in enumerate(STEG)), ""]
    u += ["### Avvik og feil", ""]
    for b in brukarar:
        for s in STEG:
            for st, http, bevis in b.steg.get(s, []):
                if st != OK:
                    u.append(f"- Brukar {b.nn:02d}, steg «{s}», {st} (HTTP {http}): {bevis}")
    u += ["", "### Formuleringar", ""]
    alle = [m for b in brukarar for m in b.meldingar]
    from collections import Counter

    def gr(m):
        if m["utfall"].startswith("forstått"):
            return "forstått"
        if m["utfall"] == "stadfesting":
            return "stadfesting"
        if m["utfall"] == "ikkje forstått":
            return "ikkje forstått"
        return "anna/feil"

    tot = Counter(gr(m) for m in alle)
    u.append(f"Totalt {len(alle)} meldingar: " + ", ".join(f"{k} {v}" for k, v in tot.items()))
    for kat in ("støtta", "utanfor"):
        c = Counter(gr(m) for m in alle if m["kat"] == kat)
        u.append(f"- {kat}: " + ", ".join(f"{k} {v}" for k, v in c.items()))
    brukte = {m["nr"] for m in alle}
    u.append(f"- Ulike formuleringsmalar brukte: {len(brukte)} av 40")
    u += ["", "| Mal | Type | Forstått | Stadfesting | Ikkje forstått | Anna |", "|---|---|---|---|---|---|"]
    for i in range(40):
        ms = [m for m in alle if m["nr"] == i]
        if not ms:
            continue
        c = Counter(gr(m) for m in ms)
        eks = ms[0]["tekst"]
        u.append(f"| {i + 1} «{eks}» | {FORMULERINGAR[i]['kat']} | {c['forstått']} | {c['stadfesting']} | {c['ikkje forstått']} | {c['anna/feil']} |")
    u += ["", "### F8 under last", ""]
    f8 = [x for b in brukarar for x in b.f8]
    c = Counter(x["http"] for x in f8)
    u.append(f"{len(f8)} førespurnader til andre brukarar sine ID-ar: " + ", ".join(f"HTTP {k}: {v}" for k, v in sorted(c.items())))
    return "\n".join(u)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="http://127.0.0.1:8780")
    ap.add_argument("--ut", default="testresultat")
    ap.add_argument("--samanstilling", help="Skriv markdown-samanstillinga til denne fila i tillegg til stdout")
    ap.add_argument("--json", help="Skriv råresultat som JSON til denne fila")
    ap.add_argument("--cacert", help="Sertifikat å stole på ved HTTPS, t.d. sertifikat/minmat-sertifikat.pem")
    a = ap.parse_args()
    global VERIFISER
    if a.cacert:
        VERIFISER = a.cacert  # HTTPS-7: stol på det sjølvsignerte sertifikatet
    ut = Path(a.ut)
    ut.mkdir(parents=True, exist_ok=True)
    bro = Bro(ANTAL)
    with ThreadPoolExecutor(max_workers=ANTAL) as ex:
        framtid = [ex.submit(køyr_brukar, nn, a.url, bro) for nn in range(1, ANTAL + 1)]
        brukarar = [f.result() for f in framtid]
    for b in brukarar:
        skriv_rapport(b, ut)
    tekst = samanstilling(brukarar)
    print(tekst)
    if a.samanstilling:
        Path(a.samanstilling).write_text(tekst, encoding="utf-8")
    if a.json:
        Path(a.json).write_text(
            json.dumps([{"nn": b.nn, "steg": b.steg, "meldingar": b.meldingar, "f8": b.f8, "tid": b.tid} for b in brukarar],
                       ensure_ascii=False, indent=1, default=str),
            encoding="utf-8",
        )
    return 1 if any(b.stat(s) == FEIL for b in brukarar for s in STEG) else 0


if __name__ == "__main__":
    raise SystemExit(main())
