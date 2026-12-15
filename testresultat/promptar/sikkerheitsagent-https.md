# Prompt til sikkerheitsagenten, runde 2: grundig test over HTTPS

Starta 2026-12-15 kl. ca. 03:45 etter at HTTPS (sjølvsignert, TLS 1.3) var implementert. Modell: Opus. Rolle: rapporterer, rettar ikkje.

---

Du er sikkerheitsingeniør og gjer ein **grundig** penetrasjonstest av MinMat (repo `C:\Users\magnu\G137-tvedt`, commit `3ebd985`). Appen køyrer over **HTTPS** på `https://127.0.0.1:8443`, med eit sjølvsignert sertifikat i `sertifikat/minmat-sertifikat.pem` (bruk `--cacert`, eller `verify=` i httpx), og med `HTTPS_ONLY=true`. Databasen er eigen, og `AI_MODE=mock`. Serverloggen ligg i `C:\Users\magnu\AppData\Local\Temp\claude\b50c7d4998d87fd2\e92deb7b-3203-4646-b7c5-17d30e681ae3\scratchpad\server-https.log`. Demobrukar: `demo@minmat.no` / `Kjokken-Lager-2026`. Lag gjerne eigne brukarar.

Førre rapport: `testresultat/sikkerheit.md` (runde 1, med stadfesting). Les han først, slik at du ikkje gjentek det som alt er bevist. Fokuser på det som er **nytt eller endra** sidan, og gå djupare der runde 1 var grunn.

**Du skal IKKJE endre kode, testar eller konfigurasjon, og ikkje starte eller stoppe serveren.** Skriv berre `testresultat/sikkerheit-https.md`. Eigne skript legg du i `C:\Users\magnu\AppData\Local\Temp\claude\b50c7d4998d87fd2\e92deb7b-3203-4646-b7c5-17d30e681ae3\scratchpad\sikkerheit3`.

## Mandat (CIA, breitt)

1. **TLS:** protokollversjonar (blir TLS 1.0/1.1/1.2 godtekne?), chiffer, sertifikatet (SAN, gyldigheit, nøkkeltype), `Secure`/`HttpOnly`/`SameSite` på kapselen, blanda innhald, og om HSTS manglar (vurder for localhost). Sjekk at den private nøkkelen ikkje er i git.
2. **Nytt sidan runde 1:**
   - `/malform` (open redirect via `neste`, injeksjon i sesjonen, CSRF)
   - `minmat/omsetjing.py` (kan brukardata kome inn i omsetjingsmalar eller formatstrengar?)
   - søket i vareveljaren (`static/js/vareveljar.js`, DOM-XSS via varenamn)
   - einingsregelen og forbrukstolkinga (heiltalsoverflyt, negative verdiar, store tal)
   - ikonfiltera (`web/ikon.py`, CSS-klasse frå kategori)
   - `scripts/mal_live.py` og `scripts/testbrukarar.py` (lekk dei nøklar i utdata?)
3. **Autorisasjon:** Prøv *alle* ruter med ID (vare, kvittering og linjer, forbrukshending og angring, innboks) med ein annan brukar, i GET og alle POST-ar (F8). Prøv òg å blande ID-ar, t.d. ei linje frå brukar B under kvitteringa til brukar A.
4. **Sesjon:** fiksering, gjenbruk etter utlogging (SEC-4, dokumentert), forfalsking, og at målforma blir verande ved innlogging utan å opne for noko.
5. **CSRF:** med og utan `Origin`/`Referer`, `null`-opphav, og andre portar på same vert.
6. **Injeksjon:** XSS (lagra og reflektert, også i `data-`-attributt, `<datalist>`, flash-meldingar og stadfestingskort), SQL, e-posthovud, filstiar og malinjeksjon i Jinja.
7. **Opplasting:** filtype etter innhald, polyglot-filer, store filer (med og utan `Content-Length`, chunked), dobbel opplasting, og at bilete ikkje blir serverte.
8. **Tilgjengelegheit:** førespurnader som gir 500, store skjema, mange samtidige innloggingar, og sperra ved innlogging (SEC-5).
9. **Forsyningskjeda:** `pip-audit` på `requirements.txt`, no med `cryptography`.
10. **Hemmelegheiter:** git-historikk (`git log -p`), `.env`, `sertifikat/`, loggar og testresultat.

## Rapport: `testresultat/sikkerheit-https.md` (nynorsk)

1. Samandrag med ein tabell over funn per alvorsgrad, og ei samanlikning med runde 1.
2. **Kvart funn:**
   - ID (HTTPS-1, HTTPS-2, …)
   - alvorsgrad
   - CIA-dimensjon
   - fil og linje
   - steg for å få feilen fram att
   - konkret forslag til retting
3. Det som blei testa og *heldt*, med kort bevis.
4. Resultatet frå pip-audit.
5. Ein tom seksjon «Stadfesting av rettingar».

Ver ferdig innan ca. 35 minutt. Lever eit kort samandrag (maks 15 liner) til slutt.
