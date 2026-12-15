# Brukar 07

E-post: `testbrukar07-a80d516c@minmat.test`. Tid: 9.1 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar07-a80d516c@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 4 oppretta frå testdata/kvitteringar/07/bilde.jpg (78240 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 1 usikre linjer retta til fasit, 0 forkasta, 7 klare linjer uendra
- **AVVIK** (HTTP –) 2 av appen sine forslag (ikkje usikre) avvik frå fasit: «MILLS KAVIAR 185G»: app kaviar 1, fasit kaviar 0.185; «COCA-COLA 0,5L»: app cola 1,5, fasit brus 1.5
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['8 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 8 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Kaviar: lager 1000 vs fasit 185; Brus: lager None vs fasit 1500; Cola er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Havregryn: beholdning 1 kg, grense 0,999. Ikkje lita enno.

## Forbruk: AVVIK
- **OK** (HTTP 303) «brukte 1 g havregryn» → forstått: Havregryn: 1 → 0,999 kg; Havregryn er lita: 0,999 kg att. Varsel er sendt.
- **AVVIK** (HTTP 303) «brukte 2 kg syltetøy» → forstått: Syltetøy: 0,4 → 0 kg; Du hadde berre 0,4 kg syltetøy. Syltetøy er sett til 0.; Syltetøy er lita: 0 kg att. Varsel er sendt. (venta «stadfesting», fekk «forstått»)
- **OK** (HTTP 200) «tok litt havregryn» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 156: Havregryn: 0,999 → 0,899 kg; Havregryn er lita: 0,899 kg att.
- **OK** (HTTP 303) «kokte 3 syltetøy» → forstått: Syltetøy var alt 0 kg. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Havregryn er lita» (av 2 i innboksen). Andre: ['MinMat: Syltetøy er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/106 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /kvittering/14 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /innboks/7 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /vare/46 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /kvittering/12 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /innboks/10 (brukar 06): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 g havregryn» | støtta | forstått | Havregryn: 1 → 0,999 kg; Havregryn er lita: 0,999 kg att. Varsel er sendt. |
| 20 | «brukte 2 kg syltetøy» | støtta | forstått | Syltetøy: 0,4 → 0 kg; Du hadde berre 0,4 kg syltetøy. Syltetøy er sett til 0.; Syltetøy er lita: 0 kg att. Varsel er sendt. |
| 21 | «tok litt havregryn» | utanfor | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 156: Havregryn: 0,999 → 0,899 kg; Havregryn er lita: 0,899 kg att. |
| 22 | «kokte 3 syltetøy» | utanfor | forstått | Syltetøy var alt 0 kg. Ingenting er endra. |
