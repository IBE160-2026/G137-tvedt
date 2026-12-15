# MinMat (gruppe G137)

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, hausten 2026 (15 studiepoeng).

MinMat er ei nettside for kjøkkenlageret ditt, laga for både mobil og PC, på nynorsk eller bokmål (brytar øvst til høgre). Du skannar kvitteringa, godkjenner varene, skriv det du brukar med vanlege ord («brukte 2 egg») og får éin e-post når ei vare blir lita.

## Medlemmer

- Magnus Eldal Tvedt

## Kom i gang (testmodus, ingen nøklar)

Du treng **Python 3.12 eller nyare**. Testane er køyrde på Python 3.15.2 (Windows 11).

```bash
git clone https://github.com/IBE160-2026/G137-tvedt.git
cd G137-tvedt
python -m venv .venv
# Windows:    .venv\Scripts\activate
# Mac/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.seed              # lagar demobrukaren
uvicorn minmat.main:app             # startar appen
```

Opne <http://127.0.0.1:8000> og logg inn som demobrukaren:

| E-post | Passord |
| --- | --- |
| `demo@minmat.no` | `Kjokken-Lager-2026` |

Demobrukaren finst berre i lokale demodata som seed-skriptet lagar. Passordet står her med vilje. Ei ny køyring av `python -m scripts.seed` set demolageret attende til starttilstanden.

### Prøv heile flyten på fem minutt

1. **Lager:** Sjå «Lite no» og kategoriane, og søk etter ei vare.
2. **Skann:** Last opp ei av eksempelkvitteringane i `testdata/kvitteringar/NN/bilde.jpg`. I testmodus kan berre desse lesast.
3. **Godkjenning:** Rett eller forkast linjene under «Treng svar», og godkjenn.
4. **Forbruk:** Skriv t.d. «brukte 2 egg» eller «drakk opp lettmjølka». Passar meldinga fleire varer (t.d. «mjølka» når du har både lett- og heilmjølk), spør appen kva du meinte. Han gjettar aldri. Trykk Angre for å angre.
5. **Innboks:** Når ei vare blir lita, kjem det éin e-post her.

Vil du teste at brukarane ikkje ser kvarandre sine data, kan du lage ein eigen konto under «Lag konto».

## Køyr med eigne API-nøklar (live-modus)

Repoet inneheld **ingen API-nøklar**. For ekte lesing av kvitteringsbilete treng du éin nøkkel. E-post er valfritt.

| Nøkkel | Påkravd? | Kor du får han | Kostnad |
| --- | --- | --- | --- |
| `GEMINI_API_KEY` | Ja, for live-modus | [Google AI Studio → Get API key](https://aistudio.google.com/apikey) | Gratisnivå finst |
| `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD` | Nei. Utan dei blir e-post vist i Innboks i appen. | Ein e-postleverandør med SMTP, t.d. ein Gmail-konto med app-passord | Gratis |

1. Kopier `.env.example` til `.env`. `.env` er i `.gitignore` og blir aldri committa.
2. Set `AI_MODE=live` og `GEMINI_API_KEY=<nøkkelen din>`.
3. Valfritt: Set `EMAIL_MODE=smtp` og SMTP-felta. Port 465 brukar SSL, og andre portar krev STARTTLS.
4. Start appen på nytt. Utan nøkkel i live-modus stoppar appen med ei forklaring.

I live-modus blir kvitteringsbiletet sendt til Google Gemini. Forbruksmeldingar blir sende med namna på varene dine, ingenting anna.

## Køyr med HTTPS (valfritt)

Standardkøyringa over er HTTP, og det held lokalt. Vil du ha kryptert trafikk, t.d. når du opnar appen frå mobilen på same nett, kan du køyre med eit sjølvsignert sertifikat:

```bash
python -m scripts.lag_sertifikat          # lagar sertifikat/ for localhost, 127.0.0.1 og IP-adressa di
# Windows (PowerShell):
$env:HTTPS_ONLY="true"; uvicorn minmat.main:app --host 127.0.0.1 --port 8443 --ssl-keyfile sertifikat/minmat-nokkel.pem --ssl-certfile sertifikat/minmat-sertifikat.pem --ssl-ciphers "ECDHE+AESGCM:ECDHE+CHACHA20"
# Mac/Linux:
HTTPS_ONLY=true uvicorn minmat.main:app --host 127.0.0.1 --port 8443 --ssl-keyfile sertifikat/minmat-nokkel.pem --ssl-certfile sertifikat/minmat-sertifikat.pem --ssl-ciphers "ECDHE+AESGCM:ECDHE+CHACHA20"
```

Opne <https://127.0.0.1:8443>.

**Mobiltest på eige nett:** Byt `--host 127.0.0.1` med `--host 0.0.0.0` og opne `https://<IP-adressa di>:8443` på mobilen. Då kan *alle* på same nettverk nå appen, og demopassordet står offentleg i denne README-en. Gjer det berre på eit nett du stolar på, og ikkje med demodata du ikkje vil dele (HTTPS-2).

- Trafikken blir kryptert med TLS 1.3, og sesjonskapselen får `Secure` (`HTTPS_ONLY=true`).
- Nettlesaren åtvarar **første gong** («Tilkoplinga er ikkje privat»), fordi sertifikatet er sjølvsignert og ikkje utstedt av ein kjend instans. Vel «Avansert → Fortset». Eit klarert sertifikat utan åtvaring krev eit domene og publisering, og det er utanfor v1.
- `sertifikat/` og `*.pem` står i `.gitignore`. Den private nøkkelen blir aldri committa.
- `--ssl-ciphers` avgrensar TLS 1.2 til moderne chiffer (ECDHE med AES-GCM eller ChaCha20). TLS 1.3 blir brukt når nettlesaren støttar det (HTTPS-5).

## Testmodus og live-modus

Utan `.env` køyrer appen i testmodus. Kopier `.env.example` til `.env` for å endre det.

| Variabel | Standard | Forklaring |
| --- | --- | --- |
| `AI_MODE` | `mock` | `mock` gir lagra KI-svar for eksempelkvitteringane og regelbasert tolking av forbruk. `live` brukar Google Gemini og krev `GEMINI_API_KEY`. |
| `GEMINI_API_KEY` | – | Gratis nøkkel frå Google AI Studio |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Stadfesta 2026-12-15 med ekte nøkkel. `gemini-2.5-flash` står i lista, men gav 404. |
| `EMAIL_MODE` | `log` | `log` viser e-post i Innboks i appen. `smtp` sender ekte e-post. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | – | Berre for `EMAIL_MODE=smtp` |
| `DATABASE_URL` | `sqlite:///minmat.db` | SQLite-fil |
| `SECRET_KEY` | tilfeldig ved oppstart | Signerer innloggingskapselen. Utan han blir alle logga ut ved omstart. |
| `BASE_URL` | `http://127.0.0.1:8000` | Brukt i lenkjer i e-post |
| `HTTPS_ONLY` | `false` | Set til `true` bak HTTPS, slik at sesjonskapselen berre blir send kryptert |

## Testar og målingar

```bash
pytest                                   # alle automatiske testar, utan nettverk
python -m scripts.mal_kvitteringar       # 85 %-målinga av kvitteringstolkinga
```

Testnamn nemner ID-en til kravet eller funnet dei dekkjer, til dømes `test_f6_…` (PRD) og `test_s1_…` (sikkerheitsfunn). Sporet **krav → test** kan følgjast med `grep`. Sjå [tests/README.md](tests/README.md).

### Bevis i `testresultat/`

| Fil | Innhald |
| --- | --- |
| `prd-status.md` | **Status mot PRD-en**: krav for krav, med bevis |
| `maling-kvitteringar.md` | Tekstmålinga (story 6.1): **83,7 %** på heile settet, og **79,4 % på kontrollsettet** (kvittering 11–20), som ikkje blei studert då koplinga og einingsregelen blei forbetra. Målet var 85 %. Tidlegare målingar: `maling-kvitteringar-for-retting.md` (66,1 %) og `maling-kvitteringar-for-holdout.md` (78,5 %). |
| `maling-live.md` | Ekte biletlesing med Gemini på alle 20 kvitteringane (`python -m scripts.mal_live`, krev nøkkel) |
| `sikkerheit.md` | Rapporten frå sikkerheitsagenten, med stadfesta rettingar (story 6.2) |
| `brukar-01.md` til `brukar-20.md`, `testbrukarar-samandrag.md` | 20 KI-testbrukarar som brukte appen samtidig (story 6.3) |
| `kodegjennomgang.md` | Samla kodegjennomgang (story 2.6 og 5.7) |
| `rein-klone.md` | Køyring frå rein klone etter denne README-en (story 6.4): ca. 1 min 40 s frå klone til varsel |
| `etter-retting/` | Dei 20 testbrukarane køyrde på nytt etter alle rettingar: 0 FEIL, F8 120/120 |
| `sikkerheit-https.md` | Sikkerheitstest runde 2 over HTTPS: 0 kritiske, høge eller middels funn, rettingar stadfesta |
| `https/` | Dei 20 testbrukarane køyrde samtidig over HTTPS: 0 FEIL, F8 20 av 20 |
| `promptar/` | Promptane til alle KI-agentane som laga katalog, testdata og kode, og som testa appen |

## Kjende avgrensingar

- **Live-modus er testa med ein ekte Gemini-nøkkel** (`gemini-3.8-flash`). Ekte biletlesing gav **62,3 %** rette varelinjer på dei 20 kvitteringane, eller **70,2 %** når to kvitteringar der Google svarte 503 er haldne utanfor (`testresultat/maling-live.md`). Éi kvittering tek ca. 25 sekund.
- **Gratisnivået til Gemini har kvote.** Etter ca. 20 kvitteringar på kort tid svarte Google 429 («RESOURCE_EXHAUSTED»). Appen prøver éin gong til ved 429 og 503, og viser elles ei feilmelding. Vent litt, eller registrer varene manuelt.
- **Testkvitteringane er syntetiske.** Det fanst ingen norske kvitteringsbilete med open lisens. Testdata-agenten laga 20 realistiske kvitteringar (sjå `kjelde.txt` i kvar mappe). Bileta er reine, så målinga gjeld tolkinga av linjene, ikkje lesing av bilete.
- **Tre katalogvarer er lagde til etter innsyn i testsettet:** asparges, kardemomme og marsipan (commit `c8a790e`). Målinga blir derfor rapportert både med og utan tillegga.
- **Forbruk i testmodus** forstår enkle mønster («brukte N vare», «drakk opp vare»). Alt anna blir merkt usikkert og må stadfestast.
- **Registreringa seier ifrå når ei e-postadresse alt finst.** Det er eit kjent kompromiss for brukarvennlegheit. Innlogginga avslører ikkje om ein konto finst.
- **I live-modus blir kvitteringsbilete sende til Google Gemini.** Unngå bilete med personopplysningar. Appen fjernar lange siffersekvensar (t.d. kortnummer) frå svaret.
- **HTTP er standard lokalt.** Opnar du appen frå mobilen via `http://<IP-adressa til PC-en>:8000`, går passord og sesjonskapsel ukryptert over nettverket. Bruk «Køyr med HTTPS» over for kryptert trafikk (SEC-2). Ved publisering trengst eit klarert sertifikat.
- Vern mot forfalska skjema (CSRF) er sjekk av `Origin`/`Referer` mot `Host` og `SameSite=Lax`, ikkje eigne token. Ingen GET-ruter endrar data. Bak ein proxy må `Host` vere sett rett (HTTPS-4).
- Sesjonskapselen er signert, ikkje kryptert. Innhaldet (brukar-ID og målform) kan lesast, men ikkje endrast. Han inneheld ingen hemmelegheiter (HTTPS-6).
- Ein sesjonskapsel er gyldig til han går ut (14 dagar), også etter utlogging (SEC-4). Innloggingssperra kan misbrukast til å låse ute andre ein kort periode (SEC-5). Begge er dokumenterte i `testresultat/sikkerheit.md`.

## Korleis prosjektet blei til

Prosjektet er planlagt med BMAD og implementert med Claude Code. Alle planleggingsdokumenta ligg i `_bmad-output/planning-artifacts/`:

| Steg | Dokument |
| --- | --- |
| Product brief v2 (etter tilbakemelding frå faglærar) | `briefs/brief-G137-tvedt-2026-12-14/brief.md` |
| Prosjektplan | `prosjektplan-minmat.md` |
| PRD med F1–F8 | `prds/prd-G137-tvedt-2026-12-14/prd.md` |
| UX (design og oppleving) | `ux-designs/ux-G137-tvedt-2026-12-14/` |
| Arkitektur (spine og forklaring) | `architecture/architecture-G137-tvedt-2026-12-14/` |
| Epics og stories, med sikkerheits-, grense- og feilfunn | `epics.md` |
| Sprintstatus | `../implementation-artifacts/sprint-status.yaml` |
