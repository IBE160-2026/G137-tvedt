"""Omsetjing nynorsk → bokmål (story 6.6). Nynorsk er standard og grunnteksten overalt.

`t(tekst, malform)` gir bokmålsteksten når målforma er «nb» og teksten finst i ordboka.
Elles kjem nynorsk-teksten uendra tilbake, så ein tekst som manglar i ordboka, blir
berre verande på nynorsk. Ferdig formaterte meldingar frå `tekstar.py` (t.d. «Egg: 6 → 4 stk»)
blir kjende att med mønster laga frå malane med `{plasshaldarar}`.
"""
from __future__ import annotations

import re
import string

NYNORSK = "nn"
BOKMAL = "nb"
MALFORMER = (NYNORSK, BOKMAL)

ORDBOK: dict[str, str] = {
    # --- tekstar.py ---
    "Velkomen! Kontoen er oppretta.": "Velkommen! Kontoen er opprettet.",
    "Du er logga inn.": "Du er logget inn.",
    "Du er logga ut.": "Du er logget ut.",
    "Det finst alt ein konto med denne e-postadressa.": "Det finnes allerede en konto med denne e-postadressen.",
    "Skriv ei gyldig e-postadresse.": "Skriv en gyldig e-postadresse.",
    "Passordet må ha minst 8 teikn.": "Passordet må ha minst 8 tegn.",
    "Passordet er for vanleg og lett å gjette. Vel eit anna.": "Passordet er for vanlig og lett å gjette. Velg et annet.",
    "Passordet er for langt. Bruk maks 72 teikn.": "Passordet er for langt. Bruk maks 72 tegn.",
    "Feil e-post eller passord.": "Feil e-post eller passord.",
    "For mange forsøk. Vent 5 minutt og prøv igjen.": "For mange forsøk. Vent 5 minutter og prøv igjen.",
    "Denne delen kjem snart.": "Denne delen kommer snart.",
    "Vel ei vare frå lista, eller skriv eit eige namn.": "Velg en vare fra listen, eller skriv et eget navn.",
    "Namnet er for langt. Bruk maks 120 teikn.": "Navnet er for langt. Bruk maks 120 tegn.",
    "Vel ei eining: stk, l, kg eller pakke.": "Velg en enhet: stk, l, kg eller pakke.",
    "Fann ikkje vara i katalogen. Vel ei anna vare.": "Fant ikke varen i katalogen. Velg en annen vare.",
    "{namn}: {gammal} → {ny} {eining}": "{namn}: {gammal} → {ny} {eining}",
    "Grensa for {namn} er {grense} {eining}.": "Grensen for {namn} er {grense} {eining}.",
    "Ingenting er endra.": "Ingenting er endret.",
    "{namn} er sletta.": "{namn} er slettet.",
    "Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg».": "Vi forstod ikke meldingen. Prøv f.eks. «brukte 2 egg».",
    "Skriv kva du har brukt, t.d. «brukte 2 egg».": "Skriv hva du har brukt, f.eks. «brukte 2 egg».",
    "Meldinga er for lang. Bruk maks 500 teikn.": "Meldingen er for lang. Bruk maks 500 tegn.",
    "Mengda må vere større enn 0.": "Mengden må være større enn 0.",
    "Du har ingen varer i lageret enno. Legg til varer før du registrerer forbruk.":
        "Du har ingen varer på lageret ennå. Legg til varer før du registrerer forbruk.",
    "{namn}: {for_} → {etter}": "{namn}: {for_} → {etter}",
    "Du hadde berre {hadde}. {namn} er sett til 0.": "Du hadde bare {hadde}. {namn} er satt til 0.",
    "{namn} var alt 0 {eining}. Ingenting er endra.": "{namn} var allerede 0 {eining}. Ingenting er endret.",
    "{namn} er lita: {mengd} att.": "{namn} er lav: {mengd} igjen.",
    "{namn} er lita: {mengd} att. Varsel er sendt.": "{namn} er lav: {mengd} igjen. Varsel er sendt.",
    "Vi er usikre på mengda. Sjekk og trykk Stadfest.": "Vi er usikre på mengden. Sjekk og trykk Bekreft.",
    "Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest.": "Varen måles i kg. Forslaget er regnet ut fra vekten per stykk. Sjekk og trykk Bekreft.",
    "Fleire varer passar. Vel rett vare.": "Flere varer passer. Velg riktig vare.",
    "Fann ikkje «{namn}» i lageret. Vel rett vare.": "Fant ikke «{namn}» på lageret. Velg riktig vare.",
    "Eininga passar ikkje til vara. Skriv mengda i {eining}.": "Enheten passer ikke til varen. Skriv mengden i {eining}.",
    "Angra. {namn} er {mengd} igjen.": "Angret. {namn} er {mengd} igjen.",
    "Berre det siste forbruket kan angrast.": "Bare det siste forbruket kan angres.",
    "Fann ikkje forbruket. Det kan alt vere angra, eller vara er sletta.":
        "Fant ikke forbruket. Det kan allerede være angret, eller varen er slettet.",
    "Ingen varsel enno.": "Ingen varsler ennå.",
    "Fann ikkje e-posten.": "Fant ikke e-posten.",
    "KI-en gav eit svar som ikkje kunne lesast. Prøv igjen, eller registrer varene manuelt.":
        "KI-en ga et svar som ikke kunne leses. Prøv igjen, eller registrer varene manuelt.",
    "KI-en svarte ikkje innan 60 sekund. Prøv igjen, eller registrer varene manuelt.":
        "KI-en svarte ikke innen 60 sekunder. Prøv igjen, eller registrer varene manuelt.",
    "Fann ikkje KI-modellen «{modell}». Sjekk GEMINI_MODEL i .env mot modellista til Google: {modelliste}":
        "Fant ikke KI-modellen «{modell}». Sjekk GEMINI_MODEL i .env mot modellisten til Google: {modelliste}",
    "Kallet til KI-en feila. Sjekk nettverket, GEMINI_API_KEY og GEMINI_MODEL i .env "
    "(modellista til Google: {modelliste}). Du kan registrere varene manuelt.":
        "Kallet til KI-en feilet. Sjekk nettverket, GEMINI_API_KEY og GEMINI_MODEL i .env "
        "(modellisten til Google: {modelliste}). Du kan registrere varene manuelt.",
    "I testmodus kan berre eksempelkvitteringane lesast.": "I testmodus kan bare eksempelkvitteringene leses.",
    "Fann ingen varer på bildet.": "Fant ingen varer på bildet.",
    "Denne kvitteringa er lasta opp før.": "Denne kvitteringen er lastet opp før.",
    "Vel eit bilde av kvitteringa.": "Velg et bilde av kvitteringen.",
    "Fila må vere eit JPEG- eller PNG-bilde.": "Filen må være et JPEG- eller PNG-bilde.",
    "Bildet er for stort. Maks er 10 MB.": "Bildet er for stort. Maks er 10 MB.",
    "Filnamnet er ugyldig. Gi fila eit vanleg namn og prøv igjen.":
        "Filnavnet er ugyldig. Gi filen et vanlig navn og prøv igjen.",
    "Opplastinga er avbroten.": "Opplastingen er avbrutt.",
    "Fann ingen opplasting å halde fram med. Last opp bildet på nytt.":
        "Fant ingen opplasting å fortsette med. Last opp bildet på nytt.",
    "Kvitteringa er alt godkjend og kan ikkje endrast.": "Kvitteringen er allerede godkjent og kan ikke endres.",
    "{n} linjer treng svar.": "{n} linjer trenger svar.",
    "Vel ei vare før du godkjenner linja.": "Velg en vare før du godkjenner linjen.",
    "Linja er retta og klar til lageret.": "Linjen er rettet og klar for lageret.",
    "Linja er klar til lageret.": "Linjen er klar for lageret.",
    "Linja blir forkasta.": "Linjen blir forkastet.",
    "{n} varer lagde til lageret.": "{n} varer lagt til lageret.",
    "Vi er usikre på denne linja. Vel rett vare.": "Vi er usikre på denne linjen. Velg riktig vare.",
    "Fann ikkje det du leita etter.": "Fant ikke det du lette etter.",
    # --- base.html ---
    "Hovudmeny": "Hovedmeny",
    "Lager": "Lager",
    "Skann": "Skann",
    "Forbruk": "Forbruk",
    "Innboks": "Innboks",
    "Logg ut": "Logg ut",
    "Målform": "Målform",
    # --- logg_inn.html og registrer.html ---
    "Logg inn": "Logg inn",
    "E-post": "E-post",
    "Passord": "Passord",
    "Har du ikkje konto?": "Har du ikke konto?",
    "Lag konto": "Opprett konto",
    "Passord (minst 8 teikn)": "Passord (minst 8 tegn)",
    "Har du konto?": "Har du konto?",
    # --- lager.html ---
    "lita": "lav",
    "Lageret er tomt. Skann ei kvittering eller legg til ei vare.":
        "Lageret er tomt. Skann en kvittering eller legg til en vare.",
    "Skann kvittering": "Skann kvittering",
    "Legg til vare": "Legg til vare",
    "Søk i lageret": "Søk i lageret",
    "Søk i lageret …": "Søk i lageret …",
    "Søk": "Søk",
    "+ Legg til vare": "+ Legg til vare",
    "Sidekolonne": "Sidekolonne",
    "Lite no": "Lite nå",
    "Ingenting er lite no.": "Ingenting er lite nå.",
    "Ingen av treffa er lite no.": "Ingen av treffene er lite nå.",
    "Siste forbruk": "Siste forbruk",
    "Ingen varer heiter «{sok}».": "Ingen varer heter «{sok}».",
    "Legg til «{sok}»": "Legg til «{sok}»",
    "Vis alle varer": "Vis alle varer",
    "{n} treff på «{sok}».": "{n} treff på «{sok}».",
    # --- lager_ny.html, vare.html, vare_slett.html ---
    "← Til lageret": "← Til lageret",
    "Til lageret": "Til lageret",
    "Vare": "Vare",
    "Vel vare, eller skriv eit eige namn under": "Velg vare, eller skriv et eget navn under",
    "Finst ikkje vara i lista?": "Finnes ikke varen i listen?",
    "Eige namn": "Eget navn",
    "Eining": "Enhet",
    "Vel eining": "Velg enhet",
    "Mengd": "Mengde",
    "t.d. 2 eller 0,5": "f.eks. 2 eller 0,5",
    "I eininga til vara. Bruk komma eller punktum.": "I enheten til varen. Bruk komma eller punktum.",
    "Legg til": "Legg til",
    "Beholdning ({eining})": "Beholdning ({eining})",
    "Grense ({eining})": "Grense ({eining})",
    "Vara er lita når beholdninga er lik eller under grensa.":
        "Varen er lav når beholdningen er lik eller under grensen.",
    "Lagre": "Lagre",
    "Slett vara": "Slett varen",
    "Slett {namn}": "Slett {namn}",
    "Slett {namn}?": "Slett {namn}?",
    "Vara og forbruket som er registrert på henne, blir sletta. Kvitteringar beheld teksten.":
        "Varen og forbruket som er registrert på den, blir slettet. Kvitteringer beholder teksten.",
    "Ja, slett": "Ja, slett",
    "Avbryt": "Avbryt",
    # --- feil.html, kjem_snart.html ---
    "Fann ikkje": "Fant ikke",
    "Kjem snart": "Kommer snart",
    # --- forbruk.html og _siste_forbruk.html ---
    "Kva har du brukt?": "Hva har du brukt?",
    "brukte 2 egg": "brukte 2 egg",
    "Registrer": "Registrer",
    "Vel vare": "Velg vare",
    "Vara blir sett til 0.": "Varen blir satt til 0.",
    "Mengd (i eininga til vara)": "Mengde (i enheten til varen)",
    "Stadfest": "Bekreft",
    "Angre": "Angre",
    "Døme på meldingar": "Eksempler på meldinger",
    "åt 1 banan": "spiste 1 banan",
    "brukte 200 g ost": "brukte 200 g ost",
    "brukte 3 dl lettmjølk": "brukte 3 dl lettmelk",
    "drakk opp mjølka": "drakk opp melka",
    "ferdig med smøret": "ferdig med smøret",
    "brukte litt ost": "brukte litt ost",
    "Ingen forbruk enno.": "Ikke noe forbruk ennå.",
    # --- innboks.html, innboks_epost.html ---
    "E-postar som MinMat har sendt deg. I testmodus blir dei viste her i staden for å bli sende.":
        "E-poster som MinMat har sendt deg. I testmodus blir de vist her i stedet for å bli sendt.",
    "Til {til}": "Til {til}",
    "← Innboks": "← Innboks",
    # --- skann.html ---
    "Hald fram likevel": "Fortsett likevel",
    "Legg til vare manuelt": "Legg til vare manuelt",
    "Last ned ei av eksempelkvitteringane under og last henne opp.":
        "Last ned en av eksempelkvitteringene under og last den opp.",
    "Bilde av kvitteringa (JPEG eller PNG, maks 10 MB)": "Bilde av kvitteringen (JPEG eller PNG, maks 10 MB)",
    "Last opp": "Last opp",
    "Les kvitteringa …": "Leser kvitteringen …",
    "Søk etter vare …": "Søk etter vare …",
    "Til godkjenning": "Til godkjenning",
    "Kvittering {tid}": "Kvittering {tid}",
    "{n} linjer": "{n} linjer",
    "Eksempelkvitteringar": "Eksempelkvitteringer",
    "I testmodus kan du laste ned ei eksempelkvittering og laste henne opp att.":
        "I testmodus kan du laste ned en eksempelkvittering og laste den opp igjen.",
    "Kvittering {namn}": "Kvittering {namn}",
    # --- kvittering.html ---
    "Kvittering": "Kvittering",
    "Vel vare …": "Velg vare …",
    "Kvitteringstekst": "Kvitteringstekst",
    "Status": "Status",
    "Handling": "Handling",
    "usikker": "usikker",
    "forkasta": "forkastet",
    "ok": "ok",
    "Godkjenn": "Godkjenn",
    "Forkast": "Forkast",
    "← Skann": "← Skann",
    "{n} linjer · {u} usikre": "{n} linjer · {u} usikre",
    "Godkjend {tid}": "Godkjent {tid}",
    "Treng svar": "Trenger svar",
    "Klare til lageret": "Klare for lageret",
    "Blir forkasta": "Blir forkastet",
    "1 linje treng svar": "1 linje trenger svar",
    "{n} linjer treng svar": "{n} linjer trenger svar",
    "Godkjenn eller forkast linjene under «Treng svar» først.":
        "Godkjenn eller forkast linjene under «Trenger svar» først.",
    "Godkjenn kvitteringa": "Godkjenn kvitteringen",
    "Samanstilling": "Sammendrag",
    "{n} nye varer": "{n} nye varer",
    "{n} eksisterande varer aukar": "{n} eksisterende varer øker",
    "{n} blir forkasta": "{n} blir forkastet",
}


def _monster(mal: str) -> re.Pattern[str] | None:
    """Regex som kjenner att ein ferdig formatert tekst laga frå `mal`, eller None utan plasshaldarar."""
    delar = list(string.Formatter().parse(mal))
    if not any(felt for _, felt, _, _ in delar):
        return None
    sett: set[str] = set()
    regex = ""
    for bokstavleg, felt, _, _ in delar:
        regex += re.escape(bokstavleg)
        if felt:
            regex += f"(?P={felt})" if felt in sett else f"(?P<{felt}>.+?)"
            sett.add(felt)
    return re.compile(rf"^{regex}$", re.DOTALL)


_MONSTER = [(m, bm) for nn, bm in ORDBOK.items() if (m := _monster(nn))]


def t(tekst, malform: str | None = NYNORSK, **verdiar) -> str:
    """Omset `tekst` til `malform`. Med `verdiar` blir teksten formatert etterpå (verdiane blir ikkje omsette)."""
    if not isinstance(tekst, str):
        return tekst
    ut = tekst
    if malform == BOKMAL:
        if tekst in ORDBOK:
            ut = ORDBOK[tekst]
        elif not verdiar:
            for monster, bm in _MONSTER:
                if treff := monster.match(tekst):
                    ut = bm.format(**treff.groupdict())
                    break
    return ut.format(**verdiar) if verdiar else ut
