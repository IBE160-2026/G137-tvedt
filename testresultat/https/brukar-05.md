# Brukar 05

E-post: `testbrukar05-015ffa75@minmat.test`. Tid: 9.0 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar05-015ffa75@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 25 oppretta frå testdata/kvitteringar/05/bilde.jpg (98100 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 2 usikre linjer retta til fasit, 0 forkasta, 9 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Ris: beholdning 1 kg, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 g ris» → forstått: Ris: 1 → 0,999 kg; Ris er lita: 0,999 kg att. Varsel er sendt.
- **OK** (HTTP 303) «mjølkesjokolade er brukt opp» → forstått: Mjølkesjokolade: 0,2 → 0 kg; Mjølkesjokolade er lita: 0 kg att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 0,5 l soyasaus» → forstått: Soyasaus: 0,15 → 0 l; Du hadde berre 0,15 l soyasaus. Soyasaus er sett til 0.; Soyasaus er lita: 0 l att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 50 g ris» → forstått: Ris: 0,999 → 0,949 kg; Ris er lita: 0,949 kg att.
- **OK** (HTTP 200) «brukte litt mjølkesjokolade» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 230: Mjølkesjokolade var alt 0 kg. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Ris er lita» (av 3 i innboksen). Andre: ['MinMat: Soyasaus er lita', 'MinMat: Mjølkesjokolade er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/281 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /kvittering/43 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /innboks/34 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /vare/382 (brukar 04): venta 404.
- **OK** (HTTP 404) GET /kvittering/39 (brukar 04): venta 404.
- **OK** (HTTP 404) GET /innboks/26 (brukar 04): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 g ris» | støtta | forstått | Ris: 1 → 0,999 kg; Ris er lita: 0,999 kg att. Varsel er sendt. |
| 14 | «mjølkesjokolade er brukt opp» | støtta | forstått | Mjølkesjokolade: 0,2 → 0 kg; Mjølkesjokolade er lita: 0 kg att. Varsel er sendt. |
| 15 | «brukte 0,5 l soyasaus» | støtta | forstått | Soyasaus: 0,15 → 0 l; Du hadde berre 0,15 l soyasaus. Soyasaus er sett til 0.; Soyasaus er lita: 0 l att. Varsel er sendt. |
| 16 | «brukte 50 g ris» | støtta | forstått | Ris: 0,999 → 0,949 kg; Ris er lita: 0,949 kg att. |
| 17 | «brukte litt mjølkesjokolade» | støtta | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 230: Mjølkesjokolade var alt 0 kg. Ingenting er endra. |
