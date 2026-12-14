# Prosjektplan: MinMat

**Forfattar:** Magnus (utarbeidd med KI-støtte)
**Emne:** IBE160 Programmering med KI
**Dato:** 7. november 2026
**Grunnlag:** `product-brief-minmat.md` og `tilbakemelding-product-brief.md` (faglærar, 6. oktober 2026)

## 1. Mål for prosjektet

Levere versjon 1 av MinMat: ei mobiltilpassa nettside der éin brukar held eit korrekt kjøkkenlager med lite arbeid, og får e-post før varene går tomme.

**Kjerneflyten som skal vere ferdig og stabil før noko anna blir lagt til:**

```
Skann kvittering → godkjenn/rett varene → registrer forbruk med tekst → sjå oversikta → få e-post når ei vare er under grensa
```

Alt i planen under er prioritert ut frå denne flyten.

## 2. Korleis tilbakemeldinga blir innarbeidd

Tilbakemeldinga gav tre hovudendringar, to justeringar av omfang og fire «Juster»-punkt mot sensorkriteria. Tabellen viser kvar kvart punkt blir løyst.

| # | Tilbakemelding | Forslag til løysing | Kvar |
| --- | --- | --- | --- |
| 1 | Manglar funksjonelle, testbare suksesskriterium | Legg til 8 funksjonelle kriterium (sjå 2.1). Dei blir automatiske testar. | Brief v2 → PRD → testar |
| 2 | Sensor må kunne køyre appen utan nøklar | Testmodus med lagra KI-svar og lokal e-post (sjå 2.2) | Arkitektur + README |
| 3 | Uklare reglar for varer, einingar og mengder | Datamodell med kanoniske varer, aliasar og basiseiningar, og ein fast regel for usikre KI-svar (sjå 2.3) | PRD |
| 4 | Reserve når kvitteringslesinga feilar | Manuell registrering av vare blir eit eige punkt i v1-scope | Brief v2 → PRD |
| 5 | Brukartesten bør vere eit tillegg | Brukartest blir «tillegg»; ferdig-kriteriet er funksjonelle testar + 20 kvitteringar (sjå 2.4) | Brief v2 |
| 6 | Testbarheit: fast testsett | 20 sladda testkvitteringar med fasit i `testdata/` | Testplan |
| 7 | Ryddigheit i repoet | `.env.example`, sladding av kvitteringar, planleggingsdokument i BMAD-mappa (sjå 2.5) | Repo |
| 8 | Skisser viktige skjermbilde | Skisser godkjenningsskjermen og butikkoversikta i UX-fasen | UX-dokument |

### 2.1 Funksjonelle suksesskriterium (forslag til ny tabell i briefen)

Desse kan testast utan testbrukarar, og blir akseptansekriterium i stories og automatiske testar.

| # | Kriterium | Forventa resultat |
| --- | --- | --- |
| F1 | «brukte 2 egg» når lageret har 6 egg | Egg = 4 stk |
| F2 | «drakk opp mjølka» | Mjølk = 0 |
| F3 | Forbruk større enn beholdninga («brukte 10 egg» med 4 egg) | Egg = 0, brukaren får melding om avviket. Aldri negativ beholdning. |
| F4 | Vare går frå over til under grensa | Nøyaktig éin e-post blir sendt |
| F5 | Vare er alt under grensa og blir redusert meir | Ingen ny e-post før vara har vore over grensa igjen |
| F6 | Godkjend kvittering med «TINE LETTMELK 1L» × 2 når mjølk er kjend vare | Mjølk aukar med 2 l. Ingen ny vare blir oppretta. |
| F7 | KI er usikker på ei kvitteringslinje | Linja blir merkt «usikker» og blir ikkje lagd i lageret før brukaren har godkjent eller retta henne |
| F8 | Brukar A er innlogga | Brukar A ser og endrar berre sitt eige lager |

Den eksisterande målinga på 85 % rett tolka kvitteringslinjer på 20 ekte kvitteringar blir verande, og blir saman med F1–F8 det som avgjer om kjernen fungerer.

### 2.2 Testmodus for sensor

Appen skal kunne køyrast lokalt etter README utan betalte kontoar. Forslag, med endeleg val i arkitekturfasen:

- **`AI_MODE=mock` (standard i utvikling):** Kvitteringsbilde i `testdata/kvitteringar/` blir kjende att (t.d. på filnamn eller hash), og appen returnerer lagra KI-svar frå `testdata/ki-svar/`. Forbruksmeldingar blir tolka med eit lite sett lagra svar, med enkel regelbasert tolking («brukte N <vare>», «<verb> opp <vare>») som reserve.
- **`AI_MODE=live`:** Ekte kall til KI-modellen med nøkkel frå `.env`. Brukt av utviklaren og til 20-kvitteringstesten.
- **`EMAIL_MODE=log`:** E-post blir skriven til logg og vist på ei enkel «testinnboks»-side i appen. Alternativt kan ein lokal SMTP-fangar som Mailpit brukast.
- **`EMAIL_MODE=smtp`:** Ekte utsending via ein e-posttenest med gratisnivå.
- **Demodata:** Eit seed-skript lagar ein testbrukar med eit lite lager, slik at sensor kan prøve heile flyten på få minutt.

Same mock-oppsett gjer òg dei automatiske testane deterministiske og gratis.

### 2.3 Reglar for varer, einingar og mengder (utkast til PRD)

**Datamodell (forslag):**

- **Vare:** kanonisk namn (t.d. «Mjølk»), basiseining (`stk`, `l`, `kg` eller `pakke`), grense for «lite» og gjeldande beholdning.
- **Alias:** kopling frå tekst på kvittering eller i forbruksmelding til vare, t.d. «TINE LETTMELK 1L» → Mjølk, 1 l per eining. Aliasar blir lagra når brukaren godkjenner eller rettar, slik at same kvitteringslinje blir kjend att neste gong.
- **Kvittering og kvitteringslinje:** råtekst, tolka vare, mengd, sikkerheit og status (`foreslått`, `godkjend`, `forkasta`).
- **Forbrukshending:** råtekst, tolka vare og mengd, tidspunkt. Gir historikk og gjer det mogleg å angre.

**Reglar:**

1. Beholdning blir lagra i basiseininga til vara. Mengder blir rekna om ved behov (t.d. 2 × 1 l = 2 l).
2. KI-en returnerer strukturert JSON (vare, mengd, eining, sikkerheit). Appen validerer svaret før noko blir lagra.
3. Kjende aliasar blir brukte før KI-en. KI-en blir berre spurd om linjer appen ikkje kjenner.
4. **Usikre svar:** Under ein fast terskel for sikkerheit, eller når vara ikkje finst, blir linja merkt «usikker» og må stadfestast av brukaren. Appen gjettar aldri stille.
5. **Vage mengder** («litt ost», «noko ris»): KI-en foreslår ei mengd, og brukaren stadfestar eller rettar før lageret blir endra.
6. «Opp», «tom», «ferdig» set beholdninga til 0.
7. Beholdninga kan aldri bli negativ (sjå F3).
8. Ikkje-matvarer på kvitteringa (pant, posar, rabattar) blir filtrerte bort eller merkte for forkasting.

### 2.4 Brukartesten blir eit tillegg

Den opphavlege brukartesten krev fire veker (to veker logging og to veker test). Med om lag fem veker att av semesteret er han ikkje realistisk som krav for at v1 er ferdig. Forslag:

- Flytt brukartesten til ein eigen del «Tilleggsmåling» i briefen, og skriv tydeleg at han ikkje er ein føresetnad for v1.
- Behald KI-simulerte testbrukarar (testkvitteringar og forbruksmeldingar) som ein del av den vanlege testinga.
- Viss det blir tid: ein kort test med 2–3 personar i éi veke, og rapporter resultatet ærleg som indikasjon, ikkje som bevis.

### 2.5 Ryddigheit i repoet

- `.env.example` med alle variablar (`AI_MODE`, `EMAIL_MODE`, `ANTHROPIC_API_KEY`/tilsvarande, SMTP-innstillingar), og `.env` i `.gitignore`.
- Testkvitteringar blir sladda for kortnummer, namn og anna personleg informasjon før dei blir lagde i repoet.
- Kvitteringsbilde som brukarar lastar opp, blir sletta etter at tolkinga er godkjend.
- Planleggingsdokument blir lagde i `_bmad-output/planning-artifacts/`. Briefen blir flytta dit og oppdatert der, slik at git-historikken viser utviklinga.

### 2.6 Endringar i v1-scope

**INN i versjon 1** (oppdatert):

1. Innlogging for éin brukar med eige lager
2. Skanning av kvitteringar, der KI les varene og brukaren godkjenner eller rettar
3. **Manuell registrering og redigering av varer (reserve når skanning feilar)** – nytt
4. Oppdatering av forbruk med vanleg tekst
5. Grense for «lite» som brukaren set sjølv per vare, og e-post når grensa blir nådd
6. Oversikt over lageret som kan søkjast i og brukast i butikken
7. **Testmodus med lagra KI-svar og lokal e-post** – nytt

## 3. Fasar og tidsplan

Datoane under føreset innlevering rundt midten av desember 2026. Juster når endeleg frist er kjend.

| Veke | Fase | BMAD-skill | Leveranse | Ferdig når |
| --- | --- | --- | --- | --- |
| 45 (no) | Brief v2 | `bmad-product-brief` (oppdater) | Oppdatert brief i `planning-artifacts/` med punkta i kap. 2 | Alle «Juster»-punkt frå tilbakemeldinga er dekte |
| 45–46 | PRD | `bmad-prd` | PRD med funksjonelle krav, reglar for varer/einingar (2.3) og F1–F8 | Kvart krav kan sporast til briefen |
| 46 | UX | `bmad-ux` | DESIGN.md og EXPERIENCE.md, skisser av godkjenningsskjerm og butikkoversikt | Kjerneflyten er skissert skjerm for skjerm |
| 46 | Arkitektur | `bmad-architecture` | Arkitekturdokument: stakk, KI-modell, e-posttenest, testmodus, datamodell | Sensor-køyring er beskriven |
| 46–47 | Epics og stories | `bmad-create-epics-and-stories`, `bmad-sprint-planning` | Stories med akseptansekriterium, sprintstatus | Alle F1–F8 er dekte av minst éin story |
| 47–49 | Implementasjon | `bmad-build`, `bmad-code-review` | Fungerande app, story for story | Kjerneflyten køyrer frå start til slutt |
| 49–50 | Test og retting | `bmad-qa-generate-e2e-tests` | Automatiske testar, 20-kvitteringstest med resultat | F1–F8 grøne, ≥ 85 % på kvitteringane |
| 50 | README og innlevering | `bmad-retrospective` | README med køyring i testmodus, retrospektiv | Ein ny person kan køyre appen etter README |

### Forslag til rekkjefølgje på epics

1. **Grunnmur:** prosjektoppsett, database, innlogging, testmodus-brytarar, seed-data
2. **Lager:** manuell registrering, oversikt med søk, redigering (gir ein brukbar app tidleg)
3. **Forbruk:** tolking av fritekst, oppdatering av beholdning, angre
4. **Varsling:** grenser, éin e-post per kryssing, testinnboks
5. **Kvitteringar:** opplasting, KI-tolking, godkjenningsskjerm, aliasar
6. **Ferdigstilling:** 20-kvitteringstest, README, opprydding

Kvitteringar kjem sist sjølv om dei er den mest spennande funksjonen, fordi dei avheng av lager og aliasar, og fordi resten av flyten då fungerer sjølv om KI-delen tek lengre tid enn venta.

## 4. Risiko

| Risiko | Sannsyn | Konsekvens | Tiltak |
| --- | --- | --- | --- |
| Kvitteringslesinga er dårlegare enn 85 % | Middels | Kjerneflyten verkar upåliteleg | Aliasar, godkjenningsskjerm og manuell registrering som reserve. Rapporter faktisk tal ærleg. |
| For lite tid att av semesteret | Middels | Kjernen blir ikkje stabil | Fast rekkjefølgje på epics, ingenting frå UT-lista, brukartest som tillegg |
| KI-kostnad | Låg | Uventa utgifter | Mock-modus som standard, live berre for 20-kvitteringstesten |
| Sensor får ikkje køyrt appen | Låg med tiltak | Trekk på README og kjørbarheit | Testmodus som standard, seed-data, test README på ei rein maskin |
| Personopplysningar i testdata | Låg | Brot på personvern i offentleg repo | Sladding før commit, slett opplasta bilde etter godkjenning |

## 5. Opne avgjerder

- Endeleg innleveringsfrist (påverkar tidsplanen i kap. 3)
- Teknologistakk og KI-modell (arkitekturfasen). Tilråding frå tilbakemeldinga: enkel stakk, éin database, éin KI-leverandør.
- E-posttenest med gratisnivå (arkitekturfasen)
- Om ein kort brukartest skal gjennomførast, og i så fall når
