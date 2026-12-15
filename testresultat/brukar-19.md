# Brukar 19

E-post: `testbrukar19-e9386d6d@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar19-e9386d6d@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 25 oppretta frå testdata/kvitteringar/19/bilde.jpg (84659 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 2 usikre linjer retta til fasit, 2 forkasta, 7 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['9 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 9 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Sukker: beholdning 1 kg, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 g sukker» → forstått: Sukker: 1 → 0,999 kg; Sukker er lita: 0,999 kg att. Varsel er sendt.
- **OK** (HTTP 200) «brukte litt gjær» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 242: Gjær: 0,036 → 0 pakke; Du hadde berre 0,036 pakke gjær. Gjær er sett til 0.; Gjær er lita: 0 pakke att. Varsel er sendt.
- **OK** (HTTP 200) «åt litt gjær» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 242: Gjær var alt 0 pakke. Ingenting er endra.
- **OK** (HTTP 303) «brukte 1 pakke gjær» → forstått: Gjær var alt 0 pakke. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Sukker er lita» (av 2 i innboksen). Andre: ['MinMat: Gjær er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/313 (brukar 20): venta 404.
- **OK** (HTTP 404) GET /kvittering/24 (brukar 20): venta 404.
- **OK** (HTTP 404) GET /innboks/53 (brukar 20): venta 404.
- **OK** (HTTP 404) GET /vare/223 (brukar 18): venta 404.
- **OK** (HTTP 404) GET /kvittering/29 (brukar 18): venta 404.
- **OK** (HTTP 404) GET /innboks/42 (brukar 18): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 g sukker» | støtta | forstått | Sukker: 1 → 0,999 kg; Sukker er lita: 0,999 kg att. Varsel er sendt. |
| 17 | «brukte litt gjær» | støtta | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 242: Gjær: 0,036 → 0 pakke; Du hadde berre 0,036 pakke gjær. Gjær er sett… |
| 18 | «åt litt gjær» | støtta | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 242: Gjær var alt 0 pakke. Ingenting er endra. |
| 19 | «brukte 1 pakke gjær» | støtta | forstått | Gjær var alt 0 pakke. Ingenting er endra. |
