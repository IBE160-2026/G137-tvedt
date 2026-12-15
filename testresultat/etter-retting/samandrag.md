# Testbrukarar etter rettingane (story 6.3, ny køyring)

Køyrd 2026-12-15 kl. 01:50 med `python -m scripts.testbrukarar --url http://127.0.0.1:8781 --ut testresultat/etter-retting` mot koden i commit `11255ac`, etter sikkerheitsrettingane og dei 18 rettingane frå kodegjennomgangen. Databasen var ny og eigen. Det er same skript som i første køyring (`testresultat/testbrukarar-samandrag.md`).

| | Resultat |
| --- | --- |
| Brukarar | 20, samtidig |
| Steg OK / AVVIK / FEIL | 153 / 27 / 0 |
| F8 under last | 120 av 120 førespurnader til andre sine ID-ar gav 404 |
| Serverlogg | 670 × 200, 254 × 303, 7 × 400 (validering), 120 × 404 (F8). Ingen 500-feil og ingen «database is locked». |

AVVIK er skilnader mot fasiten, mest eining og variant (sjå `testresultat/maling-kvitteringar.md`). Dei er ikkje feil i flyten. Mock-modus testar flyten og lageroppdateringa, ikkje lesinga av bilete.
