---
name: 'MinMat'
type: architecture-spine
purpose: build-substrate
altitude: feature
paradigm: 'Lagdelt arkitektur med portar og adapterar for eksterne tenester'
scope: 'MinMat versjon 1: heile applikasjonen, testdata og målingsskript'
status: final
created: '2026-12-14'
updated: '2026-12-14'
binds: [FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, FR-24, FR-25, FR-26, FR-27]
sources:
  - ../../prds/prd-G137-tvedt-2026-12-14/prd.md
  - ../../prds/prd-G137-tvedt-2026-12-14/addendum.md
  - ../../ux-designs/ux-G137-tvedt-2026-12-14/DESIGN.md
  - ../../ux-designs/ux-G137-tvedt-2026-12-14/EXPERIENCE.md
companions:
  - FORKLARING.md
---

# Architecture Spine — MinMat

## Design Paradigm

Lagdelt arkitektur med portar og adapterar. Eksterne tenester (KI og e-post) ligg bak portar. Adapterar blir valde i konfigurasjonen.

| Lag | Mappe | Ansvar |
| --- | --- | --- |
| Web | `minmat/web/` | Ruter, skjema, Jinja-malar, statiske filer. Ingen forretningsreglar. |
| Tenester | `minmat/tenester/` | Brukstilfelle: lager, forbruk, kvittering, varsling, brukarar. Eig transaksjonane. |
| Domene | `minmat/domene/` | Reine funksjonar utan IO: kopling, mengd og einingar, forbrukstolking, reglar. |
| Data | `minmat/data/` | SQLAlchemy-modellar, økt og innlasting av varekatalogen. |
| Portar | `minmat/porter.py` | Protokollane `KiTolkar` og `EpostSendar`. |
| Adapterar | `minmat/adapterar/` | `ki_mock`, `ki_gemini`, `epost_log`, `epost_smtp`. |

```mermaid
flowchart TD
  web[web] --> tenester[tenester]
  tenester --> domene[domene]
  tenester --> data[data]
  tenester --> porter[porter]
  adapterar[adapterar] --> porter
  adapterar --> domene
  config[config] --> adapterar
  web --> config
  skript[scripts/mal_kvitteringar.py] --> domene
  data --> domene
```

Avhengigheiter går berre i pilretninga. `domene` importerer ingenting frå andre lag i appen.

## Invariants & Rules

### AD-1 — Ruter inneheld ingen forretningsreglar [ADOPTED]

- **Binds:** alle FR
- **Prevents:** at same regel blir implementert ulikt i to ruter, og at reglar ikkje kan testast utan HTTP.
- **Rule:** Ei rute les skjema, kallar éin tenestefunksjon og vel mal eller redirect. Validering av domeneverdiar, utrekning og endring av data skjer i `tenester` eller `domene`.

### AD-2 — Éin endringsveg for beholdning

- **Binds:** FR-8, FR-9, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21
- **Prevents:** at ein kodeveg (godkjenning, manuell endring, forbruk, angring) endrar beholdninga utan å klemme til 0 eller vurdere varsel.
- **Rule:** All endring av `Vare.beholdning_milli` og `Vare.grense_milli` skjer gjennom `tenester.lager.juster(...)` eller `tenester.lager.set_grense(...)`. Funksjonen klemmer resultatet til ≥ 0, returnerer kor mykje som faktisk blei trekt frå, og kallar `tenester.varsling.vurder(vare)` før commit. Ingen annan kode skriv til desse felta.
- **Rule:** Varer blir oppretta berre av `tenester.lager.finn_eller_opprett(brukar_id, katalogvare_id | namn, eining)`. Han returnerer den eksisterande vara når brukaren alt har same katalogvare (eller same namn utan katalogvare), slik at godkjenning og manuell registrering aldri lagar duplikat (F6, FR-8).
- **Rule:** Ei forbrukshending lagrar mengda som *faktisk* blei trekt frå (returverdien frå `juster`). Angring legg tilbake akkurat den mengda.

### AD-3 — Varseltilstand på vara

- **Binds:** FR-19, FR-20, FR-21
- **Prevents:** dobbel e-post, manglande e-post, eller to ulike tolkingar av «allereie varsla».
- **Rule:** `Vare.varsel_sendt` (bool). Etter kvar endring: viss vara er lita (`beholdning_milli <= grense_milli`) og `varsel_sendt` er false, send e-post. Set `varsel_sendt = true` berre når sendinga lukkast. Viss vara ikkje er lita, set `varsel_sendt = false`. Feil ved sending blir logga og stoppar ikkje endringa.

### AD-4 — Mengder er heiltal i tusendelar

- **Binds:** FR-6, FR-8, FR-14, FR-15, FR-16, FR-19, FR-26
- **Prevents:** flyttalsfeil (0,1 + 0,2) og at lag lagrar mengder ulikt.
- **Rule:** Beholdning, grense og mengder blir lagra og rekna som `int` i tusendelar av basiseininga (`1 l = 1000`, `12 stk = 12000`). Omrekning frå og til tekst skjer berre i `domene.mengd` (`les_mengd`, `formater_mengd`). Basiseiningane er `stk`, `l`, `kg` og `pakke` (enum `Eining`).

### AD-5 — Alle oppslag på brukardata er avgrensa til brukaren

- **Binds:** FR-2, FR-5, FR-23
- **Prevents:** at brukar A les eller endrar data til brukar B (F8).
- **Rule:** Alle tenestefunksjonar som les eller endrar vare, kvittering, forbrukshending, lært alias eller e-post, tek `brukar_id` og filtrerer på han. Oppslag på ID med feil eigar gir same svar som ein ID som ikkje finst: HTTP 404.

### AD-6 — Portar for KI og e-post, valde éin stad

- **Binds:** FR-10, FR-15, FR-17, FR-22, FR-23, FR-27
- **Prevents:** at kode spør etter `AI_MODE` eller `EMAIL_MODE` fleire stader, eller kallar Gemini eller SMTP direkte.
- **Rule:** `KiTolkar.les_kvittering(bilde: bytes) -> list[RaaLinje]` og `KiTolkar.tolk_forbruk(tekst: str, varer: list[str]) -> ForbrukForslag | None`. `EpostSendar.send(til, emne, tekst) -> None` kastar unntak ved feil. Adapterar blir valde berre i `minmat/avhengigheiter.py` ut frå `Settings`. Tenester får porten som parameter. Svar frå live-KI blir validert med ein Pydantic-modell før bruk.

### AD-7 — Kopling er éin rein funksjon, delt med målingsskriptet

- **Binds:** FR-4, FR-5, FR-6, FR-12, FR-15, FR-26
- **Prevents:** at målinga i SM-2 måler annan kode enn appen køyrer.
- **Rule:** `domene.kopling.kople_linje(tekst, antal, katalog, alias) -> KoplaLinje` er den einaste koplinga frå kvitteringstekst til katalogvare, mengd og status. Ho gjer ingen IO og får katalog og alias som argument. Appen og `scripts/mal_kvitteringar.py` kallar same funksjon. Rekkjefølgja er lærte alias → felles alias → KI-forslag. Usikker-terskelen er konstanten `domene.reglar.USIKKER_TERSKEL = 0.8`, definert berre der.

### AD-8 — Varekatalogen er ei fil i repoet

- **Binds:** FR-3, FR-4
- **Prevents:** at katalogen blir redigert i databasen og kjem ut av synk med repoet, og at ID-ar endrar seg mellom køyringar.
- **Rule:** `data/varekatalog.csv` er kjelda (kolonner: `id`, `namn`, `kategori`, `eining`, `pakning`, `alias`, der alias er skilde med `|`). `id` er ein stabil slug (`lettmjolk`). Fila blir lasta inn med upsert på `id` ved oppstart. Appen skriv aldri til katalogtabellen elles.

### AD-9 — Innlogging med signert sesjonskapsel

- **Binds:** FR-1, FR-2
- **Prevents:** fleire innloggingsmekanismar og passord lagra feil.
- **Rule:** Starlette `SessionMiddleware` med `SECRET_KEY` frå `Settings`, `same_site="lax"` og `https_only` av lokalt. Sesjonen held berre `brukar_id`. Passord blir hasha med `bcrypt`. Ruter med brukardata brukar avhengigheita `krev_brukar`, som redirectar til `/logg-inn`.

### AD-10 — Visuelle token berre som CSS-variablar [ADOPTED]

- **Binds:** UX (DESIGN.md)
- **Prevents:** at fargar blir hardkoda rundt om, slik at temaet ikkje kan endrast seinare.
- **Rule:** `minmat/web/static/css/tokens.css` definerer alle fargar, avstandar og radiar som CSS-variablar med same namn som i DESIGN.md (`--lime`, `--graphite` …). Andre CSS-filer og malar brukar berre `var(--…)`. Ingen fargekodar utanfor `tokens.css`.

### AD-11 — Éin konfigurasjon med testmodus som standard

- **Binds:** FR-22, FR-23, FR-24, NFR køyrbarheit
- **Prevents:** at modulane les miljøvariablar sjølve med ulike standardverdiar.
- **Rule:** `minmat/config.py` har `Settings`, som les miljøet og `.env`. Standardverdiar: `AI_MODE=mock`, `EMAIL_MODE=log`, `DATABASE_URL=sqlite:///minmat.db`, `GEMINI_MODEL=gemini-flash-latest`. `AI_MODE=live` utan `GEMINI_API_KEY` stoppar oppstarten med ei tydeleg melding. `.env.example` listar alle variablane.

### AD-12 — Kvitteringsbilde og mock-gjenkjenning

- **Binds:** FR-10, FR-14, FR-22, FR-25
- **Prevents:** at opplasta bilde blir verande eller blir serverte offentleg, og at mock-modus blir kopla til filnamn.
- **Rule:** Opplasta bilde blir lagra i `uploads/` (ikkje under `static/`, og i `.gitignore`) og sletta når kvitteringa blir godkjend. Mock-KI kjenner att bildet på `sha256` av innhaldet mot `testdata/kvitteringar/*/bilde.*`, og returnerer linjene frå `ki-svar.json` i same mappe.

```mermaid
erDiagram
  BRUKAR ||--o{ VARE : eig
  BRUKAR ||--o{ KVITTERING : lastar_opp
  BRUKAR ||--o{ FORBRUKSHENDING : registrerer
  BRUKAR ||--o{ LAERT_ALIAS : har
  BRUKAR ||--o{ EPOST : mottek
  KATALOGVARE ||--o{ VARE : "er mal for"
  KATALOGVARE ||--o{ LAERT_ALIAS : "peikar til"
  KVITTERING ||--|{ KVITTERINGSLINJE : har
  KVITTERINGSLINJE }o--o| KATALOGVARE : "foreslått"
  VARE ||--o{ FORBRUKSHENDING : "endra av"
```

## Consistency Conventions

| Område | Konvensjon |
| --- | --- |
| Namn i kode | Domenenamn på norsk utan æøå, i `snake_case` (`kvitteringslinje`, `beholdning_milli`, `varsel_sendt`). Rammeverksord på engelsk. Klasser i `PascalCase`. |
| Namn i grensesnittet | Omgrepa i PRD kap. 3, ordrett, på nynorsk. |
| ID-ar | Heiltal autoinkrement i alle tabellar, bortsett frå `katalogvare.id`, som er ein slug-streng. |
| Tid | Lagra som UTC (`datetime` med tidssone). Vist i `Europe/Oslo`. |
| Statusverdiar | `Enum` i `domene.reglar`: kvitteringslinje `foreslatt`, `usikker`, `godkjend`, `forkasta`; kvittering `til_godkjenning`, `godkjend`. |
| Feil | Tenester kastar `DomeneFeil(melding)` med ei melding på nynorsk som kan visast til brukaren. Ruter fangar han og viser han som statuslinje eller skjemafeil. Andre unntak gir 500 og blir logga. |
| Statusmelding etter handling | POST, redirect og GET. Meldinga blir lagra i sesjonen («flash») og vist éin gong. |
| Logging | Standardmodulen `logging`, logger per modul (`logging.getLogger(__name__)`). E-post i log-modus blir logga på INFO. |
| Transaksjonar | Éi databaseøkt per førespurnad (FastAPI-avhengigheit). Tenesta committar. Ruter committar aldri. |
| Testar | `pytest`, med `TestClient` og ein ny SQLite-fil per test i `tmp_path`, med `AI_MODE=mock` og `EMAIL_MODE=log`. Testane for F1–F8 heiter `test_f1_...` til `test_f8_...`. |

## Stack

| Name | Version |
| --- | --- |
| Python | ≥ 3.12 (testa på 3.15.2) |
| FastAPI | 0.168.1 |
| Starlette | 1.10.0 |
| Uvicorn | 0.57.0 |
| Jinja2 | 3.1.6 |
| SQLAlchemy | 2.1.10 |
| Pydantic | 2.14.4 |
| python-multipart | 0.0.34 |
| bcrypt | 5.1.0 |
| itsdangerous | 2.2.0 |
| google-genai | 3.9.0 |
| pytest | 9.2.0 |
| httpx | 0.29.0 |
| SQLite | følgjer med Python |

## Structural Seed

```text
G137-tvedt/
  minmat/
    main.py            # lagar app, mounter static, registrerer ruter
    config.py          # Settings (AD-11)
    avhengigheiter.py  # db-økt, krev_brukar, val av adapterar (AD-6, AD-9)
    porter.py          # KiTolkar, EpostSendar
    domene/            # kopling.py, mengd.py, forbruk_tolking.py, reglar.py
    tenester/          # brukarar.py, lager.py, varsling.py, forbruk.py, kvittering.py
    data/              # modellar.py, db.py, katalog.py
    adapterar/         # ki_mock.py, ki_gemini.py, epost_log.py, epost_smtp.py
    web/
      ruter/           # konto.py, lager.py, skann.py, forbruk.py, innboks.py
      templates/
      static/css/      # tokens.css, app.css
  data/varekatalog.csv
  testdata/kvitteringar/NN/   # bilde.jpg, linjer.txt, fasit.csv, ki-svar.json, kjelde.txt
  scripts/             # seed.py, mal_kvitteringar.py
  tests/
  uploads/             # i .gitignore
  requirements.txt
  .env.example
```

```mermaid
flowchart LR
  nettlesar[Nettlesar mobil/PC] -->|HTTP lokalt| app[uvicorn + FastAPI]
  app --> db[(SQLite-fil)]
  app -->|AI_MODE=live| gemini[Google Gemini API]
  app -->|AI_MODE=mock| testdata[testdata/]
  app -->|EMAIL_MODE=smtp| smtp[SMTP-teneste]
  app -->|EMAIL_MODE=log| db
```

## Capability → Architecture Map

| Område | Ligg i | Styrt av |
| --- | --- | --- |
| Konto (FR-1, FR-2) | `tenester/brukarar.py`, `web/ruter/konto.py` | AD-5, AD-9 |
| Varekatalog og alias (FR-3 til FR-6) | `data/katalog.py`, `domene/kopling.py`, `domene/mengd.py` | AD-4, AD-7, AD-8 |
| Lager (FR-7 til FR-9) | `tenester/lager.py`, `web/ruter/lager.py` | AD-2, AD-4, AD-5 |
| Kvittering (FR-10 til FR-14) | `tenester/kvittering.py`, `web/ruter/skann.py` | AD-2, AD-6, AD-7, AD-12 |
| Forbruk (FR-15 til FR-18) | `domene/forbruk_tolking.py`, `tenester/forbruk.py` | AD-2, AD-6, AD-7 |
| Varsling (FR-19 til FR-21) | `tenester/varsling.py` | AD-2, AD-3, AD-6 |
| Testmodus og demodata (FR-22 til FR-24) | `config.py`, `adapterar/`, `scripts/seed.py` | AD-6, AD-11, AD-12 |
| Måling (FR-25, FR-26) | `scripts/mal_kvitteringar.py`, `testdata/` | AD-7 |
| Live-tolking (FR-27) | `adapterar/ki_gemini.py` | AD-6 |
| Utsjånad (DESIGN.md) | `web/static/css/tokens.css` | AD-10 |

## Deferred

- **Databasemigreringar (Alembic):** `create_all` ved oppstart held for v1, sidan det ikkje finst produksjonsdata å ta vare på. Blir aktuelt ved første endring av skjemaet etter at nokon har ekte data.
- **CSRF-token:** `SameSite=Lax` på sesjonskapselen stoppar POST frå andre nettstader i moderne nettlesarar. Eigne token blir aktuelt viss appen blir publisert på nett.
- **Hosting og drift:** Versjon 1 køyrer berre lokalt med uvicorn. Hosting, HTTPS og backup blir avgjort når appen skal publiserast.
- **SMTP-leverandør:** smtp-adapteren er generisk (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`). Leverandøren blir vald av den som set opp smtp-modus.
- **Gemini-modellnamn:** `GEMINI_MODEL` blir stadfesta mot Google si modelliste når nokon lagar nøkkel. Standarden `gemini-flash-latest` er ikkje verifisert.
- **JavaScript-forbetringar:** Søk medan du skriv og søk i vareveljaren blir lagde til etter at alt fungerer utan JS.
