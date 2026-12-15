# Testbrukarar: samandrag (story 6.3)

Køyrt 2026-12-15 med `.venv/Scripts/python -m scripts.testbrukarar --url http://127.0.0.1:8780 --ut testresultat`. Skriptet startar 20 trådar (éin per brukar, eigen klient og eigne kapslar) som møtest ved barrierar før registrering, opplasting, forbruk og F8. Heile køyringa tok ca. 12 s. Rapport per brukar ligg i `testresultat/brukar-01.md` til `brukar-20.md` (frå siste køyring).

**Konklusjon.** Ingen FEIL: ingen 500, ingen «database is locked», F4 og F8 haldt for alle 20 under samtidig last. Alle AVVIK gjeld at appen sine automatiske forslag på kvitteringslinjer avvik frå fasit (sjå under), og eitt forbruksavvik som viste seg å vere testen sin eigen feil (rydda i skriptet).

## Tabell: 20 brukarar × 9 steg

| Brukar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Tid (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 02 | OK | OK | OK | OK | OK | OK | OK | OK | OK | 12 |
| 03 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 04 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 05 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 06 | OK | OK | OK | OK | OK | OK | OK | OK | OK | 12 |
| 07 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 08 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 09 | OK | OK | OK | OK | OK | OK | OK | OK | OK | 12 |
| 10 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 11 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 12 | OK | OK | OK | OK | OK | OK | OK | OK | OK | 12 |
| 13 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 14 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 15 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 16 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 17 | OK | OK | OK | OK | OK | OK | OK | OK | OK | 12 |
| 18 | OK | OK | AVVIK | AVVIK | OK | OK | OK | OK | OK | 12 |
| 19 | OK | OK | OK | OK | OK | OK | OK | OK | OK | 12 |
| 20 | OK | OK | OK | OK | OK | OK | OK | OK | OK | 12 |

Steg: 1 = Registrering; 2 = Opplasting; 3 = Godkjenning; 4 = Lagerkontroll; 5 = Grense; 6 = Forbruk; 7 = Innboks (F4); 8 = Andre sine ID-ar (F8); 9 = Utlogging


Kolonnane 3 og 4 er AVVIK når appen sine ikkje-usikre forslag (som brukaren ikkje retta) avvik frå fasit. Kontrollen i steg 4 mot summen av *godkjende linjer* var OK for alle 20.

## FEIL og AVVIK

Det fanst ingen FEIL. AVVIK, med steg for å få dei fram att (kjør skriptet, eller: registrer brukar, last opp `testdata/kvitteringar/NN/bilde.jpg`, sjå forslaga som ikkje er merka «usikker», godkjenn, sjå `/lager`):

1. **Mengd blir antal, ikkje pakkestorleik, for visse varer** (brukar 01, 05, 08, 10, 14, 18, 07). Linja får mengd 1 i staden for fasit: `TORO TACOKRYDDER 40G` gav 1 (fasit 0,04 kg), `OLD EL PASO TORTILLA 8STK` gav 1 (fasit 8), `MAARUD POTETGULL 250G` 1 (0,25), `WASA SPORT KNEKKEBRØD 550G` 1 (0,55), `REMA KNEKKEBRØD GROVT 520G` 1 (0,52), `HUSMOR LOMPER 10STK` 1 (10), `MILLS KAVIAR 185G` 1 (0,185), `TINE PRIM 500G` 1 (0,5). Linjene var ikkje merka usikre, så dei går rett til lageret med feil mengd.
2. **Negative linjer (retur) blir forkasta i staden for å trekkje frå** (brukar 03 `-1 x COOP LETTMELK 1L`: lager 3 l mot fasit 2 l; brukar 08 `-1 x PEPSI MAX 1,5L`). Fasit reknar dei som minus.
3. **Gulrot** (`GULROT POSE 750G`, brukar 07) blir forkasta av appen; fasit seier 0,75 kg gulrot.
4. **Annan katalogvare enn fasit** (kopla utan å vere usikker): `COCA-COLA`/`PEPSI MAX`/`COCA-COLA ZERO` blir «Cola» (fasit «Brus»; brukar 01, 03, 07, 08, 13, 15), `GRESK YOGHURT` blir «Gresk yoghurt» (fasit «Yoghurt», brukar 04), `CHERRYTOMATER` blir «Cherrytomat» (fasit «Tomat», brukar 11), `TINE REVET NORVEGIA` blir «Kvitost» (fasit «Revet ost», brukar 16), `BIG ONE PEPPERONI` blir «Pepperoni» med mengd 1,13 (fasit frossenpizza 2, brukar 08), `SØRLANDSCHIPS SALT` blir «Salt» (fasit potetgull, brukar 15). Delar av dette er nok eit spørsmål om fasiten og katalogen er einige (både cola og brus finst), ikkje berre ein appfeil.

Elles gjorde appen det fasit venta: alle usikre linjer blei retta, forkasta linjer (PANT, bærepose, SUM, BANKAXEPT, RABATT) blei borte, godkjenning gav 303 til `/lager`, og `/lager` og `/vare/ID` stemte med summen av godkjende linjer for alle 20.

Mindre merknader:
- Første forsøk på skriptet (første av to køyringar) viste eitt falskt AVVIK for brukar 09 («brukte 1 pakke appelsinjuice» når lageret ikkje har pakkevare). Det er retta i skriptet (formuleringa blir ikkje lenger rekna som «forstått»-krav når vara ikkje har venta eining).
- Appen gir ingen vareval når namnet ikkje finst («ferdig med brødet»). Skjermen viser stadfestingskort med alle varer som kandidatar, så brukaren kan velje sjølv.

## Forbruk: 81 meldingar frå lista på 40 formuleringar

Totalt 81 meldingar: forstått 60, stadfesting 14, ikkje forstått 7
- støtta: forstått 51, stadfesting 7
- utanfor: stadfesting 7, forstått 9, ikkje forstått 7
- Ulike formuleringsmalar brukte: 40 av 40

| Mal | Type | Forstått | Stadfesting | Ikkje forstått | Anna |
|---|---|---|---|---|---|
| 1 «brukte 1 agurk» | støtta | 20 | 0 | 0 | 0 |
| 2 «åt 1 banan» | støtta | 2 | 0 | 0 | 0 |
| 3 «drakk opp lettmjølk» | støtta | 2 | 0 | 0 | 0 |
| 4 «mais er tomt» | støtta | 2 | 0 | 0 | 0 |
| 5 «brukte 200 g kaffe» | støtta | 2 | 0 | 0 | 0 |
| 6 «brukte 3 dl heilmjølk» | støtta | 2 | 0 | 0 | 0 |
| 7 «spiste 2 grovbrød» | støtta | 2 | 0 | 0 | 0 |
| 8 «ferdig med gulrot» | støtta | 2 | 0 | 0 | 0 |
| 9 «eg brukte 1 sitron» | støtta | 2 | 0 | 0 | 0 |
| 10 «brukte to sitron» | støtta | 2 | 0 | 0 | 0 |
| 11 «brukte ein brokkoli» | støtta | 2 | 0 | 0 | 0 |
| 12 «tom for gresk yoghurt» | støtta | 2 | 0 | 0 | 0 |
| 13 «gresk yoghurt er ferdig» | støtta | 2 | 0 | 0 | 0 |
| 14 «mjølkesjokolade er brukt opp» | støtta | 2 | 0 | 0 | 0 |
| 15 «brukte 0,5 l soyasaus» | støtta | 2 | 0 | 0 | 0 |
| 16 «brukte 50 g frosne wokgrønsaker» | støtta | 2 | 0 | 0 | 0 |
| 17 «brukte litt mjølkesjokolade» | støtta | 0 | 2 | 0 | 0 |
| 18 «åt litt servelat» | støtta | 0 | 2 | 0 | 0 |
| 19 «brukte 1 pakke servelat» | støtta | 1 | 1 | 0 | 0 |
| 20 «brukte 2 kg cola» | støtta | 0 | 2 | 0 | 0 |
| 21 «tok litt syltetøy» | utanfor | 0 | 2 | 0 | 0 |
| 22 «kokte 3 cola» | utanfor | 2 | 0 | 0 | 0 |
| 23 «ferdig med brødet» | utanfor | 0 | 2 | 0 | 0 |
| 24 «brukt 2 sennep» | utanfor | 1 | 0 | 0 | 0 |
| 25 «bakte 2 sennep» | utanfor | 1 | 0 | 0 | 0 |
| 26 «laga 3 sennep» | utanfor | 1 | 0 | 0 | 0 |
| 27 «jeg brukte 2 egg» | utanfor | 0 | 0 | 1 | 0 |
| 28 «spiste opp appelsinjuice» | utanfor | 1 | 0 | 0 | 0 |
| 29 «har brukt 2 agurk» | utanfor | 0 | 0 | 1 | 0 |
| 30 «brus tok slutt» | utanfor | 1 | 0 | 0 | 0 |
| 31 «la 2 agurk i gryta» | utanfor | 0 | 0 | 1 | 0 |
| 32 «brukte 2 sitron til middag» | utanfor | 0 | 1 | 0 | 0 |
| 33 «mamma drakk 2 dl mineralvatn» | utanfor | 0 | 0 | 1 | 0 |
| 34 «tok 3 sitron frå kjøleskapet» | utanfor | 0 | 1 | 0 | 0 |
| 35 «eg trengde 200 g mjølkesjokolade» | utanfor | 0 | 0 | 1 | 0 |
| 36 «brukte 1,5 liter lettmjølk» | utanfor | 1 | 0 | 0 | 0 |
| 37 «kasta kjøttdeig» | utanfor | 0 | 0 | 1 | 0 |
| 38 «brukte noko cola» | utanfor | 0 | 1 | 0 | 0 |
| 39 «øydela 2 egg» | utanfor | 0 | 0 | 1 | 0 |
| 40 «drakk 2 glas lettmjølk» | utanfor | 1 | 0 | 0 | 0 |

Merknad: mal 1 er alltid første melding til alle 20 (liten, støtta mengd mot vara som fekk grense, slik at ho blir lita). Mal 2-40 er brukte sekvensielt, så alle 40 er testa minst éin gong. «Forstått» tyder at appen trekte frå lageret utan stadfesting (også «var alt 0»). «Stadfesting» tyder at stadfestingskortet kom, og skriptet stadfesta. Alle 81 gav kontrollert, forventa lagerendring for mål-vara.

Utanfor mønstra: appen støtter meir enn venta (`brukt 2 …`, `bakte`, `laga`, `kokte`, `spiste opp`, `tok slutt`, `brukte 1,5 liter`, `drakk 2 glas` blei forstått). Ikkje forstått (og heilt utan skade, med forklarande feilmelding): bokmålsformene `jeg brukte`, `har brukt`, `la … i gryta`, `mamma drakk`, `eg trengde`, `kasta`, `øydela`. Alle gav eit 400-svar med «Vi forstod ikkje meldinga», ingen 500.

## F4 (éin e-post)

For alle 20 brukarar låg det nøyaktig éin e-post «MinMat: <vare> er lita» for vara som fekk grense, også når vara blei trekt vidare ned (ingen duplikat). Der ei anna vare gjekk til 0 ved forbruk, kom éin e-post per slik vare, ikkje fleire.

## F8 under samtidig last

120 førespurnader til andre brukarar sine ID-ar: HTTP 404: 120. Kvar brukar prøvde `/vare/ID`, `/kvittering/ID` og `/innboks/ID` for to andre brukarar (neste og førre) medan alle 20 køyrde same steg samtidig (barriere). Kontroll: eigne ID-ar gav 200 for alle. Ingen sider lekte.

## Serverlogg

Loggen (`server-testbrukarar.log`) dekkjer to køyringar av skriptet (den første, før eit par rettingar i skriptet, og den siste), dvs. 40 testbrukarar i databasen. Oppsummert: 1330 × 200, 571 × 303, 18 × 400, 240 × 404 (to gongar 120 F8-forsøk), **ingen 5xx, ingen «Traceback», ingen «database is locked»** (S9). Dei 18 × 400 er `POST /forbruk` med «Vi forstod ikkje meldinga» (9 per køyring, forventa).

## Ærleg merknad

Appen køyrer i `AI_MODE=mock`. Mock-KI-en kjenner att bileta på sha256 og leverer linjene frå `ki-svar.json`. Testen prøver dermed flyten (opplasting, kopling, retting, godkjenning, lager, forbruk, varsel, tilgangsstyring og samtidig bruk), **ikkje biletlesinga**, og forbrukstolkinga er regelmotoren i mock-modus, ikkje Gemini. Avvika i kopling gjeld koplingsreglane, ikkje bilete. Skriptet kan køyrast på nytt av sensor (`python -m scripts.testbrukarar --url … --ut testresultat`); det registrerer nye brukarar kvar gong.
