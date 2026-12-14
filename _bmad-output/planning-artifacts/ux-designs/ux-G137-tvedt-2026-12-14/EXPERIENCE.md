---
name: MinMat
status: final
updated: 2026-12-14
sources:
  - ../../prds/prd-G137-tvedt-2026-12-14/prd.md
---

# MinMat: opplevingsspesifikasjon

## Grunnlag

MinMat er ei nettside laga for både mobil og PC. Sidene blir laga på serveren (FastAPI med Jinja-malar), utan JavaScript-rammeverk. Nedtrekkbare seksjonar er HTML sin innebygde `<details>`/`<summary>`, så dei fungerer utan skript, med tastatur og med skjermlesar. Lite JavaScript er lov til forbetringar (t.d. søk medan du skriv), men alt skal fungere utan. [DESIGN.md](DESIGN.md) eig det visuelle. Denne fila eig korleis appen oppfører seg. Omgrepa følgjer kap. 3 i PRD-en.

## Informasjonsarkitektur

| Side | Kjem frå | Formål | Krav |
| --- | --- | --- | --- |
| Logg inn / Registrer | Start når du ikkje er innlogga | Konto og tilgang | FR-1 |
| **Lager** (startside) | Menyen, etter innlogging | Oversikt, søk, «Lite no», varer per kategori | FR-7, UJ-3 |
| Vare | Trykk på ei varelinje | Endre beholdning og grense, slette | FR-8, FR-9 |
| Legg til vare | Knapp på Lager | Manuell registrering med søk i varekatalogen | FR-8 |
| **Skann** | Menyen | Last opp kvitteringsbilde | FR-10 |
| **Godkjenning** | Etter opplasting | Godkjenn, rett eller forkast kvitteringslinjer | FR-11 til FR-14, UJ-1 |
| **Forbruk** | Menyen | Skriv forbruksmelding, stadfest, angre | FR-15 til FR-18, UJ-2 |
| **Innboks** | Menyen | Testinnboks med varsel | FR-23, UJ-4, UJ-5 |

**Meny:** Lager, Skann, Forbruk og Innboks. På mobil er han ein botnmeny. På PC ligg han i topplinja. Logg ut ligg i topplinja på begge. Ingen side er meir enn to trykk frå menyen.

## Skisser

### Lageroversikta: mobil (butikkbruk, UJ-3)

Søkjefeltet står øvst, så det er det første tommelen når i butikken. «Lite no» er alltid ope. Kategoriane er lukka, med talet på varer synleg.

```
┌────────────────────────────────┐
│ MinMat               Logg ut   │  ← grafitt topplinje
├────────────────────────────────┤
│ ┌────────────────────────────┐ │
│ │ 🔍 Søk i lageret …          │ │
│ └────────────────────────────┘ │
│ [ + Legg til vare ]            │  ← sekundærknapp
│                                │
│ ▼ Lite no (3)                  │  ← alltid ope
│ ┌────────────────────────────┐ │
│ │ Lettmjølk     0,5 l  [lita]│ │
│ │ Ris           0,2 kg [lita]│ │
│ │ Egg             0 stk[lita]│ │
│ └────────────────────────────┘ │
│                                │
│ ▶ Meieri (5)                   │  ← lukka seksjon
│ ▶ Kjøt og fisk (4)             │
│ ▶ Frukt og grønt (7)           │
│ ▼ Tørrvarer (3)                │  ← opna seksjon
│ │ Pasta          1 kg          │
│ │ Ris          0,2 kg  [lita]  │
│ │ Havregryn    0,8 kg          │
│                                │
├────────────────────────────────┤
│ ▣Lager  ◎Skann  ✎Forbruk ✉Inn │  ← svart botnmeny, Lager er lime
└────────────────────────────────┘
```

### Lageroversikta: PC

```
┌──────────────────────────────────────────────────────────────────────┐
│ MinMat     [Lager]  Skann  Forbruk  Innboks                 Logg ut  │
├──────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────┐  ┌────────────────────┐  │
│  │ 🔍 Søk i lageret …                      │  │ Lite no (3)        │  │
│  └────────────────────────────────────────┘  │ Lettmjølk 0,5 l    │  │
│  [ + Legg til vare ]                         │ Ris      0,2 kg    │  │
│                                              │ Egg        0 stk   │  │
│  ▼ Meieri (5)                                ├────────────────────┤  │
│  │ Lettmjølk         0,5 l    [lita]        │ Siste forbruk      │  │
│  │ Heilmjølk           0 l                  │ brukte 3 egg       │  │
│  │ Smør              0,5 kg                 │ drakk opp mjølka   │  │
│  ▶ Kjøt og fisk (4)                          └────────────────────┘  │
│  ▶ Frukt og grønt (7)                                                │
└──────────────────────────────────────────────────────────────────────┘
```

### Godkjenningsskjermen: mobil (UJ-1)

Usikre linjer står først og er opne. Godkjende forslag ligg i ein lukka seksjon, så brukaren ikkje må bla gjennom alt som allereie er rett. Forslag om å forkaste (pant, berepose) ligg i ein eigen lukka seksjon. «Godkjenn kvitteringa» er inaktiv til alle usikre linjer er handsama (FR-11).

```
┌────────────────────────────────┐
│ ← Kvittering 14.12             │
├────────────────────────────────┤
│ 12 linjer · 2 usikre           │
│                                │
│ ▼ Treng svar (2)               │  ← alltid ope, gul venstrekant
│ ┃ «KYLL.FILET 400G»  [usikker] │
│ ┃ Vare: [ Vel vare … ▾ ]       │  ← <select> med søk
│ ┃ Mengd: [0,4] kg              │
│ ┃ ( Godkjenn )  ( Forkast )    │
│ ┃                              │
│ ┃ «GRANDIOSA ORIG» [usikker]   │
│ ┃ Vare: [ Frossenpizza ▾ ]     │
│ ┃ Mengd: [1] pakke             │
│ ┃ ( Godkjenn )  ( Forkast )    │
│                                │
│ ▶ Klare til lageret (8)        │  ← lukka; kvar linje kan rettast
│ │ TINE LETTMELK 1L ×2          │
│ │   → Lettmjølk  2 l     [ok]  │
│                                │
│ ▶ Blir forkasta (2)            │  ← PANT, BÆREPOSE
│                                │
│ ┌────────────────────────────┐ │
│ │   Godkjenn kvitteringa     │ │  ← lime, inaktiv til 0 usikre
│ └────────────────────────────┘ │
├────────────────────────────────┤
│ ▣Lager  ◎Skann  ✎Forbruk ✉Inn │
└────────────────────────────────┘
```

På PC står kvitteringslinjene som ein tabell (råtekst, vare, mengd, eining, status, handling) med same tre seksjonar. Sidekolonna viser ei samanstilling: kor mange linjer, kor mange nye varer og kor mange eksisterande varer som aukar.

### Forbruk: mobil (UJ-2)

```
┌────────────────────────────────┐
│ Forbruk                        │
├────────────────────────────────┤
│ Kva har du brukt?              │
│ ┌────────────────────────────┐ │
│ │ brukte 3 egg               │ │
│ └────────────────────────────┘ │
│ ┌────────────────────────────┐ │
│ │         Registrer          │ │  ← lime
│ └────────────────────────────┘ │
│                                │
│ ✓ Egg: 6 → 3 stk     ( Angre ) │  ← kvittering for siste hending
│                                │
│ ▶ Døme på meldingar            │
│ ▶ Siste forbruk (5)            │
└────────────────────────────────┘
```

Når meldinga treng stadfesting (FR-17), blir resultatlinja byte ut med eit stadfestingskort:

```
│ «brukte litt ost»              │
│ Vare: [ Ost (kvitost) ▾ ]      │
│ Mengd: [0,1] kg                │
│ ( Stadfest )   ( Avbryt )      │
```

## Røyst og tone

| Gjer | Ikkje |
| --- | --- |
| «Egg: 6 → 3 stk» | «Lageret ditt er oppdatert!» |
| «Du hadde berre 4 egg. Egg er sett til 0.» | «Feil: negativ beholdning» |
| «Vi er usikre på denne linja. Vel rett vare.» | «Låg konfidens (0,62)» |
| «Lettmjølk er lita: 0,5 l att.» | «Varsel! Lite mjølk!!» |
| «I testmodus kan berre eksempelkvitteringane lesast.» | «Mock-feil 404» |

Korte, fullstendige setningar på nynorsk. Bruk tal og einingar i staden for adjektiv. Ingen utropsteikn.

## Komponentmønster

| Komponent | Bruk | Reglar for oppførsel |
| --- | --- | --- |
| Nedtrekkbar seksjon | Lager, Godkjenning, Forbruk | `<details>`. Seksjonar som treng merksemd («Lite no», «Treng svar») er opne frå start. Andre er lukka og viser talet på element i tittelen. |
| Søk | Lager | Filtrerer varelinjene på namn utan omsyn til store og små bokstavar. Fungerer som skjema (GET `?q=`) utan JS, og filtrerer medan du skriv med JS. Opnar seksjonar med treff. |
| Varelinje | Lager | Heile linja er ei lenkje til Vare-sida. |
| Kvitteringslinje | Godkjenning | Endring av vare eller mengd gjer linja godkjend. Status endrar seg med ein gong i grensesnittet. |
| Vareveljar | Godkjenning, Legg til vare, Forbruk | `<select>` gruppert per kategori (`<optgroup>`), med søkjefelt framfor når JS er på. |
| Primærknapp | Alle skjema | Éin per skjermbilete. Inaktiv med forklaring når handlinga ikkje er lov. |
| Statuslinje | Etter lagring | Kort tekst øvst i innhaldet. Blir ståande til neste handling. |

## Tilstandar

| Tilstand | Side | Handsaming |
| --- | --- | --- |
| Tomt lager | Lager | «Lageret er tomt. Skann ei kvittering eller legg til ei vare.» med to knappar. |
| Ingen treff | Lager-søk | «Ingen varer heiter «xyz».» og knapp «Legg til «xyz»». |
| Ingen lita varer | Lager | Seksjonen «Lite no» viser «Ingenting er lite no.» |
| Uleseleg kvittering | Skann | «Fann ingen varer på bildet.» og knapp til manuell registrering (FR-10). |
| Ukjend kvittering i testmodus | Skann | «I testmodus kan berre eksempelkvitteringane lesast.» og ei liste over eksempelfilene. |
| Usikre linjer att | Godkjenning | Primærknappen er inaktiv. Teksten under seier «2 linjer treng svar». |
| Allereie godkjend | Godkjenning | Lesemodus med «Godkjend 14.12 kl. 18.02». Ingen knappar. |
| Forbruk større enn beholdning | Forbruk | Statuslinje med avviket (F3). |
| Melding som ikkje kan tolkast | Forbruk | «Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».» Feltet beheld teksten. |
| Tom innboks | Innboks | «Ingen varsel enno.» |
| E-post feila | Lager | Vara er markert lita som vanleg. Feilen blir berre logga (FR-21). |
| Skjemafeil | Alle skjema | Raud tekst under feltet. Feltet beheld verdien. |

## Interaksjon

- Trykk og vanlege skjema. Ingen sveip og ingen langt trykk.
- Etter POST blir brukaren send vidare til ei side (POST-redirect-GET), slik at oppfrisking ikkje sender skjemaet på nytt.
- Sletting av ei vare krev stadfesting på eiga side eller i ein `confirm()`-dialog.
- **Ikkje brukt:** karusellar, modalvindauge i fleire lag, animasjonar ved opning, uendeleg rulling.

## Tilgjengelegheit

- Alt kan brukast med tastatur. Synleg fokusring i sterk lime.
- Alle felt har `<label>`. Statusmerke har tekst, ikkje berre farge («lita», «usikker»).
- Statuslinja har `role="status"`, slik at skjermlesarar les ho opp.
- Trykkflater er minst 44 × 44 px.
- Fungerer med 200 % tekstforstørring utan vassrett rulling.

## Responsivt oppsett

| | Mobil (under 900 px) | PC (900 px og breiare) |
| --- | --- | --- |
| Meny | Botnmeny med fire val | I topplinja |
| Lager | Éi kolonne, «Lite no» øvst | To kolonner, «Lite no» og «Siste forbruk» i sidekolonna |
| Godkjenning | Kort per linje | Tabell per seksjon, samanstilling i sidekolonna |
| Skjema | Full breidd | Maks 560 px breie |

## Hovudflytar

Flytane følgjer brukarreisene i PRD-en.

**UJ-1. Ingrid legg inn ei handletur.**
1. Skann → vel bilde → «Last opp».
2. Godkjenning opnar med «Treng svar (2)» ope.
3. Ingrid vel «Kyllingfilet» på første linje og trykkjer «Forkast» på den andre.
4. **Høgdepunkt:** «Godkjenn kvitteringa» blir limegrøn og aktiv. Ho trykkjer.
5. Lager opnar med statuslinja «10 varer lagde til lageret».

**UJ-2. Ingrid registrerer forbruk.**
1. Forbruk → «brukte 3 egg» → Registrer.
2. **Høgdepunkt:** «Egg: 6 → 3 stk» med Angre-knapp.

**UJ-3. Ingrid i butikken.**
1. Lager er startsida. Ho skriv «ris» i søkjefeltet.
2. **Høgdepunkt:** «Ris 0,2 kg [lita]» står som einaste treff.

**UJ-4. Ingrid får varsel.**
1. Forbruket gjer lettmjølk lita. Statuslinja seier «Lettmjølk er lita: 0,5 l att. Varsel er sendt.»
2. **Høgdepunkt:** E-posten kjem (eller synest i Innboks i testmodus).

**UJ-5. Sensor i testmodus.**
1. Logg inn med demobrukaren frå README.
2. Skann → vel eksempelkvittering frå `testdata/` → godkjenn.
3. Forbruk → «drakk opp mjølka».
4. **Høgdepunkt:** Innboks viser varselet for mjølk.
