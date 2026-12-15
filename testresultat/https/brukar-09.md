# Brukar 09

E-post: `testbrukar09-fd78881c@minmat.test`. Tid: 9.0 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar09-fd78881c@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 33 oppretta frå testdata/kvitteringar/09/bilde.jpg (85846 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 0 usikre linjer retta til fasit, 0 forkasta, 9 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['9 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 9 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Egg: beholdning 18 stk, grense 17,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 egg» → forstått: Egg: 18 → 17 stk; Egg er lita: 17 stk att. Varsel er sendt.
- **OK** (HTTP 303) «jeg brukte 2 egg» → forstått: Egg: 17 → 15 stk; Egg er lita: 15 stk att.
- **OK** (HTTP 303) «spiste opp appelsinjuice» → forstått: Appelsinjuice: 1 → 0 l; Appelsinjuice er lita: 0 l att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Egg er lita» (av 2 i innboksen). Andre: ['MinMat: Appelsinjuice er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/257 (brukar 10): venta 404.
- **OK** (HTTP 404) GET /kvittering/29 (brukar 10): venta 404.
- **OK** (HTTP 404) GET /innboks/28 (brukar 10): venta 404.
- **OK** (HTTP 404) GET /vare/269 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /kvittering/40 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /innboks/37 (brukar 08): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 egg» | støtta | forstått | Egg: 18 → 17 stk; Egg er lita: 17 stk att. Varsel er sendt. |
| 27 | «jeg brukte 2 egg» | utanfor | forstått | Egg: 17 → 15 stk; Egg er lita: 15 stk att. |
| 28 | «spiste opp appelsinjuice» | utanfor | forstått | Appelsinjuice: 1 → 0 l; Appelsinjuice er lita: 0 l att. Varsel er sendt. |
