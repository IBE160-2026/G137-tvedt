# Agent E: Story 6.6, velje målform (nynorsk og bokmål)

Starta 2026-12-15 kl. ca. 02:30. Godkjend av Magnus. Kodestopp kl. 03:15.

---

Du er agent E på MinMat (FastAPI og Jinja, server-rendra, ingen JS-rammeverk). Repoet er klona inn i worktreen din.

## 0. Stadfest utgangspunktet først (lærdom T4 frå retrospektiven)

Køyr `git log --oneline -1`. HEAD skal vere `71d169a` («Retrospektiv for MinMat v1 …»). Er han ikkje det, og worktreen er rein (`git status`), køyr `git reset --hard 71d169a` og sjekk på nytt. Start ikkje før HEAD er `71d169a`.

## Les

- Story 6.6 i `_bmad-output/planning-artifacts/epics.md`
- `minmat/tekstar.py`, `minmat/web/felles.py`, `minmat/web/templates/*.html`
- `minmat/domene/forbruk_tolking.py` (berre for å sjå kva bokmålsord som alt er støtta)

## Å byggje

1. **Brytar for målform øvst til høgre i topplinja** (`base.html`), synleg på både mobil og PC: «Nynorsk | Bokmål», der den aktive er markert. Han skal fungere utan JavaScript, til dømes som eit lite POST-skjema eller to POST-knappar mot `/malform`.
   - **Standard er alltid nynorsk.**
   - Valet blir lagra i sesjonen (`request.session["malform"]`), ikkje i databasen. Dette er eit godkjent avvik frå «lagra på brukaren».
   - Brytaren skal òg vere synleg på innloggingssida.
   - Etter POST blir brukaren send tilbake til sida han kom frå, men **berre til ein intern sti** som byrjar med `/` og ikkje `//`, så det ikkje blir ein open redirect. Ellers til `/lager`.
2. **Omsetjing:**
   - Lag `minmat/omsetjing.py` med ein funksjon `t(tekst, malform)` og ei ordbok nynorsk → bokmål for **alle** synlege tekstar i malane og i `tekstar.py`. Standard er å returnere nynorsk-teksten uendra.
   - Registrer ein Jinja-global eller -filter i `web/felles.py` som les målforma frå `request.session`.
   - Bruk han på alle synlege tekstar i malane.
   - Meldingar frå `tekstar.py` som blir viste via flash eller feil, blir omsette når dei blir viste. Det skal ikkje krevje endring i alle tenestene: omset i `side()` eller i flash-visinga.
   - E-posten (varselet) kan bli verande på nynorsk. Skriv det i rapporten.
3. **Forbruksmeldingar:** Bokmålsformer skal forståast uansett valt målform. Mange er alt støtta. Legg til det som manglar for dei vanlegaste: «jeg brukte», «spiste opp», «melk», «melka», «egget», «tomt». Endre berre `forbruk_tolking.py` *additivt*, og ikkje endre oppførsel for nynorsk.
4. **Testar** i `tests/test_malform.py`:
   - standard er nynorsk
   - byte til bokmål endrar tekst på `/lager` og `/logg-inn`
   - byte tilbake fungerer
   - ein redirect til ein ekstern URL blir avvist (går til `/lager`)
   - bokmålsforbruk («jeg brukte 2 egg») fungerer
   - brytaren er ei POST-handling, ikkje ein GET som endrar data
5. Køyr alle testane med `C:/Users/magnu/G137-tvedt/.venv/Scripts/python -m pytest -q`. Alle skal vere grøne, også dei 359 som fanst frå før. Eksisterande testar som sjekkar nynorsk tekst, skal framleis passere, sidan standard er nynorsk.

## Filgrenser

Du eig: `minmat/omsetjing.py` (ny), `minmat/web/templates/*.html`, `minmat/web/felles.py`, `minmat/web/ruter/malform.py` (ny) og `tests/test_malform.py` (ny). Til `minmat/main.py` kan du berre leggje til `malform` i lista over rutemodular. Til `forbruk_tolking.py` kan du berre gjere additive endringar. Rør **ikkje** CSS-filene, `domene/kopling.py`, `data/` eller `scripts/`. Ein annan utviklar jobbar med desse samtidig.

## Commit og rapport

Commit i worktree-greina med meldinga «Story 6.6: velje målform nynorsk/bokmål (agent E)». Ikkje push. Lever ein sluttrapport på maks 15 liner: commit-hash, testtal og avvik. Er du ikkje ferdig kl. 03:10, commit det som er grønt og rapporter kva som står att.
