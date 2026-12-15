# Brukar 01

E-post: `testbrukar01-d51a911b@minmat.test`. Tid: 9.0 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar01-d51a911b@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 42 oppretta frå testdata/kvitteringar/01/bilde.jpg (92442 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 3 usikre linjer retta til fasit, 0 forkasta, 8 klare linjer uendra
- **AVVIK** (HTTP –) 2 av appen sine forslag (ikkje usikre) avvik frå fasit: «OLD EL PASO TORTILLA 8STK»: app tortilla 1, fasit tortilla 8; «COCA-COLA 1,5L»: app cola 3, fasit brus 3
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Tortillalefser: lager 1000 vs fasit 8000; Brus: lager None vs fasit 3000; Cola er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Agurk: beholdning 1 stk, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 agurk» → forstått: Agurk: 1 → 0 stk; Agurk er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 303) «åt 1 egg» → forstått: Egg: 12 → 11 stk
- **OK** (HTTP 303) «drakk opp lettmjølk» → forstått: Lettmjølk: 2 → 0 l; Lettmjølk er lita: 0 l att. Varsel er sendt.
- **OK** (HTTP 303) «kjøttdeig er tomt» → forstått: Kjøttdeig: 0,4 → 0 kg; Kjøttdeig er lita: 0 kg att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Agurk er lita» (av 3 i innboksen). Andre: ['MinMat: Kjøttdeig er lita', 'MinMat: Lettmjølk er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/402 (brukar 02): venta 404.
- **OK** (HTTP 404) GET /kvittering/36 (brukar 02): venta 404.
- **OK** (HTTP 404) GET /innboks/35 (brukar 02): venta 404.
- **OK** (HTTP 404) GET /vare/369 (brukar 20): venta 404.
- **OK** (HTTP 404) GET /kvittering/37 (brukar 20): venta 404.
- **OK** (HTTP 404) GET /innboks/25 (brukar 20): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 agurk» | støtta | forstått | Agurk: 1 → 0 stk; Agurk er lita: 0 stk att. Varsel er sendt. |
| 2 | «åt 1 egg» | støtta | forstått | Egg: 12 → 11 stk |
| 3 | «drakk opp lettmjølk» | støtta | forstått | Lettmjølk: 2 → 0 l; Lettmjølk er lita: 0 l att. Varsel er sendt. |
| 4 | «kjøttdeig er tomt» | støtta | forstått | Kjøttdeig: 0,4 → 0 kg; Kjøttdeig er lita: 0 kg att. Varsel er sendt. |
