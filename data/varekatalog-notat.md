# Notat til varekatalogen (story 2.1)

Fila `data/varekatalog.csv` har 344 generiske varer. Aliasa er skrivne ut frå korleis varer vanlegvis står på kvitteringar frå norske daglegvarekjeder. Katalogen er laga utan å sjå på testkvitteringane.

## Varer per kategori

| Kategori | Tal på varer |
|---|---|
| Meieri | 34 |
| Kjøt og fisk | 40 |
| Frukt og grønt | 53 |
| Brød og bakevarer | 21 |
| Tørrvarer | 39 |
| Hermetikk | 18 |
| Frysevarer | 13 |
| Drikke | 20 |
| Pålegg | 20 |
| Krydder og sausar | 31 |
| Snacks og godteri | 20 |
| Husholdning | 35 |
| **Sum** | **344** |

## Val om generiske alias

Nokre korte alias kan i prinsippet bety fleire variantar. Dei er lagde på den vanlegaste varianten fordi koplinga vel det lengste aliaset. Når kvitteringslinja seier meir, vinn derfor eit meir presist alias.

- `MELK` → lettmjølk. Lettmjølk er den mest kjøpte. Heilmjølk, skummamjølk, ekstra lett og laktosefri har eigne, lengre alias.
- `OST` → kvitost (gulost/norvegia-typen). Revet ost, brunost, smøreost, fetaost og liknande har eigne alias som anten er lengre eller er eitt samanskrive ord.
- `SKINKE` → kokt skinke. Spekeskinke har eigne alias (`SPEKESKINKE`, `SERRANO`, `PARMASKINKE` og fleire).
- `BRØD`/`BROD` → grovbrød. Kneipp, loff, rugbrød og andre har eigne alias.
- `JUICE` → appelsinjuice. Eplejuice har `EPLE JUICE`/`EPLEJUICE`.
- `CHIPS` → potetgull. Tortillachips har `TORTILLA CHIPS`/`TORTILLACHIPS`.
- `PIZZA` → frossenpizza. Pizzabotn og pizzasaus har lengre alias (`PIZZA BUNN`, `PIZZA SAUS`).
- `LAKS` → fersk laksefilet. Røykt laks har `RØKT LAKS` og liknande.
- `SJOKOLADE` → mjølkesjokolade. Mørk sjokolade og bakesjokolade har eigne alias.
- `IS` → iskrem (boks). Pinneis har eigne alias. Aliaset er kort, men står berre åleine som eige ord.
- `TE`, `RIS`, `SALT`, `DIP`, `SEI` og `VANN` er korte ord som berre slår til når dei står som eigne ord.
- Somme produktnamn som fungerer som generiske nemningar, er tekne med som alias, men aldri i `namn`. Det gjeld `KESAM`, `NORVEGIA`, `JARLSBERG`, `GRANDIOSA`, `NUGATTI`, `NUTELLA`, `PEPSI MAX`, `COCA COLA`, `SOLO`, `FANTA`, `FARRIS`, `ZALO`, `FINISH`, `PARACET`, `IBUX`, `MR LEE`, `O'BOY`, `NESCAFE`, `RED BULL` og `MONSTER`. Kvar av dei peikar berre på éin type vare.
- Kjedenamnet «KIWI» er med vilje ikkje brukt som alias åleine. Kiwifrukt blir kopla via `KIWIFRUKT`, `KIWI GRØNN`, `KIWI GULL` og `KIWI FRUKT`.
- `VANILJE` og `SJOKO` er tekne bort som alias fordi dei ofte står som smaksord på andre varer (til dømes is og yoghurt).

## Avgrensingar

- Ulike smakar og fettinnhald er slått saman når bruken er den same: yoghurt, smøreost, rømme og lettrømme, kjøttdeig av ulike dyr (unnateke kylling), pasta-typar og ris-typar.
- Fisk og bær er ikkje delte i ferske og frosne, med unntak av «Frosne bær» og nokre ferdigrettar.
- Eininga er vald ut frå korleis folk tenkjer om varene, ikkje ut frå korleis dei blir selde. Bananar, eple og paprika er derfor `stk`, sjølv om kvitteringa ofte viser vekt i kg.
- `pakning` er ein typisk storleik og kan avvike frå den faktiske pakninga.
- Kvitteringar kuttar ofte tekst vilkårleg, til dømes «KYLL.BRYSTFIL». Slike avkortingar blir berre kopla viss dei går gjennom eit anna alias. Det gjeld særleg avkortingar med punktum: om dei blir kopla, avheng av korleis koplingskoden deler opp i ord.
- Når to alias er like lange, avgjer koplingskoden kva som vinn. Eit døme er «BRØD LOFF», der både `BRØD` og `LOFF` har fire teikn.
- Tobakk (snus, sigarettar), alkohol over 4,7 %, pant, posar, rabattar og betaling er ikkje med. Søppelposar og fryseposar er med som husholdningsvarer, men ikkje bereposar.
- Katalogen er meint for éin vaksen person. Babyvarer er ikkje med, og dyremat er berre med som to generelle varer (kattemat og hundemat).


## Einingsregel (2026-12-15)

Lagt til etter retrospektiven (B2/T2) og godkjend av Magnus. Varer som blir selde etter vekt eller har vekt på pakken, har **kg** som basiseining. `pakning` er typisk vekt per stykk eller pakke. Det gjeld brød, snacks i pose, tørrvarer og krydder i pakke, kaviar og frukt i laus vekt. Varer som blir talde, held fram med stk eller pakke: bollar, rundstykke, tortilla, lomper, bar, tacoskjel, sitron, avokado og liknande. 50 varer er endra. Regelen er utforma ut frå korleis varene blir selde, ikkje ut frå testsettet. Han blei vurdert på kontrollsettet (kvittering 11–20) i `testresultat/maling-kvitteringar.md`.

Forbruk: Eit tal utan eining på ei kg-vare (t.d. «åt 1 banan») blir tolka som talet på stykk × `pakning`, og går alltid til stadfesting.
