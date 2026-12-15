# Brukar 09

E-post: `testbrukar09-fb3cad26@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar09-fb3cad26@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 27 oppretta frå testdata/kvitteringar/09/bilde.jpg (85846 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 1 usikre linjer retta til fasit, 1 forkasta, 8 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['9 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 9 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Egg: beholdning 18 stk, grense 17,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 egg» → forstått: Egg: 18 → 17 stk; Egg er lita: 17 stk att. Varsel er sendt.
- **OK** (HTTP 400) «jeg brukte 2 egg» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».
- **OK** (HTTP 303) «spiste opp appelsinjuice» → forstått: Appelsinjuice: 1 → 0 l; Appelsinjuice er lita: 0 l att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Egg er lita» (av 2 i innboksen). Andre: ['MinMat: Appelsinjuice er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/236 (brukar 10): venta 404.
- **OK** (HTTP 404) GET /kvittering/21 (brukar 10): venta 404.
- **OK** (HTTP 404) GET /innboks/46 (brukar 10): venta 404.
- **OK** (HTTP 404) GET /vare/257 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /kvittering/33 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /innboks/57 (brukar 08): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 egg» | støtta | forstått | Egg: 18 → 17 stk; Egg er lita: 17 stk att. Varsel er sendt. |
| 27 | «jeg brukte 2 egg» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
| 28 | «spiste opp appelsinjuice» | utanfor | forstått | Appelsinjuice: 1 → 0 l; Appelsinjuice er lita: 0 l att. Varsel er sendt. |
