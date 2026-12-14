# Tillegg til PRD: MinMat

Tekniske avgjerder og detaljar som høyrer heime i arkitekturen, ikkje i krava.

## Til arkitektur

- **Stakk (brukarval 2026-12-14):** Python/FastAPI og SQLite, med server-rendra sider. Sjå også [tillegget til briefen](../../briefs/brief-G137-tvedt-2026-12-14/addendum.md).
- **KI-tolkaren** skal vere eitt grensesnitt med to implementasjonar (mock og live), valt med `AI_MODE`. Mock-varianten kjenner att eksempelkvitteringar på hash av filinnhaldet (FR-22).
- **E-post** skal vere eitt grensesnitt med to implementasjonar (log og smtp), valt med `EMAIL_MODE`. Log-varianten lagrar e-posten i databasen for testinnboksen (FR-23).
- **Varekatalogen** skal liggje som datafil i repoet (t.d. CSV eller JSON), lasta inn ved oppretting av databasen (FR-3). Fila skal kunne lesast og rettast for hand.
- **Varseltilstand:** Kvar vare treng eit felt som viser om varsel er sendt sidan vara sist var over grensa (FR-19, FR-20).
- **Kopling og målingsskript** skal bruke same funksjon, slik at SM-2 måler den koden appen faktisk køyrer (FR-26).
- **Opne val:** Kva KI-modell live-tolkaren skal bruke og kva SMTP-teneste smtp-modus skal bruke (PRD kap. 9).
