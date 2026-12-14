# Prompt til katalog-agenten (story 2.1)

Starta 2026-12-14 ca. kl. 23:45 i ein eigen git-worktree. Worktreen inneheld ikkje `testdata/`, sidan mappa ikkje er committa. Agenten hadde derfor ikkje tilgang til testkvitteringane (SM-C1).

---

Du lagar varekatalogen for MinMat, ei norsk nettside for kjøkkenlager. Kvitteringslinjer frå norske daglegvarebutikkar (Kiwi, Rema 1000, Coop Extra/Prix/Mega/Obs, Meny, Spar, Joker, Bunnpris) skal koplast til generiske varer ved hjelp av katalogen din.

**Viktig regel:** Du skal IKKJE lese, søkje etter eller bruke testkvitteringar eller noko i ei `testdata/`-mappe. Bruk kunnskapen din om korleis varer typisk står på norske kvitteringar. Katalogen skal vere generell, slik at målinga mot testkvitteringane blir ærleg.

## Leveranse

Fila `data/varekatalog.csv` (UTF-8, komma-separert, med header):

```
id,namn,kategori,eining,pakning,alias
lettmjolk,Lettmjølk,Meieri,l,1,LETTMELK|LETT MELK|LETTMJØLK|LETTMJOLK
```

- `id`: stabil slug med små bokstavar a–z, tal og bindestrek, utan æøå (æ→ae, ø→o, å→a). Unik.
- `namn`: generisk namn på nynorsk, utan merke (ikkje Tine, Q, Gilde, Prior, Grandiosa, Coop, Kiwi, Rema, First Price, Eldorado, Synnøve, Kavli, Stabburet, Freia, Nora osv.).
- `kategori`: éin av Meieri, Kjøt og fisk, Frukt og grønt, Brød og bakevarer, Tørrvarer, Hermetikk, Frysevarer, Drikke, Pålegg, Krydder og sausar, Snacks og godteri, Husholdning.
- `eining`: `stk`, `l`, `kg` eller `pakke`. Vel eininga folk tenkjer i (egg = stk, mjølk = l, kjøttdeig = kg, toalettpapir = pakke).
- `pakning`: typisk pakningsstorleik i basiseininga, med punktum som desimalteikn (mjølk `1`, kjøttdeig `0.4`, egg `12`, pakke `1`).
- `alias`: 2–6 tekstar skilde med `|`, i STORE BOKSTAVAR, slik varene typisk står på kvitteringar: forkortingar («KYLL.FILET», «KJØTTD.»), bokmål og nynorsk («MELK», «MJØLK»), og med og utan æøå («SMOR», «SMØR»).

## Krav

1. **Minst 200 varer** (sikt mot 220–250), som dekkjer vanleg handel for éin person.
2. **Variantar** blir eigne varer berre når dei er ulike i bruk. Lettmjølk, heilmjølk, skummamjølk og laktosefri mjølk skal vere eigne. Kokt skinke og spekeskinke er eigne. Ulike smakar av yoghurt er IKKJE eigne varer. Bruk «Yoghurt».
3. **Kvart alias er unikt i heile fila** etter normalisering (store bokstavar, samanslåtte mellomrom). Same alias kan ikkje peike på to varer.
4. **Ikkje for generiske alias.** Bruk ikkje alias som «MELK» åleine viss det kan bety fleire variantar. Bruk det på den vanlegaste varianten berre viss det er rimeleg (t.d. «MELK» → lettmjølk), og skriv det i notatfila.
5. **Koplinga** finn det *lengste* aliaset som står som heile ord i kvitteringslinja. «TINE LETTMELK 1L» blir kopla via «LETTMELK». Lag derfor alias som er særmerkte ord eller ordgrupper, ikkje merke eller storleik.
6. Ta med typiske ikkje-matvarer som folk kjøper i daglegvarebutikk (toalettpapir, oppvaskmiddel, tørkerull), men IKKJE pant, posar, rabattar, sum eller betaling. Desse blir filtrerte av koden.

## Kontroll før du er ferdig

Skriv og køyr eit lite Python-skript (ikkje lagra i repoet) som stadfestar:
- minst 200 rader
- unike `id`-ar
- unike alias etter normalisering
- gyldige einingar og kategoriar
- `pakning` > 0
- ingen merke frå lista over i `namn`

Lag i tillegg `data/varekatalog-notat.md` med:
- talet på varer per kategori
- val du har gjort om generiske alias
- avgrensingar du kjenner til

Rapporter til slutt: talet på varer, resultatet av kontrollen og stien til filene. Ikkje commit. Ikkje endre andre filer.
