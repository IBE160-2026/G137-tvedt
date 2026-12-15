# Sluttkontroll (story 6.5)

**Dato:** 2026-12-15 ca. kl. 02:15, commit `73ce25b`.

## SM-1: kjerneflyten (F1–F8)

`pytest`: **359 testar grøne** i testmodus, utan nettverk. Funksjonane er 261, og parametrisering gir 359 testtilfelle.

| Krav | Kva | Testar (døme) | Tal |
| --- | --- | --- | --- |
| F1 | «brukte 2 egg» med 6 egg gir 4 | `test_f1_brukte_2_egg_gir_4_og_kvittering` | 1 |
| F2 | «drakk opp mjølka» gir 0 | `test_f2_drakk_opp_mjolka_gir_0` | 1 |
| F3 | Forbruk over beholdninga gir 0 og melding, aldri negativ | `test_f3_forbruk_over_beholdning_gir_0_og_melding` | 1 |
| F4 | Nøyaktig éin e-post når vara blir lita | `test_f4_eitt_varsel_naar_vara_blir_lita` | 1 |
| F5 | Ingen ny e-post før vara har vore over grensa | `test_f5_ingen_ny_epost_naar_vara_alt_er_varsla` | 1 |
| F6 | «TINE LETTMELK 1L» × 2 aukar eksisterande lettmjølk med 2 l | `test_f6_fr4_tine_lettmelk_1l_gange_2` | 2 |
| F7 | Usikre linjer kjem ikkje inn i lageret utan godkjenning | `test_f7_godkjenn_er_inaktiv_med_usikre_linjer` | 1 |
| F8 | Brukar A ser og endrar berre sitt eige lager | `test_f8_*` på alle ruter med brukardata | 12 |

I tillegg er F4, F6 og F8 stadfesta under ekte samtidig bruk med 20 brukarar (`etter-retting/samandrag.md`: 0 FEIL, F8 120 av 120).

## SM-2: kvitteringstolkinga (mål 85 %)

| Måling | Resultat |
| --- | --- |
| Tekst → kopling, uavhengig katalog | 77,5 % (strengt 72,7 %, rett vare 86,9 %) |
| Tekst → kopling, med katalogtillegg | 78,5 % (strengt 73,7 %, rett vare 87,9 %) |
| Ekte biletlesing med Gemini | 62,3 %, eller 70,2 % utan to 503-feil hos Google |

**Målet på 85 % er ikkje nådd.** Grunnane og analysen står i `maling-kvitteringar.md` og `maling-live.md`.

## SM-3: køyrbarheit

Frå rein klone frå GitHub til varsel i innboksen: **ca. 1 min 40 s** (`rein-klone.md`). Kravet er under 10 minutt.

## NFR-3: responstid (krav under 1 s)

Målt mot appen frå den reine klonen med demodata, verste av tre målingar:

| Side | Tid |
| --- | --- |
| `/lager` | 0,015 s |
| `/lager?q=ris` | 0,009 s |
| `/lager/ny` | 0,033 s |
| `/forbruk` | 0,008 s |
| `/innboks` | 0,007 s |
| `/skann` | 0,035 s |
| `/kvittering/1` | 0,027 s |

## Kvalitetssikring

| Kontroll | Resultat | Fil |
| --- | --- | --- |
| Kodegjennomgang (4 agentar) | 18 rettingar, alle gjorde | `kodegjennomgang.md` |
| Sikkerheit | 0 kritiske og 0 høge. Middels funn retta og stadfesta. | `sikkerheit.md` |
| Testbrukarar, 20 samtidig | 0 FEIL før og etter rettingane | `testbrukarar-samandrag.md`, `etter-retting/` |
| Live-modus med ekte nøkkel | Fungerer. Tre feil funne og retta (L1–L3) pluss nytt forsøk (L4). | `maling-live.md` |
| Ingen nøklar i repoet | Stadfesta av sikkerheitsagenten og før kvar push | `sikkerheit.md` |

## Ikkje gjort

- Story 6.6 (bokmål) var valfri og blei ikkje gjord.
- Utsette punkt står i `_bmad-output/implementation-artifacts/deferred-work.md`.
