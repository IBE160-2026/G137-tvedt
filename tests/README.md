# Testar for MinMat

Køyr alle testane med `pytest` frå rota av repoet. Testane køyrer i testmodus utan nettverk, med ein ny SQLite-fil per test.

## Namngjeving

Testnamn nemner ID-en til kravet eller funnet dei dekkjer, slik at sporet **funn → krav → test** kan følgjast med `grep`:

- `test_f1_…` til `test_f8_…`: funksjonelle kriterium i PRD-en
- `test_s1_…`, `test_p1_…`, `test_b3_…`, `test_m7_…`: funn frå elicitation-rundane i `epics.md`
- `test_fr12_…`, `test_ad2_…`: krav i PRD og avgjerder i arkitekturen

## Obligatorisk isolasjonstest (F8)

**Kvar ny rute som les eller endrar brukardata, skal ha ein isolasjonstest.** Bruk hjelparen `forvent_isolert` i `conftest.py`. Brukar A prøver å lese eller endre data som tilhøyrer brukar B, og testen krev svaret 404:

```python
from tests.conftest import forvent_isolert

def test_f8_vare_til_b_er_isolert(klient_a, klient_b, ...):
    vare_id_til_b = ...
    forvent_isolert(klient_a, "GET", f"/vare/{vare_id_til_b}")
```
