# Brukar 17

E-post: `testbrukar17-67bcbfea@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar17-67bcbfea@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 23 oppretta frå testdata/kvitteringar/17/bilde.jpg (71349 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 3 usikre linjer retta til fasit, 1 forkasta, 4 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['7 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 7 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Bollar: beholdning 2 stk, grense 1,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 bollar» → forstått: Bollar: 2 → 1 stk; Bollar er lita: 1 stk att. Varsel er sendt.
- **OK** (HTTP 303) «brukte ein bollar» → forstått: Bollar: 1 → 0 stk; Bollar er lita: 0 stk att.
- **OK** (HTTP 303) «tom for mineralvatn» → forstått: Mineralvatn: 0,5 → 0 l; Mineralvatn er lita: 0 l att. Varsel er sendt.
- **OK** (HTTP 303) «mineralvatn er ferdig» → forstått: Mineralvatn var alt 0 l. Ingenting er endra.
- **OK** (HTTP 303) «mineralvatn er brukt opp» → forstått: Mineralvatn var alt 0 l. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Bollar er lita» (av 2 i innboksen). Andre: ['MinMat: Mineralvatn er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/223 (brukar 18): venta 404.
- **OK** (HTTP 404) GET /kvittering/29 (brukar 18): venta 404.
- **OK** (HTTP 404) GET /innboks/42 (brukar 18): venta 404.
- **OK** (HTTP 404) GET /vare/300 (brukar 16): venta 404.
- **OK** (HTTP 404) GET /kvittering/28 (brukar 16): venta 404.
- **OK** (HTTP 404) GET /innboks/41 (brukar 16): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 bollar» | støtta | forstått | Bollar: 2 → 1 stk; Bollar er lita: 1 stk att. Varsel er sendt. |
| 11 | «brukte ein bollar» | støtta | forstått | Bollar: 1 → 0 stk; Bollar er lita: 0 stk att. |
| 12 | «tom for mineralvatn» | støtta | forstått | Mineralvatn: 0,5 → 0 l; Mineralvatn er lita: 0 l att. Varsel er sendt. |
| 13 | «mineralvatn er ferdig» | støtta | forstått | Mineralvatn var alt 0 l. Ingenting er endra. |
| 14 | «mineralvatn er brukt opp» | støtta | forstått | Mineralvatn var alt 0 l. Ingenting er endra. |
