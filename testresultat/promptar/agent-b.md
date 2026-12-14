# Agent B: Epic 3 og 4, forbruk og varsling (story 3.1–3.4 og 4.1–4.3)

Les `testresultat/promptar/agent-felles.md` først.

## Du eig desse filene
- `minmat/domene/forbruk_tolking.py`: `tolk_med_reglar(tekst, varer) -> ForbrukForslag | None`. Rein funksjon utan IO.
- `minmat/tenester/forbruk.py` (ny), `minmat/tenester/varsling.py` (implementer `vurder` etter AD-3) og `minmat/adapterar/epost_smtp.py` (ny, `SmtpEpostSendar(settings)`).
- `minmat/web/ruter/forbruk.py` og `minmat/web/ruter/innboks.py`. Byt ut plasshaldarane med ekte sider.
- Nye malar som byrjar på `forbruk` eller `innboks`, og malen `_siste_forbruk.html` (ein delmal som agent A sin lagerside kan inkludere seinare).
- `tests/test_forbruk.py` og `tests/test_varsling.py`.
- Seksjonane «Epic 3» og «Epic 4» i `tekstar.py` og `app.css`.

## Å byggje
- **3.1** «brukte N vare» og «åt N vare»:
  - F1 og F3, med melding om avviket.
  - B3: negative tal, 0, tom melding og over 500 teikn gir ingen endring. Forbruk kan aldri auke beholdninga.
  - B4: vara er alt 0.
  - B6: g/kg og ml/dl/l blir rekna om. Feil eining går til stadfesting.
  - B13.
  - Kopling berre mot varene til brukaren: normaliser tekst og samanlikn namn, eintal og fleirtal og bokmål og nynorsk (mjølk, melk, mjølka, egg, egga).
  - Lagre forbrukshending med `trekt_milli` lik det faktisk trekte. Tolking via `KiTolkar` frå `hent_ki` (AD-6). Mock-adapteren delegerer allereie til `tolk_med_reglar`.
- **3.2** «opp», «tom» og «ferdig» gir 0 (F2).
- **3.3** Vage mengder («litt ost») og fleirtydige varer (lett- og heilmjølk) gir eit stadfestingskort. Ingen endring før POST Stadfest. Meldingar som ikkje kan tolkast, gir teksten frå EXPERIENCE.md.
- **3.4** Angre den siste hendinga via POST (B10). «Siste forbruk» (5 siste) og «Døme på meldingar» på Forbruk-sida, og `_siste_forbruk.html` som delmal.
- **4.1** `varsling.vurder(okt, vare, sendar)` etter AD-3:
  - Lita = `beholdning <= grense` (bruk `reglar.er_lita`).
  - Send éin e-post til brukaren si e-postadresse når vara er lita og `varsel_sendt` er false. Set `varsel_sendt=True` berre når sendinga lukkast. Viss vara ikkje er lita, set `varsel_sendt=False`.
  - Feil ved sending blir logga og stoppar ikkje endringa (FR-21).
  - Emne utan CR/LF (S7). Lenkje `{settings.base_url}/lager`. F4, F5 og B5 (lik grensa; grense 0 og beholdning 0).
  - Ruter som endrar lageret, sender `sendar=Depends(hent_sendar)` vidare. Ruta di for forbruk gjer det. A sine ruter vil gjere det ved samanslåing.
- **4.2** Innboks: berre den innlogga brukaren sine e-postar, `/innboks` og eventuelt `/innboks/{id}` med F8-test.
- **4.3** `SmtpEpostSendar` med `smtplib` og `email.message.EmailMessage` (S7). Test med mocka `smtplib.SMTP`.
