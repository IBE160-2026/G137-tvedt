# Arkitekturen i MinMat, forklart

Dette dokumentet forklarer arkitekturen i MinMat for sensor og andre lesarar. Sjølve kontrakten som koden følgjer, står i [ARCHITECTURE-SPINE.md](ARCHITECTURE-SPINE.md), med avgjerdene AD-1 til AD-12. Her står *kvifor* dei er tekne, og korleis delane heng saman. Grunngjevingane kjem frå avgjerdsloggen (`.memlog.md`) i same mappe.

## Kort oversikt

MinMat er ein vanleg nettapplikasjon som køyrer lokalt. Nettlesaren snakkar med ein Python-server (FastAPI). Han lagar HTML-sidene på serveren og lagrar alt i éi SQLite-fil. To ting ligg utanfor appen: ein KI-modell som les kvitteringsbilde, og ein e-postteneste som sender varsel. Begge kan bytast ut med lokale erstatningar. Det er det som gjer at appen kan køyrast utan nøklar.

```mermaid
flowchart LR
  B[Nettlesar] --> W[Web: ruter og malar]
  W --> T[Tenester: lager, forbruk, kvittering, varsling]
  T --> D[Domene: kopling, mengd, reglar]
  T --> DB[(SQLite)]
  T --> P{{Portar}}
  P --> KI[KI: mock eller Gemini]
  P --> E[E-post: logg eller SMTP]
```

## Kvifor desse teknologiane

| Val | Kvifor | Alternativ vi valde bort |
| --- | --- | --- |
| **Python og FastAPI** | Lite oppsett, god dokumentasjon, og Claude Code arbeider godt med det. Éin installasjonskommando for sensor. | Next.js: fleire delar (bygging, Node-avhengigheiter, Prisma) og lengre byggetid. |
| **Server-rendra HTML (Jinja) utan JS-rammeverk** | Appen er skjema og lister. Nedtrekkbare seksjonar finst i HTML (`<details>`). Mindre kode betyr færre feil. | React eller Vue: gir lite for denne appen og dobbel kode for validering. |
| **SQLite** | Éi fil, ingen databaseserver. Sensor treng ikkje installere noko. | PostgreSQL: krev ein eigen server for ingen gevinst med éin brukar per lager. |
| **Google Gemini for live-modus** | Har gratis API-nøkkel med bildestøtte, så live-modus kan prøvast utan å betale. | Anthropic Claude: sterk på bilete, men krev betalt nøkkel. |
| **pytest** | Standard i Python. `TestClient` lèt oss teste heile flyten utan å starte ein server. | |

Tilbakemeldinga på briefen bad om «en enkel stakk med én database og én KI-leverandør». Det er det vi har.

## Dei viktigaste avgjerdene

### Lag og retning (AD-1)

Koden er delt i lag. Ruter tek imot skjema og viser sider, men inneheld ingen reglar. Reglane ligg i tenester og domene. Det gjer at F1–F8 kan testast direkte på tenestene, og at same regel ikkje blir skriven to gonger.

### Éin veg inn i lageret (AD-2 og AD-3)

Beholdninga kan endrast frå fire stader: godkjend kvittering, manuell endring, forbruk og angring. Viss kvar av dei hadde sin eigen kode, ville éin av dei før eller sidan gløyme å stoppe på 0 (F3) eller å sende varsel (F4). Derfor går alle endringar gjennom éin funksjon, `lager.juster`. Han:

1. reknar ut ny beholdning og stoppar på 0,
2. returnerer kor mykje som faktisk blei trekt frå, slik at angring blir riktig,
3. vurderer varsel før endringa blir lagra.

Varselregelen brukar eitt felt per vare, `varsel_sendt`. Det blir sett når e-posten er send, og nullstilt når vara er over grensa igjen. Det er heile logikken bak F4 («nøyaktig éin e-post») og F5 («ingen ny e-post før vara har vore over grensa»).

```mermaid
sequenceDiagram
  participant R as Rute (forbruk)
  participant F as tenester.forbruk
  participant L as tenester.lager.juster
  participant V as tenester.varsling
  participant E as EpostSendar
  R->>F: «brukte 3 egg»
  F->>L: egg, -3 stk
  L->>L: ny beholdning = max(0, gammal - 3)
  L->>V: vurder(egg)
  alt lita og ikkje varsla
    V->>E: send(...)
    V->>V: varsel_sendt = true
  else ikkje lita
    V->>V: varsel_sendt = false
  end
  L-->>F: faktisk trekt frå
  F-->>R: «Egg: 6 → 3 stk»
```

### Mengder som heiltal (AD-4)

Datamaskiner reknar ikkje nøyaktig med desimaltal: 0,1 + 0,2 blir 0,30000000000000004. For eit lager som skal «stemme», er det ikkje godt nok. Derfor blir alle mengder lagra som heiltal i tusendelar: 1 liter er 1000, og 0,5 kg er 500. Omrekninga frå og til tekst skjer på éin stad.

### Kvar brukar ser berre sitt eige (AD-5)

Alle oppslag tek brukar-ID med seg. Prøver brukar A å opne ei vare som tilhøyrer brukar B, får A same svar som om vara ikkje fanst. Det er F8.

### Testmodus (AD-6, AD-11 og AD-12)

KI og e-post ligg bak to små grensesnitt («portar»). Kvar port har to implementasjonar:

| Port | Testmodus (standard) | Live |
| --- | --- | --- |
| `KiTolkar` | Kjenner att eksempelkvitteringane på innhaldet i fila og returnerer lagra svar. Forbruk blir tolka med faste reglar. | Sender bildet til Gemini og validerer svaret før bruk. |
| `EpostSendar` | Lagrar e-posten i databasen, og han blir vist i Innboks. | Sender via SMTP. |

Valet blir gjort éin stad, ut frå `.env`. Utan `.env` køyrer appen i testmodus. Sensor treng derfor ingen nøklar, og dei automatiske testane går utan nettverk og utan kostnad.

### Kopling av kvitteringstekst (AD-7 og AD-8)

Den vanskelegaste delen er å gjere «TINE LETTMELK 1L × 2» om til «Lettmjølk, 2 l». Det skjer i éin rein funksjon utan database eller nettverk:

1. Normaliser teksten (store bokstavar, fjern merke og storleik).
2. Sjå etter lærte alias til brukaren, så felles alias i varekatalogen.
3. Les storleiken («1L», «500G») og rekn om til basiseininga.
4. Er ingenting funne, eller sikkerheita under 0,8: merk linja som usikker.

Varekatalogen er ei CSV-fil i repoet med over 200 generiske varer. Ho kan lesast og rettast for hand, og git-historikken viser endringane.

Målingsskriptet for 85 %-målet kallar **same funksjon** som appen. Talet vi rapporterer, gjeld derfor den koden som faktisk køyrer. For å halde målinga ærleg skal ingen alias leggjast inn berre for å treffe ei bestemt testlinje (motmål SM-C1 i PRD-en).

### Utsjånad som kan endrast (AD-10)

Alle fargar og storleikar ligg som CSS-variablar i `tokens.css`. Vil brukaren ha mørkt tema eller ein annan grønfarge etter å ha sett sida, er det ei endring i éi fil.

## Forhold til faglæraren si teknologioversikt

Faglæraren la ut [technology.md](../../../../.docs/planning-artifacts/architecture/technology.md) som referanse. Ho beskriv ei stor produksjonsløysing (FastAPI og Next.js, Postgres, Redis, Docker og Railway). Det vi tek med derifrå:

| Prinsipp i technology.md | I MinMat |
| --- | --- |
| *Zero-config / mock-fallback:* kvar ekstern integrasjon har deterministiske mock-svar, og appen køyrer utan hemmelegheiter lokalt | AD-6 og AD-11: KI og e-post bak portar, testmodus som standard |
| E-post blir berre logga når nøkkelen manglar | `EMAIL_MODE=log` med testinnboks |
| FastAPI, SQLAlchemy 2, Pydantic 2, bcrypt, Jinja2 og pytest med SQLite per test | Same bibliotek, men synkron SQLAlchemy og SQLite i staden for async og Postgres |
| Demokontoar berre lokalt (`seed_if_empty`) | `scripts/seed.py` (FR-24) |
| Appen nektar å starte med manglande hemmelegheit i produksjon | AD-11: `AI_MODE=live` utan nøkkel stoppar oppstarten |

Det vi bevisst *ikkje* tek med: Next.js, Docker, Caddy, Redis, Postgres og Railway. MinMat har éin brukar per lager og skal køyrast lokalt av sensor. Kvar av desse ville gjort oppsettet tyngre utan at appen blir betre.

## Kva vi bevisst ikkje har gjort

| Utsett | Kvifor det er greitt no |
| --- | --- |
| Databasemigreringar | Det finst ingen ekte data å ta vare på. Databasen blir oppretta på nytt ved oppstart. |
| CSRF-token | Sesjonskapselen har `SameSite=Lax`, som stoppar skjema frå andre nettstader i moderne nettlesarar. Må på plass før appen blir publisert. |
| Hosting | Versjon 1 skal køyrast lokalt av sensor. |
| Fast Gemini-modell | Gjeldande modellnamn kunne ikkje stadfestast. Det blir sett i `.env`. |

## Risiko i arkitekturen

- **Live-modus er ikkje målt mot ekte bilete.** Prosjektet har ingen nøkkel. Adapteren blir testa med eit mocka svar. Det står ærleg i README og rapporten.
- **Regelbasert forbrukstolking i testmodus** forstår berre enkle mønster («brukte N vare», «drakk opp vare»). Alt anna blir merkt usikkert og må stadfestast. Appen gjettar aldri stille.
