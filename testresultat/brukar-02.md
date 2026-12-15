# Brukar 02

E-post: `testbrukar02-4c70f3c5@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar02-4c70f3c5@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 30 oppretta frå testdata/kvitteringar/02/bilde.jpg (98970 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 3 usikre linjer retta til fasit, 1 forkasta, 10 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['13 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 13 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Heilmjølk: beholdning 1,75 l, grense 1,749. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 dl heilmjølk» → forstått: Heilmjølk: 1,75 → 1,65 l; Heilmjølk er lita: 1,65 l att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 200 g kaffe» → forstått: Kaffe: 0,25 → 0,05 kg
- **OK** (HTTP 303) «brukte 3 dl heilmjølk» → forstått: Heilmjølk: 1,65 → 1,35 l; Heilmjølk er lita: 1,35 l att.
- **OK** (HTTP 303) «spiste 2 grovbrød» → forstått: Grovbrød: 0,75 → 0 stk; Du hadde berre 0,75 grovbrød. Grovbrød er sett til 0.; Grovbrød er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 303) «ferdig med gulrot» → forstått: Gulrot: 1 → 0 kg; Gulrot er lita: 0 kg att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Heilmjølk er lita» (av 3 i innboksen). Andre: ['MinMat: Gulrot er lita', 'MinMat: Grovbrød er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/397 (brukar 03): venta 404.
- **OK** (HTTP 404) GET /kvittering/31 (brukar 03): venta 404.
- **OK** (HTTP 404) GET /innboks/45 (brukar 03): venta 404.
- **OK** (HTTP 404) GET /vare/344 (brukar 01): venta 404.
- **OK** (HTTP 404) GET /kvittering/37 (brukar 01): venta 404.
- **OK** (HTTP 404) GET /innboks/48 (brukar 01): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 dl heilmjølk» | støtta | forstått | Heilmjølk: 1,75 → 1,65 l; Heilmjølk er lita: 1,65 l att. Varsel er sendt. |
| 5 | «brukte 200 g kaffe» | støtta | forstått | Kaffe: 0,25 → 0,05 kg |
| 6 | «brukte 3 dl heilmjølk» | støtta | forstått | Heilmjølk: 1,65 → 1,35 l; Heilmjølk er lita: 1,35 l att. |
| 7 | «spiste 2 grovbrød» | støtta | forstått | Grovbrød: 0,75 → 0 stk; Du hadde berre 0,75 grovbrød. Grovbrød er sett til 0.; Grovbrød er lita: 0 stk att. Varsel er sendt. |
| 8 | «ferdig med gulrot» | støtta | forstått | Gulrot: 1 → 0 kg; Gulrot er lita: 0 kg att. Varsel er sendt. |
