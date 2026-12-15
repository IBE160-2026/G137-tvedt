"""Mål ekte biletlesing med Gemini på dei 20 testkvitteringane (live-modus).

Køyr:  python -m scripts.mal_live [--ut testresultat/maling-live.md]
Krev GEMINI_API_KEY i .env (sjå README). Brukar GEMINI_MODEL frå .env, elles standardmodellen.

For kvar kvittering blir biletet sendt til Gemini (`GeminiKiTolkar.les_kvittering`). Linjene
blir kopla med same funksjon som appen (`kople_linje`, AD-7) og den gjeldande katalogen.
Målet er kor mange av *varelinjene* i fasiten (ikkje dei som skal forkastast) som kjem ut med rett
vare, mengd og eining. Linjene blir samanlikna som ei mengd (multimengd), ikkje etter rekkjefølgje,
sidan modellen kan hoppe over eller slå saman linjer.

NB: Testbileta er syntetiske og reine (kvit bakgrunn, maskinskrift). Talet er difor
optimistisk samanlikna med ekte, krøllete kvitteringar fotografert med mobil.
"""
from __future__ import annotations

import argparse
import csv
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

from minmat.adapterar.ki_gemini import GeminiKiTolkar
from minmat.config import hent_settings
from minmat.domene.feil import DomeneFeil
from minmat.domene.kopling import katalog_frå_rader, kople_linje
from minmat.domene.reglar import LINJE_FORKASTA

ROT = Path(__file__).resolve().parent.parent
TESTDATA = ROT / "testdata" / "kvitteringar"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ut", type=Path, default=ROT / "testresultat" / "maling-live.md")
    args = parser.parse_args()
    s = hent_settings()
    if not s.gemini_api_key:
        raise SystemExit("GEMINI_API_KEY manglar i .env. Sjå README.")
    tolkar = GeminiKiTolkar(s.gemini_api_key, s.gemini_model)
    with (ROT / "data" / "varekatalog.csv").open(encoding="utf-8", newline="") as f:
        katalog = katalog_frå_rader(list(csv.DictReader(f)))

    rader, rette_tot, venta_tot, tider, feil = [], 0, 0, [], []
    for mappe in sorted(p for p in TESTDATA.iterdir() if p.is_dir()):
        with (mappe / "fasit.csv").open(encoding="utf-8", newline="") as f:
            fasit = [r for r in csv.DictReader(f) if r["id"] != "forkast"]
        venta = Counter((r["id"], round(float(r["mengd"]) * 1000), r["eining"]) for r in fasit)
        t = time.time()
        try:
            linjer = tolkar.les_kvittering((mappe / "bilde.jpg").read_bytes())
        except DomeneFeil as e:
            feil.append(f"{mappe.name}: {e.melding}")
            rader.append(f"| {mappe.name} | – | 0 av {sum(venta.values())} | {time.time() - t:.1f} s | feil |")
            venta_tot += sum(venta.values())
            continue
        tider.append(time.time() - t)
        fått = Counter()
        for l in linjer:
            k = kople_linje(l.tekst, l.antal, katalog, ki_sikkerheit=l.sikkerheit)
            if k.status != LINJE_FORKASTA and k.katalogvare_id:
                fått[(k.katalogvare_id, k.mengd_milli, k.eining)] += 1
        rette = sum((venta & fått).values())
        rader.append(f"| {mappe.name} | {len(linjer)} | {rette} av {sum(venta.values())} | {tider[-1]:.1f} s | |")
        rette_tot += rette
        venta_tot += sum(venta.values())
        print(f"{mappe.name}: {rette}/{sum(venta.values())} ({tider[-1]:.1f} s)", flush=True)
        time.sleep(2)  # skånsamt mot gratisnivået

    del_ = rette_tot / venta_tot if venta_tot else 0
    snitt = sum(tider) / len(tider) if tider else 0
    args.ut.write_text("\n".join([
        "# Måling av ekte biletlesing med Gemini (live-modus)",
        "",
        f"Køyrd {datetime.now():%Y-%m-%d kl. %H:%M} med `python -m scripts.mal_live`, modell `{s.gemini_model}`.",
        "",
        f"**Resultat: {rette_tot} av {venta_tot} varelinjer ({del_:.1%}) blei lesne frå biletet og kopla til rett vare, mengd og eining.**",
        f"Snittid per kvittering: {snitt:.1f} s.",
        "",
        "- Heile kjeda blir målt: bilde → Gemini → validering (P1/P2/S6) → `kople_linje` → samanlikning med fasit.",
        "- Berre varelinjer i fasiten tel. Pant, posar, rabattar og betaling er utelatne.",
        "- **Testbileta er syntetiske og reine**, så talet er optimistisk samanlikna med ekte fotograferte kvitteringar.",
        "- Til samanlikning: tekstmålinga (`maling-kvitteringar.md`) måler berre koplinga på avskrivne linjer.",
        "",
        "| Kvittering | Linjer frå modellen | Rette varelinjer | Tid | Merknad |",
        "| --- | --- | --- | --- | --- |",
        *rader,
        "",
        *(["## Feil", "", *[f"- {f}" for f in feil]] if feil else []),
    ]) + "\n", encoding="utf-8")
    print(f"Totalt: {rette_tot}/{venta_tot} = {del_:.1%}. Rapport: {args.ut}")


if __name__ == "__main__":
    main()
