# Testbrukarar over HTTPS (story 6.3, tredje køyring)

Køyrd 2026-12-15 ca. kl. 04:25 med `python -m scripts.testbrukarar --url https://127.0.0.1:8443 --ut testresultat/https --cacert sertifikat/minmat-sertifikat.pem` mot HTTPS-instansen (sjølvsignert sertifikat, TLS 1.3, `HTTPS_ONLY=true`) med alle rettingar.

| | Resultat |
| --- | --- |
| Brukarar | 20, samtidig over HTTPS |
| Brukarar med FEIL | 0 |
| F8 under last | 20 av 20 brukarar OK, og alle 120 forsøk på andre sine ID-ar gav 404 |
| Serverlogg | Ingen 500-feil |

Første køyring over HTTPS viste FEIL i lagerkontrollen. Feilen låg i **testskriptet**, ikkje i appen: etter designendringa las skriptet ikonet (emoji) som ein del av varenamnet på godkjenningsskjermen. `rydd()` i `scripts/testbrukarar.py` fjernar no ikonspannar, og køyringa over er etter rettinga.
