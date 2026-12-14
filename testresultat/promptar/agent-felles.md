# Felles instruks for programmeringsagentane A–D

Starta 2026-12-14 kl. 23:55. Kvar agent jobbar i sin eigen git-worktree, laga frå commit `fe6998f` (Epic 1, grunnmur).

## Du er ein av fire utviklarar som jobbar parallelt på MinMat

MinMat er ei mobil- og PC-tilpassa nettside for kjøkkenlager: Python/FastAPI, SQLite og server-rendra Jinja-malar utan JS-rammeverk. Fristen er kl. 04:00. Arbeidet ditt blir slått saman med dei tre andre, så **filgrensene under er absolutte**.

### Les først (berre det du treng)
- `_bmad-output/planning-artifacts/epics.md`: storyane dine, «Felles definisjon av ferdig», og funn-ID-ane (S, P, B og M) som akseptansekriteria viser til.
- `_bmad-output/planning-artifacts/architecture/architecture-G137-tvedt-2026-12-14/ARCHITECTURE-SPINE.md`: AD-1 til AD-12 er bindande.
- `_bmad-output/planning-artifacts/ux-designs/ux-G137-tvedt-2026-12-14/EXPERIENCE.md` (skisser, tilstandar, tekst) og `DESIGN.md` (komponentar).
- Eksisterande kode i `minmat/` og `tests/`, særleg `tenester/lager.py` (AD-2), `porter.py`, `avhengigheiter.py`, `web/felles.py`, `tests/conftest.py` og `tests/README.md`.

### Bindande reglar
1. **Endre berre filene agenten din eig** (sjå di eiga instruksfil). Nye filer er greitt viss namnet høyrer til området ditt. Rør ikkje `main.py`, `base.html`, `modellar.py`, `conftest.py`, `config.py` eller `avhengigheiter.py`. Treng du ei endring der, skriv det i sluttrapporten i staden.
2. `minmat/tekstar.py` og `minmat/web/static/css/app.css` har ein merkt seksjon per agent. Legg til berre i **din** seksjon.
3. All endring av beholdning og grense går gjennom `lager.juster`/`lager.set_grense`, og nye varer berre gjennom `lager.finn_eller_opprett` (AD-2). Alle oppslag tek `brukar_id` (AD-5). Ruter inneheld ingen forretningsreglar (AD-1). Mengder er heiltal i tusendelar via `domene/mengd.py` (AD-4).
4. All tekst i grensesnittet er nynorsk, med tekstane i EXPERIENCE.md. Brukarmeldingar frå Python ligg i `tekstar.py`. Fargar kjem berre via `var(--…)`. Ingen `|safe`. Ingen GET-rute endrar data. Alt fungerer utan JavaScript.
5. **Testar:** Kvart akseptansekriterium i storyane dine skal ha ein test, med ID i namnet (`test_f1_…`, `test_b3_…`). Kvar ny rute med brukardata skal ha ein isolasjonstest med `forvent_isolert` (F8). Testane brukar ikkje nettverk og ikkje `sleep`. Varekatalogen og `testdata/` finst IKKJE i worktreen din. Lag små katalogar og testdata som fixtures i testane dine (t.d. via `tmp_path`).
6. **Køyr testane** frå rota av worktreen med `C:/Users/magnu/G137-tvedt/.venv/Scripts/python -m pytest -q`. Alle testar skal vere grøne, også dei som fanst frå før.
7. Python ≥ 3.12-syntaks, ikkje nyare. Ingen nye avhengigheiter.
8. **Commit** i worktree-greina di med meldinga `Story X.Y–X.Z: <kort> (agent N)` når alt er grønt. Fleire commits er greitt. Ikkje push.

### Sluttrapport (kort, maks 25 liner)
- Greinnamn og commit-hash
- Stories som er ferdige, og kvar akseptansekriterium er testa
- Tal på testar, og at alle er grøne
- Avvik, ting du ikkje rakk, og endringar du treng i filer du ikkje eig
