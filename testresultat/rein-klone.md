# Køyring frå rein klone (story 6.4, SM-3)

**Køyrd:** 2026-12-15 ca. kl. 02:10, frå `https://github.com/IBE160-2026/G137-tvedt.git`, commit `b42de7c`, i ei ny og tom mappe. Stega følgde README nøyaktig. Det var ingen `.env`, så appen køyrde i testmodus.
**Maskin:** Windows 11, Python 3.15.2. Ingen andre Python-versjonar var installerte, så 3.12–3.14 er ikkje testa (M6). Koden brukar ikkje syntaks som er nyare enn 3.12.

| Steg (README) | Resultat | Tid |
| --- | --- | --- |
| `git clone` + `python -m venv .venv` + `pip install -r requirements.txt` | OK, alle låste versjonar installerte | 89 s |
| `python -m scripts.seed` | «Demobrukaren er klar: demo@minmat.no / Kjokken-Lager-2026 (12 varer).» | 3 s |
| `uvicorn minmat.main:app` | Startar i testmodus med 347 katalogvarer | ~2 s |
| Logg inn som demobrukaren | OK | |
| Lager med «Lite no» og kategoriar | OK | |
| Skann `testdata/kvitteringar/01/bilde.jpg` | OK, blir kjend att i mock-modus og går til godkjenningsskjermen | |
| Godkjenn (4 usikre linjer godkjende først) | OK, sendt til Lager | |
| Forbruk «drakk opp lettmjølka» | OK: «Lettmjølk: 3,5 → 0 l» | |
| Innboks | OK, varsel for lettmjølk | |

**Total tid frå klone til varsel i innboksen:** ca. 1 minutt og 40 sekund. SM-3 krev under 10 minutt.

**Observasjon:** «drakk opp mjølka» gav stadfestingskortet «Fleire varer passar. Vel rett vare.», fordi demolageret har både lettmjølk og heilmjølk. Det er rett oppførsel etter FR-17: appen gjettar ikkje. README nemner «drakk opp mjølka» som døme. Med eitt klikk på rett vare i kortet går det gjennom.

**Live-modus:** Testa separat med ein ekte Gemini-nøkkel i lokal `.env` (sjå `testresultat/maling-live.md`).

Flyten blei køyrd automatisk med eit lite `httpx`-skript (same steg som ein sensor ville klikka seg gjennom).
