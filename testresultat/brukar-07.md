# Brukar 07

E-post: `testbrukar07-374d3757@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar07-374d3757@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 32 oppretta frå testdata/kvitteringar/07/bilde.jpg (78240 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 1 usikre linjer retta til fasit, 3 forkasta, 6 klare linjer uendra
- **AVVIK** (HTTP –) 3 av appen sine forslag (ikkje usikre) avvik frå fasit: «GULROT POSE 750G» forkasta av appen, fasit: gulrot; «MILLS KAVIAR 185G»: app kaviar 1, fasit kaviar 0.185; «COCA-COLA 0,5L»: app cola 1,5, fasit brus 1.5
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['7 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 7 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Gulrot: lager None vs fasit 750; Kaviar: lager 1000 vs fasit 185; Brus: lager None vs fasit 1500; Cola er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Havregryn: beholdning 1 kg, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 g havregryn» → forstått: Havregryn: 1 → 0,999 kg; Havregryn er lita: 0,999 kg att. Varsel er sendt.
- **OK** (HTTP 200) «brukte 2 kg cola» → stadfesting: Eininga passar ikkje til vara. Skriv mengda i l. → stadfesta vare 276: Cola: 1,5 → 0,5 l
- **OK** (HTTP 200) «tok litt syltetøy» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 274: Syltetøy: 0,4 → 0,3 kg
- **OK** (HTTP 303) «kokte 3 cola» → forstått: Cola: 0,5 → 0 l; Du hadde berre 0,5 l cola. Cola er sett til 0.; Cola er lita: 0 l att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Havregryn er lita» (av 2 i innboksen). Andre: ['MinMat: Cola er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/257 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /kvittering/33 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /innboks/57 (brukar 08): venta 404.
- **OK** (HTTP 404) GET /vare/281 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /kvittering/40 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /innboks/39 (brukar 06): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 g havregryn» | støtta | forstått | Havregryn: 1 → 0,999 kg; Havregryn er lita: 0,999 kg att. Varsel er sendt. |
| 20 | «brukte 2 kg cola» | støtta | stadfesting | Eininga passar ikkje til vara. Skriv mengda i l. → stadfesta vare 276: Cola: 1,5 → 0,5 l |
| 21 | «tok litt syltetøy» | utanfor | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 274: Syltetøy: 0,4 → 0,3 kg |
| 22 | «kokte 3 cola» | utanfor | forstått | Cola: 0,5 → 0 l; Du hadde berre 0,5 l cola. Cola er sett til 0.; Cola er lita: 0 l att. Varsel er sendt. |
