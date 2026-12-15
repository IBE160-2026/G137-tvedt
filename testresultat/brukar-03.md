# Brukar 03

E-post: `testbrukar03-5d0e72b8@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar03-5d0e72b8@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 31 oppretta frå testdata/kvitteringar/03/bilde.jpg (106450 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 4 usikre linjer retta til fasit, 2 forkasta, 7 klare linjer uendra
- **AVVIK** (HTTP –) 2 av appen sine forslag (ikkje usikre) avvik frå fasit: «PEPSI MAX 0,5L»: app cola 2, fasit brus 2; «COOP LETTMELK 1L» forkasta av appen, fasit: lettmjolk
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Lettmjølk: lager 3000 vs fasit 2000; Brus: lager None vs fasit 2000; Cola er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Kvitlauk: beholdning 3 stk, grense 2,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 kvitlauk» → forstått: Kvitlauk: 3 → 2 stk; Kvitlauk er lita: 2 stk att. Varsel er sendt.
- **OK** (HTTP 303) «eg brukte 1 sitron» → forstått: Sitron: 2 → 1 stk
- **OK** (HTTP 303) «brukte to sitron» → forstått: Sitron: 1 → 0 stk; Du hadde berre 1 sitron. Sitron er sett til 0.; Sitron er lita: 0 stk att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Kvitlauk er lita» (av 2 i innboksen). Andre: ['MinMat: Sitron er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/389 (brukar 04): venta 404.
- **OK** (HTTP 404) GET /kvittering/35 (brukar 04): venta 404.
- **OK** (HTTP 404) GET /innboks/55 (brukar 04): venta 404.
- **OK** (HTTP 404) GET /vare/323 (brukar 02): venta 404.
- **OK** (HTTP 404) GET /kvittering/30 (brukar 02): venta 404.
- **OK** (HTTP 404) GET /innboks/49 (brukar 02): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 kvitlauk» | støtta | forstått | Kvitlauk: 3 → 2 stk; Kvitlauk er lita: 2 stk att. Varsel er sendt. |
| 9 | «eg brukte 1 sitron» | støtta | forstått | Sitron: 2 → 1 stk |
| 10 | «brukte to sitron» | støtta | forstått | Sitron: 1 → 0 stk; Du hadde berre 1 sitron. Sitron er sett til 0.; Sitron er lita: 0 stk att. Varsel er sendt. |
