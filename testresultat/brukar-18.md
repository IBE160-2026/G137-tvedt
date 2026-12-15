# Brukar 18

E-post: `testbrukar18-7389e067@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar18-7389e067@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 29 oppretta frå testdata/kvitteringar/18/bilde.jpg (80074 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 3 usikre linjer retta til fasit, 2 forkasta, 4 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «TINE PRIM 500G»: app prim 1, fasit prim 0.5
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['7 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 7 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Prim: lager 1000 vs fasit 500

## Grense: OK
- **OK** (HTTP 303) Frossenpizza: beholdning 1 stk, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 frossenpizza» → forstått: Frossenpizza: 1 → 0 stk; Frossenpizza er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 303) «brukte 0,5 l energidrikk» → forstått: Energidrikk: 1 → 0,5 l
- **OK** (HTTP 303) «brukte 50 g kaffe» → forstått: Kaffe: 0,25 → 0,2 kg

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Frossenpizza er lita» (av 1 i innboksen)

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/245 (brukar 19): venta 404.
- **OK** (HTTP 404) GET /kvittering/25 (brukar 19): venta 404.
- **OK** (HTTP 404) GET /innboks/51 (brukar 19): venta 404.
- **OK** (HTTP 404) GET /vare/205 (brukar 17): venta 404.
- **OK** (HTTP 404) GET /kvittering/23 (brukar 17): venta 404.
- **OK** (HTTP 404) GET /innboks/40 (brukar 17): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 frossenpizza» | støtta | forstått | Frossenpizza: 1 → 0 stk; Frossenpizza er lita: 0 stk att. Varsel er sendt. |
| 15 | «brukte 0,5 l energidrikk» | støtta | forstått | Energidrikk: 1 → 0,5 l |
| 16 | «brukte 50 g kaffe» | støtta | forstått | Kaffe: 0,25 → 0,2 kg |
