# Måling av kvitteringstolkinga (story 6.1, SM-2)

Køyrd 2026-12-15 kl. 02:45 med `python -m scripts.mal_kvitteringar`. Mål: 85 %.

| Katalog | Rette linjer | Del | Strengt: rette utan stadfesting | Sekundært: rett vare uansett mengd/eining |
| --- | --- | --- | --- | --- |
| Utan dei tre varene lagde til etter innsyn (SM-C1) | 239 av 289 | **82.7%** | 226 av 289 (78.2%) | 251 av 289 (86.9%) |
| Gjeldande katalog | 242 av 289 | **83.7%** | 229 av 289 (79.2%) | 254 av 289 (87.9%) |

### Utviklingssett og kontrollsett (hold-out)

Forbetringar av koplinga etter 2026-12-15 kl. 02:30 er utvikla berre mot utviklingssettet (kvittering 01–10). Kontrollsettet (11–20) er ikkje studert, og viser om forbetringane generaliserer.

| Katalog | Utviklingssett 01–10 | Kontrollsett 11–20 |
| --- | --- | --- |
| Utan dei tre varene lagde til etter innsyn (SM-C1) | 130 av 148 (87.8%) | 109 av 141 (77.3%) |
| Gjeldande katalog | 130 av 148 (87.8%) | 112 av 141 (79.4%) |

## Slik blir det målt

- Same koplingsfunksjon som appen (`minmat.domene.kopling.kople_linje`, AD-7), med berre felles alias (ingen lærte alias).
- Testsettet er 20 **syntetiske** kvitteringar (sjå `testdata/kvitteringar/NN/kjelde.txt`). Målinga gjeld tolkinga av teksten, ikkje lesing av bilete.
- Ei linje er rett når katalogvare, mengd og eining er like fasiten, eller når både fasit og kopling seier forkast.
- Linjer som er rette men merkte «usikker», tel som rette i hovudtalet: forslaget er rett, og brukaren må berre stadfeste. Det strenge talet tel berre linjer som er rette *og* går rett inn utan stadfesting (kodegjennomgang K8).
- **Sekundært tal:** del linjer med rett vare (eller rett forkasting) uansett mengd og eining. Mykje av gapet mellom dei to tala kjem av at fasiten og katalogen er laga av to uavhengige agentar som valde ulik eining (t.d. brød i kg mot stk). Det primære talet er framleis det strenge.
- **Rettingar etter første måling:** Første køyring gav 65,1 % / 66,1 % (`maling-kvitteringar-for-retting.md`). Deretter blei generelle feil i koplinga retta: betalings- og kampanjeord, emballasje på kjende varer, fleirpakning (2X150G) og NPK for varer i stk. Ingen produktalias frå testsettet er lagde til.
- **Returlinjer:** Fasiten reknar returar som negativ mengd av vara. Appen føreslår å forkaste dei (regel B7). Dei tel som feil.
- **Katalogtillegg:** Asparges, kardemomme og marsipan blei lagde til *etter* innsyn i testsettet (commit `c8a790e`). Det bryt motmålet SM-C1, og derfor står begge tala.

## Utan dei tre varene lagde til etter innsyn (SM-C1): per kvittering

| Kvittering | Rette |
| --- | --- |
| 01 | 12 av 15 |
| 02 | 16 av 17 |
| 03 | 15 av 17 |
| 04 | 13 av 16 |
| 05 | 15 av 16 |
| 06 | 9 av 10 |
| 07 | 13 av 14 |
| 08 | 13 av 17 |
| 09 | 13 av 13 |
| 10 | 11 av 13 |
| 11 | 12 av 20 |
| 12 | 12 av 13 |
| 13 | 7 av 9 |
| 14 | 15 av 15 |
| 15 | 14 av 19 |
| 16 | 11 av 15 |
| 17 | 8 av 10 |
| 18 | 7 av 12 |
| 19 | 10 av 13 |
| 20 | 13 av 15 |

### Feil (50)

| Kvittering | Linje | Venta | Fått |
| --- | --- | --- | --- |
| 01 | `2 x GRANDIOSA ORIGINAL 575G` | frossenpizza 2000 pakke | frossenpizza 2000 stk |
| 01 | `OLD EL PASO TORTILLA 8STK` | tortilla 8000 stk | tortilla 1000 pakke |
| 01 | `2 x COCA-COLA 1,5L` | brus 3000 l | cola 3000 l |
| 02 | `3 x TINE YOGH JORDB 125G` | yoghurt 375 kg | None None None |
| 03 | `4 x PEPSI MAX 0,5L` | brus 2000 l | cola 2000 l |
| 03 | `-1 x COOP LETTMELK 1L` | lettmjolk -1000 l | forkast |
| 04 | `STEINOVNSBAKT GROVT 750G` | grovbrod 750 kg | None None None |
| 04 | `MENY GRESK YOGHURT 500G` | yoghurt 500 kg | gresk-yoghurt 500 kg |
| 04 | `KVIKK LUNSJ 3-PK` | sjokolade 1000 pakke | None None None |
| 05 | `FINDUS WOKGRØNNS 600G` | wokgronsaker 600 kg | None None None |
| 06 | `TINE GUDBR.DALSOST 500G` | brunost 500 kg | None None None |
| 07 | `3 x COCA-COLA 0,5L` | brus 1500 l | cola 1500 l |
| 08 | `2 x BIG ONE PEPPERONI 565G` | frossenpizza 2000 pakke | pepperoni 1130 kg |
| 08 | `HUSMOR LOMPER 10STK` | lomper 10000 stk | lomper 1000 pakke |
| 08 | `2 x PEPSI MAX 1,5L` | brus 3000 l | cola 3000 l |
| 08 | `-1 x PEPSI MAX 1,5L` | brus -1500 l | forkast |
| 10 | `COCKTAILTOMAT 250G` | tomat 250 kg | None None None |
| 10 | `SÆTRE GOD MORGEN 210G` | kjeks 1000 pakke | None None None |
| 11 | `BAKEPOTETER 1KG` | potet 1000 kg | None None None |
| 11 | `ASPARGES GRØNN 250G` | asparges 250 kg | None None None |
| 11 | `TORO BEARNAISE 1PK` | bearnaise 1000 pakke | bearnaise 30 kg |
| 11 | `CHERRYTOMATER 250G` | tomat 250 kg | cherrytomat 250 kg |
| 11 | `BAGUETTE STEINOVN` | baguett 1000 stk | baguett 400 kg |
| 11 | `2 x FARRIS SITRON 1,5L` | mineralvatn 3000 l | sitron 2000 stk |
| 11 | `OLW SOUR CREAM 275G` | potetgull 275 kg | None None None |
| 11 | `FREIA MELKESJ. 200G` | sjokolade 200 kg | None None None |
| 12 | `SYNNØVE REVET PIZZA 300G` | revet-ost 300 kg | frossenpizza 1000 stk |
| 13 | `BAKEHUSET HJEMMEBAKST 750G` | grovbrod 750 kg | None None None |
| 13 | `COCA-COLA ZERO 1,5L` | brus 1500 l | cola 1500 l |
| 15 | `TINE YOGHURT NAT. 1KG` | yoghurt 1000 kg | yoghurt 1000 stk |
| 15 | `SØRLANDSCHIPS SALT 300G` | potetgull 300 kg | salt 300 kg |
| 15 | `2 x DR.OETKER RISTORANTE 330G` | frossenpizza 2000 pakke | None None None |
| 15 | `LAMBI DORULL 8 RULL` | toalettpapir 1000 pakke | None None None |
| 15 | `PEPSI MAX 1,5L` | brus 1500 l | cola 1500 l |
| 16 | `OLD EL PASO TORTILLA 8PK` | tortilla 8000 stk | tortilla 1000 pakke |
| 16 | `TINE RØMME 18% 3DL` | romme 300 l | romme 300 kg |
| 16 | `TINE REVET NORVEGIA 400G` | revet-ost 400 kg | kvitost 400 kg |
| 16 | `DORITOS NACHO 185G` | tortillachips 185 kg | None None None |
| 17 | `2 x SKOLEBOLLE` | boller 2000 stk | boller 12000 stk |
| 17 | `FREIA KVIKK LUNSJ 47G` | sjokolade 47 kg | None None None |
| 18 | `PIZZA GRANDIOSA PEPPERONI` | frossenpizza 1000 pakke | pepperoni 100 kg |
| 18 | `BAKEHUSET MÅLTIDSBRØD 750G` | grovbrod 750 kg | None None None |
| 18 | `TINE PRIM 500G` | prim 500 kg | prim 1000 pakke |
| 18 | `EPLER 4PK` | eple 4000 stk | eple 150 kg |
| 18 | `TILBUD 4 FOR 70` | forkast | None None None |
| 19 | `3 x IDUN TØRRGJÆR 12G` | gjaer 36 kg | gjaer 3000 pakke |
| 19 | `HINDU KARDEMOMME MALT 50G` | kardemomme 50 kg | None None None |
| 19 | `NIDAR MARSIPAN 200G` | marsipan 200 kg | None None None |
| 20 | `KIWI 4STK` | kiwifrukt 4000 stk | None None None |
| 20 | `OMO FLYTENDE 1,5L` | klesvask 1500 l | None None None |

## Gjeldande katalog: per kvittering

| Kvittering | Rette |
| --- | --- |
| 01 | 12 av 15 |
| 02 | 16 av 17 |
| 03 | 15 av 17 |
| 04 | 13 av 16 |
| 05 | 15 av 16 |
| 06 | 9 av 10 |
| 07 | 13 av 14 |
| 08 | 13 av 17 |
| 09 | 13 av 13 |
| 10 | 11 av 13 |
| 11 | 13 av 20 |
| 12 | 12 av 13 |
| 13 | 7 av 9 |
| 14 | 15 av 15 |
| 15 | 14 av 19 |
| 16 | 11 av 15 |
| 17 | 8 av 10 |
| 18 | 7 av 12 |
| 19 | 12 av 13 |
| 20 | 13 av 15 |

### Feil (47)

| Kvittering | Linje | Venta | Fått |
| --- | --- | --- | --- |
| 01 | `2 x GRANDIOSA ORIGINAL 575G` | frossenpizza 2000 pakke | frossenpizza 2000 stk |
| 01 | `OLD EL PASO TORTILLA 8STK` | tortilla 8000 stk | tortilla 1000 pakke |
| 01 | `2 x COCA-COLA 1,5L` | brus 3000 l | cola 3000 l |
| 02 | `3 x TINE YOGH JORDB 125G` | yoghurt 375 kg | None None None |
| 03 | `4 x PEPSI MAX 0,5L` | brus 2000 l | cola 2000 l |
| 03 | `-1 x COOP LETTMELK 1L` | lettmjolk -1000 l | forkast |
| 04 | `STEINOVNSBAKT GROVT 750G` | grovbrod 750 kg | None None None |
| 04 | `MENY GRESK YOGHURT 500G` | yoghurt 500 kg | gresk-yoghurt 500 kg |
| 04 | `KVIKK LUNSJ 3-PK` | sjokolade 1000 pakke | None None None |
| 05 | `FINDUS WOKGRØNNS 600G` | wokgronsaker 600 kg | None None None |
| 06 | `TINE GUDBR.DALSOST 500G` | brunost 500 kg | None None None |
| 07 | `3 x COCA-COLA 0,5L` | brus 1500 l | cola 1500 l |
| 08 | `2 x BIG ONE PEPPERONI 565G` | frossenpizza 2000 pakke | pepperoni 1130 kg |
| 08 | `HUSMOR LOMPER 10STK` | lomper 10000 stk | lomper 1000 pakke |
| 08 | `2 x PEPSI MAX 1,5L` | brus 3000 l | cola 3000 l |
| 08 | `-1 x PEPSI MAX 1,5L` | brus -1500 l | forkast |
| 10 | `COCKTAILTOMAT 250G` | tomat 250 kg | None None None |
| 10 | `SÆTRE GOD MORGEN 210G` | kjeks 1000 pakke | None None None |
| 11 | `BAKEPOTETER 1KG` | potet 1000 kg | None None None |
| 11 | `TORO BEARNAISE 1PK` | bearnaise 1000 pakke | bearnaise 30 kg |
| 11 | `CHERRYTOMATER 250G` | tomat 250 kg | cherrytomat 250 kg |
| 11 | `BAGUETTE STEINOVN` | baguett 1000 stk | baguett 400 kg |
| 11 | `2 x FARRIS SITRON 1,5L` | mineralvatn 3000 l | sitron 2000 stk |
| 11 | `OLW SOUR CREAM 275G` | potetgull 275 kg | None None None |
| 11 | `FREIA MELKESJ. 200G` | sjokolade 200 kg | None None None |
| 12 | `SYNNØVE REVET PIZZA 300G` | revet-ost 300 kg | frossenpizza 1000 stk |
| 13 | `BAKEHUSET HJEMMEBAKST 750G` | grovbrod 750 kg | None None None |
| 13 | `COCA-COLA ZERO 1,5L` | brus 1500 l | cola 1500 l |
| 15 | `TINE YOGHURT NAT. 1KG` | yoghurt 1000 kg | yoghurt 1000 stk |
| 15 | `SØRLANDSCHIPS SALT 300G` | potetgull 300 kg | salt 300 kg |
| 15 | `2 x DR.OETKER RISTORANTE 330G` | frossenpizza 2000 pakke | None None None |
| 15 | `LAMBI DORULL 8 RULL` | toalettpapir 1000 pakke | None None None |
| 15 | `PEPSI MAX 1,5L` | brus 1500 l | cola 1500 l |
| 16 | `OLD EL PASO TORTILLA 8PK` | tortilla 8000 stk | tortilla 1000 pakke |
| 16 | `TINE RØMME 18% 3DL` | romme 300 l | romme 300 kg |
| 16 | `TINE REVET NORVEGIA 400G` | revet-ost 400 kg | kvitost 400 kg |
| 16 | `DORITOS NACHO 185G` | tortillachips 185 kg | None None None |
| 17 | `2 x SKOLEBOLLE` | boller 2000 stk | boller 12000 stk |
| 17 | `FREIA KVIKK LUNSJ 47G` | sjokolade 47 kg | None None None |
| 18 | `PIZZA GRANDIOSA PEPPERONI` | frossenpizza 1000 pakke | pepperoni 100 kg |
| 18 | `BAKEHUSET MÅLTIDSBRØD 750G` | grovbrod 750 kg | None None None |
| 18 | `TINE PRIM 500G` | prim 500 kg | prim 1000 pakke |
| 18 | `EPLER 4PK` | eple 4000 stk | eple 150 kg |
| 18 | `TILBUD 4 FOR 70` | forkast | None None None |
| 19 | `3 x IDUN TØRRGJÆR 12G` | gjaer 36 kg | gjaer 3000 pakke |
| 20 | `KIWI 4STK` | kiwifrukt 4000 stk | None None None |
| 20 | `OMO FLYTENDE 1,5L` | klesvask 1500 l | None None None |
