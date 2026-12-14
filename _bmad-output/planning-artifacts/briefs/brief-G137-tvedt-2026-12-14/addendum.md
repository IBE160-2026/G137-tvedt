# Tillegg til product brief v2: MinMat

Detaljar som høyrer heime i PRD og arkitektur, ikkje i briefen.

## Til PRD

- **Reglar for varer, einingar og mengder:** Utkastet i [prosjektplanen, kap. 2.3](../../prosjektplan-minmat.md) skal brukast som grunnlag. Det dekkjer datamodell (vare, alias, kvittering, kvitteringslinje, forbrukshending), basiseiningar, usikre KI-svar, vage mengder, «opp/tom/ferdig» = 0, aldri negativ beholdning og filtrering av pant, posar og rabattar.
- **Varekatalogen:** Minst 200 generiske varer. Kvar vare har kanonisk namn, kategori, basiseining, typisk pakningsstorleik og nokre søkjeord eller aliasar slik dei står på norske kvitteringar (t.d. «LETTMELK», «LETTMJØLK», «LETT MELK»). Ingen merke som eigne varer. Variantar blir eigne varer berre når dei er ulike i bruk: lettmjølk og heilmjølk, kokt og rå skinke, laktosefri mjølk.
- **Mengd frå kvitteringslinja:** Storleiken i linja («1L», «500G», «12STK») blir lesen og rekna om til basiseininga. Talet på einingar kjem frå antal-feltet (t.d. «2 x»).

## Til arkitektur

- **Stakk (brukarval 2026-12-14):** Python/FastAPI og SQLite. Begrunninga skal skrivast i arkitekturdokumentet.
- **Testmodus:** `AI_MODE=mock|live` og `EMAIL_MODE=log|smtp`, som i [prosjektplanen, kap. 2.2](../../prosjektplan-minmat.md). Mock er standard. Live-modus treng ein nøkkel som prosjektet ikkje har, så han blir implementert bak eit grensesnitt og testa med mock.
- **Kvitteringstesten:** 20 kvitteringsbilete frå nettet blir sladda før dei blir lagde i `testdata/`. Avskrivne linjer og fasit ligg ved sida av. Testen måler koplinga frå tekst til vare, eining og mengd.

## Avviste alternativ

- **Skrape heile produktkatalogane til Coop, Kiwi og Rema 1000:** Avvist 2026-12-14. Det ville ta fleire timar, sidene er laga for å stoppe skraping, det bryt truleg vilkåra til kjedene, og ein full katalog i eit offentleg repo kan krenkje databasevernet (åndsverklova § 24). Ein handlaga generisk katalog dekkjer behovet: å kjenne att produkt og einingar på kvitteringa.
