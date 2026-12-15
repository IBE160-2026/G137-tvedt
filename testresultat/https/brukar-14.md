# Brukar 14

E-post: `testbrukar14-c67db8a3@minmat.test`. Tid: 9.0 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar14-c67db8a3@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 30 oppretta frå testdata/kvitteringar/14/bilde.jpg (95129 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 1 usikre linjer retta til fasit, 0 forkasta, 10 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Toalettpapir: beholdning 1 pakke, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 toalettpapir» → forstått: Toalettpapir: 1 → 0 pakke; Toalettpapir er lita: 0 pakke att. Varsel er sendt.
- **OK** (HTTP 200) «åt 1 kyllinglår» → stadfesting: Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 394: Kyllinglår: 1,2 → 0,4 kg
- **OK** (HTTP 303) «drakk opp lettmjølk» → forstått: Lettmjølk: 2 → 0 l; Lettmjølk er lita: 0 l att. Varsel er sendt.
- **OK** (HTTP 303) «fiskebollar er tomt» → forstått: Fiskebollar: 0,4 → 0 kg; Fiskebollar er lita: 0 kg att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 200 g fiskebollar» → forstått: Fiskebollar var alt 0 kg. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Toalettpapir er lita» (av 3 i innboksen). Andre: ['MinMat: Fiskebollar er lita', 'MinMat: Lettmjølk er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/287 (brukar 15): venta 404.
- **OK** (HTTP 404) GET /kvittering/44 (brukar 15): venta 404.
- **OK** (HTTP 404) GET /innboks/31 (brukar 15): venta 404.
- **OK** (HTTP 404) GET /vare/274 (brukar 13): venta 404.
- **OK** (HTTP 404) GET /kvittering/28 (brukar 13): venta 404.
- **OK** (HTTP 404) GET /innboks/23 (brukar 13): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 toalettpapir» | støtta | forstått | Toalettpapir: 1 → 0 pakke; Toalettpapir er lita: 0 pakke att. Varsel er sendt. |
| 2 | «åt 1 kyllinglår» | støtta | stadfesting | Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest. → stadfesta vare 394: Kyllinglår: 1,2 → 0,4 kg |
| 3 | «drakk opp lettmjølk» | støtta | forstått | Lettmjølk: 2 → 0 l; Lettmjølk er lita: 0 l att. Varsel er sendt. |
| 4 | «fiskebollar er tomt» | støtta | forstått | Fiskebollar: 0,4 → 0 kg; Fiskebollar er lita: 0 kg att. Varsel er sendt. |
| 5 | «brukte 200 g fiskebollar» | støtta | forstått | Fiskebollar var alt 0 kg. Ingenting er endra. |
