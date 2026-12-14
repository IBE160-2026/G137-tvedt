---
title: "Product Brief: MinMat"
status: final
version: 2
created: 2026-09-27
updated: 2026-12-14
---

# Product Brief: MinMat

**Forfattar:** Magnus Eldal Tvedt
**Emne:** IBE160 Programmering med KI
**Versjon:** 2 (14. desember 2026). Versjon 1 frå 27. september 2026 ligg i git-historikken.

## Endringar frå versjon 1

Versjon 2 byggjer på tilbakemeldinga frå faglæraren (6. oktober 2026) og [prosjektplanen](../../prosjektplan-minmat.md).

| Tilbakemelding | Endring i versjon 2 |
| --- | --- |
| Manglar funksjonelle, testbare suksesskriterium | Åtte funksjonelle kriterium (F1–F8) er no hovudmålet for at versjon 1 er ferdig |
| Sensor må kunne køyre appen utan nøklar | Testmodus med lagra KI-svar og lokal testinnboks for e-post er med i scope |
| Uklare reglar for varer, einingar og mengder | Ein generisk varekatalog og aliasar koplar kvitteringslinjer til varer. Detaljerte reglar står i PRD-en. |
| Reserve når kvitteringslesinga feilar | Manuell registrering av varer er med i scope |
| Brukartesten bør vere eit tillegg | Brukartesten er flytta til «Tilleggsmåling» og er ikkje eit krav for versjon 1 |

## Executive Summary

For folk som bur åleine og lagar mat til seg sjølv, lagar vi MinMat: ei nettside som veit kva du har på kjøkkenet, slik at du ikkje går tom midt i matlaginga. I dag må du hugse kva som står i kjøleskapet og skapa, og det går ofte gale. Du handlar noko du alt har, eller oppdagar at mjølka er tom når middagen er halvvegs laga.

MinMat fjernar det manuelle arbeidet som gjer at folk gir opp slike oversikter. Du tek eit bilde av kvitteringa, og varene blir lagde inn etter at du har godkjent dei. Når du brukar noko, skriv du det med vanlege ord, til dømes «brukte 1 egg». MinMat sender deg ein e-post når ei vare kjem under grensa du sjølv har sett.

Det er aktuelt no fordi KI-modellar har blitt gode nok til å lese rotete kvitteringar og forstå vanleg språk. Eksisterande appar viser at behovet finst, men dei er laga for å redusere matsvinn, ikkje for å hindre at du går tom.

## Problemet

Folk som bur åleine, har ingen andre som held oversikt over kjøkkenet, og dei handlar ofte på veg heim utan å vite kva dei har. I dag løyser dei det ved å sjå i kjøleskapet før dei går, prøve å hugse det, eller skrive ei handleliste som fort blir utdatert.

**Eit typisk døme:** Eg skulle lage middag og handla inn det eg trudde eg mangla. Eg var sikker på at eg hadde mjølk. Då eg kom heim og byrja å lage maten, var mjølka tom, og eg måtte avbryte middagslaginga for å gå tilbake til butikken. Minst éin gong i månaden går eg tom for noko eg trudde eg hadde, eller kjøper noko eg alt har.

Dette kostar tid og ekstra turar på butikken. Det fører òg til dobbeltkjøp av varer du alt har, som igjen aukar matsvinnet. Viss ingenting endrar seg, held folk fram med å stole på hukommelsen, og den sviktar nettopp når dei er travle.

## Løysinga

Med MinMat har brukaren alltid ei oppdatert oversikt over kjøkkenet i lomma, utan å måtte registrere alt for hand.

- **Etter handling:** Brukaren tek eit bilde av kvitteringa. MinMat foreslår varene, og brukaren godkjenner eller rettar før noko kjem inn i lageret. Linjer MinMat er usikker på, er tydeleg merkte.
- **Når skanninga ikkje fungerer:** Brukaren legg inn eller endrar varer for hand.
- **Når noko blir brukt:** Brukaren skriv det med vanlege ord, som «brukte 2 egg» eller «drakk opp mjølka». Oversikta blir oppdatert.
- **Før det er for seint:** Brukaren set sjølv kva som er «lite» for kvar vare, og får éin e-post når ei vare kjem under grensa.
- **I butikken:** Brukaren opnar MinMat på mobilen, søkjer og ser kva som faktisk er heime.

For å kjenne att varene på norske kvitteringar har MinMat ein **generisk varekatalog** med minst 200 vanlege daglegvarer. Katalogen har ikkje med merke, men skil mellom variantar som betyr noko i bruk, til dømes lettmjølk og heilmjølk. Han gir kvar vare ei fast eining (stk, liter, kg eller pakke), slik at «TINE LETTMELK 1L» × 2 blir 2 liter lettmjølk. Når brukaren rettar ei linje, hugsar MinMat rettinga til neste gong.

MinMat er ei nettside laga for bruk på mobil. Ho kan køyrast i ein **testmodus** utan KI-nøkkel og e-postkonto. Då brukar MinMat lagra KI-svar for eksempelkvitteringane og viser e-postane i ei testinnboks i appen. Slik kan sensor prøve heile flyten lokalt.

## Kva som gjer det annleis

MinMat er ikkje den første løysinga for matlager. Fordelen er ei anna vinkling: MinMat skal hindre at du går tom, ikkje først og fremst varsle om utløpsdato. I tillegg er han laga for norske forhold.

| Alternativ i dag | Kvifor folk nøyer seg med det | Kvifor MinMat er betre |
| --- | --- | --- |
| Sjå i skapa og hugse | Gratis og krev inga oppsett | Hukommelsen sviktar i butikken, der du treng han |
| Handleliste på papir eller mobil | Enkel og kjend | Lista viser kva du vil kjøpe, ikkje kva du har |
| Lagerappar med strekkode, som [NoWaste](https://apps.apple.com/no/app/mat-liste-til-fryseboks-kj/id926211004?l=no) | Gir oversikt | Kvar vare må skannast for hand, og folk gir opp |
| KI-lagerappar med kvitteringsskanning, som [Fridge Inventory & AI Scan](https://apps.apple.com/us/app/fridge-inventory-ai-scan/id6757185053), [Pantry Eagle](https://pantryeagle.com/) og [Fango](https://fango.fi/no/blog/sjekk-utlopsdato-pa-mat-app/) | Løyser registreringa | Dei fleste er bygde rundt utløpsdato og matsvinn, og er på engelsk |

Det MinMat kan forsvare er ei tettare løysing for eitt konkret problem: å gå tom. Det inkluderer tolking av norske kvitteringar og oppdatering på norsk. Fordelen ligg i utføringa og fokuset, ikkje i ein teknologi som ingen andre har.

## Kven det er for

**Primærbrukar:** Ein person som bur åleine, handlar sjølv og lagar mat til seg sjølv. Det er typisk ein student eller ung vaksen som handlar på veg heim frå skule eller jobb.

Denne brukaren vil lage middag utan avbrot og slepp helst å planleggje handlinga i detalj. Suksess i kvardagen ser slik ut: brukaren står i butikken, opnar MinMat og veit med ein gong om det trengst mjølk. Når brukaren kjem heim, er det som trengst på plass.

Husstandar med fleire personar, som kollektiv og familiar, er ikkje målgruppa for første versjon. Dei krev delt lager og er ein del av visjonen.

## Suksesskriterium

Versjon 1 er ferdig når kjerneflyten fungerer frå start til slutt og er dekt av automatiske testar:

```
Skann kvittering → godkjenn eller rett varene → registrer forbruk med tekst → sjå oversikta → få e-post når ei vare er under grensa
```

### Funksjonelle kriterium

Desse blir akseptansekriterium i stories og automatiske testar. Alle må vere oppfylte.

| # | Situasjon | Forventa resultat |
| --- | --- | --- |
| F1 | «brukte 2 egg» når lageret har 6 egg | Egg = 4 stk |
| F2 | «drakk opp mjølka» | Mjølk = 0 |
| F3 | Forbruk større enn beholdninga («brukte 10 egg» med 4 egg) | Egg = 0, og brukaren får melding om avviket. Beholdninga blir aldri negativ. |
| F4 | Ei vare går frå over til under grensa | Nøyaktig éin e-post blir sendt |
| F5 | Ei vare er alt under grensa og blir redusert meir | Ingen ny e-post før vara har vore over grensa igjen |
| F6 | Godkjend kvittering med «TINE LETTMELK 1L» × 2 når lettmjølk er kjend vare | Lettmjølk aukar med 2 l. Ingen ny vare blir oppretta. |
| F7 | KI-en er usikker på ei kvitteringslinje | Linja blir merkt «usikker» og kjem ikkje inn i lageret før brukaren har godkjent eller retta henne |
| F8 | Brukar A er innlogga | Brukar A ser og endrar berre sitt eige lager |

### Kvalitet på kvitteringstolkinga

| Måling | Mål | Korleis |
| --- | --- | --- |
| Del av kvitteringslinjene som blir kopla til rett vare, mengd og eining utan retting | 85 % | 20 kvitteringar frå nettet, sladda for personopplysningar. Linjene blir skrivne av, og ein fasit blir laga for hand. Testen køyrer koplinga mot fasiten automatisk. |

Prosjektet har ingen betalt KI-nøkkel. Testen over måler derfor koplinga frå kvitteringstekst til vare, eining og mengd, som er den delen MinMat sjølv styrer. Sjølve biletlesinga med ein ekte KI-modell blir implementert, men ikkje målt. Det blir rapportert ærleg.

### Tilleggsmåling (ikkje krav for versjon 1)

Ein brukartest med ekte personar ville måle om brukarane faktisk registrerer forbruket, og om dei går sjeldnare tom. Den opphavlege planen krev fire veker, og det rekk vi ikkje innan fristen. Han er derfor flytta til neste fase. Den største antakinga står att: at brukarane faktisk registrerer det dei brukar. Viss ho ikkje held, er det viktigare å gjere oppdateringa enklare enn å leggje til nye funksjonar.

## Scope

Første versjon skal berre bevise at éin person kan halde eit korrekt lager med lite arbeid og få varsel før varene går tomme.

**INN i versjon 1**

1. Innlogging, der kvar brukar har sitt eige lager
2. Skanning av kvitteringar, der KI les varene og brukaren godkjenner eller rettar
3. **Ny:** Manuell registrering og redigering av varer, som reserve når skanninga feilar
4. Oppdatering av forbruk med vanleg tekst
5. Grense for «lite» som brukaren set sjølv per vare, og e-post når grensa blir nådd
6. Oversikt over lageret som kan søkjast i og brukast i butikken
7. **Ny:** Generisk varekatalog med minst 200 varer, som koplar kvitteringslinjer til vare og eining
8. **Ny:** Testmodus med lagra KI-svar, lokal testinnboks for e-post og demodata, slik at appen kan køyrast utan nøklar

**UT av versjon 1**

1. Fleire brukarar eller delt lager for husstanden
2. Oppskriftsforslag ut frå det som er heime
3. Sporing av utløpsdato og varsel om det
4. Automatiske grenser som MinMat lærer av brukaren sine rutinar
5. Oppdatering av forbruk med bilde, og rekning av mengder ut frå bilde av kjøleskapet
6. Eigen mobilapp og push-varsel
7. Fullstendige produktkatalogar frå daglegvarekjedene. Det tok for lang tid, braut truleg vilkåra til kjedene og kunne krenkje databasevernet i eit offentleg repo.

## Visjon

Om 2–3 år skal MinMat vere kjøkkenassistenten som veit kva du har, kva du treng og kva du kan lage.

| Fase | Innhald |
| --- | --- |
| No: versjon 1 | Bevis at éin person kan halde eit korrekt lager med kvitteringsskanning og e-postvarsel |
| Neste | Brukartest med 5–10 personar, eigen mobilapp med push-varsel, oppdatering med bilde, delt lager for kollektiv og familiar, sporing av utløpsdato og grenser som MinMat lærer av rutinane dine |
| Om 2–3 år | Oppskriftsforslag ut frå det du har, handleliste som lagar seg sjølv, og mindre matsvinn i heile husstanden |

Kvar fase byggjer på den førre. Oppskrifter og automatiske handlelister er berre nyttige når lageret frå versjon 1 er til å stole på.
