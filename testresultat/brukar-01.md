# Brukar 01

E-post: `testbrukar01-213064b2@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar01-213064b2@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 37 oppretta frå testdata/kvitteringar/01/bilde.jpg (92442 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 4 usikre linjer retta til fasit, 1 forkasta, 7 klare linjer uendra
- **AVVIK** (HTTP –) 3 av appen sine forslag (ikkje usikre) avvik frå fasit: «TORO TACOKRYDDER 40G»: app tacokrydder 1, fasit tacokrydder 0.04; «OLD EL PASO TORTILLA 8STK»: app tortilla 1, fasit tortilla 8; «COCA-COLA 1,5L»: app cola 3, fasit brus 3
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Tacokrydder: lager 1000 vs fasit 40; Tortillalefser: lager 1000 vs fasit 8000; Brus: lager None vs fasit 3000; Cola er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Agurk: beholdning 1 stk, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 agurk» → forstått: Agurk: 1 → 0 stk; Agurk er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 303) «åt 1 banan» → forstått: Banan: 0,812 → 0 stk; Du hadde berre 0,812 banan. Banan er sett til 0.; Banan er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 303) «drakk opp lettmjølk» → forstått: Lettmjølk: 2 → 0 l; Lettmjølk er lita: 0 l att. Varsel er sendt.
- **OK** (HTTP 303) «mais er tomt» → forstått: Mais: 0,34 → 0 kg; Mais er lita: 0 kg att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Agurk er lita» (av 4 i innboksen). Andre: ['MinMat: Mais er lita', 'MinMat: Lettmjølk er lita', 'MinMat: Banan er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/323 (brukar 02): venta 404.
- **OK** (HTTP 404) GET /kvittering/30 (brukar 02): venta 404.
- **OK** (HTTP 404) GET /innboks/49 (brukar 02): venta 404.
- **OK** (HTTP 404) GET /vare/313 (brukar 20): venta 404.
- **OK** (HTTP 404) GET /kvittering/24 (brukar 20): venta 404.
- **OK** (HTTP 404) GET /innboks/53 (brukar 20): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 agurk» | støtta | forstått | Agurk: 1 → 0 stk; Agurk er lita: 0 stk att. Varsel er sendt. |
| 2 | «åt 1 banan» | støtta | forstått | Banan: 0,812 → 0 stk; Du hadde berre 0,812 banan. Banan er sett til 0.; Banan er lita: 0 stk att. Varsel er sendt. |
| 3 | «drakk opp lettmjølk» | støtta | forstått | Lettmjølk: 2 → 0 l; Lettmjølk er lita: 0 l att. Varsel er sendt. |
| 4 | «mais er tomt» | støtta | forstått | Mais: 0,34 → 0 kg; Mais er lita: 0 kg att. Varsel er sendt. |
