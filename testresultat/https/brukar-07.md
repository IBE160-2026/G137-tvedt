# Brukar 07

E-post: `testbrukar07-0d35e0d0@minmat.test`. Tid: 9.0 s.

| Steg | Resultat |
|---|---|
| Registrering | OK |
| Opplasting | OK |
| Godkjenning | AVVIK |
| Lagerkontroll | AVVIK |
| Grense | OK |
| Forbruk | AVVIK |
| Innboks (F4) | OK |
| Andre sine ID-ar (F8) | OK |
| Utlogging | OK |

## Registrering: OK
- **OK** (HTTP 303 → 200) Konto testbrukar07-0d35e0d0@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 41 oppretta frå testdata/kvitteringar/07/bilde.jpg (78240 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 1 usikre linjer retta til fasit, 0 forkasta, 7 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «COCA-COLA 0,5L»: app cola 1,5, fasit brus 1.5
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['8 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 8 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Brus: lager None vs fasit 1500; Cola er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Potet: beholdning 1,5 kg, grense 1,499. Ikkje lita enno.

## Forbruk: AVVIK
- **OK** (HTTP 303) «brukte 1 g potet» → forstått: Potet: 1,5 → 1,499 kg; Potet er lita: 1,499 kg att. Varsel er sendt.
- **AVVIK** (HTTP 303) «brukte 2 kg syltetøy» → forstått: Syltetøy: 0,4 → 0 kg; Du hadde berre 0,4 kg syltetøy. Syltetøy er sett til 0.; Syltetøy er lita: 0 kg att. Varsel er sendt. (venta «stadfesting», fekk «forstått»)
- **OK** (HTTP 200) «tok litt gulrot» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 308: Gulrot: 0,75 → 0,65 kg
- **OK** (HTTP 200) «kokte 3 syltetøy» → stadfesting: Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 310: Syltetøy var alt 0 kg. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Potet er lita» (av 2 i innboksen). Andre: ['MinMat: Syltetøy er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/269 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /kvittering/40 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /innboks/37 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /vare/281 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /kvittering/43 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /innboks/34 (brukar 06): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 g potet» | støtta | forstått | Potet: 1,5 → 1,499 kg; Potet er lita: 1,499 kg att. Varsel er sendt. |
| 20 | «brukte 2 kg syltetøy» | støtta | forstått | Syltetøy: 0,4 → 0 kg; Du hadde berre 0,4 kg syltetøy. Syltetøy er sett til 0.; Syltetøy er lita: 0 kg att. Varsel er sendt. |
| 21 | «tok litt gulrot» | utanfor | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 308: Gulrot: 0,75 → 0,65 kg |
| 22 | «kokte 3 syltetøy» | utanfor | stadfesting | Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 310: Syltetøy var alt 0 kg. Ingentin… |
