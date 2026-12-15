# Måling av ekte biletlesing med Gemini (live-modus)

Køyrd 2026-12-15 kl. 02:07 med `python -m scripts.mal_live`, modell `gemini-3.8-flash`.

**Resultat: 127 av 204 varelinjer (62.3%) blei lesne frå biletet og kopla til rett vare, mengd og eining.**

**Utan dei to kvitteringane der Google svarte 503 (07 og 11): 127 av 181 varelinjer (70,2 %).**

> **Om feila:** Kvittering 07 og 11 feila med HTTP 503 («tenesta er overbelasta») frå Google. Det er ein mellombels feil hos tenesta, ikkje i MinMat. Etter dette blei det lagt inn eitt automatisk nytt forsøk ved 503 og 429 (L4, `minmat/adapterar/ki_gemini.py`, med testar). Ei ny køyring for å måle dei to på nytt blei stoppa av gratiskvoten til nøkkelen (HTTP 429 RESOURCE_EXHAUSTED på nesten alle kall), og resultatet derifrå er derfor forkasta. Talet over er frå den første, gyldige køyringa.
Snittid per kvittering: 24.8 s.

- Heile kjeda blir målt: bilde → Gemini → validering (P1/P2/S6) → `kople_linje` → samanlikning med fasit.
- Berre varelinjer i fasiten tel. Pant, posar, rabattar og betaling er utelatne.
- **Testbileta er syntetiske og reine**, så talet er optimistisk samanlikna med ekte fotograferte kvitteringar.
- Til samanlikning: tekstmålinga (`maling-kvitteringar.md`) måler berre koplinga på avskrivne linjer.

| Kvittering | Linjer frå modellen | Rette varelinjer | Tid | Merknad |
| --- | --- | --- | --- | --- |
| 01 | 13 | 6 av 11 | 10.3 s | |
| 02 | 14 | 11 av 13 | 24.4 s | |
| 03 | 14 | 10 av 12 | 24.8 s | |
| 04 | 13 | 9 av 12 | 57.7 s | |
| 05 | 13 | 8 av 11 | 15.6 s | |
| 06 | 8 | 5 av 7 | 26.7 s | |
| 07 | – | 0 av 8 | 2.0 s | feil |
| 08 | 15 | 7 av 11 | 31.0 s | |
| 09 | 11 | 8 av 9 | 21.7 s | |
| 10 | 11 | 5 av 9 | 38.1 s | |
| 11 | – | 0 av 15 | 4.0 s | feil |
| 12 | 11 | 7 av 10 | 31.8 s | |
| 13 | 7 | 3 av 6 | 21.9 s | |
| 14 | 12 | 10 av 11 | 21.9 s | |
| 15 | 17 | 7 av 14 | 38.2 s | |
| 16 | 13 | 7 av 11 | 23.3 s | |
| 17 | 8 | 4 av 7 | 16.8 s | |
| 18 | 10 | 4 av 7 | 8.5 s | |
| 19 | 11 | 8 av 9 | 21.5 s | |
| 20 | 12 | 8 av 11 | 12.4 s | |

## Feil

- 07: Kallet til KI-en feila. Sjekk nettverket, GEMINI_API_KEY og GEMINI_MODEL i .env (modellista til Google: https://ai.google.dev/gemini-api/docs/models). Du kan registrere varene manuelt.
- 11: Kallet til KI-en feila. Sjekk nettverket, GEMINI_API_KEY og GEMINI_MODEL i .env (modellista til Google: https://ai.google.dev/gemini-api/docs/models). Du kan registrere varene manuelt.
