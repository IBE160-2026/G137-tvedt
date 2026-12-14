---
status: final
stepsCompleted: [1, 2, 3, 4]
inputDocuments:
  - _bmad-output/planning-artifacts/prds/prd-G137-tvedt-2026-12-14/prd.md
  - _bmad-output/planning-artifacts/prds/prd-G137-tvedt-2026-12-14/addendum.md
  - _bmad-output/planning-artifacts/ux-designs/ux-G137-tvedt-2026-12-14/DESIGN.md
  - _bmad-output/planning-artifacts/ux-designs/ux-G137-tvedt-2026-12-14/EXPERIENCE.md
  - _bmad-output/planning-artifacts/architecture/architecture-G137-tvedt-2026-12-14/ARCHITECTURE-SPINE.md
  - _bmad-output/planning-artifacts/architecture/architecture-G137-tvedt-2026-12-14/FORKLARING.md
---

# MinMat – oppdeling i epics og stories

## Oversikt

Dette dokumentet deler krava i PRD-en, UX-spesifikasjonen og arkitekturen opp i epics og stories som kan implementerast.

## Kravoversikt

### Funksjonelle krav

FR1: Ein besøkjande kan lage konto (e-post og passord på minst 8 teikn), logge inn og logge ut. Duplikat-e-post blir avvist, passord blir lagra som hash, og sider med lagerdata krev innlogging.
FR2: Ein brukar ser og endrar berre sitt eige lager. Oppslag på andre sine data gir «ikkje funne» (F8).
FR3: Varekatalog med minst 200 generiske katalogvarer (namn, kategori, basiseining, pakning, minst eitt alias, ingen merke, variantar som lett-/heil-/laktosefri mjølk). Lasta inn frå fil.
FR4: Kopling av tekst til katalogvare i rekkjefølgja lærte alias → felles alias → KI-tolkar. Ser bort frå store og små bokstavar, merke og storleik. Treff gir sikkerheit 1,0, og ingen treff gir usikker.
FR5: Retting av ei kvitteringslinje lagrar eit lært alias per brukar, og det blir brukt neste gong.
FR6: Mengd = antal × storleik frå teksten («1L», «500G», «12STK», «6 PK»), rekna om til basiseininga. Manglar storleiken, blir pakningsstorleiken brukt og linja merkt usikker. `pakke` = antal.
FR7: Lageroversikt med namn, beholdning og om vara er lita. Lita varer står først. Søk på namn utan omsyn til store og små bokstavar. Brukbar på 360 px.
FR8: Manuell registrering (frå katalogen eller med eige namn og eining), endring og sletting. Same katalogvare aukar den eksisterande vara. Negative verdiar blir avviste.
FR9: Grense per vare. Standard 0. Endra grense blir vurdert for varsel.
FR10: Opplasting av kvitteringsbilde (JPEG/PNG, maks 10 MB) lagar ei kvittering `til godkjenning` med linjer. Ingen linjer gir beskjed og tilbod om manuell registrering.
FR11: Usikre linjer kjem ikkje inn i lageret før brukaren har godkjent eller retta dei. Kvitteringa kan ikkje godkjennast med usikre linjer att (F7).
FR12: Pant, berepose, rabatt, sum og betaling blir føreslått forkasta.
FR13: Godkjenningsskjerm: råtekst, foreslått vare, mengd og status. Brukaren kan rette vare og mengd og forkaste. Brukbar på 360 px.
FR14: Godkjenning legg godkjende linjer til i lageret (F6). Nye katalogvarer gir nye varer, og forkasta linjer blir hoppa over. Kvitteringa kan godkjennast berre éin gong, og bildet blir sletta etterpå.
FR15: Forbruksmelding reduserer beholdninga (F1, F2). «opp», «tom» og «ferdig» gir 0. Kopling berre mot varer brukaren har. Regelmønster utan KI. Kvar endring blir lagra som forbrukshending.
FR16: Beholdninga blir aldri negativ, og brukaren får melding om avviket (F3).
FR17: Vage mengder og usikre eller fleirtydige varer krev stadfesting. Meldingar som ikkje kan tolkast, endrar ingenting.
FR18: Angre siste forbrukshending. Gir same beholdning som før og kan nullstille varselet.
FR19: Éin e-post når ei vare blir lita (F4). Ingen ny før vara har vore over grensa (F5). E-posten har varenamn, beholdning og lenkje. Gjeld alle kjelder til endring.
FR20: Varselet blir nullstilt når beholdninga går over grensa.
FR21: Feil ved sending stoppar ikkje oppdateringa. Feilen blir logga, og vara er framleis markert lita.
FR22: `AI_MODE` (standard mock). Mock kjenner att eksempelkvitteringar på innhald. Ukjend kvittering gir tom liste og melding. Forbruk blir tolka med reglar. `live` utan nøkkel gir feil ved oppstart.
FR23: `EMAIL_MODE` (standard log). Log lagrar e-posten for testinnboksen, som berre viser brukaren sine eigne. Smtp brukar `.env`.
FR24: Seed-skript lagar demobrukar (innloggingsdata i README) med minst 10 varer, éi like over grensa. Kan køyrast fleire gonger.
FR25: `testdata/` har 20 sladda kvitteringar med avskrivne linjer, fasit og kjelde.
FR26: Målingsskript køyrer koplinga mot fasiten og viser del rette totalt og per kvittering, med feilliste. Berre felles alias.
FR27: Live-tolking via Gemini med validering av svaret. Testa med mocka svar, ikkje målt mot ekte bilete.

### Ikkje-funksjonelle krav

NFR1: Alle sider er brukbare på 360 px utan vassrett rulling. Trykkflater minst 44 px.
NFR2: Brukargrensesnittet er på nynorsk.
NFR3: Sider svarar på under 1 sekund lokalt i testmodus med demodata.
NFR4: Personvern: kvitteringsbilde blir sletta etter godkjenning, testdata er sladda, og passord er hasha.
NFR5: Hemmelegheiter ligg i `.env` (ikkje i git), og `.env.example` listar alle variablane.
NFR6: Ein ny person kan starte appen i testmodus med éin installasjonskommando og éin startkommando, utan kontoar.
NFR7: F1–F8 er dekte av automatiske testar som køyrer i testmodus utan nettverk.

### Tilleggskrav frå arkitekturen

- Ingen startmal. Prosjektet blir sett opp for hand etter mappestrukturen i spinen (`minmat/` med `web`, `tenester`, `domene`, `data` og `adapterar`, pluss `requirements.txt`). Dette er story 1.1.
- AD-1: Ruter inneheld ingen forretningsreglar.
- AD-2: All endring av beholdning og grense går gjennom `tenester.lager.juster` og `set_grense`. Varer blir oppretta berre via `finn_eller_opprett`. Forbrukshending lagrar faktisk trekt mengd.
- AD-3: `varsel_sendt` blir sett true berre ved vellukka sending og false når vara ikkje er lita.
- AD-4: Mengder er heiltal i tusendelar. Omrekning berre i `domene.mengd`.
- AD-5: Alle oppslag tek `brukar_id`. Feil eigar gir 404.
- AD-6: Portane `KiTolkar` og `EpostSendar`, valde berre i `avhengigheiter.py`. Live-svar blir validert med Pydantic.
- AD-7: `domene.kopling.kople_linje` er rein og blir delt med målingsskriptet. `USIKKER_TERSKEL = 0.8` står berre i `domene.reglar`.
- AD-8: `data/varekatalog.csv` (id, namn, kategori, eining, pakning, alias) med upsert på slug-id ved oppstart.
- AD-9: SessionMiddleware med `SameSite=Lax`, bcrypt og avhengigheita `krev_brukar`.
- AD-10: Alle visuelle token som CSS-variablar i `tokens.css`.
- AD-11: Eitt `Settings`-objekt med testmodus som standard og `.env.example`.
- AD-12: Opplastingar i `uploads/` (gitignore), sletta ved godkjenning. Mock kjenner att på sha256.
- Konvensjonar: norske domenenamn utan æøå, UTC lagra og Oslo-tid vist, `DomeneFeil`, flash-meldingar med POST-redirect-GET, éi DB-økt per førespurnad, pytest med SQLite per test, testnamn `test_f1_...`.
- Agentplan (avtalt med brukaren 2026-12-14):
  - **Katalog-agent** lagar varekatalogen utan å sjå testkvitteringane.
  - **Testdata-agent** lagar dei 20 kvitteringane.
  - `bmad-code-review` etter epic 2 og 5.
  - **Sikkerheitsagent** (Opus, rapporterer berre) etter epic 5.
  - **20 testbrukar-agentar** (Sonnet, éin brukar og éi kvittering kvar, samtidig) til slutt.

### UX-krav

UX-DR1: `tokens.css` med alle fargar, avstandar og radiar frå DESIGN.md som CSS-variablar (`--lime`, `--graphite` …). Ingen fargekodar utanfor fila.
UX-DR2: Grunnmal (`base.html`) med grafitt topplinje (tittel og Logg ut). På mobil under 900 px: svart botnmeny med Lager, Skann, Forbruk og Innboks, der aktivt val er lime, og 64 px luft nedst. På PC: menyen i topplinja og ingen botnmeny. Innhaldet maks 1100 px.
UX-DR3: Nedtrekkbar seksjon som `<details>` med tittel og tal på element. Seksjonar som treng merksemd, er opne frå start.
UX-DR4: Knappar: primær (lime med svart tekst, maks éin per skjermbilete, inaktiv med forklaring når handlinga ikkje er lov) og sekundær (kvit med grafitt kant). Minst 44 px.
UX-DR5: Statusmerke med tekst: «lita» og «usikker» i gult, «godkjend» i lime.
UX-DR6: Statuslinje (flash) med `role="status"` øvst i innhaldet. Feltfeil i raud tekst under feltet, og feltet beheld verdien.
UX-DR7: Felt med `<label>`, 16 px skrift og lime fokusring. Vareveljar som `<select>` med `<optgroup>` per kategori.
UX-DR8: Lagerside på mobil: søk øvst, «Legg til vare», «Lite no» ope og kategoriseksjonar lukka. På PC: to kolonner med sidekolonna «Lite no» og «Siste forbruk».
UX-DR9: Godkjenningsskjerm: seksjonane «Treng svar» (ope, gul venstrekant), «Klare til lageret» og «Blir forkasta». Primærknappen er inaktiv med teksten «N linjer treng svar». På PC: tabell og samanstilling i sidekolonna.
UX-DR10: Forbruksside med felt, Registrer, resultatlinja «Egg: 6 → 3 stk» med Angre, stadfestingskort for vage eller fleirtydige meldingar, og seksjonane «Døme» og «Siste forbruk».
UX-DR11: Alle tilstandane i tilstandstabellen i EXPERIENCE.md med nøyaktig tekst (tomt lager, ingen treff, ingen lita varer, uleseleg kvittering, ukjend kvittering i testmodus, allereie godkjend, avvik, uforståeleg melding, tom innboks, skjemafeil).
UX-DR12: Tekstreglane i «Røyst og tone»: tal og einingar, korte setningar på nynorsk, ingen utropsteikn.
UX-DR13: POST-redirect-GET på alle skjema. Sletting krev stadfesting.
UX-DR14: Tilgjengelegheit: tastatur, synleg fokus, tekst og ikkje berre farge, brukbar med 200 % tekstforstørring.
UX-DR15: Alt fungerer utan JavaScript. JS-forbetringar er utsette.

### Dekning av FR

FR1: Epic 1 – konto, innlogging og utlogging
FR2: Epic 1 – kvar brukar har sitt eige lager (F8)
FR3: Epic 2 – varekatalog med minst 200 varer (katalog-agent)
FR4: Epic 5 – kopling av kvitteringstekst til katalogvare (namnekopling for forbruk i Epic 3)
FR5: Epic 5 – lærte alias
FR6: Epic 5 – mengd og eining frå kvitteringslinja
FR7: Epic 2 – lageroversikt med søk
FR8: Epic 2 – manuell registrering og redigering
FR9: Epic 2 – grense per vare
FR10: Epic 5 – opplasting av kvittering
FR11: Epic 5 – usikre linjer (F7)
FR12: Epic 5 – linjer som ikkje er matvarer
FR13: Epic 5 – godkjenningsskjerm
FR14: Epic 5 – godkjenning oppdaterer lageret (F6)
FR15: Epic 3 – tolking av forbruksmelding (F1, F2)
FR16: Epic 3 – aldri negativ beholdning (F3)
FR17: Epic 3 – usikre og vage forbruksmeldingar
FR18: Epic 3 – angre
FR19: Epic 4 – éin e-post når ei vare blir lita (F4, F5)
FR20: Epic 4 – nullstilling av varsel
FR21: Epic 4 – feil ved utsending
FR22: Epic 1 (Settings og val av adapter), Epic 3 (mock-tolking av forbruk), Epic 5 (mock-kvittering)
FR23: Epic 4 – e-postmodus og testinnboks
FR24: Epic 2 – demodata
FR25: Epic 5 – testsett med 20 kvitteringar (testdata-agent)
FR26: Epic 6 – målingsskript
FR27: Epic 5 – live-tolking via Gemini

## Avgjerder frå rundbordet (2026-12-14)

Avgjerdene kjem frå ein gjennomgang i party mode og er godkjende av Magnus:

1. **Stoppklosse:** Live-tolking med Gemini (FR27) er den siste storyen i Epic 5. Han blir kutta først viss tida ikkje strekk til, **men berre etter godkjenning frå Magnus**. Ingenting blir kutta utan godkjenning.
2. **Koplinga først:** Den første storyen i Epic 5 er den reine koplingsfunksjonen (AD-7) med testar, før skjermbileta.
3. **Bevis i filer, isolert frå koden:** Kvar testbrukar-agent skriv berre til `testresultat/brukar-NN.md` og køyrer mot ein eigen database (`minmat-testagentar.db`). Prompten til katalog-agenten og sikkerheitsagenten blir lagra i `testresultat/promptar/`.
4. **Isolasjonstest frå Epic 1:** Ein test-fixture med to brukarar. Kvar story som lagar ei rute med brukardata, legg til ein test som prøver brukar B sine data med sesjonen til brukar A og forventar 404 (F8, AD-5). Det er ein del av «ferdig» for kvar story.
5. **Fargestopp:** Etter Epic 2 ser Magnus på lagersida på mobil og PC i 5 minutt, og godkjenner eller avslår fargane i `tokens.css`.
6. **Sensor som brukar:** Seed-skriptet lagar ein ferdig demobrukar (innlogging i README, med merknad om at kontoen berre finst i demodata). Registrering fungerer òg, slik at sensor kan teste F8 med ein eigen brukar.
7. **CIA-triaden er mandatet for sikkerheitsagenten:**
   - **Konfidensialitet:** F8, passordhash, opplasting og bilde.
   - **Integritet:** AD-2 og validerte KI-svar.
   - **Tilgjengelegheit:** feil i KI eller e-post tek ikkje ned appen (FR21).
8. **Funn-ID i testnamn:** Testar nemner ID-en til funnet eller kravet, slik at sensor kan følgje sporet funn → krav → test.
9. **Agentane startar samtidig med story 1.1:** Katalog-agenten og testdata-agenten køyrer parallelt med Epic 1. Katalogen må vere ferdig før Epic 5.
10. **Forsyningskjeda:** `pip-audit` på avhengigheitene i story 6.2. **Opplastingsknappen:** blir inaktiv med «Les kvitteringa …» når skjemaet blir sendt (story 5.3).
11. **Frist kl. 04:00 (avgjerd 2026-12-14 kl. 23:40):** Kvalitetsportane 2.6 og 5.7 blir slått saman til éin kodegjennomgang ca. kl. 02:15. Epic 2–5 blir bygde av parallelle programmeringsagentar i eigne git-worktrees etter at grunnmuren er laga. Magnus godkjenner kvar samanslåing.

## Epicliste

### Epic 1: Konto og trygg start
Ein ny brukar kan starte appen i testmodus utan nøklar, lage konto, logge inn og sjå sitt eige (tomme) lager i eit mobil- og PC-tilpassa grensesnitt.
**FR dekte:** FR1, FR2, FR22 (konfigurasjon). **Også:** NFR2, NFR5, NFR6, UX-DR1, UX-DR2, UX-DR6, UX-DR13–15, AD-1, AD-5, AD-9, AD-11.

### Epic 2: Eit lager du kan stole på i butikken
Brukaren kan leggje inn varer frå ein katalog med over 200 daglegvarer, sjå kva som er lite, søkje i lageret og setje grenser. Appen er nyttig utan skanning. Demobrukaren finst.
**FR dekte:** FR3, FR7, FR8, FR9, FR24. **Også:** NFR1, NFR3, UX-DR3–5, UX-DR7, UX-DR8, AD-2, AD-4, AD-8. **Agentar:** katalog-agenten (startar parallelt med Epic 1), `bmad-code-review` etter epicen.

### Epic 3: Forbruk med vanlege ord
Brukaren skriv «brukte 2 egg» eller «drakk opp mjølka», og lageret blir oppdatert. Beholdninga blir aldri negativ, vage meldingar må stadfestast, og brukaren kan angre.
**FR dekte:** FR15, FR16, FR17, FR18, FR22 (mock-tolking av forbruk). **Også:** UX-DR10, UX-DR12, AD-2, AD-6, AD-7.

### Epic 4: Varsel før det er tomt
Brukaren får éin e-post når ei vare blir lita, og ingen fleire før vara er fylt på igjen. I testmodus synest e-posten i Innboks.
**FR dekte:** FR19, FR20, FR21, FR23. **Også:** AD-3, AD-6.

### Epic 5: Skann kvitteringa
Brukaren lastar opp eit bilde av kvitteringa, ser foreslåtte varer med mengd, rettar det som er usikkert og godkjenner. Lageret blir oppdatert, og rettingar blir hugsa til neste gong.
**FR dekte:** FR4, FR5, FR6, FR10, FR11, FR12, FR13, FR14, FR22 (mock-kvittering), FR25, FR27. **Også:** NFR4, UX-DR9, UX-DR11, AD-6, AD-7, AD-12. **Agentar:** testdata-agenten (startar parallelt med Epic 1), `bmad-code-review` etter epicen.

### Epic 6: Sensor kan stole på MinMat
Sensor (UJ-5) er brukaren her. Kvaliteten er dokumentert med bevis i repoet: 85 %-målinga er køyrd, sikkerheitsagenten har gått gjennom appen og funna er retta, og 20 testbrukar-agentar har brukt appen samtidig. Sensor kan køyre alt etter README.
**FR dekte:** FR26. **Også:** NFR3, NFR6, NFR7 (sluttsjekk), SM-1, SM-2, SM-3. **Agentar:** sikkerheitsagenten (Opus), 20 testbrukar-agentar (Sonnet).

## Felles definisjon av ferdig (gjeld alle stories)

- Alle akseptansekriterium har automatiske testar i `tests/`, og `pytest` er grønt i testmodus utan nettverk.
- Kvar ny rute med brukardata har ein isolasjonstest: brukar A prøver B sine data og får 404 (F8, AD-5, rundbordspunkt 4).
- Koden følgjer AD-1 til AD-12 og konvensjonane i arkitekturspinen.
- All tekst i grensesnittet er nynorsk og følgjer «Røyst og tone» (UX-DR12). Fargar og storleikar kjem berre frå `tokens.css` (UX-DR1).
- Sidene fungerer utan JavaScript (UX-DR15), og på 360 px og PC (UX-DR2).
- Éin commit per story, med story-ID i meldinga.
- Ingen GET-rute endrar data. Slett, angre, godkjenn og logg ut er POST, og kvar av dei har ein test (S3).
- Malane brukar aldri `|safe` på data frå brukarar eller KI (S4).
- Tid blir henta via ein funksjon som testane kan styre. Testane brukar ikkje `sleep` (M10).
- Koden brukar ikkje syntaks som er nyare enn Python 3.12 (M6).
- Alle meldingar frå Python-koden (statuslinjer, feilmeldingar, e-posttekst) ligg i `minmat/tekstar.py`, ikkje spreidde i koden. Det gjer bokmål (story 6.6) billig å leggje til seinare.
- Testnamn nemner ID-en til kravet eller funnet dei dekkjer (`test_f6_…`, `test_s1_…`, `test_b3_…`, `test_m7_…`), slik at sporet funn → krav → test kan følgjast med `grep` (rundbordspunkt 8).

## Epic 1: Konto og trygg start

Ein ny brukar kan starte appen i testmodus utan nøklar, lage konto, logge inn og sjå sitt eige (tomme) lager i eit grensesnitt som er tilpassa mobil og PC.

### Story 1.1: Køyrbar app i testmodus med grunnmal

Som sensor
vil eg starte MinMat med éin installasjonskommando og éin startkommando, utan nøklar,
slik at eg kan prøve appen med ein gong.

**Akseptansekriterium:**

**Gitt** ein rein klone av repoet med Python 3.12 eller nyare
**Når** eg køyrer `pip install -r requirements.txt` og `uvicorn minmat.main:app`
**Så** startar appen på `http://127.0.0.1:8000` utan `.env` og utan feil
**Og** `Settings` (AD-11) har standardverdiane `AI_MODE=mock`, `EMAIL_MODE=log` og `DATABASE_URL=sqlite:///minmat.db`, og `.env.example` listar alle variablane.

**Gitt** at appen køyrer
**Når** eg opnar ei side på 360 px breidd
**Så** ser eg grafitt topplinje og svart botnmeny med Lager, Skann, Forbruk og Innboks (UX-DR2)
**Og** på 900 px og breiare ligg menyen i topplinja, og det er ingen botnmeny.

**Gitt** CSS-filene
**Når** dei blir gjennomgått
**Så** er alle fargar, avstandar og radiar definerte berre i `minmat/web/static/css/tokens.css` med namn frå DESIGN.md (UX-DR1, AD-10)
**Og** primær- og sekundærknapp, felt og fokusring er stylte etter DESIGN.md (UX-DR4, UX-DR7, UX-DR14).

**Gitt** eit menypunkt eller ein knapp som peikar på ei side som ikkje er bygd enno
**Når** eg trykkjer på han
**Så** ser eg ei enkel side med «Denne delen kjem snart.» i grunnmalen, og ikkje ein 404-feil
**Og** storyen som byggjer sida, byter ut denne plasshaldaren. Kvar story er dermed ferdig utan dei neste (validering steg 4).

**Gitt** prosjektet
**Når** eg køyrer `pytest`
**Så** køyrer ein røyktest som startar appen med `TestClient` og ein SQLite-fil i `tmp_path`
**Og** mappestrukturen følgjer «Structural Seed» i spinen, og `uploads/`, `.env` og `*.db` står i `.gitignore`.

**Gitt** at `SECRET_KEY` ikkje er sett
**Når** appen startar
**Så** blir det generert ein tilfeldig nøkkel med `secrets.token_urlsafe`, og det finst ingen fast standardverdi i koden (S1)
**Og** ein sesjonskapsel signert med ein annan nøkkel blir avvist (test).

**Gitt** SQLite-databasen
**Så** blir han opna med WAL-modus og `busy_timeout` på minst 5 sekund, slik at samtidige skrivingar ventar i staden for å feile (S9).

**Gitt** `requirements.txt`
**Så** er alle avhengigheitene låste til versjonane i spinen med `==` (M5).

**Gitt** ein rein klone utan `uploads/`
**Når** appen startar
**Så** blir mappa oppretta (M7).

### Story 1.2: Registrering, innlogging og utlogging

Som Ingrid
vil eg lage konto med e-post og passord og logge inn,
slik at lageret mitt er mitt eige.

**Akseptansekriterium:**

**Gitt** at eg ikkje er innlogga
**Når** eg registrerer meg med ny e-post og eit passord på minst 8 teikn
**Så** blir det laga ein brukar med passordet hasha med bcrypt (FR1, AD-9)
**Og** eg blir innlogga og send til Lager med statuslinje (UX-DR6).

**Gitt** at e-posten finst frå før, eller passordet er kortare enn 8 teikn
**Når** eg registrerer meg
**Så** blir registreringa avvist med raud feiltekst under feltet, og feltet beheld verdien (UX-DR6).

**Gitt** ein eksisterande brukar
**Når** eg loggar inn med feil passord
**Så** får eg ei generell feilmelding som ikkje avslører om e-posten finst.

**Gitt** at eg er innlogga
**Når** eg trykkjer Logg ut
**Så** blir sesjonen tømd, og sider med lagerdata sender meg til `/logg-inn`.

**Gitt** 5 feil innloggingar for same e-post innan 5 minutt
**Når** eg prøver igjen
**Så** blir forsøket avvist i 5 minutt med ei generell melding, også med rett passord (S2).

**Gitt** eit passord over 72 byte
**Når** eg registrerer meg eller loggar inn
**Så** får eg ei feilmelding og ikkje ein 500-feil (S8)
**Og** sesjonen blir tømd før `brukar_id` blir sett ved innlogging.
**Og** e-postadressa blir normalisert (trim og små bokstavar) før lagring og innlogging, slik at «Ingrid@X.no » og «ingrid@x.no» er same konto (B12).

**Gitt** alle skjema i storyen
**Når** dei blir sende
**Så** følgjer dei POST-redirect-GET (UX-DR13), og sesjonskapselen har `SameSite=Lax`.

### Story 1.3: Tom lagerside og isolasjonstest

Som Ingrid
vil eg sjå mitt eige lager med ein gong etter innlogging,
slik at eg veit kvar eg skal byrje.

**Akseptansekriterium:**

**Gitt** at eg er innlogga og ikkje har varer
**Når** eg opnar Lager
**Så** ser eg «Lageret er tomt. Skann ei kvittering eller legg til ei vare.» (UX-DR11).

**Gitt** testane
**Når** `pytest` køyrer
**Så** finst det ein fixture med to innlogga brukarar (A og B) og ein hjelpar `forvent_isolert(klient_a, url_til_b_sine_data)` som krev 404 (FR2, F8)
**Og** testen er dokumentert i `tests/README.md` som obligatorisk for alle nye ruter med brukardata.

**Gitt** at eg ikkje er innlogga
**Når** eg opnar `/lager`
**Så** blir eg send til `/logg-inn`.

## Epic 2: Eit lager du kan stole på i butikken

Brukaren kan leggje inn varer frå ein katalog med over 200 daglegvarer, sjå kva som er lite, søkje i lageret og setje grenser. Appen er nyttig utan skanning. Demobrukaren finst.

### Story 2.1: Varekatalog med minst 200 daglegvarer

Som Ingrid
vil eg at MinMat kjenner vanlege daglegvarer frå før,
slik at eg slepp å skrive inn kvar vare.

**Akseptansekriterium:**

**Gitt** katalog-agenten
**Når** han lagar `data/varekatalog.csv`
**Så** har fila minst 200 rader med `id` (slug), `namn`, `kategori`, `eining` (`stk`/`l`/`kg`/`pakke`), `pakning` og `alias` (skilde med `|`) (FR3, AD-8)
**Og** agenten har **ikkje** hatt tilgang til `testdata/`, og prompten hans er lagra i `testresultat/promptar/katalog-agent.md` (SM-C1).

**Gitt** katalogfila
**Når** testane køyrer
**Så** finst det minst 200 unike `id`-ar, kvar rad har minst eitt alias, og ingen namn inneheld merke frå ei liste over kjende merke (Tine, Q, Gilde, Prior, Grandiosa, Coop, Kiwi, Rema, First Price, Eldorado)
**Og** lettmjølk, heilmjølk og laktosefri mjølk er eigne katalogvarer.
**Og** kvart alias er unikt i heile katalogen etter normalisering, og testen listar eventuelle duplikat. Fila blir lesen med `encoding="utf-8"` (M1).

**Gitt** ein tom database
**Når** appen startar to gonger
**Så** blir katalogen lasta inn med upsert på `id`, utan duplikat.

### Story 2.2: Leggje til vare manuelt

Som Ingrid
vil eg leggje til ei vare for hand,
slik at lageret stemmer sjølv når skanninga ikkje fungerer.

**Akseptansekriterium:**

**Gitt** at eg er innlogga
**Når** eg vel «Legg til vare», vel ei katalogvare frå vareveljaren (gruppert per kategori, UX-DR7) og skriv mengd
**Så** blir vara oppretta med `tenester.lager.finn_eller_opprett` og beholdninga sett via `lager.juster` (AD-2)
**Og** mengda blir lagra som heiltal i tusendelar via `domene.mengd` (AD-4).

**Gitt** at eg alt har lettmjølk
**Når** eg legg til lettmjølk igjen
**Så** aukar beholdninga på den eksisterande vara, og det blir ikkje laga ei ny (FR8).

**Gitt** at vara ikkje finst i katalogen
**Når** eg skriv eit eige namn og vel basiseining
**Så** blir vara oppretta utan katalogvare.

**Gitt** eit varenamn med HTML (t.d. `<script>alert(1)</script>`)
**Når** vara blir vist på Lager
**Så** er teksten escapa og blir ikkje køyrd (S4).

**Gitt** mengdene «0,5», «0.5», «2» og «1,25»
**Så** blir både komma og punktum godtekne av `domene.mengd` (B1)
**Og** meir enn 3 desimalar, negative tal eller meir enn 100 000 i basiseininga blir avviste med feiltekst (B1, B2).

**Gitt** ei negativ mengd
**Når** eg sender skjemaet
**Så** blir det avvist med feiltekst under feltet.

**Gitt** at brukar B prøver å endre lageret til A via skjemaet
**Så** gir isolasjonstesten 404.

### Story 2.3: Lageroversikt med «Lite no», kategoriar og søk

Som Ingrid i butikken
vil eg søkje og sjå kva som er lite,
slik at eg veit kva eg skal kjøpe.

**Akseptansekriterium:**

**Gitt** at eg har varer
**Når** eg opnar Lager
**Så** ser eg søkjefelt øvst, «Legg til vare», seksjonen «Lite no» open, og ein lukka `<details>`-seksjon per kategori med talet på varer (UX-DR3, UX-DR8)
**Og** kvar varelinje viser namn, beholdning med eining i tabulære tal, og eit gult «lita»-merke når beholdninga er lik eller under grensa (UX-DR5, FR7).

**Gitt** at eg søkjer på «ris» (GET `?q=ris`)
**Når** sida blir vist
**Så** blir berre varer der namnet inneheld «ris» viste, uavhengig av store og små bokstavar, og seksjonar med treff er opne
**Og** utan treff ser eg «Ingen varer heiter «ris».» og ein knapp for å leggje til vara.
**Og** spesialteikn som `%` og `_` i søket blir escapa og treffer berre seg sjølve. Tomt søk viser alle varer (B9).

**Gitt** at ingen varer er lita
**Så** viser «Lite no» teksten «Ingenting er lite no.».

**Gitt** ei skjermbreidd på 900 px eller meir
**Så** står «Lite no» i ei sidekolonne til høgre (UX-DR8).

**Gitt** ei skjermbreidd på 360 px og 200 % tekstforstørring
**Så** blir det ingen vassrett rulling (NFR1).

### Story 2.4: Endre, slette og setje grense for ei vare

Som Ingrid
vil eg rette beholdning, setje grense og slette varer,
slik at lageret stemmer og eg bestemmer sjølv kva som er «lite».

**Akseptansekriterium:**

**Gitt** ei vare i lageret mitt
**Når** eg trykkjer på varelinja
**Så** opnar Vare-sida med felt for beholdning og grense, og ein sletteknapp.

**Gitt** Vare-sida
**Når** eg endrar beholdning eller grense
**Så** går endringa gjennom `lager.juster` eller `lager.set_grense` (AD-2), og negative verdiar blir avviste.
**Og** ei ny vare har grense 0 som standard (FR9).

**Gitt** at eg trykkjer Slett
**Når** eg stadfestar
**Så** er vara sletta, og eg ser statuslinja på Lager (UX-DR13).
**Og** forbrukshendingane til vara blir sletta med henne. Kvitteringslinjer beheld teksten, men koplinga til vara blir fjerna (B11).

**Gitt** at brukar A prøver å opne, endre eller slette ei vare til brukar B
**Så** får A 404 (F8).

### Story 2.5: Demobrukar for sensor

Som sensor
vil eg logge inn på ein ferdig brukar med eit realistisk lager,
slik at eg kan prøve flyten på få minutt.

**Akseptansekriterium:**

**Gitt** `python -m scripts.seed`
**Når** skriptet blir køyrt
**Så** finst demobrukaren `demo@minmat.no` med eit kjent passord og minst 10 varer, der minst éi er like over grensa (FR24)
**Og** skriptet kan køyrast fleire gonger utan feil eller duplikat.
**Og** ei ny køyring set demolageret attende til kjend tilstand og rører ikkje andre brukarar (B15).

**Gitt** README
**Så** står innloggingsdata for demobrukaren der, med merknad om at kontoen berre finst i lokale demodata.

### Story 2.6: Kvalitetsport etter Epic 2

Som Magnus
vil eg ha uavhengig kodegjennomgang og sjå fargane i ekte nettlesar,
slik at feil og stygge val blir fanga før resten blir bygd på same grunnmur.

**Akseptansekriterium:**

**Gitt** at Epic 1 og 2 er ferdige
**Når** `bmad-code-review` har gått gjennom endringane
**Så** er alle funn retta, eller grunngjevne og avviste, og resultatet er lagra i `testresultat/kodegjennomgang-epic2.md`.

**Gitt** demobrukaren
**Når** Magnus opnar Lager på mobil og PC i 5 minutt
**Så** har Magnus godkjent fargane, eller endringane er gjorde berre i `tokens.css` (rundbordspunkt 5).

## Epic 3: Forbruk med vanlege ord

Brukaren skriv «brukte 2 egg» eller «drakk opp mjølka», og lageret blir oppdatert. Beholdninga blir aldri negativ, vage meldingar må stadfestast, og brukaren kan angre.

### Story 3.1: Registrere forbruk med tal

Som Ingrid
vil eg skrive «brukte 2 egg»,
slik at lageret blir oppdatert utan at eg må leite opp vara.

**Akseptansekriterium:**

**Gitt** 6 egg i lageret
**Når** eg skriv «brukte 2 egg» på Forbruk
**Så** er egg = 4 stk, og eg ser «Egg: 6 → 4 stk» (F1, FR15, UX-DR10).

**Gitt** 4 egg
**Når** eg skriv «brukte 10 egg»
**Så** er egg = 0, og eg ser «Du hadde berre 4 egg. Egg er sett til 0.» (F3, FR16).

**Gitt** «brukte -2 egg», «brukte 0 egg», ei tom melding eller ei melding over 500 teikn
**Så** blir lageret ikkje endra, og eg ser «Vi forstod ikkje meldinga …» eller ein feiltekst. Forbruk kan aldri auke beholdninga (B3, B13, test).

**Gitt** at egg alt er 0
**Når** eg skriv «brukte 1 egg»
**Så** blir egg verande 0, eg får melding om avviket, og det blir ikkje sendt ny e-post (B4, F5).

**Gitt** ost med basiseining kg
**Når** eg skriv «brukte 200 g ost»
**Så** blir 0,2 kg trekt frå. g/kg og ml/dl/l blir rekna om
**Og** ei eining som ikkje passar (t.d. «brukte 2 l egg») går til stadfesting etter FR17 (B6).

**Gitt** mønstra «brukte N <vare>» og «åt N <vare>»
**Når** dei blir tolka
**Så** skjer tolkinga i `domene.forbruk_tolking` med reglar, utan KI-tolkaren
**Og** varenamnet blir kopla berre mot varer brukaren har.

**Gitt** forbruket
**Så** blir det lagra som forbrukshending med faktisk trekt mengd (AD-2)
**Og** porten `KiTolkar` med mock-adapteren er vald i `avhengigheiter.py` ut frå `AI_MODE` (AD-6, FR22).

**Gitt** at brukar A sender forbruk for ei vare til brukar B
**Så** endrar det ingenting, og isolasjonstesten gir 404 eller «ikkje funne».

### Story 3.2: «Opp», «tom» og «ferdig»

Som Ingrid
vil eg skrive «drakk opp mjølka»,
slik at eg slepp å vite nøyaktig kor mykje som var att.

**Akseptansekriterium:**

**Gitt** at lettmjølk er den einaste mjølkevara i lageret
**Når** eg skriv «drakk opp mjølka»
**Så** er lettmjølk = 0 (F2).

**Gitt** orda «opp», «tom» og «ferdig» (t.d. «egga er tom», «ferdig med smøret»)
**Når** dei blir tolka
**Så** blir beholdninga til den kopla vara sett til 0.

### Story 3.3: Stadfesting av vage og fleirtydige meldingar

Som Ingrid
vil eg bli spurd når MinMat er usikker,
slik at lageret aldri blir endra på grunn av ei gjetting.

**Akseptansekriterium:**

**Gitt** «brukte litt ost»
**Når** meldinga blir tolka
**Så** ser eg eit stadfestingskort med foreslått vare og mengd (t.d. 0,1 kg), og ingenting er endra før eg trykkjer Stadfest (FR17, UX-DR10).

**Gitt** at både lettmjølk og heilmjølk finst
**Når** eg skriv «brukte 1 l mjølk»
**Så** må eg velje vare før noko blir endra.

**Gitt** ei melding som ikkje kan tolkast
**Så** ser eg «Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».», og feltet beheld teksten (UX-DR11).

### Story 3.4: Angre og siste forbruk

Som Ingrid
vil eg angre det siste forbruket og sjå dei siste,
slik at feilskrivingar ikkje øydelegg lageret.

**Akseptansekriterium:**

**Gitt** at eg nett registrerte «brukte 10 egg» med 4 egg
**Når** eg trykkjer Angre
**Så** er egg = 4 igjen (ikkje 10), og hendinga er sletta (FR18, AD-2).
**Og** berre den siste hendinga kan angrast. Utan hendingar, ved angring to gonger eller viss vara er sletta, ser eg ei melding, og ingenting krasjar (B10).

**Gitt** Forbruk-sida
**Så** viser seksjonen «Siste forbruk» dei 5 siste hendingane mine, og «Døme på meldingar» er lukka
**Og** på PC viser Lager «Siste forbruk» i sidekolonna (UX-DR8).

**Gitt** at brukar A prøver å angre ei hending til brukar B
**Så** får A 404.

## Epic 4: Varsel før det er tomt

Brukaren får éin e-post når ei vare blir lita, og ingen fleire før vara er fylt på igjen. I testmodus synest e-posten i Innboks.

### Story 4.1: Éin e-post når ei vare blir lita

Som Ingrid
vil eg få éin e-post når ei vare blir lita,
slik at eg handlar før ho er tom.

**Akseptansekriterium:**

**Gitt** lettmjølk 1,5 l med grense 0,5 l
**Når** eg registrerer «brukte 1 l lettmjølk»
**Så** blir nøyaktig éin e-post sendt med varenamn, «0,5 l att» og lenkje til Lager (F4, FR19)
**Og** `varsel_sendt` er true (AD-3).

**Gitt** at lettmjølk alt er lita og varsla
**Når** eg brukar meir
**Så** blir det ikkje sendt ny e-post (F5).

**Gitt** at lettmjølk blir fylt på over grensa og så blir lita igjen
**Så** blir det sendt ein ny e-post (FR20).

**Gitt** at beholdninga blir *nøyaktig lik* grensa
**Så** er vara lita, og varsel blir sendt. Ved grense 0 blir varsel sendt når vara blir 0 (B5, test).

**Gitt** at ei vare blir lita på grunn av manuell endring eller endra grense
**Så** gjeld same regel, fordi alle vegar går gjennom `lager.juster` og `set_grense` (AD-2)
**Og** porten `EpostSendar` med log-adapteren er vald ut frå `EMAIL_MODE` (AD-6).

**Gitt** eit varenamn med linjeskift (`

`)
**Når** e-posten blir laga
**Så** blir linjeskifta fjerna frå emnet, og e-posten blir bygd med `email.message.EmailMessage` (S7).

### Story 4.2: Testinnboks

Som sensor
vil eg sjå varsla i appen,
slik at eg kan stadfeste varslinga utan e-postkonto.

**Akseptansekriterium:**

**Gitt** `EMAIL_MODE=log`
**Når** ein e-post blir «send»
**Så** blir han logga på INFO og lagra, og Innboks viser mottakar, emne, tekst og tidspunkt (FR23)
**Og** Innboks utan e-post viser «Ingen varsel enno.» (UX-DR11).

**Gitt** at brukar A opnar Innboks
**Så** ser A berre sine eigne e-postar, og eit oppslag på ein e-post til B gir 404.

### Story 4.3: SMTP og feil ved sending

Som Ingrid
vil eg få ekte e-post når smtp er sett opp,
slik at varselet når meg utan at eg opnar appen.

**Akseptansekriterium:**

**Gitt** `EMAIL_MODE=smtp` og SMTP-variablar i `.env`
**Når** ein e-post skal sendast
**Så** blir han send med `smtplib` (testa med ein mocka SMTP-server).
**Og** emnet kan ikkje innehalde linjeskift, slik at ingen kan leggje til ekstra e-posthovud (S7).

**Gitt** at sendinga feilar
**Når** ei vare blir lita
**Så** blir lageret likevel oppdatert, feilen blir logga, `varsel_sendt` blir verande false, og vara er markert lita (FR21, AD-3).

## Epic 5: Skann kvitteringa

Brukaren lastar opp eit bilde av kvitteringa, ser foreslåtte varer med mengd, rettar det som er usikkert og godkjenner. Lageret blir oppdatert, og rettingar blir hugsa til neste gong.

### Story 5.1: Kople kvitteringstekst til vare og mengd

Som Ingrid
vil eg at «TINE LETTMELK 1L» blir forstått som lettmjølk, 1 l,
slik at eg slepp å rette kvar linje.

**Akseptansekriterium:**

**Gitt** `domene.kopling.kople_linje(tekst, antal, katalog, alias)` (AD-7)
**Når** han får «TINE LETTMELK 1L» med antal 2
**Så** returnerer han lettmjølk, 2000 (2 l) og sikkerheit 1,0 (FR4, FR6).

**Gitt** storleikane «1L», «1,5 L», «500G», «0,5KG», «12STK» og «6 PK»
**Så** blir dei rekna om til basiseininga, og `pakke` = antal.

**Gitt** ei linje utan storleik
**Så** blir pakningsstorleiken brukt, og linja merkt usikker.

**Gitt** ei linje som ikkje blir kjend att
**Så** er ho usikker (`USIKKER_TERSKEL` = 0,8, definert berre i `domene.reglar`).

**Gitt** «PANT», «BÆREPOSE», «RABATT», «SUM» og «BANKKORT»
**Så** får dei status forkasta som forslag (FR12).

**Gitt** vektlinjer som «KYLLINGFILET 0,632 KG»
**Så** blir vekta lesen med desimalkomma (0,632 kg) (B7)
**Og** linjer med negativt antal (returar) blir føreslått forkasta.

**Gitt** «MJØLK», «mjølk» og «Mjølk»
**Så** blir dei kopla likt (B14, test).

**Gitt** lærte alias for brukaren
**Så** blir dei sjekka før felles alias.

**Gitt** funksjonen
**Så** gjer han ingen IO og har einingstestar for alle tilfella over.

### Story 5.2: Testsett med 20 kvitteringar

Som sensor
vil eg at kvitteringstolkinga blir testa mot eit fast sett med fasit,
slik at 85 %-talet kan etterprøvast.

**Akseptansekriterium:**

**Gitt** testdata-agenten
**Når** han er ferdig
**Så** har `testdata/kvitteringar/01` til `20` kvar `bilde.jpg` (sladda), `linjer.txt`, `fasit.csv`, `ki-svar.json` og `kjelde.txt` med kjelde og lisens (FR25)
**Og** prompten hans er lagra i `testresultat/promptar/testdata-agent.md`.

**Gitt** bilda
**Når** dei blir kontrollerte manuelt
**Så** viser ingen namn, kortnummer eller anna som kan identifisere ein person (NFR4).

**Gitt** `fasit.csv`
**Så** refererer alle radene til gyldige `id`-ar i varekatalogen eller til `forkast`.

**Gitt** at testdata-agenten ikkje finn 20 kvitteringsbilete med lovleg bruk (M2, reserveplan godkjend av Magnus 2026-12-14)
**Så** blir det for desse kvitteringane lagra berre avskrift, fasit og lenkje til kjelda, og agenten lagar eit enkelt bilde frå avskrifta til mock-flyten
**Og** `kjelde.txt` seier tydeleg kva for kvitteringar som har generert bilde, og rapporten opplyser det. Målinga gjeld teksten og blir ikkje påverka.

### Story 5.3: Laste opp kvittering

Som Ingrid
vil eg ta bilde av kvitteringa og laste det opp,
slik at varene blir foreslåtte for meg.

**Akseptansekriterium:**

**Gitt** at eg lastar opp ei JPEG- eller PNG-fil på under 10 MB
**Når** opplastinga er ferdig
**Så** blir fila lagra i `uploads/` med eit tilfeldig namn, og det blir laga ei kvittering `til godkjenning` med linjer kopla via `kople_linje` (FR10, AD-12).

**Gitt** `AI_MODE=mock` og ei eksempelkvittering frå `testdata/`
**Så** blir ho kjend att på sha256, og linjene kjem frå `ki-svar.json` (FR22).

**Gitt** ei ukjend kvittering i mock-modus
**Så** ser eg «I testmodus kan berre eksempelkvitteringane lesast.» og ei liste over eksempelfilene (UX-DR11).

**Gitt** ein annan filtype, ei fil over 10 MB, eller eit filnamn med stiteikn (`../`)
**Så** blir fila avvist med melding, og ingenting blir lagra utanfor `uploads/`.

**Gitt** ei fil der dei første bytane ikkje er JPEG (`FF D8 FF`) eller PNG (`89 50 4E 47`), sjølv med rett filending og `Content-Type`
**Så** blir ho avvist (S5)
**Og** opplastinga blir lesen i bitar og stoppa ved 10 MB, utan at heile fila blir lesen inn i minnet først.

**Gitt** at kvitteringa blir oppretta
**Så** kjem brukaren alltid frå sesjonen, aldri frå filnamn, skjema eller KI-svar (P2).

**Gitt** at eg lastar opp ei fil med same sha256 som ei kvittering eg har lasta opp før
**Så** ser eg «Denne kvitteringa er lasta opp før.» og kan velje å halde fram (B8).

**Gitt** at eg sender opplastingsskjemaet
**Så** blir knappen inaktiv og viser «Les kvitteringa …» (tre liner JavaScript), slik at eg ikkje sender to gonger. Utan JavaScript fungerer skjemaet som før (UX-DR15, rundbordspunkt 10).

**Gitt** at KI-tolkaren ikkje finn linjer
**Så** ser eg «Fann ingen varer på bildet.» og ein knapp til manuell registrering.

### Story 5.4: Godkjenningsskjerm

Som Ingrid
vil eg sjå og rette varene før dei kjem inn i lageret,
slik at lageret ikkje får feil frå kvitteringa.

**Akseptansekriterium:**

**Gitt** ei kvittering til godkjenning
**Når** eg opnar henne
**Så** ser eg «N linjer · M usikre», og seksjonane «Treng svar» (open, gul venstrekant), «Klare til lageret» og «Blir forkasta» (UX-DR9, FR13).

**Gitt** ei usikker linje
**Så** kjem ho ikkje inn i lageret før eg har godkjent, retta eller forkasta henne (F7, FR11)
**Og** «Godkjenn kvitteringa» er inaktiv med teksten «M linjer treng svar».

**Gitt** at eg rettar vare eller mengd på ei linje
**Så** blir linja godkjend og flytta til «Klare til lageret».

**Gitt** kvitteringstekst med HTML frå KI-svaret
**Så** blir teksten vist escapa (S4).

**Gitt** ei skjermbreidd på 900 px eller meir
**Så** står linjene i tabell, med samanstilling i sidekolonna.

**Gitt** at brukar A opnar kvitteringa til brukar B
**Så** får A 404.

### Story 5.5: Godkjenne kvittering

Som Ingrid
vil eg godkjenne kvitteringa med eitt trykk,
slik at heile handleturen kjem inn i lageret.

**Akseptansekriterium:**

**Gitt** at lettmjølk finst i lageret og kvitteringa har «TINE LETTMELK 1L» × 2
**Når** eg godkjenner
**Så** aukar lettmjølk med 2 l, og det blir ikkje laga ei ny vare (F6, FR14)
**Og** nye katalogvarer blir oppretta via `finn_eller_opprett`, og forkasta linjer blir hoppa over.

**Gitt** at kvitteringa er godkjend
**Så** blir bildet sletta frå `uploads/` (AD-12, NFR4), og sida visest i lesemodus med «Godkjend <dato og tid>»
**Og** ei ny godkjenning endrar ikkje lageret.
**Og** viss slettinga av bildet feilar (t.d. fordi fila er låst), blir godkjenninga likevel fullført og feilen logga. Ved oppstart blir gamle bilete frå godkjende kvitteringar sletta (M8).

**Gitt** at eg retta «KYLL.FILET» til kyllingfilet før godkjenning
**Så** blir «KYLL.FILET» lagra som lært alias for meg, og ikkje for andre brukarar (FR5).

**Gitt** at godkjenninga gjer ei vare over grensa
**Så** blir varselet nullstilt etter FR20.

### Story 5.6: Live-tolking med Gemini (stoppklosse)

Som Ingrid med ein Gemini-nøkkel
vil eg at ekte kvitteringsbilete blir lesne,
slik at skanning fungerer på alle kvitteringane mine.

**Akseptansekriterium:**

**Gitt** `AI_MODE=live` utan `GEMINI_API_KEY`
**Når** appen startar
**Så** stoppar han med ei tydeleg melding (AD-11).

**Gitt** `AI_MODE=live` med nøkkel
**Når** ei kvittering blir lasta opp
**Så** sender `adapterar/ki_gemini.py` bildet til `GEMINI_MODEL` og ber om strukturert JSON (tekst, antal, sikkerheit) (FR27)
**Og** svaret blir validert med ein Pydantic-modell. Eit ugyldig svar gir feilmelding og ingen linjer.

**Gitt** at kvitteringsbildet inneheld instruksar til modellen (prompt-injeksjon)
**Så** kan svaret berre påverke kvitteringa til den som lasta opp, fordi:
- Pydantic-modellen har `extra="forbid"` og berre felta tekst, antal og sikkerheit. Eit svar med t.d. `brukar_id` eller `vare_id` blir avvist (P2, test).
- Brukar og kvittering kjem frå sesjonen, og adapteren har ingen tilgang til databasen (P2).
- Alle linjer går via godkjenningsskjermen før lageret blir endra (F7).

**Gitt** personopplysningar
**Så** inneheld KI-kallet berre bildet og ein fast instruks, aldri data frå databasen, andre brukarar eller miljøvariablar (P1)
**Og** instruksen ber modellen om å utelate namn, kort- og kontonummer
**Og** siffersekvensar på 12 siffer eller fleire (med eller utan mellomrom eller bindestrek) blir fjerna frå tekstfelta i svaret før lagring (P1, test)
**Og** råsvaret frå modellen blir aldri lagra eller logga, berre dei validerte linjene.

**Gitt** eit svar som er for stort, eller ein modell som ikkje svarar
**Så** blir det avvist ved meir enn 100 linjer, tekst over 200 teikn eller antal utanfor −99..99 eller lik 0 (returar har negativt antal, godkjent avvik), og kallet har tidsgrense på 30 sekund
**Og** brukaren får ei feilmelding, og resten av appen fungerer som før (S6, tilgjengelegheit).

**Gitt** testane
**Så** blir adapteren testa med eit mocka modellsvar, både gyldig og ugyldig, utan nettverk.
**Og** viss modellen ikkje finst (feil `GEMINI_MODEL`), peikar feilmeldinga på variabelen og modellista til Google (M9).

**Merknad:** Dette er stoppklossen (rundbordspunkt 1). Han blir kutta berre etter godkjenning frå Magnus.

### Story 5.7: Kvalitetsport etter Epic 5

Som Magnus
vil eg ha uavhengig kodegjennomgang av forbruk, varsling og kvitteringar,
slik at feil blir fanga før sikkerheitsagenten og testbrukarane slepp til.

**Akseptansekriterium:**

**Gitt** at Epic 3 til 5 er ferdige
**Når** `bmad-code-review` har gått gjennom endringane
**Så** er alle funn retta, eller grunngjevne og avviste, og resultatet er lagra i `testresultat/kodegjennomgang-epic5.md`.

## Epic 6: Sensor kan stole på MinMat

Sensor (UJ-5) er brukaren her. Kvaliteten er dokumentert med bevis i repoet: 85 %-målinga er køyrd, sikkerheitsagenten har gått gjennom appen og funna er retta, og 20 testbrukar-agentar har brukt appen samtidig. Sensor kan køyre alt etter README.

### Story 6.1: Måling av kvitteringstolkinga

Som sensor
vil eg køyre éin kommando som måler kvitteringstolkinga,
slik at eg kan etterprøve 85 %-målet.

**Akseptansekriterium:**

**Gitt** `python -m scripts.mal_kvitteringar`
**Når** skriptet blir køyrt
**Så** blir `kople_linje` køyrt på alle linjene i `linjer.txt` med berre felles alias, og samanlikna med `fasit.csv` (FR26, AD-7)
**Og** resultatet viser del rette totalt og per kvittering, og listar alle feil.

**Gitt** resultatet
**Så** er det lagra i `testresultat/maling-kvitteringar.md` med dato, og talet blir rapportert slik det er, også om det er under 85 % (SM-2).

### Story 6.2: Sikkerheitsgjennomgang

Som sensor
vil eg sjå at appen er testa mot angrep,
slik at eg kan stole på at data er trygge.

**Akseptansekriterium:**

**Gitt** sikkerheitsagenten (Opus), med CIA-triaden som mandat (rundbordspunkt 7)
**Når** han går gjennom kode og køyrande app
**Så** har han vurdert:
- isolasjon mellom brukarar
- sesjon og innlogging
- opplasting (type, storleik, filstiar)
- XSS i malar
- hemmelegheiter i repoet
- prompt-injeksjon via kvitteringsbilde
- personopplysningar i testdata
- om feil i KI eller e-post kan ta ned appen
- om prompt-injeksjon kan lekke personopplysningar (P1) eller endre data hos andre brukarar (P2)
- kjende sårbarheiter i avhengigheitene, sjekka med `pip-audit` på `requirements.txt` (rundbordspunkt 10)

**Og** rapporten er lagra i `testresultat/sikkerheit.md`, med kvart funn gradert, og prompten i `testresultat/promptar/sikkerheitsagent.md`.

**Gitt** funna
**Så** har Magnus (med Claude) retta alle kritiske og høge funn, og agenten har stadfesta rettingane i rapporten. Lågare funn er retta eller grunngjevne.

### Story 6.3: 20 testbrukarar samtidig

Som sensor
vil eg sjå at appen tolte 20 brukarar samtidig,
slik at eg veit at kjerneflyten held i bruk og ikkje berre i einingstestar.

**Akseptansekriterium:**

**Gitt** appen køyrande med `DATABASE_URL=sqlite:///minmat-testagentar.db`
**Når** 20 testbrukar-agentar (Sonnet) køyrer samtidig, kvar med sin eigen brukar og si eiga kvittering (01–20)
**Så** har kvar agent registrert seg, lasta opp og godkjent (med retting), registrert 3–5 forbruk og kontrollert lager og innboks mot forventa verdiar
**Og** ingen agent har sett data frå ein annan brukar (F8).
**Og** serverloggen har ingen 500-feil og ingen «database is locked» under køyringa (S9).

**Gitt** testkøyringa
**Så** er det sett ein fast `SECRET_KEY` i ein lokal `.env` som ikkje blir committa, slik at ein omstart ikkje loggar ut agentane (M4)
**Og** kvar agent får lista over støtta forbruksformuleringar og prøver i tillegg 2 eigne formuleringar. Kva som blei forstått, står i rapporten (M3).

**Gitt** agentane
**Så** skriv kvar agent berre til `testresultat/brukar-NN.md` og rører ikkje koden (rundbordspunkt 3)
**Og** `testresultat/testbrukarar-samandrag.md` samlar funna, med ærleg merknad om at mock-modus testar flyten og ikkje biletlesinga.

**Gitt** feil som agentane fann
**Så** er dei retta med regresjonstest, eller dokumenterte som kjende avgrensingar.

### Story 6.4: README og køyring frå rein klone

Som sensor
vil eg følgje README og få appen opp på under 10 minutt,
slik at eg kan vurdere han utan hjelp.

**Akseptansekriterium:**

**Gitt** README
**Så** forklarar ho:
- installasjon, start, seed og innlogging som demobrukar
- testmodus mot live-modus, og alle variablane i `.env.example`
- korleis ein køyrer testane og målinga
- kvar bevisa i `testresultat/` ligg
- kjende avgrensingar, mellom anna at live-tolkinga ikkje er målt (NFR6, SM-3)
- at registreringa seier ifrå når ei e-postadresse alt finst. Det er eit kjent kompromiss for brukarvennlegheit (S10).
- at kvitteringsbilete i live-modus blir sende til Google Gemini, og at brukaren bør unngå bilete med personopplysningar (P1)

**Gitt** ein rein klone i ei ny mappe og eit nytt virtuelt miljø
**Når** README blir følgd steg for steg
**Så** fungerer UJ-5 frå start til slutt, og tidsbruken er notert i `testresultat/rein-klone.md`.
**Og** README oppgir kva for Python-versjonar testane faktisk er køyrde på (M6).

### Story 6.5: Sluttkontroll og retrospektiv

Som Magnus
vil eg stadfeste at alle krav er oppfylte og sjå tilbake på prosessen,
slik at innleveringa og rapporten byggjer på fakta.

**Akseptansekriterium:**

**Gitt** `pytest`
**Så** er alle testar grøne, inkludert `test_f1` til `test_f8` (SM-1, NFR7).

**Gitt** demodata
**Så** svarar alle sidene på under 1 sekund lokalt (NFR3), målt og notert.

**Gitt** `bmad-retrospective`
**Så** ligg retrospektiven i `_bmad-output/`, med kva som fungerte, kva som ikkje gjorde det, og korleis KI-en blei styrt. Det er grunnlag for rapporten.

### Story 6.6: Velje mellom nynorsk og bokmål (valfri, berre ved ekstra tid)

Som brukar som skriv bokmål
vil eg velje bokmål i grensesnittet,
slik at appen kjennest naturleg å bruke.

**Merknad:** Dette er eit tillegg utanfor PRD v1 (NFR2 seier nynorsk). Storyen blir berre gjord viss alle andre stories er ferdige og det er tid att, etter avgjerd frå Magnus 2026-12-14. Han blir ikkje rekna som manglande viss han ikkje blir gjord.

**Akseptansekriterium:**

**Gitt** ein innlogga brukar
**Når** eg vel «Bokmål» eller «Nynorsk» i topplinja
**Så** blir valet lagra på brukaren, og alle sider, meldingar frå `minmat/tekstar.py` og varsel-e-postar blir viste på valt målform
**Og** nynorsk er standard.

**Gitt** forbruksmeldingar
**Så** forstår tolkinga både nynorske og bokmålske ord (t.d. «brukte»/«brukt», «mjølk»/«melk», «opp»/«tom»), uavhengig av valt målform.
