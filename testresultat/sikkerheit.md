# Sikkerheitsgjennomgang av MinMat (story 6.2)

Dato: 2026-12-15. Gjennomgått commit `7b94a81` på `main`, med appen køyrande på `http://127.0.0.1:8770` (`AI_MODE=mock`, `EMAIL_MODE=log`, eigen database).
Metode: kodelesing av alle ruter, tenester og adapterar, dynamiske testar mot den køyrande appen med eigne testbrukarar (skript i scratchpad: `test_sik.py`, `test_sik2.py`, `t3.py`), søk i heile git-historikken og `pip-audit`.
Rolle: rapporterer, rettar ikkje. Ingen kode, testar eller konfigurasjon er endra.

## 1. Samandrag

Isolasjonen mellom brukarar held: alle 14 forsøk med ein annan brukar sine ID-ar gav 404, og ingen data blei endra. Det same gjeld forfalska kapslar, XSS, SQL-injeksjon, stigar i opplasting og e-posthovud. Det finst ingen kritiske eller høge funn.
Dei viktigaste funna gjeld innlogging og transport. Svake og lekne passord blir godtekne. Over HTTP på lokalnettet går passord og sesjonskapsel i klartekst. CSRF-vernet byggjer berre på `SameSite=Lax`.

| Alvorsgrad | Tal | Funn |
|---|---|---|
| Kritisk | 0 | – |
| Høg | 0 | – |
| Middels | 3 | SEC-1 passordpolitikk, SEC-2 HTTP på lokalnett, SEC-3 CSRF berre via SameSite |
| Låg | 8 | SEC-4 til SEC-11 |

`pip-audit`: ingen kjende sårbarheiter i `requirements.txt`.

**Status etter retting (stadfesta 2026-12-15 mot `11255ac` på `http://127.0.0.1:8771`, sjå seksjon 5):**

| Status | Funn |
|---|---|
| Stadfesta retta | SEC-2 (så langt det let seg gjere lokalt), SEC-3, SEC-6, SEC-7, SEC-8, SEC-9, SEC-10 |
| Delvis retta | SEC-1 (lita blokkliste, passord lik e-post blir godteke), SEC-11 (opplasting utan `Content-Length` blir framleis lesen heilt) |
| Dokumentert avgrensing | SEC-4, SEC-5 (uendra åtferd, står i README under «Kjende avgrensingar») |
| Ikkje retta | – |

Ingen middels funn står att uretta. Sjekken av opphav stoppar ikkje vanlege skjema frå same side (innlogging, vare, forbruk og opplasting gav 303). Restpunkta er låge og kan førast som åpne punkt.

**Tilråding for rettinga no:** SEC-1 (blokkliste og demopassord), SEC-3 (Origin-sjekk), SEC-6 (500-feil) og SEC-7 (tryggleikshovud) er små og avgrensa endringar. SEC-2 blir retta no med dokumentasjon og eit konfigurerbart `https_only`, men sjølve HTTPS høyrer til publisering. Resten kan førast som åpne punkt.

## 2. Funn

### SEC-1 – Ingen vern mot vanlege eller lekne passord, og demopassordet er lekt
- **Alvorsgrad:** middels
- **CIA:** konfidensialitet
- **Fil og linje:** `minmat/tenester/brukarar.py:15` (`MIN_PASSORD = 8`) og `:41`, `scripts/seed.py:29`, `README.md:30`
- **Utnytting:** Det einaste kravet er 8 teikn. Desse passorda blei godtekne ved registrering (303): `12345678`, `password`, `aaaaaaaa` og `demo1234`. Chrome har rett: `demo1234` står på lister over lekne passord. Ein angripar som prøver dei vanlegaste passorda, kjem gjennom sperra i SEC-5 med 5 forsøk per 5 minutt per konto, altså om lag 1440 forsøk i døgnet. Demokontoen har kjent e-post og kjent passord i README. Det er greitt så lenge appen berre lyttar på 127.0.0.1, men ikkje når han blir opna på lokalnettet.
- **Forslag til retting (no):**
  1. Avvis dei vanlegaste passorda med ei lokal blokkliste, til dømes dei 10 000 vanlegaste frå SecLists som ei fil i `data/`. Avvis òg passord som er lik e-postadressa eller lokaldelen av henne. Behald 8 teikn som minstekrav (NIST SP 800-63B), eller auk til 10. Ikkje innfør krav om teiknklassar.
  2. La `scripts/seed.py` lage eit tilfeldig demopassord, til dømes `secrets.token_urlsafe(9)`, og skrive det ut ved køyring. Alternativt kan demopassordet berre vere gyldig når appen lyttar på 127.0.0.1. README seier då «passordet blir skrive ut av seed-skriptet».
- **Ved publisering:** Sjekk passord mot «Have I Been Pwned» med k-anonymitet (Pwned Passwords-API-et). Det krev nettverk og høyrer derfor ikkje til den lokale versjonen.

### SEC-2 – Passord og sesjonskapsel går i klartekst over HTTP på lokalnettet
- **Alvorsgrad:** middels (låg når appen berre lyttar på 127.0.0.1)
- **CIA:** konfidensialitet, integritet
- **Fil og linje:** `minmat/main.py:46` (`https_only=False`), `minmat/config.py` (`BASE_URL` er `http://…`)
- **Utnytting:** Med `uvicorn --host 0.0.0.0` og mobilen mot `http://<lokal IP>:8000` går innlogginga (`epost` og `passord` i POST-kroppen) og kapselen `minmat_sesjon` ukrypterte over Wi-Fi. Andre på same nett kan lese dei, til dømes på eit ope eller delt nett, eller via ARP-forfalsking. Kapselen gir full tilgang i 14 dagar, òg etter utlogging (sjå SEC-4). Chrome si åtvaring var korrekt.
- **Forslag til retting (no):**
  1. README: skriv at appen berre skal lytte på 127.0.0.1, og at `--host 0.0.0.0` berre er for testing på eit nett du stolar på, med eit testpassord du ikkje brukar andre stader.
  2. Gjer `https_only` konfigurerbart (`SESSION_HTTPS_ONLY`, sant når `BASE_URL` byrjar på `https://`).
- **Ved publisering:** HTTPS er obligatorisk, til dømes med Caddy eller nginx og Let's Encrypt, eller med `mkcert` lokalt. Kapselen skal ha `Secure`, og svaret skal ha HSTS.

### SEC-3 – Ingen CSRF-token eller Origin-sjekk; vernet er berre `SameSite=Lax`
- **Alvorsgrad:** middels
- **CIA:** integritet
- **Fil og linje:** `minmat/main.py:41–48`. Alle POST-ruter i `minmat/web/ruter/*.py` manglar token.
- **Utnytting:** `SameSite=Lax` stoppar POST frå *andre nettstader* (site), men ikkje frå same site. Kapslar skil ikkje mellom portar. Ein annan app eller ei HTML-fil som blir servert på `http://127.0.0.1:<annan port>`, er derfor same site og kan sende skjema til MinMat med kapselen til brukaren. Det gjeld til dømes ein utviklingsserver, eller ei side frå ein annan maskin på same LAN-IP med HTTP. Slik kan han slette varer, setje beholdning, godkjenne kvitteringar eller logge ut brukaren. Test: `POST /vare/1` med `Origin: http://evil.example` gav 303, og `Origin: http://127.0.0.1:9999` gav òg 303. Endringa blei utført, og `Origin` blir ikkje sjekka. Eldre nettlesarar utan SameSite har heller ikkje vern.
- **Forslag til retting:** Lag eit lite mellomlag som avviser POST når `Origin` eller `Referer` finst og ikkje er lik `BASE_URL` eller `Host`. Det er to–tre linjer og fangar alle skjema. Eit meir robust alternativ er eit tilfeldig CSRF-token i sesjonen og eit skjult felt i `base.html`-skjema.
- **Halde:** Ingen GET-ruter endrar data (sjå seksjon 3).

### SEC-4 – Utlogging kallar ikkje tilbake sesjonen; kapselen er gyldig i 14 dagar
- **Alvorsgrad:** låg
- **CIA:** konfidensialitet
- **Fil og linje:** `minmat/main.py:47` (`max_age=60*60*24*14`), `minmat/web/ruter/konto.py:50` (`logg_ut`)
- **Utnytting:** Sesjonen ligg berre i den signerte kapselen. Test: kapselen blei lagra, brukaren logga ut (303), og deretter gav `GET /lager` med den gamle kapselen **200** (innlogga). Ein stolen kapsel, til dømes frå SEC-2, gjeld derfor i opptil 14 dagar, uansett om brukaren loggar ut eller byter passord.
- **Forslag til retting:** Legg eit felt `sesjon_versjon` (eller ein tilfeldig nonce) på `Brukar`. Lagre det i sesjonen ved innlogging, samanlikn i `krev_brukar` og auk det ved utlogging eller passordbyte. Vurder kortare `max_age`.

### SEC-5 – Sperringa ved feil passord kan misbrukast, og ho manglar grense per IP
- **Alvorsgrad:** låg
- **CIA:** tilgjengelegheit (og konfidensialitet)
- **Fil og linje:** `minmat/tenester/brukarar.py:22` (`_feilforsok`), `:52–56`, `:59–69`
- **Utnytting:**
  1. Ein kan låse ute ein annan brukar: 5 feil forsøk mot e-postadressa hans sperrar kontoen i 5 minutt, og ein angripar kan halde fram med det. Test: 6 feil forsøk, deretter rett passord, gav 400 «for mange forsøk».
  2. Ingen grense per IP, så éin klient kan prøve eitt vanleg passord mot mange kontoar (password spraying).
  3. Ordboka veks utan grense, med éin nøkkel per ny e-postadresse.
  4. Brukarnamn kan finnast via `/registrer` («Det finst alt ein konto med denne e-postadressa») og via tidsbruk. Ukjend e-post gir svar på om lag 18 ms, medan kjend e-post køyrer bcrypt.
- **Forslag til retting:** Sperr per IP i tillegg til per e-post, til dømes 20 forsøk per 5 minutt. Rydd utgåtte nøklar. Køyr `bcrypt.checkpw` mot ein fast dummy-hash når brukaren ikkje finst. Oppramsinga via registrering kan aksepterast for ei lokal app.
- **Halde:** Sperringa verkar, og varianten `" A…@TEST.NO "` blir normalisert til same konto (400).

### SEC-6 – 500-feil ved store heiltal i ID-ar og mengder
- **Alvorsgrad:** låg
- **CIA:** tilgjengelegheit
- **Fil og linje:** `minmat/domene/mengd.py:13` og `:29` (`\d+` og `int(heil)`), alle ruter med `int`-ID: `minmat/web/ruter/lager.py:103,110,137,144`, `skann.py:131` og vidare, `innboks.py:22`, `forbruk.py:61,83`
- **Utnytting:**
  - `POST /vare/1` med `beholdning` på 5000 siffer gav 500 (`ValueError: Exceeds the limit (4300 digits)`). Det same skjedde på `/lager/ny`.
  - `GET /vare/99999999999999999999` og tilsvarande på `/kvittering`, `/innboks/` og `POST /forbruk/angre/` gav 500 (`OverflowError: Python int too large to convert to SQLite INTEGER`). `vare_id` på 30 siffer i `/forbruk/stadfest` gav òg 500.
  - Appen held seg oppe, og det er berre det eine kallet som feilar, men feilen blir logga med full traceback kvar gong.
- **Forslag til retting:** I `mengd.py`: `_TAL = r"^\s*(\d{1,7})(?:[.,](\d{1,3}))?\s*$"`. Bruk eiga melding ved for mange siffer. For ID-ar: `Path(..., ge=1, le=2**63-1)` og `Form(..., le=2**63-1)`, eller ein felles handterar for `OverflowError` som gir 404. Merk òg at `\d` godtek andre sifferteikn, til dømes arabisk `١` (gav 303 og mengd 1). Det er ufarleg, men `[0-9]` er strengare.

### SEC-7 – Ingen tryggleikshovud i svara
- **Alvorsgrad:** låg
- **CIA:** konfidensialitet, integritet
- **Fil og linje:** `minmat/main.py` (ingen mellomvare for hovud)
- **Utnytting:** `GET /lager` svarar berre med `server: uvicorn` og manglar `Content-Security-Policy`, `X-Frame-Options`/`frame-ancestors`, `X-Content-Type-Options` og `Referrer-Policy`. Sida kan rammast inn (clickjacking frå same site, sjå SEC-3), og det finst ikkje noko CSP som andre forsvarslinje mot XSS.
- **Forslag til retting:** Lag eit lite mellomlag med `Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; form-action 'self'`, `X-Content-Type-Options: nosniff` og `Referrer-Policy: same-origin`. Malane har ingen inline-skript (berre `/static/js/skann.js`), så CSP utan `unsafe-inline` for skript bør fungere. Sjekk inline-`style` før CSP-en blir slått på.

### SEC-8 – Live-KI: heile kvitteringsbildet går til Google, og instruksen ligg saman med data
- **Alvorsgrad:** låg (gjeld berre `AI_MODE=live`)
- **CIA:** konfidensialitet (P1)
- **Fil og linje:** `minmat/adapterar/ki_gemini.py:216–217` og `:220–222`
- **Utnytting og vurdering:**
  - Til modellen går berre bildet og den faste instruksen, eller forbruksmeldinga og varenamna til *same* brukar. Adapteren har ikkje tilgang til database eller miljø, så ei prompt-injeksjon i bildet eller meldinga kan ikkje hente andre brukarar sine data. Svaret blir validert med Pydantic (`extra="forbid"`), og varenamnet må finnast i lista til brukaren (P2 held).
  - Sjølve bildet kan likevel innehalde personopplysningar: kortnummer (delvis), namn på kasserar, medlemsnummer og tidspunkt. Det blir sendt til Google uansett kva instruksen seier.
  - På gratisnivået i Gemini API kan Google bruke innhaldet til å betre tenestene sine.
  - Instruksen blir send som vanleg `contents` etter bildet, ikkje som `system_instruction`. Det gjer injeksjon i bildet noko lettare. Konsekvensen er avgrensa til feil linjer på eiga kvittering, som brukaren uansett må godkjenne.
- **Forslag til retting:** Flytt instruksane til `GenerateContentConfig(system_instruction=...)`. Opplys i README og på skannesida at bildet blir sendt til Google i live-modus, og tilrå betalt nivå (ingen trening) eller berre mock-modus for ekte kvitteringar.

### SEC-9 – Bilete av kvitteringar som ikkje er godkjende, blir liggjande for alltid
- **Alvorsgrad:** låg
- **CIA:** konfidensialitet (dataminimering)
- **Fil og linje:** `minmat/tenester/kvittering.py:355–365` (`rydd_gamle_bilete` ryddar berre `KVITTERING_GODKJEND`)
- **Utnytting:** Ei kvittering som blir lasta opp men aldri godkjend, ligg att i `uploads/` med bildet sitt, som kan innehalde personopplysningar, utan tidsgrense. Bileta blir ikkje serverte (sjå seksjon 3), så risikoen gjeld berre den som har tilgang til disken.
- **Forslag til retting:** Slett bilete til kvitteringar som har venta lenger enn til dømes 30 dagar ved oppstart. Slett òg foreldrelause filer i `uploads/` som ingen kvittering viser til.

### SEC-10 – SMTP: STARTTLS blir berre brukt når tenaren tilbyr det
- **Alvorsgrad:** låg (gjeld berre `EMAIL_MODE=smtp`)
- **CIA:** konfidensialitet
- **Fil og linje:** `minmat/adapterar/epost_smtp.py:39–42`
- **Utnytting:** Ein mellommann kan fjerne `STARTTLS` frå EHLO-svaret. Då blir `smtp.login(SMTP_USER, SMTP_PASSWORD)` sendt i klartekst.
- **Forslag til retting:** Krev STARTTLS (kast feil viss `has_extn("starttls")` er usann) når `SMTP_USER` er sett, eller støtt `SMTP_SSL` på port 465.

### SEC-11 – Store opplastingar blir lagra mellombels på disk før 10 MB-grensa slår inn
- **Alvorsgrad:** låg
- **CIA:** tilgjengelegheit (S6)
- **Fil og linje:** `minmat/web/ruter/skann.py:69–82` og `minmat/tenester/kvittering.py:62–96`
- **Utnytting:** Grensa på 10 MB blir sjekka når appen les fila, men Starlette og python-multipart har alt lagra heile delen i ei mellombels fil. Test: 11 MB gav 400 på 0,2 s, 100 MB gav 400 på 1,1 s og 300 MB gav 400 på 1,9 s. Alle blei avviste rett, og ingen fil blei liggjande i `uploads/`, men ein innlogga brukar kan fylle mellombels disk og bruke bandbreidd. Tekstfelt er avgrensa: 50 MB i `tekst` gav 400 på 0,4 s.
- **Forslag til retting:** Avvis på `Content-Length` (> 11 MB → 413) før skjemaet blir parsa, i ein liten mellomvare eller i ruta via `request.headers`. Ved publisering kan du òg setje `client_max_body_size` i ein omvend proxy.

## 3. Testa og halde

| Område | Test (kommando/førespurnad) | Svar |
|---|---|---|
| Isolasjon (F8, AD-5), GET | B hentar `GET /vare/1`, `/vare/1/slett`, `/kvittering/1`, `/innboks/1` (A sine) | 404 på alle |
| Isolasjon, POST | B sender `POST /vare/1` (beholdning 99), `/vare/1/slett`, `/kvittering/1/linje/1/{rett,godkjenn,forkast}`, `/kvittering/1/godkjenn`, `/forbruk/angre/2`, `/forbruk/stadfest` med `vare_id=1` (mengd og `sett_til_null`) | 404 på alle; A si vare og kvittering var uendra etterpå |
| Linje frå ei anna kvittering | B: `POST /kvittering/<B sin>/linje/<A si linje>/forkast` | 404 |
| Forfalska kapsel (S1) | Usignert base64 `{"brukar_id":1}`, med falsk signatur, med endra siste teikn, og signert med feil nøkkel | 303 → `/logg-inn` på alle fire |
| Kapselflagg | `Set-Cookie` | `httponly; samesite=lax; Max-Age=1209600` (ikkje `Secure`, sjå SEC-2) |
| Hemmeleg nøkkel | `config.py:37` | Tilfeldig `token_urlsafe(48)` når `SECRET_KEY` manglar, med åtvaring i loggen |
| Sesjonsfiksering | Kapsel før og etter innlogging | `session.clear()` ved innlogging og registrering, og ny signert kapsel (ulik). Sidan sesjonen ligg i kapselen, kan ein angripar ikkje plante ein ID |
| Opne redirect | `/logg-inn?next=https://evil.example`, `/?next=//evil.example`, `//evil.example/` | Ingen `next`-parameter finst; alle redirectar går til faste interne stiar (`/lager`, `/logg-inn`) |
| Brute force (S2) | 6 feil forsøk, deretter rett passord | 400 «for mange forsøk» (sjå SEC-5 for svakheitene) |
| Passordlagring | `brukarar.py:46` | bcrypt med `gensalt()` (kostnad 12), unikt salt. Passordet blir aldri logga |
| Passord over 72 byte (S8) | Registrering med 80 byte (`æ`×40); innlogging med 100 byte og 1 MB | 400, 400, 400 – ingen krasj og ingen trunkering |
| XSS (S4) | `grep '|safe\|Markup\|autoescape' minmat/` | Ingen treff. Jinja2 escapar automatisk `.html` |
| XSS, dynamisk | Varenamn `<script>alert(1)</script>`; forbruk `<img src=x onerror=alert(2)>` | Vist escaped (`&lt;script&gt;`) på `/lager`, i e-posten i innboksen og i forbrukslista. Ingen rå tagg i HTML |
| XSS i JS | `grep innerHTML\|eval minmat/web/static/js` | Ingen treff |
| CSRF via GET (S3) | Gjennomgang av alle `@ruter.get` | Ingen GET-rute endrar data. Sletting har eiga stadfestingsside (GET) og POST |
| SQL-injeksjon | `q=' OR 1=1--`, `q='` | 200. All SQL går via SQLAlchemy med parametrar, og ingen rå SQL-strengar |
| LIKE-escaping (B9) | `q=%`, `q=_` | 200. Søket skjer i Python med `casefold`, ikkje med `LIKE` |
| Opplasting, innhald (S5) | `\xff\xd8\xff<html><script>…` som `x.html`; `GIF89a` | 400 på begge (magiske bytar og deretter mock-gjenkjenning). Filnamnet er alltid `token_hex(16)+.jpg/.png` |
| Opplasting, sti | Filnamn `../../x.jpg` | 400 (`sjekk_filnamn`). Namnet blir uansett aldri brukt til lagring |
| Opplasting, storleik | 11 MB | 400 på 0,2 s; delvis fil sletta |
| Servering av `uploads/` | `GET /uploads/`, `/uploads/x.jpg` | 404 – mappa er ikkje montert |
| Stigar | `/static/../minmat-testagentar.db`, `/static/..%2f..%2fconfig.py`, rå `GET /skann/eksempel/..` | 404, 404, 404. `eksempelfil` godtek berre eksakte mappenamn frå lista |
| E-posthovud (S7) | Varenamn `Mjølk\r\nBcc: x@evil.example`, gjort lita slik at varsel blir sendt | Emnet blei `MinMat: Mjølk Bcc: x@evil.example er lita` på éi linje. `rens_linje` og `_rens_hovud` fjernar kontrollteikn |
| Éin endringsveg (AD-2) | `grep -rn "beholdning_milli\s*=" minmat scripts` | Berre `minmat/tenester/lager.py:91` (i `juster`). Alle andre (forbruk, angre, kvittering, endre) kallar `lager.juster` |
| Forbruk kan ikkje auke lageret (B3) | `brukte -2 stk mjølk`, `brukte minus 2 mjølk`, `fekk 5 mjølk`; stadfest med `-1`, `0`, `1e3` | 400 på alle. `les_mengd` avviser negative tal, `_trekk` trekkjer berre frå, og beholdninga var uendra (0) |
| KI-svar mot andre brukarar (P2) | Kodelesing av `kvittering.opprett` og `forbruk.registrer` | `brukar_id` kjem alltid frå sesjonen. KI-svaret har berre `tekst/antal/sikkerheit` eller eit varenamn som må finnast i lista til brukaren (`extra="forbid"`) |
| Prompt-injeksjon (P1) | Kodelesing av `ki_gemini.py` | Ingen DB- eller miljødata i kallet; lange siffersekvensar blir fjerna frå svaret. Råsvaret blir ikkje logga (sjå SEC-8 for restrisiko) |
| KI- og e-postfeil (FR21, M9) | Kodelesing av `varsling.vurder` og `GeminiKiTolkar._kall` | Alle unntak frå sendaren blir fanga og logga, og lageret blir oppdatert likevel. Alle Gemini-feil blir `DomeneFeil` med melding til brukaren. Mock med ukjent bilde gir 400 og ikkje krasj |
| Store KI-svar (S6) | Kodelesing | Maks 100 linjer à 200 teikn og `antal` i ±99, validert før bruk. Tidsgrense 30 s |
| Samtidige skrivingar (S9) | 60 samtidige `POST /vare/1` (20 trådar) | 60 × 303, ingen `database is locked` (WAL + `busy_timeout=10000`) |
| Dobbel godkjenning (S9) | 10 samtidige `POST /kvittering/4/godkjenn` | Nøyaktig éin gjekk til `/lager`, dei ni andre fekk melding om at kvitteringa alt var godkjend (atomisk `UPDATE … WHERE status=…`) |
| Hemmelegheiter i repo | `git log --all -p \| grep -iE "AIza…\|SECRET_KEY=…\|GEMINI_API_KEY=…\|BEGIN PRIVATE"`; `git log --all --name-only \| grep '\.env$\|\.db$'` | Berre testnøkkelen `"test-nokkel-som-berre-finst-i-testane"` og `"nokkel"` i testar. Ingen `.env` eller database er committa. `.gitignore` dekkjer `.env*`, `*.db` og `uploads/` |
| Personopplysningar i `testdata/` | Bilde 01 opna; `kjelde.txt` for alle 20; søk etter `Exif` | Alle 20 er merkte `SYNTETISK`. Kvitt.nr., kasserar, kort og ref.-kode er sladda med svarte felt. Ingen EXIF-data. Butikkadressene er offentlege |
| API-dokumentasjon | `docs_url=None, redoc_url=None, openapi_url=None` | `/docs` og `/openapi.json` er slått av |
| Feilsider | 500-svar | Generisk «Internal Server Error» utan traceback til klienten |

## 4. pip-audit

Eige venv i scratchpad (`sikkerheit/pa`): `pip-audit -r requirements.txt --desc`

```
No known vulnerabilities found
```

Alle 13 pakkar er låste til eksakte versjonar i `requirements.txt` (fastapi 0.168.1, starlette 1.10.0, uvicorn 0.57.0, Jinja2 3.1.6, SQLAlchemy 2.1.10, pydantic 2.14.4, python-multipart 0.0.34, bcrypt 5.1.0, itsdangerous 2.2.0, google-genai 3.9.0, pytest 9.2.0, httpx 0.29.0, tzdata 2026.6). Merk: transitive avhengigheiter er ikkje låste, så pip-audit har berre sjekka dei direkte. Vurder `pip-compile` eller ei lås-fil før publisering.

## 5. Stadfesting av rettingar

Dato: 2026-12-15. Sjekka mot commit `11255ac` (rettingane kom i `7ca73ac` og `11255ac`), med appen køyrande på `http://127.0.0.1:8771` (`AI_MODE=mock`, `EMAIL_MODE=log`, eigen database). Same angrep som i seksjon 2 blei køyrde på nytt med skriptet `sikkerheit2/stadfest.py` i scratchpad (utdata i `sikkerheit2/ut1.txt`). Det som berre gjeld live-KI, SMTP eller oppstart, er stadfesta med kodelesing og `pytest tests/test_sikkerheit.py tests/test_ki_gemini.py` (16 relevante testar grøne). Ingen kode er endra.

| ID | Retta i commit | Stadfesta (test og svar) | Status |
|---|---|---|---|
| SEC-1 | `7ca73ac` (`11255ac`: docstring) | Registrering med `12345678`, `password`, `aaaaaaaa`, `demo1234`, `abababab`, `Password1` → 400 «Passordet er for vanleg». Men `qwerty12`, `passord2026` og passord lik e-postadressa → 303. Demopassordet er no `MinMat-demo-2026` | Delvis |
| SEC-2 | `7ca73ac` | `HTTPS_ONLY` finst i `config.py`, `.env.example` og README; `test_sec2_https_only_kan_slaast_paa` grøn. Standard er framleis `false`: `Set-Cookie: …; httponly; samesite=lax` utan `Secure`. README åtvarar mot HTTP via lokal IP | Stadfesta retta (for lokal versjon; HTTPS ved publisering) |
| SEC-3 | `7ca73ac` | `POST /vare/1` med `Origin: http://evil.example`, `http://127.0.0.1:9999`, `null`, `http://localhost:8771` og `Referer: http://127.0.0.1:9999/…` → 403 på alle, og beholdninga blei ikkje endra. `POST /vare/1/slett` frå `:9999` → 403. Same opphav → 303 | Stadfesta retta |
| SEC-4 | – | Logg inn, ta vare på kapselen, logg ut (303), `GET /lager` med gammal kapsel → 200 | Dokumentert avgrensing |
| SEC-5 | – | 6 feil forsøk, deretter rett passord → 400 «for mange forsøk». Inga sperre per IP | Dokumentert avgrensing |
| SEC-6 | `7ca73ac`, `11255ac` (logging) | `beholdning`/`mengd` på 5000 siffer → 400; `1234567890` → 400. `GET /vare/`, `/kvittering/`, `/innboks/` og `POST /forbruk/angre/` med 20 siffer → 404; `vare_id` på 30 siffer i `/forbruk/stadfest` → 404. Ingen traceback i serverloggen, berre `WARNING … OverflowError på …` | Stadfesta retta |
| SEC-7 | `7ca73ac` | `GET /lager` har `Content-Security-Policy: default-src 'self'; … frame-ancestors 'none'; base-uri 'none'`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`. Malane har ingen inline `style`/`script`, så CSP-en bryt ingenting | Stadfesta retta (sjå merknad 2) |
| SEC-8 | `7ca73ac` | `ki_gemini.py`: instruksen går no i `GenerateContentConfig(system_instruction=…)`, berre bildet/meldinga i `contents`. README seier at bilete blir sende til Google i live-modus. `test_ki_gemini.py` grøn | Stadfesta retta (kode og test; live ikkje køyrt) |
| SEC-9 | `7ca73ac`, `11255ac` (K6) | `rydd_gamle_bilete` slettar no bilete til ikkje-godkjende kvitteringar eldre enn 24 timar og foreldrelause filer i `uploads/`; køyrer ved oppstart. `test_sec9_gamle_ikkje_godkjende_bilete_blir_sletta` grøn | Stadfesta retta (kode og test) |
| SEC-10 | `7ca73ac` | `epost_smtp.py` kastar feil når tenaren ikkje tilbyr STARTTLS, og brukar `SMTP_SSL` på port 465. `test_sec10_smtp_utan_starttls_sender_ikkje` grøn | Stadfesta retta (kode og test) |
| SEC-11 | `7ca73ac` | `POST /skann` på 11 MB → 413 på 0,02 s, 100 MB → 413 på 0,12 s (før var det 400 etter 1,1 s). Men same opplasting med `Transfer-Encoding: chunked` (utan `Content-Length`): 11 MB → 400 på 0,12 s, 100 MB → 400 på 0,64 s, altså blir heile kroppen framleis lesen | Delvis |

**Ingenting nytt er opna (sjekk av vanleg bruk):** Med `Origin` eller `Referer` frå same side gav `POST /logg-inn`, `/lager/ny`, `/vare/1`, `/forbruk`, `/logg-ut` og `/skann` (ekte kvittering 01) alle 303 som før. Skjema frå nettlesaren blir altså ikkje stoppa. Ingen nye 500-feil i serverloggen under heile køyringa.

**Merknader:**
1. **SEC-1, rest:** Blokklista har 56 passord (forslaget var om lag 10 000), og passord lik e-postadressa eller lokaldelen blir ikkje avvist. Låg risiko så lenge appen berre lyttar på 127.0.0.1. Tilråding: større liste frå SecLists og sjekk mot e-post. Demopassordet står framleis i README med vilje.
2. **SEC-7, rest:** Svar som mellomlaget sjølv lagar (403 ved framandt opphav, 413 ved for stor fil), manglar tryggleikshovuda fordi dei blir returnerte før hovuda blir sette. Det er rein tekst utan innhald frå brukaren, så risikoen er ubetydeleg.
3. **SEC-3, rest:** POST utan både `Origin` og `Referer` blir sleppt gjennom (303). Moderne nettlesarar sender alltid `Origin` på POST frå ei anna side, så dette gjeld berre svært gamle nettlesarar. Saman med `SameSite=Lax` er vernet godt nok for ein lokal app.
4. **SEC-3, ved publisering:** Sjekken samanliknar `Origin` med skjema og vert frå førespurnaden. Bak ein omvend proxy med HTTPS må uvicorn få rett skjema (`--proxy-headers` og `--forwarded-allow-ips`), elles blir alle POST-ar avviste med 403 fordi `https://…` ikkje er lik `http://…`. Det er ei driftsfelle, ikkje eit sikkerheitshol.
5. **SEC-11, rest:** Ein innlogga brukar med eit skript kan framleis sende store opplastingar med `chunked`-overføring, som blir lagra mellombels før appen avviser dei. Nettlesarar sender alltid `Content-Length` ved skjema. Tilråding: avvis `chunked` på `/skann`, eller tel bytar i ein ASGI-straum og stopp ved 10 MB. Ved publisering kan `client_max_body_size` i proxyen ta dette.
