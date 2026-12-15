# Brukar 04

E-post: `testbrukar04-3b215731@minmat.test`. Tid: 9.0 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar04-3b215731@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 39 oppretta frå testdata/kvitteringar/04/bilde.jpg (91298 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 4 usikre linjer retta til fasit, 0 forkasta, 8 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «MENY GRESK YOGHURT 500G»: app gresk-yoghurt 0,5, fasit yoghurt 0.5
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['12 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 12 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Yoghurt: lager None vs fasit 500; Gresk yoghurt er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Mjølkesjokolade: beholdning 1 kg, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 g mjølkesjokolade» → forstått: Mjølkesjokolade: 1 → 0,999 kg; Mjølkesjokolade er lita: 0,999 kg att. Varsel er sendt.
- **OK** (HTTP 303) «brukte ein avokado» → forstått: Avokado: 2 → 1 stk
- **OK** (HTTP 303) «tom for gresk yoghurt» → forstått: Gresk yoghurt: 0,5 → 0 kg; Gresk yoghurt er lita: 0 kg att. Varsel er sendt.
- **OK** (HTTP 303) «gresk yoghurt er ferdig» → forstått: Gresk yoghurt var alt 0 kg. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Mjølkesjokolade er lita» (av 2 i innboksen). Andre: ['MinMat: Gresk yoghurt er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/229 (brukar 05): venta 404.
- **OK** (HTTP 404) GET /kvittering/25 (brukar 05): venta 404.
- **OK** (HTTP 404) GET /innboks/30 (brukar 05): venta 404.
- **OK** (HTTP 404) GET /vare/356 (brukar 03): venta 404.
- **OK** (HTTP 404) GET /kvittering/31 (brukar 03): venta 404.
- **OK** (HTTP 404) GET /innboks/32 (brukar 03): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 g mjølkesjokolade» | støtta | forstått | Mjølkesjokolade: 1 → 0,999 kg; Mjølkesjokolade er lita: 0,999 kg att. Varsel er sendt. |
| 11 | «brukte ein avokado» | støtta | forstått | Avokado: 2 → 1 stk |
| 12 | «tom for gresk yoghurt» | støtta | forstått | Gresk yoghurt: 0,5 → 0 kg; Gresk yoghurt er lita: 0 kg att. Varsel er sendt. |
| 13 | «gresk yoghurt er ferdig» | støtta | forstått | Gresk yoghurt var alt 0 kg. Ingenting er endra. |
