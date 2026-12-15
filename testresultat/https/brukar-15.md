# Brukar 15

E-post: `testbrukar15-3db747f3@minmat.test`. Tid: 9.0 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar15-3db747f3@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 44 oppretta frå testdata/kvitteringar/15/bilde.jpg (114439 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 3 usikre linjer retta til fasit, 0 forkasta, 11 klare linjer uendra
- **AVVIK** (HTTP –) 2 av appen sine forslag (ikkje usikre) avvik frå fasit: «SØRLANDSCHIPS SALT 300G»: app salt 0,3, fasit potetgull 0.3; «PEPSI MAX 1,5L»: app cola 1,5, fasit brus 1.5
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['14 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 14 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Potetgull: lager None vs fasit 300; Brus: lager None vs fasit 1500; Cola er i lageret men ikkje i fasit; Salt er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Lettmjølk: beholdning 3,5 l, grense 3,499. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 dl lettmjølk» → forstått: Lettmjølk: 3,5 → 3,4 l; Lettmjølk er lita: 3,4 l att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 3 dl lettmjølk» → forstått: Lettmjølk: 3,4 → 3,1 l; Lettmjølk er lita: 3,1 l att.
- **OK** (HTTP 303) «spiste 2 yoghurt» → forstått: Yoghurt: 1 → 0 stk; Du hadde berre 1 yoghurt. Yoghurt er sett til 0.; Yoghurt er lita: 0 stk att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Lettmjølk er lita» (av 2 i innboksen). Andre: ['MinMat: Yoghurt er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/327 (brukar 16): venta 404.
- **OK** (HTTP 404) GET /kvittering/27 (brukar 16): venta 404.
- **OK** (HTTP 404) GET /innboks/18 (brukar 16): venta 404.
- **OK** (HTTP 404) GET /vare/391 (brukar 14): venta 404.
- **OK** (HTTP 404) GET /kvittering/30 (brukar 14): venta 404.
- **OK** (HTTP 404) GET /innboks/22 (brukar 14): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 dl lettmjølk» | støtta | forstått | Lettmjølk: 3,5 → 3,4 l; Lettmjølk er lita: 3,4 l att. Varsel er sendt. |
| 6 | «brukte 3 dl lettmjølk» | støtta | forstått | Lettmjølk: 3,4 → 3,1 l; Lettmjølk er lita: 3,1 l att. |
| 7 | «spiste 2 yoghurt» | støtta | forstått | Yoghurt: 1 → 0 stk; Du hadde berre 1 yoghurt. Yoghurt er sett til 0.; Yoghurt er lita: 0 stk att. Varsel er sendt. |
