# Brukar 13

E-post: `testbrukar13-39c763ff@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar13-39c763ff@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 26 oppretta frå testdata/kvitteringar/13/bilde.jpg (66809 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 2 usikre linjer retta til fasit, 1 forkasta, 4 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «COCA-COLA ZERO 1,5L»: app cola 1,5, fasit brus 1.5
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['6 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 6 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Brus: lager None vs fasit 1500; Cola er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Cola: beholdning 1,5 l, grense 1,499. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 dl cola» → forstått: Cola: 1,5 → 1,4 l; Cola er lita: 1,4 l att. Varsel er sendt.
- **OK** (HTTP 200) «brukte noko cola» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 230: Cola: 1,4 → 1,3 l; Cola er lita: 1,3 l att.
- **OK** (HTTP 400) «øydela 2 egg» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».
- **OK** (HTTP 303) «drakk 2 glas lettmjølk» → forstått: Lettmjølk: 1 → 0 l; Du hadde berre 1 l lettmjølk. Lettmjølk er sett til 0.; Lettmjølk er lita: 0 l att. Varsel er sendt.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Cola er lita» (av 2 i innboksen). Andre: ['MinMat: Lettmjølk er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/265 (brukar 14): venta 404.
- **OK** (HTTP 404) GET /kvittering/34 (brukar 14): venta 404.
- **OK** (HTTP 404) GET /innboks/56 (brukar 14): venta 404.
- **OK** (HTTP 404) GET /vare/339 (brukar 12): venta 404.
- **OK** (HTTP 404) GET /kvittering/22 (brukar 12): venta 404.
- **OK** (HTTP 404) GET /innboks/44 (brukar 12): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 dl cola» | støtta | forstått | Cola: 1,5 → 1,4 l; Cola er lita: 1,4 l att. Varsel er sendt. |
| 38 | «brukte noko cola» | utanfor | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 230: Cola: 1,4 → 1,3 l; Cola er lita: 1,3 l att. |
| 39 | «øydela 2 egg» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
| 40 | «drakk 2 glas lettmjølk» | utanfor | forstått | Lettmjølk: 1 → 0 l; Du hadde berre 1 l lettmjølk. Lettmjølk er sett til 0.; Lettmjølk er lita: 0 l att. Varsel er sendt. |
