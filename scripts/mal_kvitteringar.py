"""Story 6.1 / FR-26 / SM-2: mål kvitteringstolkinga mot fasiten.

Køyr:  python -m scripts.mal_kvitteringar [--ut testresultat/maling-kvitteringar.md]

Skriptet køyrer den same koplingsfunksjonen som appen (`kople_linje`, AD-7) på dei
avskrivne linjene i testdata/kvitteringar/NN/linjer.txt, berre med felles alias
(ingen lærte alias), og samanliknar med fasit.csv.

Ei linje er rett når:
- fasiten seier `forkast` og koplinga føreslår forkasting, eller
- katalogvare, mengd og eining er like fasiten og linja ikkje er føreslått forkasta.
Linjer som er rette men merkte «usikker», blir talde som rette (forslaget er rett og
treng berre stadfesting), og blir rapporterte for seg.

Målinga blir køyrd to gonger: med katalogen slik den uavhengige katalog-agenten
leverte han (commit 600f907), og med katalogen slik han er no (med tre varer lagde
til etter innsyn i testsettet, commit c8a790e).
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from minmat.domene.kopling import katalog_frå_rader, kople_linje
from minmat.domene.reglar import LINJE_FORKASTA, LINJE_USIKKER

ROT = Path(__file__).resolve().parent.parent
TESTDATA = ROT / "testdata" / "kvitteringar"
KATALOG_UTAN_TILLEGG = "600f907"  # katalogen slik katalog-agenten leverte han
TILLEGG_ETTER_INNSYN = {"asparges", "kardemomme", "marsipan"}  # commit c8a790e
# Hold-out (2026-12-15): forbetringar av koplinga blir utvikla berre mot utviklingssettet.
# Kontrollsettet blir ikkje studert, og er det ærlege målet på om forbetringane generaliserer.
UTVIKLINGSSETT = {f"{n:02d}" for n in range(1, 11)}
KONTROLLSETT = {f"{n:02d}" for n in range(11, 21)}
_ANTAL = re.compile(r"^\s*(-?\d+)\s*x\s+(.*)$", re.IGNORECASE)


@dataclass
class Resultat:
    namn: str
    rette: int = 0
    totalt: int = 0
    usikre_rette: int = 0
    rett_vare: int = 0  # sekundært: rett vare eller forkasting, uansett mengd og eining
    strengt: int = 0  # K8: rette linjer som ikkje treng stadfesting
    per_kvittering: dict[str, tuple[int, int]] = field(default_factory=dict)
    feil: list[str] = field(default_factory=list)

    @property
    def del_rette(self) -> float:
        return self.rette / self.totalt if self.totalt else 0.0

    def delsett(self, nummer: set[str]) -> tuple[int, int]:
        rette = sum(a for k, (a, _) in self.per_kvittering.items() if k in nummer)
        totalt = sum(b for k, (_, b) in self.per_kvittering.items() if k in nummer)
        return rette, totalt

    @staticmethod
    def del_av(tal: int, totalt: int) -> str:
        return f"{tal / totalt:.1%}" if totalt else "–"  # K14: ingen deling på null


def del_antal(linje: str) -> tuple[int, str]:
    treff = _ANTAL.match(linje)
    return (int(treff.group(1)), treff.group(2).strip()) if treff else (1, linje.strip())


def mengd_milli(tekst: str) -> int | None:
    return round(float(tekst) * 1000) if tekst.strip() else None


def mål(katalog_rader: list[dict], namn: str, testdata: Path = TESTDATA) -> Resultat:
    katalog = katalog_frå_rader(katalog_rader)
    res = Resultat(namn)
    for mappe in sorted(p for p in testdata.iterdir() if p.is_dir()):
        linjer = [l for l in (mappe / "linjer.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
        with (mappe / "fasit.csv").open(encoding="utf-8", newline="") as f:  # K14: lukk fila
            fasit = list(csv.DictReader(f))
        if len(linjer) != len(fasit):  # K14: tydeleg feil per kvittering, ikkje stopp heile køyringa
            res.feil.append(f"| {mappe.name} | – | {len(fasit)} fasit-rader | {len(linjer)} linjer (hoppa over) |")
            continue
        rette = 0
        for linje, rad in zip(linjer, fasit):
            antal, tekst = del_antal(linje)
            k = kople_linje(tekst, antal, katalog, alias=None)
            if rad["id"] == "forkast":
                ok = k.status == LINJE_FORKASTA
            else:
                ok = (
                    k.status != LINJE_FORKASTA
                    and k.katalogvare_id == rad["id"]
                    and k.mengd_milli == mengd_milli(rad["mengd"])
                    and k.eining == rad["eining"]
                )
            if (rad["id"] == "forkast" and k.status == LINJE_FORKASTA) or (
                rad["id"] != "forkast" and k.status != LINJE_FORKASTA and k.katalogvare_id == rad["id"]
            ):
                res.rett_vare += 1
            if ok:
                rette += 1
                res.usikre_rette += k.status == LINJE_USIKKER
                res.strengt += k.status != LINJE_USIKKER
            else:
                fått = "forkast" if k.status == LINJE_FORKASTA else f"{k.katalogvare_id} {k.mengd_milli} {k.eining}"
                venta = "forkast" if rad["id"] == "forkast" else f"{rad['id']} {mengd_milli(rad['mengd'])} {rad['eining']}"
                res.feil.append(f"| {mappe.name} | `{linje}` | {venta} | {fått} |")
        res.per_kvittering[mappe.name] = (rette, len(linjer))
        res.rette += rette
        res.totalt += len(linjer)
    return res


def les_katalog(sti: Path) -> list[dict]:
    with sti.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def les_katalog_frå_git(ref: str) -> list[dict]:
    data = subprocess.run(
        ["git", "show", f"{ref}:data/varekatalog.csv"], cwd=ROT, capture_output=True, check=True
    ).stdout.decode("utf-8")
    return list(csv.DictReader(io.StringIO(data)))


def rapport(resultat: list[Resultat]) -> str:
    ut = [
        "# Måling av kvitteringstolkinga (story 6.1, SM-2)",
        "",
        f"Køyrd {datetime.now():%Y-%m-%d kl. %H:%M} med `python -m scripts.mal_kvitteringar`. Mål: 85 %.",
        "",
        "| Katalog | Rette linjer | Del | Strengt: rette utan stadfesting | Sekundært: rett vare uansett mengd/eining |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in resultat:
        ut.append(
            f"| {r.namn} | {r.rette} av {r.totalt} | **{r.del_rette:.1%}** "
            f"| {r.strengt} av {r.totalt} ({r.del_av(r.strengt, r.totalt)}) "
            f"| {r.rett_vare} av {r.totalt} ({r.del_av(r.rett_vare, r.totalt)}) |"
        )
    ut += [
        "",
        "### Utviklingssett og kontrollsett (hold-out)",
        "",
        "Forbetringar av koplinga etter 2026-12-15 kl. 02:30 er utvikla berre mot utviklingssettet (kvittering 01–10). Kontrollsettet (11–20) er ikkje studert, og viser om forbetringane generaliserer.",
        "",
        "| Katalog | Utviklingssett 01–10 | Kontrollsett 11–20 |",
        "| --- | --- | --- |",
    ]
    for r in resultat:
        u, ut_tot = r.delsett(UTVIKLINGSSETT)
        k, k_tot = r.delsett(KONTROLLSETT)
        ut.append(f"| {r.namn} | {u} av {ut_tot} ({r.del_av(u, ut_tot)}) | {k} av {k_tot} ({r.del_av(k, k_tot)}) |")
    ut += [
        "",
        "## Slik blir det målt",
        "",
        "- Same koplingsfunksjon som appen (`minmat.domene.kopling.kople_linje`, AD-7), med berre felles alias (ingen lærte alias).",
        "- Testsettet er 20 **syntetiske** kvitteringar (sjå `testdata/kvitteringar/NN/kjelde.txt`). Målinga gjeld tolkinga av teksten, ikkje lesing av bilete.",
        "- Ei linje er rett når katalogvare, mengd og eining er like fasiten, eller når både fasit og kopling seier forkast.",
        "- Linjer som er rette men merkte «usikker», tel som rette i hovudtalet: forslaget er rett, og brukaren må berre stadfeste. Det strenge talet tel berre linjer som er rette *og* går rett inn utan stadfesting (kodegjennomgang K8).",
        "- **Sekundært tal:** del linjer med rett vare (eller rett forkasting) uansett mengd og eining. Mykje av gapet mellom dei to tala kjem av at fasiten og katalogen er laga av to uavhengige agentar som valde ulik eining (t.d. brød i kg mot stk). Det primære talet er framleis det strenge.",
        "- **Rettingar etter første måling:** Første køyring gav 65,1 % / 66,1 % (`maling-kvitteringar-for-retting.md`). Deretter blei generelle feil i koplinga retta: betalings- og kampanjeord, emballasje på kjende varer, fleirpakning (2X150G) og NPK for varer i stk. Ingen produktalias frå testsettet er lagde til.",
        "- **Returlinjer:** Fasiten reknar returar som negativ mengd av vara. Appen føreslår å forkaste dei (regel B7). Dei tel som feil.",
        "- **Katalogtillegg:** Asparges, kardemomme og marsipan blei lagde til *etter* innsyn i testsettet (commit `c8a790e`). Det bryt motmålet SM-C1, og derfor står begge tala.",
        "",
    ]
    for r in resultat:
        ut += [f"## {r.namn}: per kvittering", "", "| Kvittering | Rette |", "| --- | --- |"]
        ut += [f"| {k} | {a} av {b} |" for k, (a, b) in r.per_kvittering.items()]
        ut += ["", f"### Feil ({len(r.feil)})", "", "| Kvittering | Linje | Venta | Fått |", "| --- | --- | --- | --- |"]
        ut += r.feil + [""]
    return "\n".join(ut)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ut", type=Path, default=ROT / "testresultat" / "maling-kvitteringar.md")
    args = parser.parse_args()
    resultat = []
    gjeldande = les_katalog(ROT / "data" / "varekatalog.csv")
    utan = [r for r in gjeldande if r["id"] not in TILLEGG_ETTER_INNSYN]
    resultat.append(mål(utan, "Utan dei tre varene lagde til etter innsyn (SM-C1)"))
    resultat.append(mål(gjeldande, "Gjeldande katalog"))
    args.ut.parent.mkdir(parents=True, exist_ok=True)
    args.ut.write_text(rapport(resultat), encoding="utf-8")
    for r in resultat:
        u, ut_tot = r.delsett(UTVIKLINGSSETT)
        k, k_tot = r.delsett(KONTROLLSETT)
        print(f"{r.namn}: {r.rette}/{r.totalt} = {r.del_rette:.1%} | utvikling {u}/{ut_tot} | kontroll {k}/{k_tot} = {r.del_av(k, k_tot)}")
    print(f"Rapport: {args.ut}")


if __name__ == "__main__":
    main()
