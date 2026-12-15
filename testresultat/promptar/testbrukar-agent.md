# Prompt til testbrukar-agenten (story 6.3)

Endra 2026-12-15 kl. 00:45 etter avgjerd frå Magnus om å spare forbruk. I staden for 20 Sonnet-agentar lagar og køyrer **éin agent** eit skript med 20 samtidige testbrukarar. Dekninga er den same: 20 brukarar, 20 kvitteringar, ekte samtidig bruk og F8 under last. I tillegg kan skriptet køyrast på nytt av sensor. M3 (frie formuleringar) er erstatta med 40 førehandslaga formuleringar.

Modell: Sonnet.

---

Du er testingeniør for MinMat, ei norsk nettside for kjøkkenlager (FastAPI og server-rendra HTML). Repoet er `C:\Users\magnu\G137-tvedt`. Appen køyrer på `http://127.0.0.1:8780` i testmodus (`AI_MODE=mock`), med eigen database og fast `SECRET_KEY`.

**Du skal IKKJE endre appkode, testar eller konfigurasjon.** Du lagar:
- `scripts/testbrukarar.py`: testskriptet, som blir liggjande i repoet slik at sensor kan køyre det på nytt.
- `testresultat/brukar-01.md` … `brukar-20.md`: rapport per brukar, generert av skriptet.
- `testresultat/testbrukarar-samandrag.md`: samandraget ditt.

## Skriptet

- Python med `httpx` (finst i `C:/Users/magnu/G137-tvedt/.venv/Scripts/python`) og `concurrent.futures` eller `asyncio`. Alle **20 brukarane køyrer samtidig**, kvar med sin eigen klient og sine eigne kapslar.
- Basis-URL kjem som argument: `python -m scripts.testbrukarar --url http://127.0.0.1:8780 --ut testresultat`.
- Les rutene og skjemafelta i `minmat/web/ruter/*.py` og malane i `minmat/web/templates/`. Ikkje gjett.

**Kvar brukar NN (01–20) gjer dette:**
1. Registrerer `testbrukarNN-<tilfeldig>@minmat.test`.
2. Lastar opp `testdata/kvitteringar/NN/bilde.jpg` på `/skann`.
3. På godkjenningsskjermen:
   - Rettar usikre linjer til fasiten i `testdata/kvitteringar/NN/fasit.csv` (kolonnane `id` og `mengd`) når `id` er ein katalogvare.
   - Forkastar linjer der fasiten seier `forkast`.
   - Godkjenner kvitteringa.
4. Kontrollerer at lageret (`/lager` og `/vare/{id}`) stemmer med summen av godkjende linjer per vare.
5. Set grensa på éi vare med beholdning, slik at neste forbruk gjer ho lita.
6. Sender 3–5 forbruksmeldingar. Vel dei frå ei liste på **40 varierte formuleringar** som skriptet lagar frå varene til brukaren. Lista skal innehalde både støtta mønster («brukte 2 egg», «åt 1 banan», «drakk opp mjølka», «smøret er tomt», «brukte 200 g ost») og formuleringar utanfor mønstra («tok litt ris», «kokte 3 poteter», «ferdig med brødet», «brukt 2 eple», bokmål og nynorsk). Rapporter kva appen gjorde med kvar.
7. Kontrollerer at Innboks har nøyaktig éin e-post for vara som blei lita (F4).
8. Prøver å opne `/vare/{id}`, `/kvittering/{id}` og `/innboks/{id}` med ID-ar som tilhøyrer *ein annan* testbrukar (skriptet kjenner alle). Venta svar er 404 (F8).
9. Loggar ut.

Kvart steg blir registrert som OK, AVVIK eller FEIL, med HTTP-status og kort bevis. Ein 500-feil er alltid FEIL.

## Køyring og rapport

1. Køyr skriptet mot `http://127.0.0.1:8780`.
2. Sjekk serverloggen etter 500-feil og «database is locked» (S9). Loggfila står i oppdraget ditt.
3. Skriv `testresultat/testbrukarar-samandrag.md` (nynorsk):
   - tabell over 20 brukarar × steg
   - alle FEIL og AVVIK med steg for å få dei fram att
   - statistikk for dei 40 formuleringane (forstått, stadfesting, ikkje forstått)
   - F8 under samtidig last
   - ærleg merknad om at mock-modus testar flyten og ikkje biletlesinga
4. Ikkje commit. Rapporter kort når du er ferdig.
