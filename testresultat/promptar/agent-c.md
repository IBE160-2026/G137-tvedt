# Agent C: Epic 5, kvitteringar (story 5.1, 5.3, 5.4 og 5.5)

Les `testresultat/promptar/agent-felles.md` først.

## Du eig desse filene
- `minmat/domene/kopling.py` (ny, AD-7): `kople_linje(tekst, antal, katalog, alias) -> KoplaLinje`. Rein, utan IO. Lag dataklassar for katalog-innslag og resultat i same fil, slik at målingsskriptet (story 6.1) kan kalle funksjonen med data lese frå `data/varekatalog.csv`.
- `minmat/adapterar/mock_kvittering.py`: `les(testdata_dir, bilde)`.
- `minmat/tenester/kvittering.py` (ny) og `minmat/web/ruter/skann.py`. Byt ut plasshaldaren.
- Nye malar som byrjar på `skann` eller `kvittering`, og `minmat/web/static/js/skann.js`.
- `tests/test_kopling.py` og `tests/test_kvittering.py`.
- Seksjonen «Epic 5» i `tekstar.py` og `app.css`.

## Å byggje
- **5.1** Kopling:
  - Normaliser: store bokstavar, samanslåtte mellomrom, æøå bevart (B14).
  - Rekkjefølgja er lærte alias → felles alias. Det *lengste* aliaset som står som heile ord i linja, vinn (t.d. «TINE LETTMELK 1L» via «LETTMELK»).
  - Storleik: «1L», «1,5 L», «500G», «0,5KG», «12STK», «6 PK», vekt «0,632 KG» (B7). Rekna om til basiseininga (g→kg, ml/cl/dl→l). `pakke` = antal.
  - Manglar storleiken: pakningsstorleiken × antal, og linja er usikker.
  - Ingen treff gir usikker. Treff gir sikkerheit 1,0.
  - PANT, BÆREPOSE/POSE, RABATT, SUM, BANKKORT/KORT/BETALT, og negativt antal, gir forslag om forkasting (FR-12, B7).
  - Endeleg status: usikker viss KI-sikkerheita < `USIKKER_TERSKEL` eller kopling/storleik er usikker.
- **5.3** Opplasting (POST `/skann`):
  - JPEG og PNG, sjekk dei første bytane (S5), les i bitar med stopp ved 10 MB.
  - Lagre i `settings.uploads_dir` med tilfeldig namn. Brukaren kjem frå sesjonen (P2). Sha256 gir åtvaring ved dobbel opplasting (B8).
  - Mock: `les` kjenner att bildet på sha256 mot `testdata_dir/kvitteringar/*/bilde.*` og les `ki-svar.json` (`{"linjer":[{"tekst","antal","sikkerheit"}]}`). Ukjend bilde i mock gir eit eige unntak, slik at UI-et kan vise «I testmodus kan berre eksempelkvitteringane lesast.» med lista over eksempelfiler.
  - Ingen linjer gir «Fann ingen varer på bildet.» og ei lenkje til `/lager/ny`.
  - `skann.js` (tre liner): knappen blir inaktiv med «Les kvitteringa …» når skjemaet blir sendt.
  - Malen kan liste eksempelkvitteringane som kan lastast ned, slik at sensor kan prøve. Server dei trygt, utan stiteikn.
- **5.4** Godkjenningsskjerm `/kvittering/{id}`:
  - Seksjonane «Treng svar» (open), «Klare til lageret» og «Blir forkasta».
  - Kvar linje kan rettast (vareveljar og mengd), godkjennast og forkastast via POST.
  - Knappen «Godkjenn kvitteringa» er inaktiv med «N linjer treng svar» (F7).
  - Tabell på PC. Escaping (S4). F8-testar for alle ruter.
- **5.5** Godkjenning via POST:
  - Godkjende linjer går til lageret via `finn_eller_opprett` og `juster(delta)`, med `sendar=Depends(hent_sendar)`. F6: «TINE LETTMELK 1L» × 2 aukar eksisterande lettmjølk med 2 l.
  - Berre éin godkjenning. Lesemodus etterpå.
  - Bildet blir sletta, og feil ved sletting blir logga (M8).
  - Retta linjer blir lagra som `LaertAlias` for brukaren (FR-5).
