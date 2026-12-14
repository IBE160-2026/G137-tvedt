---
name: MinMat
description: Kjøkkenlager for éin person. Mørk ramme, kvit arbeidsflate, limegrøn handling. Mykje informasjon, ordna i seksjonar som kan opnast og lukkast.
status: final
updated: 2026-12-14
sources:
  - ../../prds/prd-G137-tvedt-2026-12-14/prd.md
colors:
  lime: '#A3E635'
  lime-strong: '#84CC16'
  black: '#111111'
  graphite: '#1F2328'
  graphite-soft: '#2D333B'
  white: '#FFFFFF'
  surface: '#F4F5F2'
  ink: '#111111'
  ink-secondary: '#5B616B'
  ink-on-dark: '#FFFFFF'
  border: '#D9DCD3'
  warn-bg: '#FEF3C7'
  warn-ink: '#78350F'
  error: '#B91C1C'
typography:
  base:
    fontFamily: 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'
    fontSize: 16px
    lineHeight: 1.5
  title:
    fontSize: 22px
    fontWeight: 700
    lineHeight: 1.25
  section:
    fontSize: 18px
    fontWeight: 600
  meta:
    fontSize: 14px
    lineHeight: 1.4
  quantity:
    fontSize: 16px
    fontWeight: 600
    note: 'Tabulære tal (font-variant-numeric: tabular-nums), slik at mengder står under kvarandre'
rounded:
  sm: 6px
  md: 10px
  full: 9999px
spacing:
  '1': 4px
  '2': 8px
  '3': 12px
  '4': 16px
  '5': 24px
  '6': 32px
  gutter-mobile: 16px
  gutter-desktop: 24px
  touch-min: 44px
  content-max: 1100px
components:
  topbar:
    background: '{colors.graphite}'
    text: '{colors.ink-on-dark}'
  bottom-nav:
    background: '{colors.black}'
    text: '{colors.ink-on-dark}'
    active: '{colors.lime}'
    height: 64px
  button-primary:
    background: '{colors.lime}'
    text: '{colors.black}'
    rounded: '{rounded.md}'
    minHeight: '{spacing.touch-min}'
  button-secondary:
    background: '{colors.white}'
    text: '{colors.ink}'
    border: '{colors.graphite}'
    rounded: '{rounded.md}'
    minHeight: '{spacing.touch-min}'
  section-toggle:
    background: '{colors.white}'
    border: '{colors.border}'
    rounded: '{rounded.md}'
  badge-low:
    background: '{colors.warn-bg}'
    text: '{colors.warn-ink}'
    rounded: '{rounded.full}'
  badge-uncertain:
    background: '{colors.warn-bg}'
    text: '{colors.warn-ink}'
    rounded: '{rounded.full}'
  badge-ok:
    background: '{colors.lime}'
    text: '{colors.black}'
    rounded: '{rounded.full}'
  input:
    background: '{colors.white}'
    border: '{colors.border}'
    focus: '{colors.lime-strong}'
    rounded: '{rounded.sm}'
    minHeight: '{spacing.touch-min}'
---

## Brand & Style

MinMat er eit verktøy du skal stole på i butikken. Det skal sjå ryddig og sikkert ut. Ramma (topplinja og botnmenyen) er mørk grafitt og svart. Arbeidsflata der varene står, er kvit og lys. Limegrøn er energien: han markerer det du kan gjere og det som er i orden. Han er aldri pynt.

Sidene viser mykje informasjon, men alltid ordna i seksjonar som kan opnast og lukkast, til dømes ein seksjon per kategori i lageret. Det viktigaste står alltid ope øvst, og detaljane ligg éin trykk unna.

## Colors

- **Limegrøn (`#A3E635`)** er hovudhandlinga: «Godkjenn», «Lagre», aktivt menyval og «OK»-merke. Han blir alltid brukt som fyll med svart tekst, eller som tekst på mørk bakgrunn. **Aldri limegrøn tekst på kvit bakgrunn**, for kontrasten er for låg.
- **Sterk lime (`#84CC16`)** er fokusring på felt og knappar.
- **Svart (`#111111`)** er brødtekst og bakgrunnen i botnmenyen.
- **Grafitt (`#1F2328`) og mjuk grafitt (`#2D333B`)** er topplinja og mørke flater.
- **Kvit (`#FFFFFF`)** er kort og seksjonar. **Lys flate (`#F4F5F2`)** er sidebakgrunnen bak korta.
- **Gul (`#FEF3C7` / `#78350F`)** viser «lita» og «usikker»: det som treng merksemd. `[ASSUMPTION]` Gul er lagd til fordi dei tre valde fargane ikkje kan skilje «i orden» frå «treng merksemd».
- **Raud (`#B91C1C`)** blir berre brukt til feilmeldingar.

## Typography

Systemskrift på alle einingar, utan nedlasta skrifter. Grunnstorleiken er 16 px, slik at mobilen ikkje zoomar inn i felt. Mengder har tabulære tal, slik at «0,5 l» og «12 stk» står pent under kvarandre. Det er tre nivå: sidetittel (`title`), seksjonstittel (`section`) og brødtekst eller meta.

## Layout & Spacing

Skalaen er 4/8/12/16/24/32 px. Det er to oppsett:

- **Mobil (under 900 px):** Éi kolonne, 16 px sidemarg, mørk topplinje med sidetittel, og fast botnmeny med fire val. Innhaldet har 64 px luft nedst, slik at botnmenyen ikkje dekkjer det.
- **PC (900 px og breiare):** Ingen botnmeny. Menyen ligg i den mørke topplinja. Innhaldet er maks 1100 px breitt og midtstilt, med to kolonner der det gir meining: hovudinnhald til venstre og ein sidekolonne til høgre (t.d. «Lite no» på lagersida).

## Elevation & Depth

Ingen skuggar til hierarki. Kort skil seg frå sidebakgrunnen med kvit flate og ei tynn kantlinje (`{colors.border}`). Den mørke ramma gir djupna.

## Shapes

`{rounded.md}` (10 px) på kort, seksjonar og knappar. `{rounded.sm}` (6 px) på felt. `{rounded.full}` berre på statusmerke.

## Components

- **Topplinje:** Grafitt med kvit tittel. På PC ligg menyen her, og aktivt val er limegrønt.
- **Botnmeny (berre mobil):** Svart, fire val med ikon og tekst: Lager, Skann, Forbruk og Innboks. Aktivt val er limegrønt.
- **Primærknapp:** Limegrøn med svart tekst, minst 44 px høg. Det er maks éin primærknapp per skjermbilete.
- **Sekundærknapp:** Kvit med grafitt kant.
- **Seksjon (nedtrekkbar):** Kvitt kort med tittel, tal på element og ei pil som snur seg. Lukka viser seksjonen berre tittellinja.
- **Varelinje:** Namn til venstre, mengd med eining til høgre, i tabulære tal. Lita vare har eit gult merke «lita».
- **Kvitteringslinje:** Råtekst i meta-stil øvst, og foreslått vare og mengd under. Usikker linje har gul venstrekant og eit gult merke «usikker».
- **Statusmerke:** Gult for «lita» og «usikker», limegrønt for «godkjend».
- **Felt:** Kvitt med grå kant og limegrøn fokusring.

## Endring seinare

Fargar og storleikar skal vere implementerte som CSS-variablar i éi fil, med same namn som token-a over (t.d. `--lime`, `--graphite`). Brukaren vil vurdere utsjånaden i nettlesaren og kanskje endre han, t.d. til heilt mørkt tema. Ei slik endring skal berre krevje endring av variablane.

## Do's and Don'ts

- **Gjer:** Bruk limegrøn som fyll med svart tekst.
- **Gjer:** Vis det som treng merksemd (lita, usikker) ope og øvst, og legg resten i lukka seksjonar.
- **Ikkje:** Bruk limegrøn tekst på kvitt, eller limegrøn som dekor.
- **Ikkje:** Ha meir enn éin primærknapp på same skjermbilete.
- **Ikkje:** Vis botnmenyen på PC.
- **Ikkje:** Bruk raudt til anna enn feil. Ei lita vare er ikkje ein feil.
