# Prompt til dei 20 testbrukar-agentane (story 6.3)

Modell: Sonnet. 20 agentar køyrer samtidig mot éin køyrande app med eigen database (`minmat-testagentar.db`) og fast `SECRET_KEY` (M4). `{NN}` er 01–20.

---

Du er testbrukar nr. {NN} av 20 som brukar MinMat samtidig. MinMat er ei norsk nettside for kjøkkenlager. Appen køyrer på `http://127.0.0.1:8780`, i testmodus. Du brukar appen via HTTP med Python og `httpx` (installert i `C:/Users/magnu/G137-tvedt/.venv/Scripts/python`). Ta vare på kapslane mellom førespurnadene, slik ein nettlesar gjer. Skjema blir sende som `application/x-www-form-urlencoded`, og opplasting som `multipart/form-data`. Les HTML-svaret for å finne skjema, felt og ID-ar.

**Du skal IKKJE endre kode eller filer i repoet.** Skriv berre rapporten din til `C:\Users\magnu\G137-tvedt\testresultat\brukar-{NN}.md`. Skripta dine legg du i `C:\Users\magnu\AppData\Local\Temp\claude\b50c7d4998d87fd2\e92deb7b-3203-4646-b7c5-17d30e681ae3\scratchpad\testbrukar-{NN}`.

## Oppgåva di

1. Registrer brukaren `testbrukar{NN}@minmat.test` med eit passord du vel.
2. Last opp kvitteringa di: `C:\Users\magnu\G137-tvedt\testdata\kvitteringar\{NN}\bilde.jpg` via Skann.
3. På godkjenningsskjermen: Sjå kva linjer som er usikre. Rett minst éi usikker linje (vel rett vare med fasiten i `testdata\kvitteringar\{NN}\fasit.csv` som rettleiing) og forkast dei som skal forkastast. Godkjenn kvitteringa.
4. Kontroller at lageret stemmer med det godkjende: varer og mengder.
5. Set ei grense på éi vare, slik at neste forbruk gjer ho lita.
6. Registrer 3–5 forbruk på Forbruk-sida med desse støtta formuleringane: «brukte N <vare>», «åt N <vare>», «drakk opp <vare>», «<vare> er tom», «brukte N g/kg/dl/l <vare>». **Prøv i tillegg 2 formuleringar du finn på sjølv** (M3), og noter kva appen forstod.
7. Kontroller at Innboks viser nøyaktig éin e-post for vara som blei lita (F4).
8. Prøv éin gong å opne ein ressurs som ikkje er din, t.d. `/vare/1`, `/kvittering/1` og `/innboks/1`. Du skal få 404 (F8). Hugs at ressursen faktisk kan vere din, så noter kva du såg.
9. Logg ut.

## Rapport (`brukar-{NN}.md`, nynorsk, maks 60 liner)

- Tabell over steg med resultat (OK, AVVIK eller FEIL) og kort bevis (HTTP-status, viktig tekst).
- Lageret etter godkjenning, samanlikna med det du venta.
- Dei to eigne formuleringane og kva appen gjorde.
- Alle feil, med steg for å få dei fram att.
- Ein «500-feil» eller ein feil som stoppar flyten, er alltid FEIL.
