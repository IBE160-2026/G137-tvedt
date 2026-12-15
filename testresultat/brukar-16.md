# Brukar 16

E-post: `testbrukar16-8b802f29@minmat.test`. Tid: 11.6 s.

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
- **OK** (HTTP 303 → 200) Konto testbrukar16-8b802f29@minmat.test, sendt til /lager. Flash: ['Velkomen! Kontoen er oppretta.']

## Opplasting: OK
- **OK** (HTTP 303) Kvittering 28 oppretta frå testdata/kvitteringar/16/bilde.jpg (86453 byte)

## Godkjenning: AVVIK
- **OK** (HTTP 303) 6 usikre linjer retta til fasit, 2 forkasta, 5 klare linjer uendra
- **AVVIK** (HTTP –) 1 av appen sine forslag (ikkje usikre) avvik frå fasit: «TINE REVET NORVEGIA 400G»: app kvitost 0,4, fasit revet-ost 0.4
- **OK** (HTTP 303) Kvitteringa godkjend. Flash: ['11 varer lagde til lageret.']

## Lagerkontroll: AVVIK
- **OK** (HTTP 200) 11 varer i /lager og /vare/ID stemmer med summen av godkjende linjer
- **AVVIK** (HTTP 200) Lageret avvik frå fasit (milli): Revet ost: lager None vs fasit 400; Kvitost er i lageret men ikkje i fasit

## Grense: OK
- **OK** (HTTP 303) Tortillalefser: beholdning 8 pakke, grense 7,999. Ikkje lita enno.

## Forbruk: OK
- **OK** (HTTP 303) «brukte 1 tortillalefser» → forstått: Tortillalefser: 8 → 7 pakke; Tortillalefser er lita: 7 pakke att. Varsel er sendt.
- **OK** (HTTP 303) «ferdig med rømme» → forstått: Rømme: 0,3 → 0 kg; Rømme er lita: 0 kg att. Varsel er sendt.
- **OK** (HTTP 303) «eg brukte 1 agurk» → forstått: Agurk: 1 → 0 stk; Agurk er lita: 0 stk att. Varsel er sendt.
- **OK** (HTTP 303) «brukte to agurk» → forstått: Agurk var alt 0 stk. Ingenting er endra.

## Innboks (F4): OK
- **OK** (HTTP 200) Nøyaktig éin e-post «MinMat: Tortillalefser er lita» (av 3 i innboksen). Andre: ['MinMat: Agurk er lita', 'MinMat: Rømme er lita']

## Andre sine ID-ar (F8): OK
- **OK** (HTTP 404) GET /vare/205 (brukar 17): venta 404.
- **OK** (HTTP 404) GET /kvittering/23 (brukar 17): venta 404.
- **OK** (HTTP 404) GET /innboks/40 (brukar 17): venta 404.
- **OK** (HTTP 404) GET /vare/369 (brukar 15): venta 404.
- **OK** (HTTP 404) GET /kvittering/36 (brukar 15): venta 404.
- **OK** (HTTP 404) GET /innboks/52 (brukar 15): venta 404.

## Utlogging: OK
- **OK** (HTTP 303, så /lager 303) Utlogga. /lager krev ny innlogging

## Forbruksmeldingar

| # | Formulering | Type | Utfall | Svar frå appen |
|---|---|---|---|---|
| 1 | «brukte 1 tortillalefser» | støtta | forstått | Tortillalefser: 8 → 7 pakke; Tortillalefser er lita: 7 pakke att. Varsel er sendt. |
| 8 | «ferdig med rømme» | støtta | forstått | Rømme: 0,3 → 0 kg; Rømme er lita: 0 kg att. Varsel er sendt. |
| 9 | «eg brukte 1 agurk» | støtta | forstått | Agurk: 1 → 0 stk; Agurk er lita: 0 stk att. Varsel er sendt. |
| 10 | «brukte to agurk» | støtta | forstått | Agurk var alt 0 stk. Ingenting er endra. |
