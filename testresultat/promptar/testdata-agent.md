# Prompt til testdata-agenten (story 5.2)

Starta 2026-12-14 ca. kl. 23:45, parallelt med katalog-agenten. Reserveplanen M2 er godkjend av Magnus.

---

Du lagar testsettet for MinMat, ei norsk nettside for kjøkkenlager som les kvitteringar frå daglegvarebutikkar. Testsettet blir brukt til å måle kor godt appen koplar kvitteringslinjer til rett vare, mengd og eining (mål: 85 %).

## Leveranse

20 mapper, `testdata/kvitteringar/01` til `testdata/kvitteringar/20`. Kvar mappe inneheld:

| Fil | Innhald |
| --- | --- |
| `bilde.jpg` | Kvitteringsbildet, sladda (sjå under) |
| `linjer.txt` | Varelinjene skrivne av nøyaktig slik dei står, éi linje per vare, med antal først viss det står fleire: `2 x TINE LETTMELK 1L`. Pant, posar, rabattar, sum og betaling skal òg med, slik dei står. |
| `fasit.csv` | Header `linje,tekst,vare,mengd,eining`. `vare` er eit generisk norsk varenamn (t.d. «Lettmjølk», «Kjøttdeig», «Egg») eller `forkast` for pant, pose, rabatt, sum og betaling. `mengd` er total mengd i `eining` (antal × storleik, t.d. 2 x 1L = `2`, 400G = `0.4`, 12STK = `12`), med punktum som desimalteikn. `eining` er `stk`, `l`, `kg` eller `pakke`. For forkasta linjer er mengd og eining tomme. |
| `ki-svar.json` | Det ein KI-modell ville svart: `{"linjer": [{"tekst": "TINE LETTMELK 1L", "antal": 2, "sikkerheit": 0.95}, ...]}`. Éi oppføring per linje i `linjer.txt`. Varier sikkerheita realistisk: 0,6–0,75 for uklare eller forkorta linjer, 0,9–0,99 elles. |
| `kjelde.txt` | URL til kjelda, lisens eller grunnlag for bruk, butikkkjede, og om bildet er originalt (sladda) eller generert frå avskrifta (reserveplan M2). |

## Kjelder og lov

- Bruk berre bilete med lovleg bruk: Wikimedia Commons eller anna open lisens, eller bilete der lisensen tillèt gjenbruk. Skriv lisensen i `kjelde.txt`.
- **Reserveplan M2 (godkjend):** Finn du ikkje nok bilete med lovleg bruk, kan du bruke realistiske kvitteringstekstar frå kjelder du berre kan lenkje til. Skriv av linjene og lag eit *enkelt generert bilde* frå avskrifta med Pillow (kvit bakgrunn, svart monospace-tekst). Ver open om det i `kjelde.txt`. Som siste utveg kan du lage realistiske kvitteringar sjølv, basert på kunnskapen din om norske kvitteringar. Merk dei «syntetisk» i `kjelde.txt`. Prioriter i rekkjefølgja: ekte med open lisens → ekte avskrift med lenkje → syntetisk.
- Variér kjedene (Kiwi, Rema 1000, Coop, Meny, Spar, Joker, Bunnpris) og bruk realistiske forkortingar, merkenamn, vekter («KYLLINGFILET 0,632 KG»), pant, posar, rabattar og eventuelle returlinjer.

## Personvern (obligatorisk)

- Sladd med svarte boksar (Pillow): namn, kortnummer, kontonummer, medlemsnummer, telefonnummer, kasserar-ID, transaksjons- og referansenummer og strekkodar som kan knytast til ein person.
- **Kontroller kvart ferdige `bilde.jpg` ved å sjå på det** (opne biletfila med Read-verktøyet). Skriv i `kjelde.txt` at bildet er kontrollert.
- Butikknamn, adresse til butikken, varer og prisar er greitt.

## Arbeidsmåte

- Installer Pillow i eit virtuelt miljø i scratchpad-mappa di, ikkje globalt.
- Lagre ingen skript i repoet. Berre `testdata/`.
- Ikkje commit. Ikkje endre andre filer.

## Kontroll før du er ferdig

For kvar mappe:
- alle fem filene finst
- `linjer.txt`, `fasit.csv` og `ki-svar.json` har like mange linjer
- tal i fasiten er gyldige

Rapporter til slutt ein tabell over dei 20 kvitteringane (kjede, tal på linjer, original/avskrift/syntetisk) og eventuelle avgrensingar.
