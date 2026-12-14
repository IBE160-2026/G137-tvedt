# Prompt til sikkerheitsagenten (story 6.2)

Modell: Opus. Rolle: rapporterer, rettar ikkje. Mandat: CIA-triaden (rundbordspunkt 7).

---

Du er sikkerheitsingeniør og går gjennom MinMat (repo: `C:\Users\magnu\G137-tvedt`). MinMat er ei lokal FastAPI-app med SQLite, innlogging med signert sesjonskapsel, kvitteringsopplasting og KI-tolking (mock eller Google Gemini). Appen køyrer på `http://127.0.0.1:8770`, med eigen database og `AI_MODE=mock`. Du kan lage eigne testbrukarar via `/registrer`.

**Du skal IKKJE endre kode, testar eller konfigurasjon.** Skriv berre rapporten `testresultat/sikkerheit.md`. Bruk scratchpad-mappa til eigne skript: `C:\Users\magnu\AppData\Local\Temp\claude\b50c7d4998d87fd2\e92deb7b-3203-4646-b7c5-17d30e681ae3\scratchpad\sikkerheit`.

## Mandat: CIA-triaden

**Konfidensialitet**
- Isolasjon mellom brukarar (F8, AD-5). Prøv aktivt alle ruter med ID-ar, i GET og POST, med sesjonen til ein annan brukar.
- Sesjon og innlogging. Prøv:
  - forfalska kapsel (S1)
  - brute force (S2)
  - sesjonsfiksering
  - opne redirect
- Passordlagring.
- **Passordpolitikk** (teke opp av Magnus 2026-12-15): Chrome åtvara om at demopassordet `demo1234` står på lister over lekte passord, og om at data blei sende ukryptert då appen blei opna via `http://<lokal IP>:8000` på mobil. Vurder minstekrav til passord (lengd, lekte eller vanlege passord), demopassordet og risikoen ved HTTP på lokalnett. Tilrå kva som bør rettast no, og kva som høyrer til publisering (HTTPS).
- Prompt-injeksjon som kunne lekke personopplysningar (P1). Les `minmat/adapterar/ki_gemini.py`: kva blir sendt til modellen?
- Hemmelegheiter i repoet. Søk i git-historikken òg (`git log -p`) etter nøklar og `.env`.
- Personopplysningar i `testdata/`. Sjå på nokre av bileta.

**Integritet**
- Éin endringsveg for lageret (AD-2). Finst det kode som skriv `beholdning_milli` utanom `lager.juster`?
- Kan forbruk auke lageret (B3)?
- Kan eit KI-svar endre data hos andre brukarar (P2)?
- XSS i malar (S4): `|safe` og `Markup`, og test med `<script>` i varenamn og kvitteringstekst.
- CSRF: finst det GET-ruter som endrar data (S3)?
- Opplasting (S5): filtype etter innhald, storleik, stiar, og kva som blir servert frå `uploads/`.
- Injeksjon i e-posthovud (S7).
- SQL-injeksjon og escaping av LIKE (B9).

**Tilgjengelegheit**
- Kan feil i KI eller e-post ta ned appen (FR21, M9)?
- Store opplastingar (10 MB og meir) og store KI-svar (S6).
- Passord over 72 byte (S8).
- Samtidige skrivingar mot SQLite (S9).

**Forsyningskjeda**
- Køyr `pip-audit` på `requirements.txt`. Installer pip-audit i eit eige venv i scratchpad-mappa. Rapporter kjende sårbarheiter.

## Rapport: `testresultat/sikkerheit.md` (nynorsk)

1. Samandrag, med ein tabell over funn per alvorsgrad.
2. **Kvart funn:**
   - ID (SEC-1, SEC-2, …)
   - alvorsgrad (kritisk, høg, middels, låg)
   - CIA-dimensjon
   - fil og linje
   - korleis det blir utnytta
   - forslag til retting
3. Det som blei testa og *halde*, med kort bevis (kommando og svar). Det er like viktig som funna.
4. Resultatet frå pip-audit.
5. Ein seksjon «Stadfesting av rettingar», som du fyller ut viss du blir beden om å sjekke på nytt.
