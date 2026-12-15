# Brukar 14

E-post: `testbrukar14-0acb6db2@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar14-0acb6db2@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 34 oppretta frå testdata/kvitteringar/14/bilde.jpg (95129 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 2 usikre linjer retta til fasit, 1 forkasta, 9 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «REMA KNEKKEBRØD GROVT 520G»: app knekkebrod 1, fasit knekkebrod 0.52
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Knekkebrød: lager 1000 vs fasit 520

## Grense: OK
- **OK** (HTTP 303) Kyllinglår: beholdning 1,2 kg, grense 1,199. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 g kyllinglår» → forstått: Kyllinglår: 1,2 → 1,199 kg; Kyllinglår er lita: 1,199 kg att. Varsel er sendt.
- **OK** (HTTP 303) «åt 1 kyllinglår» → forstått: Kyllinglår: 1,199 → 0,199 kg; Kyllinglår er lita: 0,199 kg att.
- **OK** (HTTP 303) «drakk opp lettmjølk» → forstått: Lettmjølk: 2 → 0 l; Lettmjølk er lita: 0 l att. Varsel er sendt.
- **OK** (HTTP 303) «kyllinglår er tomt» → forstått: Kyllinglår: 0,199 → 0 kg; Kyllinglår er lita: 0 kg att.
- **OK** (HTTP 303) «brukte 200 g kyllinglår» → forstått: Kyllinglår var alt 0 kg. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Kyllinglår er lita» (av 2 i innboksen). Andre: ['MinMat: Lettmjølk er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/369 (brukar 15): venta 404.
- **OK** (HTTP 404) GET /kvittering/36 (brukar 15): venta 404.
- **OK** (HTTP 404) GET /innboks/52 (brukar 15): venta 404.
- **OK** (HTTP 404) GET /vare/228 (brukar 13): venta 404.
- **OK** (HTTP 404) GET /kvittering/26 (brukar 13): venta 404.
- **OK** (HTTP 404) GET /innboks/50 (brukar 13): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 g kyllinglår» | støtta | forstått | Kyllinglår: 1,2 → 1,199 kg; Kyllinglår er lita: 1,199 kg att. Varsel er sendt. |
| 2 | «åt 1 kyllinglår» | støtta | forstått | Kyllinglår: 1,199 → 0,199 kg; Kyllinglår er lita: 0,199 kg att. |
| 3 | «drakk opp lettmjølk» | støtta | forstått | Lettmjølk: 2 → 0 l; Lettmjølk er lita: 0 l att. Varsel er sendt. |
| 4 | «kyllinglår er tomt» | støtta | forstått | Kyllinglår: 0,199 → 0 kg; Kyllinglår er lita: 0 kg att. |
| 5 | «brukte 200 g kyllinglår» | støtta | forstått | Kyllinglår var alt 0 kg. Ingenting er endra. |
