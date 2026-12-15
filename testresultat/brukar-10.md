# Brukar 10

E-post: `testbrukar10-d7e95153@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar10-d7e95153@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 21 oppretta frå testdata/kvitteringar/10/bilde.jpg (89489 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 4 usikre linjer retta til fasit, 1 forkasta, 5 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «WASA SPORT KNEKKEBRØD 550G»: app knekkebrod 1, fasit knekkebrod 0.55
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['9 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 9 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Knekkebrød: lager 1000 vs fasit 550

## Grense: OK
- **OK** (HTTP 303) Lettmjølk: beholdning 1 l, grense 0,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 dl lettmjølk» → forstått: Lettmjølk: 1 → 0,9 l; Lettmjølk er lita: 0,9 l att. Varsel er sendt.
- **OK** (HTTP 400) «har brukt 2 agurk» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».
- **OK** (HTTP 303) «brus tok slutt» → forstått: Brus: 1 → 0 l; Brus er lita: 0 l att. Varsel er sendt.
- **OK** (HTTP 400) «la 2 agurk i gryta» → ikkje forstått: Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Lettmjølk er lita» (av 2 i innboksen). Andre: ['MinMat: Brus er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/353 (brukar 11): venta 404.
- **OK** (HTTP 404) GET /kvittering/38 (brukar 11): venta 404.
- **OK** (HTTP 404) GET /innboks/47 (brukar 11): venta 404.
- **OK** (HTTP 404) GET /vare/217 (brukar 09): venta 404.
- **OK** (HTTP 404) GET /kvittering/27 (brukar 09): venta 404.
- **OK** (HTTP 404) GET /innboks/43 (brukar 09): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 dl lettmjølk» | støtta | forstått | Lettmjølk: 1 → 0,9 l; Lettmjølk er lita: 0,9 l att. Varsel er sendt. |
| 29 | «har brukt 2 agurk» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
| 30 | «brus tok slutt» | utanfor | forstått | Brus: 1 → 0 l; Brus er lita: 0 l att. Varsel er sendt. |
| 31 | «la 2 agurk i gryta» | utanfor | ikkje forstått | Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg». |
