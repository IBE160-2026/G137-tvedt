# Kopling frå fasit-namn til katalog-id

Testdata-agenten skreiv fasiten med generiske varenamn *utan* å sjå katalogen. Katalog-agenten laga katalogen *utan* å sjå testdata. Kolonnen `id` i `fasit.csv` koplar dei to. Han blei laga 2026-12-15 av Claude, med godkjenning frå Magnus.

- Når fasit-namnet er identisk med eit katalognamn, er `id` sett automatisk.
- Når det ikkje er identisk, viser tabellen kva namnet er kopla til, og kva kvitteringstekstar det gjeld. Koplinga endrar berre *namnet* på rett svar, ikkje *kva* som er rett svar.
- **Asparges, kardemomme og marsipan** fanst ikkje i katalogen. Dei blei lagde til i ein eigen commit etter innsyn i testsettet, etter avgjerd frå Magnus. Dette bryt motmålet SM-C1. Story 6.1 måler derfor både med og utan desse tillegga.

| Fasit-namn | Katalog-id | Kvitteringstekstar |
| --- | --- | --- |
| Appelsinjus | `appelsinjuice` | REMA APPELSINJUICE 1L |
| Asparges | `asparges` | ASPARGES GRØNN 250G |
| Baguette | `baguett` | BAGUETTE STEINOVN |
| Brie | `kvitmuggost` | PRESIDENT BRIE 200G |
| Brød | `grovbrod` | BAKEHUSET HJEMMEBAKST 750G; BAKEHUSET MÅLTIDSBRØD 750G; BAKERS GROVT BRØD 750G; COOP GROVT BRØD 750G; STEINOVNSBAKT GROVT 750G |
| Brød | `kneippbrod` | BAKEHUSET KNEIPP 750G; KNEIPPBRØD 750G |
| Brød | `loff` | X-TRA LOFF 750G |
| Entrecôte | `storfebiff` | ENTRECOTE 0,412 KG |
| Erter | `frosne-erter` | REMA ERTER 450G |
| Hermetiske tomatar | `hakka-tomat` | 2 x MUTTI TOMATER HAKKET 400G; 3 x ELDORADO HAKKEDE TOMATER 400G |
| Isbergsalat | `salat` | ISBERGSALAT |
| Kaffi | `kaffe` | EVERGOOD FILTERMALT 250G; FRIELE FROKOST KAFFE 250G; FRIELE KAFFE 500G |
| Kardemomme | `kardemomme` | HINDU KARDEMOMME MALT 50G |
| Kiwi | `kiwifrukt` | KIWI 4STK |
| Laks | `laksefilet` | LAKSEFILET 0,486 KG; REMA LAKS 2X125G |
| Lompe | `lomper` | HUSMOR LOMPER 10STK |
| Løk | `lok` | GUL LØK 1KG; LØK 1KG |
| Marsipan | `marsipan` | NIDAR MARSIPAN 200G |
| Nachochips | `tortillachips` | DORITOS NACHO 185G |
| Ost | `kvitost` | JARLSBERG SKIVET 150G; NORVEGIA 1KG; NORVEGIA SKIVER 150G; TINE NORVEGIA 500G |
| Ost | `revet-ost` | SYNNØVE REVET PIZZA 300G; TINE REVET NORVEGIA 400G |
| Pizza | `frossenpizza` | 2 x BIG ONE PEPPERONI 565G; 2 x DR.OETKER RISTORANTE 330G; 2 x GRANDIOSA ORIGINAL 575G; PIZZA GRANDIOSA PEPPERONI |
| Pølser | `grillpolser` | GILDE GRILLPØLSER 600G |
| Sjampinjong | `sopp` | SJAMPINJONG 250G |
| Sjokolade | `sjokolade` | FREIA KVIKK LUNSJ 47G; FREIA MELKESJ. 200G; FREIA MELKESJOKOLADE 200G; KVIKK LUNSJ 3-PK |
| Skinke | `kokt-skinke` | GILDE SKINKE KOKT 100G |
| Skulebolle | `boller` | 2 x SKOLEBOLLE |
| Tørkepapir | `torkerull` | REMA TØRKERULL 4PK; SERI TØRKERULL 4RL |
| Vaskemiddel | `klesvask` | OMO FLYTENDE 1,5L |
| Wokgrønsaker | `wokgronsaker` | FINDUS WOKGRØNNS 600G |
