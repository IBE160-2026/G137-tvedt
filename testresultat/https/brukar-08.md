# Brukar 08

E-post: `testbrukar08-42b9e477@minmat.test`. Tid: 9.0 s.

| Steg | Resultat |
|---|---|
| Registrering | OK |
| Opplasting | OK |
| Godkjenning | AVVIK |
| Lagerkontroll | AVVIK |
| Grense | OK |
| Forbruk | OK |
| Innboks (F4) | OK |
| Andre sine ID-ar (F8) | OK |
| Utlogging | OK |

## Registrering: OK
- **OK** (HTTP 303 → 200) Konto testbrukar08-42b9e477@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 40 oppretta frå testdata/kvitteringar/08/bilde.jpg (100230 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 0 usikre linjer retta til fasit, 0 forkasta, 10 klare linjer uendra
- **AVVIK** (HTTP –) 4 av appen sine forslag (ikkje usikre) avvik frå fasit: «BIG ONE PEPPERONI 565G»: app pepperoni 1,13, fasit frossenpizza 2; «HUSMOR LOMPER 10STK»: app lomper 1, fasit lomper 10; «PEPSI MAX 1,5L»: app cola 3, fasit brus 3; «PEPSI MAX 1,5L» forkasta av appen, fasit: brus
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['10 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 10 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Frossenpizza: lager None vs fasit 2000; Lomper: lager 1000 vs fasit 10000; Brus: lager None vs fasit 1500; Cola er i lageret men ikkje i fasit; Pepperoni er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Cola: beholdning 3 l, grense 2,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 dl cola» → forstått: Cola: 3 → 2,9 l; Cola er lita: 2,9 l att. Varsel er sendt.
- **OK** (HTTP 200) «ferdig med brødet» → stadfesting: Fann ikkje «brødet» i lageret. Vel rett vare. (ingen vare å stadfeste mot)
- **OK** (HTTP 200) «brukt 2 sennep» → stadfesting: Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 267: Sennep: 0,49 → 0 kg; Du hadde berre 0,49 kg sennep. Sennep er sett til 0.; Sennep er lita: 0 kg att. Varsel er sendt.
- **OK** (HTTP 200) «bakte 2 sennep» → stadfesting: Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 267: Sennep var alt 0 kg. Ingenting er endra.
- **OK** (HTTP 200) «laga 3 sennep» → stadfesting: Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 267: Sennep var alt 0 kg. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Cola er lita» (av 2 i innboksen). Andre: ['MinMat: Sennep er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/241 (brukar 09): venta 404.
- **OK** (HTTP 404) GET /kvittering/33 (brukar 09): venta 404.
- **OK** (HTTP 404) GET /innboks/21 (brukar 09): venta 404.
- **OK** (HTTP 404) GET /vare/312 (brukar 07): venta 404.
- **OK** (HTTP 404) GET /kvittering/41 (brukar 07): venta 404.
- **OK** (HTTP 404) GET /innboks/33 (brukar 07): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 dl cola» | støtta | forstått | Cola: 3 → 2,9 l; Cola er lita: 2,9 l att. Varsel er sendt. |
| 23 | «ferdig med brødet» | utanfor | stadfesting | Fann ikkje «brødet» i lageret. Vel rett vare. (ingen vare å stadfeste mot) |
| 24 | «brukt 2 sennep» | utanfor | stadfesting | Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 267: Sennep: 0,49 → 0 kg; Du hadde b… |
| 25 | «bakte 2 sennep» | utanfor | stadfesting | Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 267: Sennep var alt 0 kg. Ingenting … |
| 26 | «laga 3 sennep» | utanfor | stadfesting | Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 267: Sennep var alt 0 kg. Ingenting … |
