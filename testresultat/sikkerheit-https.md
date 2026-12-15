# Sikkerheitsgjennomgang av MinMat, runde 2 (HTTPS)

Dato: 2026-12-15. Gjennomgått commit `3ebd985` på `main`. Appen køyrde på `https://127.0.0.1:8443` med sjølvsignert sertifikat, `HTTPS_ONLY=true`, `AI_MODE=mock`, `EMAIL_MODE=log` og eigen database.
Metode: kodelesing av det som er nytt eller endra sidan runde 1 (`/malform`, `omsetjing.py`, `vareveljar.js`, einingsregelen, `ikon.py`, `lag_sertifikat.py`, `mal_live.py`, `testbrukarar.py`). Deretter dynamiske testar med eigne brukarar, `openssl s_client` mot TLS, søk i git-historikken og `pip-audit`. Skripta ligg i scratchpad under `sikkerheit3/` (`t1.py` autorisasjon, `t2.py` målform, CSRF og sesjon, `t3.py` XSS og malinjeksjon, `t4.py` opplasting og tilgjengelegheit, `t5.py` einingar og tal, `redos.py` omsetjingsmønster).
Rolle: rapporterer, rettar ikkje. Ingen kode, testar, konfigurasjon eller server er endra eller starta på nytt.

## 1. Samandrag

HTTPS-oppsettet held: berre TLS 1.2 og 1.3 blir godtekne, alle chiffer har framoverløyndom og AEAD eller SHA-2, og kapselen har `Secure`, `HttpOnly` og `SameSite=Lax`. Den private nøkkelen har aldri vore i git.
Isolasjonen mellom brukarar held òg. Alle 22 forsøk med ID-ar frå ein annan brukar gav 404, også når linjer og kvitteringar frå to brukarar blei blanda. Ingen data blei endra. `/malform` let seg ikkje bruke til open redirect, og malinjeksjon gjennom omsetjinga let seg ikkje gjere. Det same gjeld XSS i `<datalist>`, flash-meldingar og stadfestingskort.
Det finst ingen kritiske, høge eller middels funn. To låge funn er nye: ein 500-feil som SEC-6 ikkje fanga, og at HTTPS-oppskrifta i README opnar appen for heile lokalnettet, der demokontoen har kjent passord.

| Alvorsgrad | Tal | Funn |
|---|---|---|
| Kritisk | 0 | – |
| Høg | 0 | – |
| Middels | 0 | – |
| Låg | 3 | HTTPS-1 500-feil i `/forbruk/stadfest`, HTTPS-2 HTTPS-oppskrifta lyttar på alle nett med kjent demopassord, HTTPS-3 gammal HTTP-instans på `0.0.0.0:8000` |
| Info | 4 | HTTPS-4 til HTTPS-7 |

**Samanlikning med runde 1:**

| | Runde 1 (`7b94a81`, HTTP) | Runde 2 (`3ebd985`, HTTPS) |
|---|---|---|
| Kritisk / høg | 0 / 0 | 0 / 0 |
| Middels | 3 (SEC-1, SEC-2, SEC-3) | 0. SEC-2 er løyst når appen køyrer med HTTPS, og SEC-3 (sjekk av opphav) held over HTTPS |
| Låg | 8 | 3 nye. SEC-4 og SEC-5 er framleis dokumenterte avgrensingar (stadfesta uendra) |
| Isolasjon (F8) | 14 forsøk, alle 404 | 22 forsøk, også blanda ID-ar, alle 404 |
| `pip-audit` | ingen sårbarheiter | ingen sårbarheiter, òg med `cryptography` 51.0.1 |

## 2. Funn

### HTTPS-1 – 500-feil i `/forbruk/stadfest` ved Unicode-siffer og svært lange ID-ar
- **Alvorsgrad:** låg
- **CIA:** tilgjengelegheit
- **Fil og linje:** `minmat/web/ruter/forbruk.py:69` (`vare_id.isdigit()`) og `:76` og `:81` (`int(vare_id)`)
- **Steg for å få feilen fram att:** Logg inn, og send `POST /forbruk/stadfest` med `tekst=x&mengd=1` og
  1. `vare_id=²` (hevd 2). `str.isdigit()` godtek `²`, men `int("²")` kastar `ValueError: invalid literal for int()`, og svaret blir **500**.
  2. `vare_id` med 5000 siffer. `isdigit()` er sann, men `int()` kastar `ValueError: Exceeds the limit (4300 digits)`, og svaret blir **500**.
  Begge står med full traceback i serverloggen. SEC-6 fanga berre `OverflowError` (30 siffer gir no 404, stadfesta), ikkje `ValueError`. Til samanlikning gir `vare_id=١` (arabisk 1) 404, og `0x10`, `1e3`, `-1` og `" 1"` gir 400.
- **Konsekvens:** Berre det eine kallet feilar, og appen held seg oppe. Det krev innlogging.
- **Forslag til retting:** Byt sjekken på linje 69 med `if not re.fullmatch(r"[0-9]{1,18}", vare_id):`, eller `vare_id.isascii() and vare_id.isdigit() and len(vare_id) <= 18`. Då gir begge 400 med stadfestingskortet. Legg til ein test med `²` og 5000 siffer.

### HTTPS-2 – HTTPS-oppskrifta i README lyttar på alle nett, og demopassordet er offentleg
- **Alvorsgrad:** låg
- **CIA:** konfidensialitet, integritet
- **Fil og linje:** `README.md:67` og `:69` (`--host 0.0.0.0`), `README.md:30` og `scripts/seed.py:29` (demokonto med kjent passord)
- **Steg for å få feilen fram att:** Start appen slik README seier (det er slik testserveren køyrer: `Uvicorn running on https://0.0.0.0:8443`). Frå ei anna adresse på maskina: `curl --cacert sertifikat/minmat-sertifikat.pem -X POST https://172.20.10.3:8443/logg-inn -H "Origin: https://172.20.10.3:8443" -d "epost=demo@minmat.no&passord=Kjokken-Lager-2026"` gir **303** og ein gyldig kapsel. Det same gjeld `10.5.0.2`. Alle på same nett, til dømes eit kafé-nett eller eit delt nett, kan logge inn som demo, endre eller slette data, og registrere eigne kontoar og laste opp filer.
- **Vurdering:** Runde 1 sa at det kjende demopassordet er «greitt så lenge appen berre lyttar på 127.0.0.1» (SEC-1). Den einaste HTTPS-oppskrifta bind no alltid til alle grensesnitt, òg når brukaren berre vil ha HTTPS lokalt. TLS vernar trafikken, men ikkje mot innlogging med kjent passord. Data er matlager, så skaden er avgrensa.
- **Forslag til retting:**
  1. Bruk `--host 127.0.0.1` i oppskrifta, og vis `--host 0.0.0.0` som eit eige steg for mobiltest «på eit nett du stolar på».
  2. Skriv i README at demokontoen ikkje skal finnast i ein database som blir opna på lokalnettet, eller la `seed.py` lage eit tilfeldig passord når det får `--lan`. Alternativt: ikkje køyr `seed` mot den vanlege databasen.

### HTTPS-3 – Ein eldre MinMat-instans køyrer over HTTP på `0.0.0.0:8000` og gir 500
- **Alvorsgrad:** låg (driftsfunn i testmiljøet, ikkje i koden)
- **CIA:** konfidensialitet, tilgjengelegheit
- **Fil og linje:** – (prosess 102052: `.venv\Scripts\python.exe -m uvicorn minmat.main:app --host 0.0.0.0 --port 8000`)
- **Steg for å få feilen fram att:** `netstat -ano | grep LISTEN` viser `0.0.0.0:8000`. `curl http://127.0.0.1:8000/logg-inn` gir **500** `Internal Server Error`, medan `/static/css/app.css` gir 200. Instansen køyrer truleg gammal kode i minnet mot nyare malar. Han er nådd frå lokalnettet over HTTP, så eit passord som blir skrive inn der, går i klartekst (SEC-2). Instansane på `127.0.0.1:8770` og `:8771` er berre på loopback.
- **Forslag til retting:** Stopp gamle instansar etter testøkter. Testskripta og agentprompta bør bruke `--host 127.0.0.1` når mobiltest ikkje er målet.

### HTTPS-4 – Origin-sjekken stoler på `Host`-hovudet (info)
- **Alvorsgrad:** info
- **CIA:** integritet
- **Fil og linje:** `minmat/main.py:41–45` (`_same_opphav` samanliknar med `request.url.netloc`, som kjem frå `Host`)
- **Steg:** `POST /malform` og `POST /vare/<id>` med `Origin: https://evil.example` og `Host: evil.example` gir 303. Utan endra `Host` gir same `Origin` 403.
- **Vurdering:** Ein nettlesar kan ikkje setje `Host` fritt. Det einaste realistiske scenariet er DNS-rebinding, der `evil.example` blir peika til 127.0.0.1. Over HTTPS stoppar sertifikatet det, fordi det ikkje gjeld `evil.example`. Over HTTP (standard) får sida likevel ikkje kapselen til offeret, fordi kapselen høyrer til `127.0.0.1`. Konsekvensen er derfor berre uinnlogga handlingar.
- **Forslag til retting:** Legg til `TrustedHostMiddleware` med `localhost`, `127.0.0.1` og IP-ane frå sertifikatet, eller samanlikn `Origin` med `BASE_URL` i staden for `Host`.

### HTTPS-5 – TLS 1.2 godtek CBC-chiffer (info)
- **Alvorsgrad:** info
- **CIA:** konfidensialitet
- **Fil og linje:** oppstartskommandoen i `README.md:67`/`:69` (ingen `--ssl-ciphers`)
- **Steg:** `openssl s_client -tls1_2 -cipher <chiffer>` mot porten: `ECDHE-ECDSA-AES256-GCM-SHA384`, `ECDHE-ECDSA-CHACHA20-POLY1305`, `ECDHE-ECDSA-AES128-GCM-SHA256`, `ECDHE-ECDSA-AES256-SHA384` og `ECDHE-ECDSA-AES128-SHA256` blir godtekne. Dei to siste er CBC. Alle har ECDHE (framoverløyndom), og ingen svake chiffer (RC4, 3DES, NULL, EXPORT, RSA-nøkkelutveksling) blir godtekne.
- **Vurdering:** CBC med SHA-2 i TLS 1.2 har ingen kjend praktisk utnytting, men Mozilla «intermediate» tek dei ikkje med.
- **Forslag til retting:** Legg til `--ssl-ciphers "ECDHE+AESGCM:ECDHE+CHACHA20"` i oppskrifta. Ingen nettlesar treng CBC her.

### HTTPS-6 – Innhaldet i sesjonskapselen kan lesast (info)
- **Alvorsgrad:** info
- **CIA:** konfidensialitet
- **Fil og linje:** `minmat/main.py` (`SessionMiddleware` signerer, men krypterer ikkje)
- **Steg:** Base64-dekoding av kapselen etter innlogging gir `{"malform": "nb", "brukar_id": 2, "flash": ["Du er logga inn."]}`. Flash-meldingar kan innehalde varenamn.
- **Vurdering:** Kapselen er no `Secure` og `HttpOnly`, så berre den som alt har maskina eller nettlesaren, kan lese han. Signaturen held (sjå seksjon 3).
- **Forslag til retting:** Ingen tiltak no. Kjem det noko hemmeleg i sesjonen, bør det lagrast på tenaren.

### HTTPS-7 – `scripts/testbrukarar.py` kan ikkje køyrast mot HTTPS utan å slå av sertifikatsjekken (info)
- **Alvorsgrad:** info
- **CIA:** integritet
- **Fil og linje:** `scripts/testbrukarar.py:680` (`httpx.Client(...)` utan `verify`), `:784` (berre `--url`)
- **Vurdering:** Mot `https://127.0.0.1:8443` feilar skriptet på det sjølvsignerte sertifikatet. Den lettaste «rettinga» er `verify=False`, og det bør ikkje bli vanen.
- **Forslag til retting:** Legg til `--cacert` (standard `sertifikat/minmat-sertifikat.pem` når URL-en byrjar på `https://`) og send det som `verify=`.

## 3. Testa og halde

| Område | Test | Resultat |
|---|---|---|
| TLS-versjonar | `openssl s_client -tls1`, `-tls1_1` med `@SECLEVEL=0` | Tenaren bryt sambandet (ingen handtrykk). TLS 1.2 og 1.3 blir godtekne |
| TLS 1.3-chiffer | `-ciphersuites` kvar for seg | `AES_128_GCM`, `AES_256_GCM`, `CHACHA20_POLY1305`. `AES_128_CCM` blir avvist |
| Sertifikat | `openssl x509 -text` | ECDSA P-256, `ecdsa-with-SHA256`, `CA:FALSE` (kritisk), EKU `serverAuth`, SAN `localhost`, `127.0.0.1`, `::1`, `10.5.0.2`, `172.20.10.3`. Gyldig 15.12.2026–16.01.2028 (397 dagar, innanfor grensa på 398). Ingen `keyUsage`-utviding, men nettlesarar krev det ikkje |
| Kapselflagg | `Set-Cookie` etter innlogging | `path=/; Max-Age=1209600; httponly; samesite=lax; secure` |
| Blanda innhald | `grep` etter `http://` i malar og statiske filer, CSP | Ingen eksterne ressursar. CSP er `default-src 'self'`, så `http://`-ressursar blir uansett blokkerte |
| HSTS | Svarhovud | Manglar, og det er rett for denne bruken. Nettlesarar ignorerer HSTS på IP-adresser (RFC 6797 §8.1), og HSTS på `localhost` ville tvinge alle lokale utviklingsportar over til HTTPS. Bør på ved publisering med domene |
| HTTP mot HTTPS-porten | `curl http://127.0.0.1:8443/` | Sambandet blir brote (`Invalid HTTP request`), så ingenting går i klartekst |
| Privat nøkkel | `git log --all -p \| grep "BEGIN .*PRIVATE KEY"`, `git ls-tree` i alle commits, `git check-ignore` | 0 treff. Ingen `.pem`, `sertifikat/` eller `.env` i nokon commit. `sertifikat/` og `*.pem` er ignorerte (`.gitignore:69`). ACL på nøkkelfila: berre SYSTEM, Administrators og brukaren |
| F8, GET | B hentar `/vare/A`, `/vare/A/slett`, `/kvittering/A`, `/innboks/A` | 404 på alle |
| F8, POST | B sender `/vare/A`, `/vare/A/slett`, `/forbruk/angre/A`, `/forbruk/stadfest` med vara til A (mengd og `sett_til_null`), `/kvittering/A/godkjenn`, `/kvittering/A/linje/A/{rett,godkjenn,forkast}` | 404 på alle |
| Blanda ID-ar | `/kvittering/B/linje/A/*` (B), `/kvittering/A/linje/B/*` (både A og B), for `rett`, `godkjenn` og `forkast` | 404 på alle 12. Vare og kvittering til A var uendra etterpå, og linja til B fanst framleis |
| Store ID-ar (SEC-6) | `/vare/<30 siffer>` | 404 (stadfesta retta). 5000 siffer i sti gir 422 |
| Open redirect via `neste` | `https://evil.example`, `//evil.example`, `/\evil.example`, `http:/evil.example`, `/\r\nSet-Cookie: …` | `Location: /lager` |
| Open redirect, variantar | `/%2F%2Fevil.example`, `/%5Cevil…`, `/\x0b/…`, `/\x00/…`, `/ /…`, `/　/…`, `/／/…`, `/∕…`, `/@evil.example`, `/.//evil.example` | Alle blir relative stiar på same vert. Starlette prosentkodar kontrollteikn og ikkje-ASCII (`/%0B/evil.example`, `/%E3%80%80/…`), så nettlesaren kan ikkje tolke dei som `//` |
| Injeksjon i sesjonen via `/malform` | `malform` = `xx`, `nb\r\n`, `<script>`, 10 000 teikn | Ignorert. `lang` blir verande `nb`, og kapselen er 79 teikn. Berre `nn`/`nb` blir lagra |
| Målform ved innlogging | Kapsel før og etter innlogging | Før: `{"malform": "nb"}`. Etter: ny kapsel med `malform`, `brukar_id` og `flash`. Alt anna blir tømt, så fiksering er ikkje mogleg. Ein kapsel med berre målform gir 303 til `/logg-inn` |
| Forfalska kapsel | `brukar_id` endra til 1 med gammal signatur | 303 til `/logg-inn` |
| SEC-4 | Gammal kapsel etter utlogging | 200 (uendra, dokumentert avgrensing) |
| CSRF, framandt opphav | `Origin` = `null`, `https://127.0.0.1:9999`, `http://127.0.0.1:8443` (anna skjema), `https://localhost:8443`, `https://127.0.0.1:8443.evil.example`, `https://x@127.0.0.1:8443`; tom `Origin` med `Referer` frå evil; berre `Referer` frå evil | 403 på både `/malform` og `/vare/<id>` |
| CSRF, same opphav | `Origin` med store bokstavar, `Referer` frå same side | 303 (rett) |
| CSRF utan hovud | Verken `Origin` eller `Referer` | 303. Dette er SEC-3-resten frå runde 1. Moderne nettlesarar sender alltid `Origin` på POST frå andre sider |
| Malinjeksjon i omsetjinga | Varenamn `{namn.__class__.__mro__}`, `{0}{1}%s%(x)s`, `{{7*7}}` i nynorsk og bokmål, på lager, vare, slettesida, forbruk, stadfestingskort, flash og søk | Ingen evaluering. Formatstrengane kjem alltid frå `ORDBOK` eller faste malar, og brukardata går berre inn som verdiar (`omsetjing.py:249` og `:251`). Jinja evaluerer ikkje `{{…}}` i data |
| Mønster som etterliknar omsetjinga | Varenamn `Mjølk: 1 → 2 stk` og `x er sletta.` på bokmål | Blir berre omsett som tekst, utan nokon verknad |
| ReDoS i omsetjingsmønstra | 32 mønster med `.+?`, inndata på 500 teikn med mange `: `, ` → `, ` er lita: ` | Under 3 ms per kall |
| XSS, lagra og reflektert | `"><img src=x onerror=…>`, `</option></select><script>`, `a' onmouseover='…'` som varenamn, i forbruk og i `q` | Ingen rå taggar på nokon side, verken i `<option>`, `data-`-attributt, flash-melding eller stadfestingskort |
| DOM-XSS i vareveljaren | `vareveljar.js` | Brukar berre `textContent`, `value`, `cloneNode` og `createElement`. Ingen `innerHTML`. `data-sok` kjem frå `t()` med fast tekst |
| Ikonfilter | `kategori_klasse` | Kategorien kjem frå katalogen eller er «Anna». Brukaren kan ikkje setje han, og verdien blir escapa av Jinja. Berre `meieri` og `anna` dukka opp |
| E-posthovud | Varenamn `<b>x</b>\r\nBcc: e@evil.example`, gjort lita | Ingen rå `<b>` i innboksen og ingen `Bcc` på eiga linje |
| Einingsregel, store tal | `åt 99999 banan` gir 17999,82 kg, `åt 100000 banan` gir 18000, `åt 999999999 banan` gir 400; `brukte 10^21 egg` gir 400; `99999 kg kvitost` (har 1 kg) gir 0 kg og avviksmelding; stadfest `99999999,999` gir 400 | Ingen overflyt (Python-heiltal og `\d{1,9}`, maks 100 000). Beholdninga blei aldri negativ |
| Negative tal og null | `brukte -1 egg`, `brukte - 1 egg`, `brukte 0 egg`, `0,0001 l`, `0,5 g` | 400 på alle |
| Opplasting, innhald | JPEG-magi og HTML, PNG og ZIP (polyglot), SVG med `onload` | 400 på alle |
| Opplasting, filnamn | Ekte JPEG som `x.html` | Godteke, men lagra som `<token_hex>.jpg`. Filnamnet blir aldri brukt |
| Dobbel opplasting | Same fil to gonger, `hald-fram` to gonger | Val om å halde fram (B8). Andre `hald-fram` med tom sesjon gir 303 til `/skann` |
| Servering av bilete | `/uploads/`, `/static/../uploads`, `/static/%2e%2e/%2e%2e/.env`, `/static/..%5c..%5c.env` | 404 på alle |
| Store kroppar, chunked | 50 MB utan `Content-Length` mot `/skann` (innlogga), `/logg-inn`, `/registrer` og `/malform` (uinnlogga) | 400 på 0,14–0,35 s. Sjå merknad 1 |
| Store skjema | 200 000 felt (urlencoded), 5000 felt (multipart), øydelagd multipart, ugyldig UTF-8, `text/plain`, dobbelt felt | 400 på alle, under 0,1 s |
| Samtidige innloggingar | 40 parallelle innloggingar (bcrypt) | Alle 303, maks 1,17 s. `GET /logg-inn` svarte på 0,10 s medan dei køyrde |
| Sperre (SEC-5) | 6 feil forsøk mot ein annan konto, deretter rett passord | 400 (uendra, dokumentert avgrensing) |
| `mal_live.py` | Kodelesing | Skriv berre filnamn, treff og tid. Nøkkelen blir aldri skriven ut. Feil frå Gemini blir gjort om til faste meldingar (`ki_gemini.py:215–225`, `from None`) |
| `testbrukarar.py` | Kodelesing | Skriv ut svarstatus og utdrag av sider, ikkje kapslar. Fast testpassord `testpassord123` (berre testbrukarar) |
| `lag_sertifikat.py` | Kodelesing | Ny nøkkel kvar gong (P-256), lagra som PKCS8 utan passord i ei ignorert mappe. `chmod 600` gjer ingenting på Windows, men arva ACL er avgrensa til brukaren |
| Hemmelegheiter | `git log --all -p` etter `BEGIN … PRIVATE`, `AIza…`, `AQ.…`, `SECRET_KEY=`; `testresultat/`, `.logs/`, serverloggen | Ingen nøklar. `.env` har berre `GEMINI_API_KEY`, er ikkje spora i git og blir ikkje lesen ut nokon stad. Serverloggen inneheld ingen passord, berre stiar, statuskodar og avviste opphav |
| 500-feil i serverloggen | Etter alle testane | Berre dei to som er omtalte i HTTPS-1 |

**Merknader:**
1. **SEC-11 ser ut til å vere betre enn sist.** I runde 1 blei 100 MB med `chunked` lesen heilt før avvisinga (0,64 s). No gir 50 MB 400 på 0,35 s mot `/skann` og 0,15 s mot skjema utan innlogging. Starlette avgrensar truleg delane. Kodestien i `kvittering.py:63–96` er uendra, så eg har ikkje stadfesta grensa med ei fil som er større enn minnet.
2. **Forbrukstolking (ikkje sikkerheit):** `brukte 1e9 egg` trekte 1 egg, fordi «e9 egg» blei kopla til egg. `brukte 2 2 egg` trekte 2. Det gjeld berre eigne data og har ingenting med tryggleik å gjere, men det kan vere verdt ein test.
3. **Einingsregelen:** Forslaget (`stykk × pakning`, `forbruk.py:119`) blir ikkje avgrensa til 100 000. Det er ufarleg, fordi stadfestinga går gjennom `les_mengd`, men ei vare med stor pakning kan gi eit forslag som ikkje kan stadfestast.

## 4. pip-audit

Eige venv i scratchpad (`sikkerheit3/pa`, Python 3.15): `pip-audit -r requirements.txt --desc`

```
No known vulnerabilities found
```

Alle 14 pakkane er låste til eksakte versjonar, no også `cryptography==51.0.1` (OpenSSL 3.5.9 i `ssl`-modulen). Transitive avhengigheiter er framleis ikkje låste (sjå runde 1).

## 5. Stadfesting av rettingar


Stadfesta 2026-12-15 ca. kl. 04:25 av orkestratoren (Claude), ikkje av sikkerheitsagenten. Kommandoane under blei køyrde mot ein ny HTTPS-instans med rettingane (`uvicorn … --host 127.0.0.1 --port 8443 --ssl-ciphers "ECDHE+AESGCM:ECDHE+CHACHA20"`). Rettingane er godkjende av Magnus.

| ID | Status | Bevis |
| --- | --- | --- |
| HTTPS-1 | **Stadfesta retta** | `POST /forbruk/stadfest` med `vare_id=²` og med 5000 siffer gir **400**, ikkje 500. `forbruk.py` godtek berre `[0-9]{1,9}`. Testen er `test_https_1_rare_siffer_gir_ikkje_500`. |
| HTTPS-2 | **Stadfesta retta** | README brukar `--host 127.0.0.1`. `0.0.0.0` er forklart som berre for mobiltest på eit nett du stolar på. `netstat` viser at instansen lyttar på `127.0.0.1:8443`. Testen er `test_https_2_readme_brukar_127_som_standard`. |
| HTTPS-3 | **Stadfesta retta** | Alle gamle testinstansar (8000–8003, 8770/8771, 8780/8781, 8790) er stoppa. `netstat` viser berre 8443. |
| HTTPS-4 | Dokumentert | README: opphavssjekken går mot `Host`, og `Host` må vere rett bak ein proxy |
| HTTPS-5 | **Stadfesta retta** | `openssl s_client -tls1_2 -cipher AES128-SHA / ECDHE-RSA-AES128-SHA / ECDHE-ECDSA-AES128-SHA` blir avvist (handtrykket feilar). TLS 1.2 forhandlar `ECDHE-ECDSA-AES256-GCM-SHA384`, TLS 1.3 forhandlar `TLS_AES_256_GCM_SHA384`, og TLS 1.1 blir avvist. |
| HTTPS-6 | Dokumentert | README: kapselen er signert, ikkje kryptert, og inneheld ingen hemmelegheiter |
| HTTPS-7 | **Stadfesta retta** | `python -m scripts.testbrukarar --url https://127.0.0.1:8443 --cacert sertifikat/minmat-sertifikat.pem`: 20 samtidige brukarar over HTTPS gav **0 FEIL, F8 20 av 20 (120 forsøk gav 404) og ingen 500-feil** (`testresultat/https/`). |
| SEC-4, SEC-5 | Uendra, dokumenterte avgrensingar | Sjå README og `deferred-work.md` |

Testpakken: **393 testar grøne** etter rettingane.
