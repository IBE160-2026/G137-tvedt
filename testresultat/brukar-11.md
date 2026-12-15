# Brukar 11

E-post: `testbrukar11-ca44ad8a@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar11-ca44ad8a@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 38 oppretta frå testdata/kvitteringar/11/bilde.jpg (103955 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 7 usikre linjer retta til fasit, 3 forkasta, 8 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «CHERRYTOMATER 250G»: app cherrytomat 0,25, fasit tomat 0.25
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['15 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 15 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Tomat: lager None vs fasit 250; Cherrytomat er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Salat: beholdning 1 stk, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 salat» → forstått: Salat: 1 → 0 stk; Salat er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 200) «brukte 2 sitron til middag» → stadfesting: Fann ikkje «sitron til middag» i lageret. Vel rett vare. → stadfesta vare 361: Sitron: 1 → 0 stk; Du hadde berre 1 sitron. Sitron er sett til 0.; Sitron er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 400) «mamma drakk 2 dl mineralvatn» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».
- **OK** (HTTP 200) «tok 3 sitron frå kjøleskapet» → stadfesting: Fann ikkje «sitron frå kjøleskapet» i lageret. Vel rett vare. → stadfesta vare 361: Sitron var alt 0 stk. Ingenting er endra.
- **OK** (HTTP 400) «eg trengde 200 g mjølkesjokolade» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Salat er lita» (av 2 i innboksen). Andre: ['MinMat: Sitron er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/339 (brukar 12): venta 404.
- **OK** (HTTP 404) GET /kvittering/22 (brukar 12): venta 404.
- **OK** (HTTP 404) GET /innboks/44 (brukar 12): venta 404.
- **OK** (HTTP 404) GET /vare/236 (brukar 10): venta 404.
- **OK** (HTTP 404) GET /kvittering/21 (brukar 10): venta 404.
- **OK** (HTTP 404) GET /innboks/46 (brukar 10): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 salat» | støtta | forstått | Salat: 1 → 0 stk; Salat er lita: 0 stk att. Varsel er sendt. |
| 32 | «brukte 2 sitron til middag» | utanfor | stadfesting | Fann ikkje «sitron til middag» i lageret. Vel rett vare. → stadfesta vare 361: Sitron: 1 → 0 stk; Du hadde berre 1 sitron. Sitron er sett t… |
| 33 | «mamma drakk 2 dl mineralvatn» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
| 34 | «tok 3 sitron frå kjøleskapet» | utanfor | stadfesting | Fann ikkje «sitron frå kjøleskapet» i lageret. Vel rett vare. → stadfesta vare 361: Sitron var alt 0 stk. Ingenting er endra. |
| 35 | «eg trengde 200 g mjølkesjokolade» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
