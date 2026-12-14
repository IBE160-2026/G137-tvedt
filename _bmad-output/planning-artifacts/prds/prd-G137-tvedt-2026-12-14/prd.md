---
title: MinMat
status: final
created: 2026-12-14
updated: 2026-12-14
---

# PRD: MinMat

## 0. Om dokumentet

Denne PRD-en beskriv kva versjon 1 av MinMat skal gjere, og når kvart krav er oppfylt. Han byggjer på [product brief v2](../../briefs/brief-G137-tvedt-2026-12-14/brief.md) med tillegg, og på reglane i [prosjektplanen](../../prosjektplan-minmat.md), kap. 2.2–2.3. UX, arkitektur og stories skal byggje på denne PRD-en.

Omgrepa i kapittel 3 blir brukte nøyaktig slik dei er definerte. Krava har faste ID-ar: brukarreiser er UJ-1 til UJ-5, funksjonelle krav er FR-1 til FR-27, og suksessmål er SM-1 til SM-3. Dei funksjonelle kriteria F1–F8 frå briefen står ordrett som testbare konsekvensar under krava dei høyrer til. Antakingar er merkte `[ASSUMPTION]` og samla i kapittel 10. Teknologival står i [tillegget](addendum.md).

## 1. Visjon

MinMat er ei mobiltilpassa nettside som veit kva du har på kjøkkenet, slik at du ikkje går tom midt i matlaginga. Varene kjem inn i lageret når du godkjenner ei skanna kvittering. Når du brukar noko, skriv du det med vanlege ord. MinMat sender éin e-post når ei vare blir lita.

Versjon 1 skal bevise éin ting: at éin person kan halde eit korrekt lager med lite arbeid og få varsel før varene går tomme. Alt i denne PRD-en tener den kjerneflyten:

```
Skann kvittering → godkjenn eller rett varene → registrer forbruk med tekst → sjå oversikta → få e-post når ei vare er lita
```

MinMat gjettar aldri stille. Når appen er usikker på ei kvitteringslinje eller ei forbruksmelding, spør han brukaren før lageret blir endra. Eit lager som ikkje stemmer, er verre enn inkje lager.

## 2. Målbrukar

### 2.1 Jobbar brukaren vil få gjort

- **Funksjonelt:** Vite kva som er heime når eg står i butikken, utan å ha sjekka skapa.
- **Funksjonelt:** Halde oversikta oppdatert utan å registrere kvar vare for hand.
- **Situasjonelt:** Få beskjed før noko går tomt, ikkje når eg står midt i matlaginga.
- **Emosjonelt:** Stole på at det appen viser, faktisk stemmer.

### 2.2 Ikkje målgruppe for versjon 1

- Husstandar som deler lager (kollektiv, familiar).
- Folk som vil spore utløpsdato eller redusere matsvinn som hovudmål.

### 2.3 Brukarreiser

- **UJ-1. Ingrid legg inn ei handletur medan ho set frå seg posane.**
  Ingrid er student og bur åleine. Ho har nett handla på Kiwi og er innlogga på mobilen frå før. Ho opnar MinMat, vel «Skann kvittering» og tek bilde av kvitteringa. MinMat viser linjene som foreslåtte varer med mengd og eining, til dømes «TINE LETTMELK 1L × 2 → Lettmjølk, 2 l». To linjer er merkte «usikker». Ho rettar den eine til «Kyllingfilet» og forkastar den andre, som var pant. Ho trykkjer «Godkjenn». Lageret viser no dei nye mengdene. **Unntak:** Viss bildet er uleseleg, får ho beskjed om det, og ho legg inn dei viktigaste varene for hand.

- **UJ-2. Ingrid registrerer forbruk medan ho lagar middag.**
  Ingrid lagar omelett. Ho skriv «brukte 3 egg» i forbruksfeltet. MinMat viser «Egg: 6 → 3 stk» og lagrar. Seinare skriv ho «drakk opp mjølka», og lettmjølka blir sett til 0. **Unntak:** Ho skriv «brukte litt ost». MinMat foreslår 0,1 kg og ventar på at ho stadfestar eller rettar.

- **UJ-3. Ingrid sjekkar lageret i butikken.**
  Ingrid står i butikken og lurer på om ho treng ris. Ho opnar MinMat, skriv «ris» i søkjefeltet og ser «Ris: 0,2 kg (lite)». Ho kjøper ris.

- **UJ-4. Ingrid får varsel før mjølka er tom.**
  Ingrid har sett grensa for lettmjølk til 0,5 l. Ho registrerer at ho brukte 1 l, og beholdninga går frå 1,5 l til 0,5 l. Ho får éin e-post: «Lettmjølk er lita (0,5 l att)». Når ho seinare brukar meir mjølk, kjem det ingen ny e-post. Det kjem først ein ny e-post etter at ho har fylt på over grensa og vara blir lita igjen.

- **UJ-5. Sensor prøver heile flyten utan nøklar.**
  Ein sensor kloner repoet, følgjer README og startar appen i testmodus. Sensoren loggar inn som demobrukaren, lastar opp ei eksempelkvittering frå `testdata/` og godkjenner henne. Så registrerer sensoren forbruk til ei vare blir lita, og ser e-posten i testinnboksen i appen. Det trengst ingen KI-nøkkel eller e-postkonto.

## 3. Omgrep

- **Brukar** — Ein person med konto i MinMat. Kvar brukar har nøyaktig eitt lager.
- **Lager** — Alle varene til éin brukar.
- **Katalogvare** — Ei generisk daglegvare i varekatalogen, felles for alle brukarar. Ho har kanonisk namn (t.d. «Lettmjølk»), kategori, basiseining og typisk pakningsstorleik. Katalogvarer har ikkje med merke. Variantar blir eigne katalogvarer berre når dei er ulike i bruk (lettmjølk og heilmjølk).
- **Varekatalog** — Mengda av alle katalogvarer. Minst 200.
- **Vare** — Ein post i lageret til ein brukar: namn, basiseining, beholdning og grense. Ei vare er knytt til ei katalogvare, eller er oppretta manuelt utan katalogvare.
- **Basiseining** — Eininga beholdninga blir lagra i: `stk`, `l`, `kg` eller `pakke`.
- **Beholdning** — Kor mykje brukaren har av ei vare, i basiseininga. Aldri negativ.
- **Grense** — Beholdninga der ei vare blir «lita». Brukaren set grensa sjølv per vare.
- **Lita** — Ei vare er lita når beholdninga er lik eller under grensa. `[ASSUMPTION]`
- **Alias** — Ein tekst slik han står på ei kvittering eller i ei forbruksmelding, kopla til ei katalogvare. Alias kan vere felles (frå varekatalogen) eller lærde (lagra når brukaren rettar ei linje).
- **Kvittering** — Eit opplasta bilde med tilhøyrande kvitteringslinjer. Status: `til godkjenning` eller `godkjend`.
- **Kvitteringslinje** — Éi linje frå ei kvittering: råtekst, foreslått katalogvare, mengd, eining, sikkerheit og status (`foreslått`, `usikker`, `godkjend`, `forkasta`).
- **Sikkerheit** — Eit tal frå 0 til 1 for kor trygg MinMat er på at ei tolking er rett.
- **Usikker** — Ei kvitteringslinje eller forbruksmelding med sikkerheit under 0,8, eller utan kjend katalogvare. `[ASSUMPTION]`
- **Forbruksmelding** — Tekst brukaren skriv om noko som er brukt, t.d. «brukte 2 egg».
- **Forbrukshending** — Ei lagra endring av beholdninga frå ei forbruksmelding: råtekst, vare, mengd og tidspunkt.
- **Varsel** — E-post som blir sendt når ei vare blir lita.
- **Testinnboks** — Ei side i appen som viser varsla som er sende i testmodus.
- **Testmodus** — Køyring med `AI_MODE=mock` og `EMAIL_MODE=log`: lagra KI-svar og testinnboks i staden for ekte KI og e-post.
- **KI-tolkar** — Den delen av appen som tolkar kvitteringsbilde og forbruksmeldingar. Han har ein mock-variant og ein live-variant med same grensesnitt.

## 4. Funksjonar

### 4.1 Konto og innlogging

**Beskriving:** Brukaren lagar konto med e-postadresse og passord og loggar inn. Varsla blir sende til same e-postadresse. Kvar brukar ser berre sitt eige lager. Gjeld alle brukarreisene.

#### FR-1: Registrering og innlogging

Ein besøkjande kan lage konto med e-postadresse og passord, logge inn og logge ut.

**Konsekvensar (testbare):**
- Registrering med ny e-post og passord på minst 8 teikn lagar ein brukar med tomt lager.
- Registrering med ei e-postadresse som alt finst, blir avvist med melding.
- Feil passord gir ingen tilgang og ei generell feilmelding.
- Passord blir lagra som hash, aldri i klartekst.
- Sider med lagerdata krev innlogging. Ein brukar som ikkje er innlogga, blir send til innloggingssida.

**Utanfor:** Gløymt passord, e-poststadfesting og innlogging med Google o.l.

#### FR-2: Kvar brukar har sitt eige lager

Ein brukar kan berre sjå og endre sitt eige lager. Gjeld alle brukarreisene.

**Konsekvensar (testbare):**
- **F8:** Når brukar A er innlogga, ser og endrar brukar A berre sitt eige lager.
- Eit forsøk frå brukar A på å lese eller endre ei vare, kvittering eller forbrukshending som høyrer til brukar B (t.d. ved å endre ID i adressa), gir «ikkje funne» og endrar ingenting.

### 4.2 Varekatalog og alias

**Beskriving:** Varekatalogen gjer at MinMat kjenner att vanlege daglegvarer på norske kvitteringar utan å spørje KI-en. Kvar katalogvare har nokre felles alias, slik varene typisk står på kvitteringar frå Coop, Kiwi og Rema 1000 (t.d. «LETTMELK», «LETT MELK», «LETTMJØLK»). Når brukaren rettar ei kvitteringslinje, lagrar MinMat råteksten som eit lært alias. Neste gong blir same linje kjend att utan retting. Realiserer UJ-1.

#### FR-3: Varekatalog

Appen har ein varekatalog med minst 200 generiske katalogvarer.

**Konsekvensar (testbare):**
- Varekatalogen har minst 200 katalogvarer. Kvar har kanonisk namn, kategori, basiseining, typisk pakningsstorleik og minst eitt alias.
- Ingen katalogvare har merkenamn i det kanoniske namnet.
- Variantar som er ulike i bruk, er eigne katalogvarer. Det gjeld minst lettmjølk, heilmjølk og laktosefri mjølk.
- Varekatalogen blir lasta inn frå ei fil i repoet når databasen blir oppretta.

#### FR-4: Kopling av tekst til katalogvare

Appen koplar ein tekst (kvitteringslinje eller varenamn i ei forbruksmelding) til ei katalogvare i fast rekkjefølgje.

**Konsekvensar (testbare):**
- Rekkjefølgja er: 1) lærte alias til brukaren, 2) felles alias i varekatalogen, 3) KI-tolkaren. KI-tolkaren blir berre spurd om tekstar som ikkje blir kjende att i steg 1–2.
- Koplinga skil ikkje mellom store og små bokstavar, og ser bort frå merke, storleik og ekstra mellomrom (t.d. «TINE LETTMELK 1L» → Lettmjølk).
- Ein tekst som blir kjend att i steg 1 eller 2, får sikkerheit 1,0.
- Ein tekst som ikkje blir kjend att i noko steg, blir merkt usikker.

#### FR-5: Lærte alias

Når ein brukar rettar ei kvitteringslinje til ei anna katalogvare og godkjenner kvitteringa, blir råteksten lagra som eit lært alias for den brukaren.

**Konsekvensar (testbare):**
- Etter at brukaren har retta «KYLL.FILET» til Kyllingfilet og godkjent, blir «KYLL.FILET» kopla til Kyllingfilet med sikkerheit 1,0 på neste kvittering til same brukar.
- Eit lært alias for brukar A påverkar ikkje koplinga for brukar B.

#### FR-6: Mengd og eining frå kvitteringslinja

Appen reknar mengda i ei kvitteringslinje om til basiseininga til katalogvara.

**Konsekvensar (testbare):**
- Storleik i teksten blir lesen: «1L», «1,5 L», «500G», «0,5KG», «12STK», «6 PK».
- Mengd = antal × storleik, rekna om til basiseininga. Til dømes «LETTMELK 1L» × 2 = 2 l, «KJØTTDEIG 400G» = 0,4 kg, «EGG 12STK» = 12 stk.
- Manglar storleiken i teksten, blir den typiske pakningsstorleiken til katalogvara brukt, og linja blir merkt usikker.
- For katalogvarer med basiseining `pakke` er mengda lik antal.

### 4.3 Lager

**Beskriving:** Lageret viser alle varene til brukaren med beholdning, og markerer kva som er lite. Brukaren kan søkje, leggje inn og endre varer for hand. Det er reserven når skanninga ikkje fungerer. Realiserer UJ-1 (unntak), UJ-3 og UJ-4.

#### FR-7: Lageroversikt med søk

Ein brukar kan sjå alle varene sine og søkje etter namn. Realiserer UJ-3.

**Konsekvensar (testbare):**
- Oversikta viser for kvar vare: namn, beholdning med eining og om vara er lita.
- Varer som er lita, står først og er tydeleg markerte.
- Søk på «ris» viser alle varer der namnet inneheld «ris», uavhengig av store og små bokstavar.
- Oversikta er brukbar på ein skjerm som er 360 px brei, utan vassrett rulling.

#### FR-8: Manuell registrering og redigering

Ein brukar kan leggje til, endre og slette varer for hand.

**Konsekvensar (testbare):**
- Brukaren kan leggje til ei vare ved å velje ei katalogvare (med søk) eller skrive eit eige namn og velje basiseining.
- Viss brukaren legg til ei vare som alt finst i lageret (same katalogvare), aukar beholdninga på den eksisterande vara. Det blir ikkje laga ei ny.
- Brukaren kan endre beholdning og grense, og slette ei vare.
- Beholdning og grense under 0 blir avvist.

#### FR-9: Grense per vare

Ein brukar kan setje grensa for kvar vare. Realiserer UJ-4.

**Konsekvensar (testbare):**
- Ei ny vare får grense 0 som standard, altså ingen varsel før vara er tom. `[ASSUMPTION]`
- Når grensa blir endra slik at ei vare blir lita, blir varsel vurdert etter same regel som i FR-19.

### 4.4 Kvitteringsskanning

**Beskriving:** Brukaren lastar opp eit bilde av kvitteringa. KI-tolkaren les linjene, og appen koplar kvar linje til ei katalogvare (FR-4) med mengd (FR-6). Brukaren ser alle linjene på ein godkjenningsskjerm. Der kan brukaren godkjenne, rette eller forkaste kvar linje før noko kjem inn i lageret. Usikre linjer må handsamast eksplisitt. Realiserer UJ-1 og UJ-5.

#### FR-10: Opplasting av kvittering

Ein brukar kan laste opp eit bilde av ei kvittering (JPEG eller PNG, maks 10 MB).

**Konsekvensar (testbare):**
- Etter opplasting blir det laga ei kvittering med status `til godkjenning` og kvitteringslinjer frå KI-tolkaren.
- Andre filtypar og filer over 10 MB blir avviste med melding.
- Viss KI-tolkaren ikkje finn nokon linjer, får brukaren beskjed og blir tilbydd manuell registrering (FR-8).

#### FR-11: Usikre kvitteringslinjer

Ei kvitteringslinje som er usikker, kjem ikkje inn i lageret utan aktiv handling frå brukaren.

**Konsekvensar (testbare):**
- **F7:** Når KI-en er usikker på ei kvitteringslinje, blir linja merkt «usikker» og kjem ikkje inn i lageret før brukaren har godkjent eller retta henne.
- Kvitteringa kan ikkje godkjennast før alle usikre linjer er godkjende, retta eller forkasta.

#### FR-12: Linjer som ikkje er matvarer

Linjer for pant, berepose, rabattar, sum og betaling blir føreslått forkasta.

**Konsekvensar (testbare):**
- Linjer som «PANT», «BÆREPOSE», «RABATT», «SUM», «BANKKORT» får status `forkasta` som forslag. Brukaren kan endre det.

#### FR-13: Godkjenningsskjerm

Ein brukar kan sjå alle kvitteringslinjene og godkjenne, rette eller forkaste kvar av dei. Realiserer UJ-1.

**Konsekvensar (testbare):**
- Kvar linje viser råtekst, foreslått katalogvare, mengd med eining og status. Usikre linjer er tydeleg markerte.
- Brukaren kan rette katalogvare (med søk i varekatalogen) og mengd på kvar linje.
- Brukaren kan forkaste ei linje.
- Skjermen er brukbar på 360 px breidd.

#### FR-14: Godkjenning oppdaterer lageret

Når brukaren godkjenner kvitteringa, blir alle godkjende linjer lagde til i lageret.

**Konsekvensar (testbare):**
- **F6:** Ein godkjend kvittering med «TINE LETTMELK 1L» × 2, når lettmjølk er kjend vare, aukar lettmjølk med 2 l. Ingen ny vare blir oppretta.
- Ei godkjend linje for ei katalogvare som ikkje finst i lageret, lagar ei ny vare med beholdning lik mengda.
- Forkasta linjer endrar ikkje lageret.
- Ei kvittering kan berre godkjennast éin gong. Ny godkjenning endrar ikkje lageret.
- Etter godkjenning blir bildet sletta frå disken. Kvitteringslinjene blir verande.

### 4.5 Forbruk med tekst

**Beskriving:** Brukaren skriv ei forbruksmelding med vanlege ord. KI-tolkaren gjer meldinga om til vare og mengd, og appen oppdaterer beholdninga. Enkle mønster blir tolka med reglar før KI-tolkaren blir spurd. Usikre og vage meldingar må stadfestast. Brukaren kan angre den siste forbrukshendinga. Realiserer UJ-2 og UJ-4.

#### FR-15: Tolking av forbruksmelding

Ein brukar kan skrive ei forbruksmelding, og beholdninga blir redusert.

**Konsekvensar (testbare):**
- **F1:** «brukte 2 egg» når lageret har 6 egg gir egg = 4 stk.
- **F2:** «drakk opp mjølka» gir mjølk = 0.
- Orda «opp», «tom» og «ferdig» set beholdninga til 0.
- Varenamnet i meldinga blir kopla til ei vare i lageret med same rekkjefølgje som i FR-4, men berre mot varer brukaren har. «mjølka» blir kopla til lettmjølk når det er den einaste mjølkevara i lageret.
- Mønstra «brukte N <vare>», «åt N <vare>», «<verb> opp <vare>» blir tolka med reglar utan KI-tolkaren.
- Kvar oppdatering blir lagra som ei forbrukshending.

#### FR-16: Aldri negativ beholdning

**Konsekvensar (testbare):**
- **F3:** «brukte 10 egg» med 4 egg gir egg = 0, og brukaren får melding om avviket. Beholdninga blir aldri negativ.

#### FR-17: Usikre og vage forbruksmeldingar

Ei forbruksmelding som er usikker eller har vag mengd, endrar ikkje lageret før brukaren har stadfesta.

**Konsekvensar (testbare):**
- «brukte litt ost» gir eit forslag med mengd (t.d. 0,1 kg) som brukaren må stadfeste eller rette før beholdninga blir endra.
- Viss vara i meldinga ikkje finst i lageret eller passar med fleire varer (t.d. «mjølk» med både lettmjølk og heilmjølk), får brukaren velje vare. Ingenting blir endra før brukaren har valt.
- Ei melding som ikkje kan tolkast, gir ei melding om det og endrar ingenting.

#### FR-18: Angre

Ein brukar kan angre den siste forbrukshendinga si.

**Konsekvensar (testbare):**
- Etter angring har vara same beholdning som før forbrukshendinga, og hendinga er sletta.
- Angring som får ei vare over grensa igjen, nullstiller varselet etter FR-20.

### 4.6 Varsling

**Beskriving:** Når ei vare blir lita, sender MinMat éin e-post til brukaren. MinMat sender ikkje ny e-post for same vare før ho har vore over grensa igjen. Slik blir brukaren varsla éin gong, ikkje kvar gong noko blir brukt. Realiserer UJ-4 og UJ-5.

#### FR-19: Éin e-post når ei vare blir lita

**Konsekvensar (testbare):**
- **F4:** Når ei vare går frå over til under grensa, blir nøyaktig éin e-post sendt.
- **F5:** Når ei vare alt er under grensa og blir redusert meir, blir det ikkje sendt ny e-post før vara har vore over grensa igjen.
- E-posten inneheld varenamn, beholdning med eining og ei lenkje til lageroversikta.
- Gjeld uansett kva som gjorde vara lita: forbruksmelding, manuell endring eller endra grense.

#### FR-20: Nullstilling av varsel

**Konsekvensar (testbare):**
- Når beholdninga går over grensa (t.d. etter ei godkjend kvittering), blir vara klar for nytt varsel.

#### FR-21: Feil ved utsending

**Konsekvensar (testbare):**
- Viss e-posten ikkje kan sendast, blir lageret likevel oppdatert. Feilen blir logga, og vara blir markert som lita i oversikta.

### 4.7 Testmodus og demodata

**Beskriving:** Sensor og automatiske testar skal kunne køyre heile appen utan KI-nøkkel eller e-postkonto. Testmodus er standard. Realiserer UJ-5.

#### FR-22: KI-modus

Appen vel KI-tolkar ut frå `AI_MODE`.

**Konsekvensar (testbare):**
- `AI_MODE=mock` er standard når variabelen manglar.
- I mock-modus gir ei kjend eksempelkvittering (kjend att på innhaldet i fila, ikkje filnamnet) dei lagra kvitteringslinjene frå `testdata/`.
- I mock-modus gir ei ukjend kvittering ei tom liste og ei melding om at berre eksempelkvitteringane kan lesast i testmodus.
- I mock-modus blir forbruksmeldingar tolka med reglane i FR-15. Det som ikkje passar, blir merkt usikkert.
- `AI_MODE=live` utan nøkkel gir ei tydeleg feilmelding ved oppstart.

#### FR-23: E-postmodus og testinnboks

Appen vel utsending ut frå `EMAIL_MODE`.

**Konsekvensar (testbare):**
- `EMAIL_MODE=log` er standard når variabelen manglar.
- I log-modus blir kvar e-post skriven til loggen og lagra slik at han synest i testinnboksen.
- Testinnboksen viser mottakar, emne, tekst og tidspunkt. Han viser berre e-postane til den innlogga brukaren.
- I smtp-modus blir e-posten send via SMTP-innstillingane i `.env`.

#### FR-24: Demodata

Eit skript lagar ein demobrukar med eit lite lager.

**Konsekvensar (testbare):**
- Etter at skriptet er køyrt, kan ein logge inn som demobrukaren med innloggingsdata som står i README.
- Demolageret har minst 10 varer. Minst éi vare er like over grensa, slik at eitt forbruk utløyser varsel.
- Skriptet kan køyrast fleire gonger utan feil eller duplikat.

### 4.8 Måling av kvitteringstolkinga

**Beskriving:** Eit fast testsett med 20 kvitteringar frå nettet måler kor godt MinMat koplar kvitteringstekst til rett vare, mengd og eining. Det er grunnlaget for SM-2.

#### FR-25: Testsett med fasit

**Konsekvensar (testbare):**
- `testdata/` har 20 kvitteringar frå norske daglegvarebutikkar. Kvar har sladda bilde, avskrivne linjer og fasit (katalogvare eller «forkast», mengd og eining per linje).
- Bilda inneheld ikkje namn, kortnummer eller anna som kan identifisere ein person.
- Kjelda til kvart bilde står i ei fil ved sida av.

#### FR-26: Målingsskript

**Konsekvensar (testbare):**
- Ein kommando køyrer koplinga (FR-4, FR-6 og FR-12) på dei avskrivne linjene og samanliknar med fasiten.
- Resultatet viser del rette linjer totalt og per kvittering, og listar alle feil.
- Ei linje er rett når katalogvare (eller forkasting), mengd og eining alle stemmer med fasiten.
- Målinga brukar berre felles alias, ikkje lærte alias.

#### FR-27: Live-tolking av bilde

I live-modus sender KI-tolkaren kvitteringsbildet til ein KI-modell med bildestøtte og får tilbake strukturerte kvitteringslinjer (tekst, antal, sikkerheit).

**Konsekvensar (testbare):**
- Svaret frå modellen blir validert mot eit fast format før noko blir lagra. Ugyldig svar gir ei feilmelding og ingen kvitteringslinjer.
- Live-tolkaren blir testa med eit mocka modellsvar. Han blir ikkje målt mot ekte bilde, fordi prosjektet ikkje har ein KI-nøkkel. `[NOTE FOR PM]` Rapporter dette i README og rapporten.

## 5. Kryssande ikkje-funksjonelle krav

- **Mobil:** Alle sider er brukbare på 360 px breidd utan vassrett rulling. Knappar og felt er minst 44 px høge.
- **Språk:** Brukargrensesnittet er på nynorsk. `[ASSUMPTION]`
- **Responstid:** I testmodus svarar alle sider på under 1 sekund lokalt med demodata.
- **Personvern:** Kvitteringsbilde blir sletta etter godkjenning (FR-14). Bilde i `testdata/` er sladda (FR-25). Passord er hasha (FR-1).
- **Hemmelegheiter:** Nøklar og SMTP-innstillingar ligg i `.env`, som ikkje er i git. `.env.example` viser alle variablane.
- **Køyrbarheit:** Ein ny person kan starte appen i testmodus etter README med éin installasjonskommando og éin startkommando, utan kontoar eller nøklar.
- **Testbarheit:** F1–F8 er dekte av automatiske testar som køyrer i testmodus utan nettverk.

## 6. Ikkje-mål

- MinMat er ikkje ein handleliste-app og lagar ikkje handlelister i versjon 1.
- MinMat sporar ikkje utløpsdato eller matsvinn.
- MinMat trenar ingen KI-modell. Varekatalogen er oppslagsdata, ikkje treningsdata.
- MinMat hentar ikkje produktdata frå nettsidene til daglegvarekjedene.
- MinMat er ikkje laga for fleire brukarar per lager.

## 7. Omfang for versjon 1

### 7.1 Med

- Konto og innlogging med eige lager per brukar (FR-1, FR-2)
- Varekatalog med minst 200 katalogvarer og lærte alias (FR-3 til FR-6)
- Lageroversikt med søk, manuell registrering og grenser (FR-7 til FR-9)
- Kvitteringsskanning med godkjenningsskjerm (FR-10 til FR-14)
- Forbruk med tekst, med angring (FR-15 til FR-18)
- Éin e-post når ei vare blir lita, med testinnboks (FR-19 til FR-21, FR-23)
- Testmodus og demodata (FR-22 til FR-24)
- Testsett og måling av kvitteringstolkinga (FR-25, FR-26)
- Live-tolking av bilde, implementert men ikkje målt (FR-27)

### 7.2 Ikkje med i versjon 1

- Delt lager for husstanden: krev roller og samtidigheit. Neste fase.
- Oppskriftsforslag og automatiske handlelister: er berre nyttige når lageret er til å stole på. Seinare fase.
- Gløymt passord og e-poststadfesting: ikkje nødvendig for å bevise kjerneflyten.
- Forbruk med bilde, og mengder ut frå bilde av kjøleskapet.
- Eigen mobilapp og push-varsel.
- Brukartest med 5–10 personar: krev fire veker. Flytta til neste fase, sjå briefen.

## 8. Suksessmål

**Primære**
- **SM-1: Kjerneflyten fungerer.** Alle automatiske testar for F1–F8 er grøne i testmodus. Validerer FR-2, FR-11, FR-14, FR-15, FR-16 og FR-19.
- **SM-2: Kvitteringstolking.** Minst 85 % av linjene på dei 20 kvitteringane i testsettet blir kopla til rett katalogvare (eller forkasta), mengd og eining, målt med FR-26. Talet blir rapportert slik det blir, også om målet ikkje blir nådd. Validerer FR-4, FR-6 og FR-12.

**Sekundære**
- **SM-3: Køyrbarheit.** Ein person som ikkje har sett prosjektet før, kan starte appen etter README og fullføre UJ-5 på under 10 minutt. Validerer FR-22 til FR-24.

**Motmål (skal ikkje optimaliserast)**
- **SM-C1: Alias laga for testsettet.** Alias skal vere generelle for katalogvara, ikkje lagde for å få akkurat dei 20 kvitteringane rette. Alias som berre finst for å treffe éi testlinje, blåser opp SM-2 utan at appen blir betre. Motvekt til SM-2.
- **SM-C2: Få usikre linjer.** Talet på usikre linjer skal ikkje pressast ned ved å senke terskelen. Ei usikker linje som blir stadfesta, er betre enn ei feil linje som går rett inn i lageret. Motvekt til SM-2.

## 9. Opne spørsmål

1. Kva SMTP-teneste med gratisnivå skal brukast i smtp-modus? Avgjerast i arkitekturen. Påverkar ikkje testmodus.
2. Kva KI-modell skal live-tolkaren bruke? Avgjerast i arkitekturen.

## 10. Antakingar

- §3 og FR-19: Ei vare er lita når beholdninga er *lik eller under* grensa. F4 og F5 seier «under grensa». Med «lik eller under» får brukaren varsel når beholdninga når grensa, til dømes 0,5 l når grensa er 0,5 l.
- §3 og FR-11: Terskelen for «usikker» er sikkerheit under 0,8.
- FR-9: Ei ny vare får grense 0 som standard.
- §5: Brukargrensesnittet er på nynorsk, som dokumenta.
