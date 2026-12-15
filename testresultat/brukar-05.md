# Brukar 05

E-post: `testbrukar05-ed317a57@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar05-ed317a57@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 39 oppretta frå testdata/kvitteringar/05/bilde.jpg (98100 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 3 usikre linjer retta til fasit, 1 forkasta, 8 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «MAARUD POTETGULL 250G»: app potetgull 1, fasit potetgull 0.25
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Potetgull: lager 1000 vs fasit 250

## Grense: OK
- **OK** (HTTP 303) Potetgull: beholdning 1 pakke, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 potetgull» → forstått: Potetgull: 1 → 0 pakke; Potetgull er lita: 0 pakke att. Varsel er sendt.
- **OK** (HTTP 303) «mjølkesjokolade er brukt opp» → forstått: Mjølkesjokolade: 0,2 → 0 kg; Mjølkesjokolade er lita: 0 kg att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 0,5 l soyasaus» → forstått: Soyasaus: 0,15 → 0 l; Du hadde berre 0,15 l soyasaus. Soyasaus er sett til 0.; Soyasaus er lita: 0 l att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 50 g frosne wokgrønsaker» → forstått: Frosne wokgrønsaker: 0,6 → 0,55 kg
- **OK** (HTTP 200) «brukte litt mjølkesjokolade» → stadfesting: Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 292: Mjølkesjokolade var alt 0 kg. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Potetgull er lita» (av 3 i innboksen). Andre: ['MinMat: Soyasaus er lita', 'MinMat: Mjølkesjokolade er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/281 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /kvittering/40 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /innboks/39 (brukar 06): venta 404.
- **OK** (HTTP 404) GET /vare/389 (brukar 04): venta 404.
- **OK** (HTTP 404) GET /kvittering/35 (brukar 04): venta 404.
- **OK** (HTTP 404) GET /innboks/55 (brukar 04): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 potetgull» | støtta | forstått | Potetgull: 1 → 0 pakke; Potetgull er lita: 0 pakke att. Varsel er sendt. |
| 14 | «mjølkesjokolade er brukt opp» | støtta | forstått | Mjølkesjokolade: 0,2 → 0 kg; Mjølkesjokolade er lita: 0 kg att. Varsel er sendt. |
| 15 | «brukte 0,5 l soyasaus» | støtta | forstått | Soyasaus: 0,15 → 0 l; Du hadde berre 0,15 l soyasaus. Soyasaus er sett til 0.; Soyasaus er lita: 0 l att. Varsel er sendt. |
| 16 | «brukte 50 g frosne wokgrønsaker» | støtta | forstått | Frosne wokgrønsaker: 0,6 → 0,55 kg |
| 17 | «brukte litt mjølkesjokolade» | støtta | stadfesting | Vi er usikre på mengda. Sjekk og trykk Stadfest. → stadfesta vare 292: Mjølkesjokolade var alt 0 kg. Ingenting er endra. |
