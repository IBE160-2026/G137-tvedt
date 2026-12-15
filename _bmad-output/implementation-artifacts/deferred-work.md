# Utsett arbeid

## Deferred from: code review of epics.md (2026-12-15)

- **CSRF bak TLS-proxy:** `_same_opphav` i `minmat/main.py` samanliknar `Origin: https://…` med `request.url` (http bak proxyen). Krev `uvicorn --proxy-headers` eller samanlikning mot `BASE_URL` før publisering med `HTTPS_ONLY=true`.
- **CSRF utan Origin og Referer:** Førespurnader utan nokon av hovuda slepp gjennom. Eige CSRF-token ved publisering.
- **SEC-11 med chunked opplasting:** Utan `Content-Length` blir kroppen lagra på disk før grensa på 10 MB. Treng mellomvare som tel bytar i `receive`.
- **AD-4-erosjon:** Omrekning av einingar finst òg i `domene/kopling.py` (`_EININGAR`) og `domene/forbruk_tolking.py` (`_EINING_TIL_BASIS`). Bør samlast i `domene/mengd.py`.
- **AD-6:** `web/ruter/skann.py` importerer `adapterar.mock_kvittering` direkte (`UkjendKvittering`, `eksempelbilete`).
- **Doble hjelpefunksjonar:** `katalog_gruppert` i `tenester/lager.py` og `tenester/kvittering.py` har ulik sortering. `rens_linje` (`varsling.py`) og `_rens_hovud` (`epost_smtp.py`) er òg doble.
- **Tekstar utanfor `tekstar.py`:** Det gjeld `kvittering.html`, `skann.html`, `_siste_forbruk.html` og meldingane for 403, 413 og 404 i `main.py`. Bør samlast før story 6.6 (bokmål).
- **Angring av ei hending som ikkje finst:** gir ei 404-side, ikkje ei statuslinje (B10). Det er eit medvite val for F8. Vurder ei generell melding som ikkje lekk om hendinga finst.
- **Sikkerheit (frå `testresultat/sikkerheit.md`):** SEC-4 (kapsel gyldig etter utlogging) og SEC-5 (utestenging og avsløring av kontoar).
