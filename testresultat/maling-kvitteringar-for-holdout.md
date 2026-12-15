# Måling av kvitteringstolkinga (story 6.1, SM-2)

Køyrd 2026-12-15 kl. 02:35 med `python -m scripts.mal_kvitteringar`. Mål: 85 %.

| Katalog | Rette linjer | Del | Strengt: rette utan stadfesting | Sekundært: rett vare uansett mengd/eining |
| --- | --- | --- | --- | --- |
| Utan tillegg (katalog-agenten, `600f907`) | 224 av 289 | **77.5%** | 210 av 289 (72.7%) | 251 av 289 (86.9%) |
| Med tillegg (gjeldande katalog) | 227 av 289 | **78.5%** | 213 av 289 (73.7%) | 254 av 289 (87.9%) |

### Utviklingssett og kontrollsett (hold-out)

Forbetringar av koplinga etter 2026-12-15 kl. 02:30 er utvikla berre mot utviklingssettet (kvittering 01–10). Kontrollsettet (11–20) er ikkje studert, og viser om forbetringane generaliserer.

| Katalog | Utviklingssett 01–10 | Kontrollsett 11–20 |
| --- | --- | --- |
| Utan tillegg (katalog-agenten, `600f907`) | 120 av 148 (81.1%) | 104 av 141 (73.8%) |
| Med tillegg (gjeldande katalog) | 120 av 148 (81.1%) | 107 av 141 (75.9%) |

## Slik blir det målt

- Same koplingsfunksjon som appen (`minmat.domene.kopling.kople_linje`, AD-7), med berre felles alias (ingen lærte alias).
- Testsettet er 20 **syntetiske** kvitteringar (sjå `testdata/kvitteringar/NN/kjelde.txt`). Målinga gjeld tolkinga av teksten, ikkje lesing av bilete.
- Ei linje er rett når katalogvare, mengd og eining er like fasiten, eller når både fasit og kopling seier forkast.
- Linjer som er rette men merkte «usikker», tel som rette i hovudtalet: forslaget er rett, og brukaren må berre stadfeste. Det strenge talet tel berre linjer som er rette *og* går rett inn utan stadfesting (kodegjennomgang K8).
- **Sekundært tal:** del linjer med rett vare (eller rett forkasting) uansett mengd og eining. Mykje av gapet mellom dei to tala kjem av at fasiten og katalogen er laga av to uavhengige agentar som valde ulik eining (t.d. brød i kg mot stk). Det primære talet er framleis det strenge.
- **Rettingar etter første måling:** Første køyring gav 65,1 % / 66,1 % (`maling-kvitteringar-for-retting.md`). Deretter blei generelle feil i koplinga retta: betalings- og kampanjeord, emballasje på kjende varer, fleirpakning (2X150G) og NPK for varer i stk. Ingen produktalias frå testsettet er lagde til.
- **Returlinjer:** Fasiten reknar returar som negativ mengd av vara. Appen føreslår å forkaste dei (regel B7). Dei tel som feil.
- **Katalogtillegg:** Asparges, kardemomme og marsipan blei lagde til *etter* innsyn i testsettet (commit `c8a790e`). Det bryt motmålet SM-C1, og derfor står begge tala.

## Utan tillegg (katalog-agenten, `600f907`): per kvittering

| Kvittering | Rette |
| --- | --- |
| 01 | 10 av 15 |
| 02 | 15 av 17 |
| 03 | 15 av 17 |
| 04 | 13 av 16 |
| 05 | 13 av 16 |
| 06 | 8 av 10 |
| 07 | 12 av 14 |
| 08 | 13 av 17 |
| 09 | 12 av 13 |
| 10 | 9 av 13 |
| 11 | 14 av 20 |
| 12 | 10 av 13 |
| 13 | 6 av 9 |
| 14 | 14 av 15 |
| 15 | 12 av 19 |
| 16 | 11 av 15 |
| 17 | 7 av 10 |
| 18 | 8 av 12 |
| 19 | 10 av 13 |
| 20 | 12 av 15 |

### Feil (65)

| Kvittering | Linje | Venta | Fått |
| --- | --- | --- | --- |
| 01 | `BANANER 0,812 KG` | banan 812 kg | banan 1000 stk |
| 01 | `2 x GRANDIOSA ORIGINAL 575G` | frossenpizza 2000 pakke | frossenpizza 2000 stk |
| 01 | `TORO TACOKRYDDER 40G` | tacokrydder 40 kg | tacokrydder 1000 pakke |
| 01 | `OLD EL PASO TORTILLA 8STK` | tortilla 8000 stk | tortilla 1000 pakke |
| 01 | `2 x COCA-COLA 1,5L` | brus 3000 l | cola 3000 l |
| 02 | `BAKERS GROVT BRØD 750G` | grovbrod 750 kg | grovbrod 1000 stk |
| 02 | `3 x TINE YOGH JORDB 125G` | yoghurt 375 kg | None None None |
| 03 | `4 x PEPSI MAX 0,5L` | brus 2000 l | cola 2000 l |
| 03 | `-1 x COOP LETTMELK 1L` | lettmjolk -1000 l | forkast |
| 04 | `STEINOVNSBAKT GROVT 750G` | grovbrod 750 kg | None None None |
| 04 | `MENY GRESK YOGHURT 500G` | yoghurt 500 kg | gresk-yoghurt 500 kg |
| 04 | `KVIKK LUNSJ 3-PK` | sjokolade 1000 pakke | None None None |
| 05 | `FINDUS WOKGRØNNS 600G` | wokgronsaker 600 kg | None None None |
| 05 | `EPLER RØDE 1KG` | eple 1000 kg | eple 1000 stk |
| 05 | `MAARUD POTETGULL 250G` | potetgull 250 kg | potetgull 1000 pakke |
| 06 | `KNEIPPBRØD 750G` | kneippbrod 750 kg | kneippbrod 1000 stk |
| 06 | `TINE GUDBR.DALSOST 500G` | brunost 500 kg | None None None |
| 07 | `MILLS KAVIAR 185G` | kaviar 185 kg | kaviar 1000 pakke |
| 07 | `3 x COCA-COLA 0,5L` | brus 1500 l | cola 1500 l |
| 08 | `2 x BIG ONE PEPPERONI 565G` | frossenpizza 2000 pakke | pepperoni 1130 kg |
| 08 | `HUSMOR LOMPER 10STK` | lomper 10000 stk | lomper 1000 pakke |
| 08 | `2 x PEPSI MAX 1,5L` | brus 3000 l | cola 3000 l |
| 08 | `-1 x PEPSI MAX 1,5L` | brus -1500 l | forkast |
| 09 | `BANANER 1,104 KG` | banan 1104 kg | banan 1000 stk |
| 10 | `COOP GROVT BRØD 750G` | grovbrod 750 kg | grovbrod 1000 stk |
| 10 | `COCKTAILTOMAT 250G` | tomat 250 kg | None None None |
| 10 | `WASA SPORT KNEKKEBRØD 550G` | knekkebrod 550 kg | knekkebrod 1000 pakke |
| 10 | `SÆTRE GOD MORGEN 210G` | kjeks 1000 pakke | None None None |
| 11 | `BAKEPOTETER 1KG` | potet 1000 kg | None None None |
| 11 | `ASPARGES GRØNN 250G` | asparges 250 kg | None None None |
| 11 | `CHERRYTOMATER 250G` | tomat 250 kg | cherrytomat 250 kg |
| 11 | `2 x FARRIS SITRON 1,5L` | mineralvatn 3000 l | sitron 2000 stk |
| 11 | `OLW SOUR CREAM 275G` | potetgull 275 kg | None None None |
| 11 | `FREIA MELKESJ. 200G` | sjokolade 200 kg | None None None |
| 12 | `SYNNØVE REVET PIZZA 300G` | revet-ost 300 kg | frossenpizza 1000 stk |
| 12 | `BAKEHUSET KNEIPP 750G` | kneippbrod 750 kg | kneippbrod 1000 stk |
| 12 | `EPLER GRØNNE 0,758 KG` | eple 758 kg | eple 1000 stk |
| 13 | `BAKEHUSET HJEMMEBAKST 750G` | grovbrod 750 kg | None None None |
| 13 | `BANANER 0,944 KG` | banan 944 kg | banan 1000 stk |
| 13 | `COCA-COLA ZERO 1,5L` | brus 1500 l | cola 1500 l |
| 14 | `REMA KNEKKEBRØD GROVT 520G` | knekkebrod 520 kg | knekkebrod 1000 pakke |
| 15 | `X-TRA LOFF 750G` | loff 750 kg | loff 1000 stk |
| 15 | `TINE YOGHURT NAT. 1KG` | yoghurt 1000 kg | yoghurt 1000 stk |
| 15 | `BANANER 0,672 KG` | banan 672 kg | banan 1000 stk |
| 15 | `SØRLANDSCHIPS SALT 300G` | potetgull 300 kg | salt 300 kg |
| 15 | `2 x DR.OETKER RISTORANTE 330G` | frossenpizza 2000 pakke | None None None |
| 15 | `LAMBI DORULL 8 RULL` | toalettpapir 1000 pakke | None None None |
| 15 | `PEPSI MAX 1,5L` | brus 1500 l | cola 1500 l |
| 16 | `OLD EL PASO TORTILLA 8PK` | tortilla 8000 stk | tortilla 1000 pakke |
| 16 | `TINE RØMME 18% 3DL` | romme 300 l | romme 300 kg |
| 16 | `TINE REVET NORVEGIA 400G` | revet-ost 400 kg | kvitost 400 kg |
| 16 | `DORITOS NACHO 185G` | tortillachips 185 kg | None None None |
| 17 | `2 x SKOLEBOLLE` | boller 2000 stk | boller 12000 stk |
| 17 | `BANANER 0,488 KG` | banan 488 kg | banan 1000 stk |
| 17 | `FREIA KVIKK LUNSJ 47G` | sjokolade 47 kg | None None None |
| 18 | `PIZZA GRANDIOSA PEPPERONI` | frossenpizza 1000 pakke | pepperoni 100 kg |
| 18 | `BAKEHUSET MÅLTIDSBRØD 750G` | grovbrod 750 kg | None None None |
| 18 | `TINE PRIM 500G` | prim 500 kg | prim 1000 pakke |
| 18 | `TILBUD 4 FOR 70` | forkast | None None None |
| 19 | `3 x IDUN TØRRGJÆR 12G` | gjaer 36 kg | gjaer 3000 pakke |
| 19 | `HINDU KARDEMOMME MALT 50G` | kardemomme 50 kg | None None None |
| 19 | `NIDAR MARSIPAN 200G` | marsipan 200 kg | None None None |
| 20 | `APPELSINER 1,236 KG` | appelsin 1236 kg | appelsin 1000 stk |
| 20 | `KIWI 4STK` | kiwifrukt 4000 stk | None None None |
| 20 | `OMO FLYTENDE 1,5L` | klesvask 1500 l | None None None |

## Med tillegg (gjeldande katalog): per kvittering

| Kvittering | Rette |
| --- | --- |
| 01 | 10 av 15 |
| 02 | 15 av 17 |
| 03 | 15 av 17 |
| 04 | 13 av 16 |
| 05 | 13 av 16 |
| 06 | 8 av 10 |
| 07 | 12 av 14 |
| 08 | 13 av 17 |
| 09 | 12 av 13 |
| 10 | 9 av 13 |
| 11 | 15 av 20 |
| 12 | 10 av 13 |
| 13 | 6 av 9 |
| 14 | 14 av 15 |
| 15 | 12 av 19 |
| 16 | 11 av 15 |
| 17 | 7 av 10 |
| 18 | 8 av 12 |
| 19 | 12 av 13 |
| 20 | 12 av 15 |

### Feil (62)

| Kvittering | Linje | Venta | Fått |
| --- | --- | --- | --- |
| 01 | `BANANER 0,812 KG` | banan 812 kg | banan 1000 stk |
| 01 | `2 x GRANDIOSA ORIGINAL 575G` | frossenpizza 2000 pakke | frossenpizza 2000 stk |
| 01 | `TORO TACOKRYDDER 40G` | tacokrydder 40 kg | tacokrydder 1000 pakke |
| 01 | `OLD EL PASO TORTILLA 8STK` | tortilla 8000 stk | tortilla 1000 pakke |
| 01 | `2 x COCA-COLA 1,5L` | brus 3000 l | cola 3000 l |
| 02 | `BAKERS GROVT BRØD 750G` | grovbrod 750 kg | grovbrod 1000 stk |
| 02 | `3 x TINE YOGH JORDB 125G` | yoghurt 375 kg | None None None |
| 03 | `4 x PEPSI MAX 0,5L` | brus 2000 l | cola 2000 l |
| 03 | `-1 x COOP LETTMELK 1L` | lettmjolk -1000 l | forkast |
| 04 | `STEINOVNSBAKT GROVT 750G` | grovbrod 750 kg | None None None |
| 04 | `MENY GRESK YOGHURT 500G` | yoghurt 500 kg | gresk-yoghurt 500 kg |
| 04 | `KVIKK LUNSJ 3-PK` | sjokolade 1000 pakke | None None None |
| 05 | `FINDUS WOKGRØNNS 600G` | wokgronsaker 600 kg | None None None |
| 05 | `EPLER RØDE 1KG` | eple 1000 kg | eple 1000 stk |
| 05 | `MAARUD POTETGULL 250G` | potetgull 250 kg | potetgull 1000 pakke |
| 06 | `KNEIPPBRØD 750G` | kneippbrod 750 kg | kneippbrod 1000 stk |
| 06 | `TINE GUDBR.DALSOST 500G` | brunost 500 kg | None None None |
| 07 | `MILLS KAVIAR 185G` | kaviar 185 kg | kaviar 1000 pakke |
| 07 | `3 x COCA-COLA 0,5L` | brus 1500 l | cola 1500 l |
| 08 | `2 x BIG ONE PEPPERONI 565G` | frossenpizza 2000 pakke | pepperoni 1130 kg |
| 08 | `HUSMOR LOMPER 10STK` | lomper 10000 stk | lomper 1000 pakke |
| 08 | `2 x PEPSI MAX 1,5L` | brus 3000 l | cola 3000 l |
| 08 | `-1 x PEPSI MAX 1,5L` | brus -1500 l | forkast |
| 09 | `BANANER 1,104 KG` | banan 1104 kg | banan 1000 stk |
| 10 | `COOP GROVT BRØD 750G` | grovbrod 750 kg | grovbrod 1000 stk |
| 10 | `COCKTAILTOMAT 250G` | tomat 250 kg | None None None |
| 10 | `WASA SPORT KNEKKEBRØD 550G` | knekkebrod 550 kg | knekkebrod 1000 pakke |
| 10 | `SÆTRE GOD MORGEN 210G` | kjeks 1000 pakke | None None None |
| 11 | `BAKEPOTETER 1KG` | potet 1000 kg | None None None |
| 11 | `CHERRYTOMATER 250G` | tomat 250 kg | cherrytomat 250 kg |
| 11 | `2 x FARRIS SITRON 1,5L` | mineralvatn 3000 l | sitron 2000 stk |
| 11 | `OLW SOUR CREAM 275G` | potetgull 275 kg | None None None |
| 11 | `FREIA MELKESJ. 200G` | sjokolade 200 kg | None None None |
| 12 | `SYNNØVE REVET PIZZA 300G` | revet-ost 300 kg | frossenpizza 1000 stk |
| 12 | `BAKEHUSET KNEIPP 750G` | kneippbrod 750 kg | kneippbrod 1000 stk |
| 12 | `EPLER GRØNNE 0,758 KG` | eple 758 kg | eple 1000 stk |
| 13 | `BAKEHUSET HJEMMEBAKST 750G` | grovbrod 750 kg | None None None |
| 13 | `BANANER 0,944 KG` | banan 944 kg | banan 1000 stk |
| 13 | `COCA-COLA ZERO 1,5L` | brus 1500 l | cola 1500 l |
| 14 | `REMA KNEKKEBRØD GROVT 520G` | knekkebrod 520 kg | knekkebrod 1000 pakke |
| 15 | `X-TRA LOFF 750G` | loff 750 kg | loff 1000 stk |
| 15 | `TINE YOGHURT NAT. 1KG` | yoghurt 1000 kg | yoghurt 1000 stk |
| 15 | `BANANER 0,672 KG` | banan 672 kg | banan 1000 stk |
| 15 | `SØRLANDSCHIPS SALT 300G` | potetgull 300 kg | salt 300 kg |
| 15 | `2 x DR.OETKER RISTORANTE 330G` | frossenpizza 2000 pakke | None None None |
| 15 | `LAMBI DORULL 8 RULL` | toalettpapir 1000 pakke | None None None |
| 15 | `PEPSI MAX 1,5L` | brus 1500 l | cola 1500 l |
| 16 | `OLD EL PASO TORTILLA 8PK` | tortilla 8000 stk | tortilla 1000 pakke |
| 16 | `TINE RØMME 18% 3DL` | romme 300 l | romme 300 kg |
| 16 | `TINE REVET NORVEGIA 400G` | revet-ost 400 kg | kvitost 400 kg |
| 16 | `DORITOS NACHO 185G` | tortillachips 185 kg | None None None |
| 17 | `2 x SKOLEBOLLE` | boller 2000 stk | boller 12000 stk |
| 17 | `BANANER 0,488 KG` | banan 488 kg | banan 1000 stk |
| 17 | `FREIA KVIKK LUNSJ 47G` | sjokolade 47 kg | None None None |
| 18 | `PIZZA GRANDIOSA PEPPERONI` | frossenpizza 1000 pakke | pepperoni 100 kg |
| 18 | `BAKEHUSET MÅLTIDSBRØD 750G` | grovbrod 750 kg | None None None |
| 18 | `TINE PRIM 500G` | prim 500 kg | prim 1000 pakke |
| 18 | `TILBUD 4 FOR 70` | forkast | None None None |
| 19 | `3 x IDUN TØRRGJÆR 12G` | gjaer 36 kg | gjaer 3000 pakke |
| 20 | `APPELSINER 1,236 KG` | appelsin 1236 kg | appelsin 1000 stk |
| 20 | `KIWI 4STK` | kiwifrukt 4000 stk | None None None |
| 20 | `OMO FLYTENDE 1,5L` | klesvask 1500 l | None None None |
