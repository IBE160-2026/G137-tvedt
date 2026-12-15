# Brukar 06

E-post: `testbrukar06-0d3f8991@minmat.test`. Tid: 11.6 s.

| Steg | Resultat |
|---|---|
| Registrering | OK |
| Opplasting | OK |
| Godkjenning | OK |
| Lagerkontroll | OK |
| Grense | OK |
| Forbruk | OK |
| Innboks (F4) | OK |
| Andre sine ID-ar (F8) | OK |
| Utlogging | OK |

## Registrering: OK
- **OK** (HTTP 303 → 200) Konto testbrukar06-0d3f8991@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 40 oppretta frå testdata/kvitteringar/06/bilde.jpg (72315 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 2 usikre linjer retta til fasit, 1 forkasta, 5 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['7 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 7 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Lettmjølk: beholdning 1 l, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 dl lettmjølk» → forstått: Lettmjølk: 1 → 0,9 l; Lettmjølk er lita: 0,9 l att. Varsel er sendt.
- **OK** (HTTP 200) «åt litt servelat» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 279: Servelat: 0,3 → 0,2 kg
- **OK** (HTTP 200) «brukte 1 pakke servelat» → stadfesting: Eininga passar ikkje til vara. Skriv mengda i kg. → stadfesta vare 279: Servelat: 0,2 → 0 kg; Du hadde berre 0,2 kg servelat. Servelat er sett til 0.; Servelat er lita: 0 kg att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Lettmjølk er lita» (av 2 i innboksen). Andre: ['MinMat: Servelat er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/276 (brukar 07): venta 404.
- **OK** (HTTP 404) GET /kvittering/32 (brukar 07): venta 404.
- **OK** (HTTP 404) GET /innboks/58 (brukar 07): venta 404.
- **OK** (HTTP 404) GET /vare/291 (brukar 05): venta 404.
- **OK** (HTTP 404) GET /kvittering/39 (brukar 05): venta 404.
- **OK** (HTTP 404) GET /innboks/54 (brukar 05): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 dl lettmjølk» | støtta | forstått | Lettmjølk: 1 → 0,9 l; Lettmjølk er lita: 0,9 l att. Varsel er sendt. |
| 18 | «åt litt servelat» | støtta | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 279: Servelat: 0,3 → 0,2 kg |
| 19 | «brukte 1 pakke servelat» | støtta | stadfesting | Eininga passar ikkje til vara. Skriv mengda i kg. → stadfesta vare 279: Servelat: 0,2 → 0 kg; Du hadde berre 0,2 kg servelat. Servelat er s… |
