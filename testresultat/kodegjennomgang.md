# Samla kodegjennomgang (story 2.6 og 5.7)

**Dato:** 2026-12-15, ca. kl. 01:45
**Omfang:** `git diff fe6998f..7ca73ac -- minmat scripts`: Epic 2–5 frå dei parallelle agentane A–D, integrasjonsrettingane og sikkerheitsrettingane. 36 filer, +3725/−52 liner.
**Metode:** `bmad-code-review` i full modus med `epics.md` som spesifikasjon. Fire uavhengige gjennomgangsagentar køyrde parallelt:

| Agent | Kva han gjer |
| --- | --- |
| Blind Hunter | Ser berre diffen, utan annan kontekst |
| Edge Case Hunter | Leitar etter grensetilfelle |
| Verification Gap | Finn endringar som ingen test fangar |
| Acceptance Auditor | Samanliknar koden med akseptansekriteria |

Alle påstandane blei kontrollerte mot koden før sortering. Til dømes blei «brukte ein bit ost» køyrd mot tolkaren og trekte 1 kg.

**Resultat:** 0 til avgjerd, 18 til retting, 8 utsette og 9 avviste. Alle 18 er gjennomgått éin og éin med Magnus, godkjende og retta med testar (`tests/test_kodegjennomgang.py`). 347 testar er grøne.

## Til retting

- [x] **K1 (høg):** Vage mengdeord blir tekne som tal. «brukte ein bit ost» og «ei skive brød» trekkjer 1 heil eining (1 kg ost) med full sikkerheit, utan stadfesting. Dette bryt «appen gjettar aldri stille» (FR-17). [`minmat/domene/forbruk_tolking.py`]
- [x] **K2 (middels):** I live-modus går forbruket til Gemini *før* reglane. FR-15 seier at regelmønster skal tolkast utan KI. Rekkjefølgja blir snudd, og KI blir berre spurd når reglane ikkje forstår meldinga. Tomt lager blir òg sjekka før KI-kallet. [`minmat/tenester/forbruk.py`]
- [x] **K3 (middels):** Stadfestingskortet viser mengda i feil eining når KI-forslaget er usikkert og har eining. 200 g blir vist som 200 i ei vare som er målt i kg. [`minmat/tenester/forbruk.py`]
- [x] **K4 (middels):** Eigne varenamn med æøå blir duplikat. SQLite `lower()` handterer berre ASCII, så «Ørret» og «ørret» blir to varer (FR-8). [`minmat/tenester/lager.py` `finn_eller_opprett`]
- [x] **K5 (middels):** Ved endring av beholdning og grense samtidig kan det kome eit falskt varsel. Beholdninga blir vurdert mot den *gamle* grensa før den nye er sett. [`minmat/tenester/lager.py` `endre`]
- [x] **K6 (middels):** Bilete frå dobbelopplastingar som aldri blir avgjorde (B8), og frå krasj før kvitteringa er oppretta, blir aldri sletta (NFR-4). [`minmat/tenester/kvittering.py` `rydd_gamle_bilete`]
- [x] **K7 (middels):** `capture="environment"` opnar kameraet direkte på mobil. Då kan sensor ikkje velje ei nedlasta eksempelkvittering. [`minmat/web/templates/skann.html`]
- [x] **K8 (middels):** Målinga tel «usikre» linjer som rette. Dei blir no òg rapporterte med eit strengare tal utan usikre linjer (SM-2, ærlegheit). [`scripts/mal_kvitteringar.py`]
- [x] **K9 (låg):** Stadfesting utan valt vare gir rå 422-JSON i staden for stadfestingskortet. [`minmat/web/ruter/forbruk.py`]
- [x] **K10 (låg):** Gemini les meldingar på 201–500 teikn avkorta til 200 teikn. [`minmat/adapterar/ki_gemini.py`]
- [x] **K11 (låg):** Den globale `OverflowError`-handsaminga gjer alle overflytingsfeil om til 404 utan å logge dei. [`minmat/main.py`]
- [x] **K12 (låg):** `HTTPS_ONLY` godtek ikkje `yes`/`on` og mellomrom. Då blir innstillinga stille `false`. [`minmat/config.py`]
- [x] **K13 (låg):** Fleirpakning brukar den første `NX`-teksten i staden for den siste. [`minmat/domene/kopling.py`]
- [x] **K14 (låg):** Målingsskriptet deler på null ved tomt testsett, og ei mismatch i linjetal stoppar heile køyringa. [`scripts/mal_kvitteringar.py`]
- [x] **K15 (låg):** Opplastingsknappen blir verande inaktiv når brukaren går tilbake til sida i nettlesaren. [`minmat/web/static/js/skann.js`]
- [x] **K16 (låg):** Dokumentasjonen til `er_svakt` stemmer ikkje med koden, som avviser passord med to ulike teikn. [`minmat/tenester/brukarar.py`]
- [x] **K17 (låg):** Den inaktive godkjenningsknappen viser ikkje «N linjer treng svar» (UX-DR9), og teksten seier «1 linjer». [`minmat/web/templates/kvittering.html`]
- [x] **K18 (testhol):** Ingen test stadfestar at `HTTPS_ONLY` gir `Secure`-kapsel (SEC-2), at nye ikkje-godkjende bilete *overlever* opprydding (SEC-9), eller at port 465 brukar SMTP_SSL (SEC-10). [`tests/test_sikkerheit.py`]

## Utsette (sjå `_bmad-output/implementation-artifacts/deferred-work.md`)

- [x] **CSRF bak TLS-proxy:** Sjekken av opphav samanliknar `https` frå nettlesaren med `http` bak proxyen. Treng `--proxy-headers` eller samanlikning mot `BASE_URL` ved publisering. Ingen publisering i v1.
- [x] **CSRF utan Origin og Referer:** Førespurnader utan nokon av hovuda slepp gjennom. Moderne nettlesarar sender `Origin` på POST frå andre nettstader. Eige CSRF-token ved publisering.
- [x] **SEC-11 med chunked opplasting:** Utan `Content-Length` blir kroppen lagra før grensa på 10 MB slår inn. Krev mellomvare som tel bytar. Risikoen er låg lokalt.
- [x] **AD-4-erosjon:** Omrekning av einingar finst òg i `kopling.py` og `forbruk_tolking.py`, ikkje berre i `domene.mengd`.
- [x] **AD-6:** `ruter/skann.py` importerer `mock_kvittering` direkte for UI-meldinga i testmodus.
- [x] **Doble hjelpefunksjonar:** `katalog_gruppert` finst i `lager.py` og `kvittering.py`, med ulik sortering. `rens_linje` og `_rens_hovud` er òg doble.
- [x] **Tekstar utanfor `tekstar.py`:** Nokre meldingar står i malar og i `main.py`.
- [x] **Angring av ei hending som ikkje finst:** gir ei 404-side, ikkje ei statuslinje (B10). Det er medvite for å ikkje lekke om ei hending finst hos ein annan brukar (F8).

## Avviste

- **Story 6.3 køyrd som skript, ikkje 20 agentar** (Acceptance Auditor): Avvika er godkjent av Magnus 2026-12-15 og dokumentert i `testresultat/promptar/testbrukar-agent.md`. Rettinga ville vore å endre spesifikasjonen, så det blir ikkje retta her.
- **P1, varenamn blir sende til Gemini ved forbruk:** Kravet til `tolk_forbruk` i live-modus var nettopp «meldinga og namna på varene», og README opplyser om det. P1 gjeld kvitteringskallet. Etter K2 blir KI dessutan berre spurd når reglane ikkje forstår meldinga.
- **Etter godkjenning blir brukaren send til Lager, ikkje til kvitteringa:** Dette følgjer UJ-1 i EXPERIENCE.md («Lager opnar med statuslinja»). Lesemodusen finst når kvitteringa blir opna igjen.
- **Ukjend mock-kvittering kastar unntak i staden for å gi tom liste:** Resultatet i UI er som kravet, og skilnaden ligg berre i den interne kontrakten.
- **`et` er både talord og verb:** Tolkinga gir rett resultat. Avvist som false.
- **Gemini-import eller `Part.from_bytes` utanfor try:** `google-genai` står i `requirements.txt`, og biletet er allereie validert (S5). Låg sannsyn.
- **`ki-svar.json` med feil format gir 500:** Fila er testdata vi styrer sjølv. Låg sannsyn.
- **Identifikatorar med æøå:** Kosmetisk. Rettinga ville vore risikabel og breitt spreidd så nær fristen.
- **Lese- og opprettingsfeil etter at biletet er lagra:** Blir dekt av oppryddinga av foreldrelause filer i K6.
