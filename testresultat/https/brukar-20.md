# Brukar 20

E-post: `testbrukar20-e0043007@minmat.test`. Tid: 9.0 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar20-e0043007@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 37 oppretta frå testdata/kvitteringar/20/bilde.jpg (87945 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 3 usikre linjer retta til fasit, 0 forkasta, 8 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Lettmjølk: beholdning 2 l, grense 1,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 dl lettmjølk» → forstått: Lettmjølk: 2 → 1,9 l; Lettmjølk er lita: 1,9 l att. Varsel er sendt.
- **OK** (HTTP 200) «brukte 2 kg brokkoli» → stadfesting: Eininga passar ikkje til vara. Skriv mengda i stk. → stadfesta vare 364: Brokkoli: 1 → 0 stk; Brokkoli er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 200) «tok litt müsli» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 368: Müsli: 0,75 → 0,65 kg
- **OK** (HTTP 303) «kokte 3 brokkoli» → forstått: Brokkoli var alt 0 stk. Ingenting er endra.
- **OK** (HTTP 200) «ferdig med brødet» → stadfesting: Fann ikkje «brødet» i lageret. Vel rett vare. (ingen vare å stadfeste mot)

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Lettmjølk er lita» (av 2 i innboksen). Andre: ['MinMat: Brokkoli er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/337 (brukar 01): venta 404.
- **OK** (HTTP 404) GET /kvittering/42 (brukar 01): venta 404.
- **OK** (HTTP 404) GET /innboks/27 (brukar 01): venta 404.
- **OK** (HTTP 404) GET /vare/318 (brukar 19): venta 404.
- **OK** (HTTP 404) GET /kvittering/35 (brukar 19): venta 404.
- **OK** (HTTP 404) GET /innboks/20 (brukar 19): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 dl lettmjølk» | støtta | forstått | Lettmjølk: 2 → 1,9 l; Lettmjølk er lita: 1,9 l att. Varsel er sendt. |
| 20 | «brukte 2 kg brokkoli» | støtta | stadfesting | Eininga passar ikkje til vara. Skriv mengda i stk. → stadfesta vare 364: Brokkoli: 1 → 0 stk; Brokkoli er lita: 0 stk att. Varsel er sendt. |
| 21 | «tok litt müsli» | utanfor | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 368: Müsli: 0,75 → 0,65 kg |
| 22 | «kokte 3 brokkoli» | utanfor | forstått | Brokkoli var alt 0 stk. Ingenting er endra. |
| 23 | «ferdig med brødet» | utanfor | stadfesting | Fann ikkje «brødet» i lageret. Vel rett vare. (ingen vare å stadfeste mot) |
