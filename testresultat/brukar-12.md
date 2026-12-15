# Brukar 12

E-post: `testbrukar12-4557ff53@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar12-4557ff53@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 22 oppretta frå testdata/kvitteringar/12/bilde.jpg (91611 byte)

## Godkjenning: OK
- **OK** (HTTP 303) 4 usikre linjer retta til fasit, 1 forkasta, 6 klare linjer uendra
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['10 varer lagde til lageret.']

## Lagerkontroll: OK
- **OK** (HTTP 200) 10 varer i /lager og /vare/ID stemmer med summen av godkjende linjer

## Grense: OK
- **OK** (HTTP 303) Kvitlauk: beholdning 1 stk, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 kvitlauk» → forstått: Kvitlauk: 1 → 0 stk; Kvitlauk er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 1,5 liter lettmjølk» → forstått: Lettmjølk: 1,75 → 0,25 l
- **OK** (HTTP 400) «kasta kjøttdeig» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Kvitlauk er lita» (av 1 i innboksen)

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/228 (brukar 13): venta 404.
- **OK** (HTTP 404) GET /kvittering/26 (brukar 13): venta 404.
- **OK** (HTTP 404) GET /innboks/50 (brukar 13): venta 404.
- **OK** (HTTP 404) GET /vare/353 (brukar 11): venta 404.
- **OK** (HTTP 404) GET /kvittering/38 (brukar 11): venta 404.
- **OK** (HTTP 404) GET /innboks/47 (brukar 11): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 kvitlauk» | støtta | forstått | Kvitlauk: 1 → 0 stk; Kvitlauk er lita: 0 stk att. Varsel er sendt. |
| 36 | «brukte 1,5 liter lettmjølk» | utanfor | forstått | Lettmjølk: 1,75 → 0,25 l |
| 37 | «kasta kjøttdeig» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
