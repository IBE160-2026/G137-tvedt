# Prosjektplan MinMat

## 2026-11-07 kl. 13:28 — Magnus Eldal Tvedt

### Oppgave
Lage ein prosjektplan for MinMat med product brief som grunnlag, og foreslå korleis tilbakemeldinga i `tilbakemelding-product-brief.md` kan innarbeidast.

### Plan
- Lese `product-brief-minmat.md`, `tilbakemelding-product-brief.md` og BMAD-konfig (output-mappe og språk).
- Skrive planen som BMAD-planleggingsdokument: [prosjektplan-minmat.md](../../_bmad-output/planning-artifacts/prosjektplan-minmat.md).

### Resultat
- Ny fil `_bmad-output/planning-artifacts/prosjektplan-minmat.md` (ukommittert), med:
  - kopling frå kvart tilbakemeldingspunkt til konkret løysing,
  - 8 funksjonelle, testbare suksesskriterium (F1–F8),
  - testmodus for sensor (`AI_MODE=mock/live`, `EMAIL_MODE=log/smtp`, seed-data),
  - utkast til reglar for varer, aliasar, einingar og usikre KI-svar,
  - brukartest flytta til tillegg, repo-ryddigheit, oppdatert v1-scope (manuell registrering + testmodus),
  - fasar/tidsplan veke 45–50 med BMAD-skills, epic-rekkjefølgje og risikotabell.
- Git hadde ingen `user.name`/`user.email`; loggmappe-slug og commit-forfattar er sett frå README og brukaren sin e-post.

### Åpne punkter
- Oppdatere product brief (v2) med punkta frå planen og flytte han til `_bmad-output/planning-artifacts/`.
- Avklare endeleg innleveringsfrist og justere tidsplanen.
- Velje teknologistakk, KI-modell og e-posttenest i arkitekturfasen.
- Avgjere om ein kort brukartest skal gjennomførast.
