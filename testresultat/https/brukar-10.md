# Brukar 10

E-post: `testbrukar10-4bd380ec@minmat.test`. Tid: 9.0 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar10-4bd380ec@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 29 oppretta frå testdata/kvitteringar/10/bilde.jpg (89489 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 3 usikre linjer retta til fasit, 0 forkasta, 6 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['9 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 9 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Brus: beholdning 1 l, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 dl brus» → forstått: Brus: 1 → 0,9 l; Brus er lita: 0,9 l att. Varsel er sendt.
- **OK** (HTTP 400) «har brukt 2 agurk» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».
- **OK** (HTTP 303) «brus tok slutt» → forstått: Brus: 0,9 → 0 l; Brus er lita: 0 l att.
- **OK** (HTTP 400) «la 2 agurk i gryta» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Brus er lita» (av 1 i innboksen)

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/411 (brukar 11): venta 404.
- **OK** (HTTP 404) GET /kvittering/38 (brukar 11): venta 404.
- **OK** (HTTP 404) GET /innboks/29 (brukar 11): venta 404.
- **OK** (HTTP 404) GET /vare/241 (brukar 09): venta 404.
- **OK** (HTTP 404) GET /kvittering/33 (brukar 09): venta 404.
- **OK** (HTTP 404) GET /innboks/21 (brukar 09): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 dl brus» | støtta | forstått | Brus: 1 → 0,9 l; Brus er lita: 0,9 l att. Varsel er sendt. |
| 29 | «har brukt 2 agurk» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
| 30 | «brus tok slutt» | utanfor | forstått | Brus: 0,9 → 0 l; Brus er lita: 0 l att. |
| 31 | «la 2 agurk i gryta» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
