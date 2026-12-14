# Agent A: Epic 2, lager (story 2.2, 2.3, 2.4 og 2.5)

Les `testresultat/promptar/agent-felles.md` først.

## Du eig desse filene
- `minmat/web/ruter/lager.py`, som du byggjer ut. Fjern plasshaldaren for `/lager/ny` og lag ekte sider.
- `minmat/tenester/lager.py`: Du kan leggje til funksjonar (legg til manuelt, endre, slett, søk, gruppering per kategori, lista over katalogvarer til vareveljaren). Du kan ikkje endre oppførselen til `juster`, `set_grense` eller `finn_eller_opprett`. Utvid berre.
- `minmat/web/templates/lager.html`, og nye malar som byrjar på `lager_` eller `vare`.
- `scripts/seed.py`, `tests/test_lager.py` og `tests/test_seed.py`.
- Seksjonen «Epic 2» i `tekstar.py` og `app.css`.

## Å byggje
- **2.2** Legg til vare: vareveljar `<select>` med `<optgroup>` per kategori frå katalogtabellen, eller eige namn med eining. Mengd med komma eller punktum (B1, B2). S4-test for escaping.
- **2.3** Lageroversikt: søk øvst (GET `?q=`, `%` og `_` escapa, B9), «Lite no» open, ein lukka `<details>`-seksjon per kategori med tal, gule «lita»-merke, tomme tilstandar, og to kolonner på PC med «Lite no» i sidekolonna. Legg att eit tomt `{% block sidekolonne_ekstra %}{% endblock %}` under «Lite no» i sidekolonna. Agent B fyller det seinare med «Siste forbruk».
- **2.4** Vare-sida: `/vare/{id}` med endring av beholdning og grense (via `juster` og `set_grense`) og sletting via POST med stadfesting. Sletting fjernar forbrukshendingane (cascade finst i modellen) og set `vare_id` til NULL på kvitteringslinjer (B11). F8-testar for GET og alle POST-ar.
- **2.5** `python -m scripts.seed`: lagar `demo@minmat.no` med passordet `demo1234`, og minst 10 varer der minst éi er like over grensa. Ei ny køyring set demolageret attende til kjend tilstand og rører ikkje andre brukarar (B15). Katalogen finst kanskje ikkje i worktreen. Bruk katalogvarer når id-en finst (t.d. `egg`, `lettmjolk`, `heilmjolk`, `smor`, `kjottdeig`, `ris`, `pasta`, `havregryn`, `kyllingfilet`, `ost`), og fall tilbake til eigne varer med namn og eining viss han ikkje finst.
