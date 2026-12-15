"""Alle meldingar frå Python-koden på eitt stad (gjer bokmål i story 6.6 billig)."""

REGISTRERT = "Velkomen! Kontoen er oppretta."
INNLOGGA = "Du er logga inn."
UTLOGGA = "Du er logga ut."
EPOST_FINST = "Det finst alt ein konto med denne e-postadressa."
EPOST_UGYLDIG = "Skriv ei gyldig e-postadresse."
PASSORD_KORT = "Passordet må ha minst 8 teikn."
PASSORD_SVAKT = "Passordet er for vanleg og lett å gjette. Vel eit anna."
PASSORD_LANGT = "Passordet er for langt. Bruk maks 72 teikn."
FEIL_INNLOGGING = "Feil e-post eller passord."
FOR_MANGE_FORSOK = "For mange forsøk. Vent 5 minutt og prøv igjen."
KJEM_SNART = "Denne delen kjem snart."

# --- Epic 2: lager (agent A) ---
VEL_VARE = "Vel ei vare frå lista, eller skriv eit eige namn."
NAMN_FOR_LANGT = "Namnet er for langt. Bruk maks 120 teikn."
VEL_EINING = "Vel ei eining: stk, l, kg eller pakke."
UKJEND_KATALOGVARE = "Fann ikkje vara i katalogen. Vel ei anna vare."
VARE_ENDRA = "{namn}: {gammal} → {ny} {eining}"
GRENSE_ENDRA = "Grensa for {namn} er {grense} {eining}."
INGA_ENDRING = "Ingenting er endra."
VARE_SLETTA = "{namn} er sletta."

# --- Epic 3: forbruk (agent B) ---
FORBRUK_IKKJE_FORSTATT = "Vi forstod ikkje meldinga. Prøv t.d. «brukte 2 egg»."
FORBRUK_TOM = "Skriv kva du har brukt, t.d. «brukte 2 egg»."
FORBRUK_FOR_LANG = "Meldinga er for lang. Bruk maks 500 teikn."
FORBRUK_NULL = "Mengda må vere større enn 0."
FORBRUK_TOMT_LAGER = "Du har ingen varer i lageret enno. Legg til varer før du registrerer forbruk."
FORBRUK_ENDRING = "{namn}: {for_} → {etter}"  # «Egg: 6 → 4 stk» (F1)
FORBRUK_AVVIK = "Du hadde berre {hadde}. {namn} er sett til 0."  # F3
FORBRUK_ALT_NULL = "{namn} var alt 0 {eining}. Ingenting er endra."  # B4
FORBRUK_LITA = "{namn} er lita: {mengd} att."
FORBRUK_LITA_SENDT = "{namn} er lita: {mengd} att. Varsel er sendt."
STADFEST_VAG = "Vi er usikre på mengda. Sjekk og trykk Stadfest."
STADFEST_STYKK = "Vara blir målt i kg. Forslaget er rekna frå vekta per stykk. Sjekk og trykk Stadfest."
STADFEST_FLEIRE = "Fleire varer passar. Vel rett vare."
STADFEST_INGI = "Fann ikkje «{namn}» i lageret. Vel rett vare."
STADFEST_EINING = "Eininga passar ikkje til vara. Skriv mengda i {eining}."
ANGRA = "Angra. {namn} er {mengd} igjen."
ANGRE_BERRE_SISTE = "Berre det siste forbruket kan angrast."
ANGRE_FINST_IKKJE = "Fann ikkje forbruket. Det kan alt vere angra, eller vara er sletta."

# --- Epic 4: varsling og innboks (agent B) ---
VARSEL_EMNE = "MinMat: {namn} er lita"
VARSEL_TEKST = (
    "{namn} er lita: {mengd} att.\n\n"
    "Sjå lageret: {lenkje}\n\n"
    "Du får ikkje fleire varsel om {namn} før vara er fylt på igjen.\n"
)
INNBOKS_TOM = "Ingen varsel enno."
EPOST_FINST_IKKJE = "Fann ikkje e-posten."

# --- Epic 5: kvitteringar (agent C og D) ---

# Story 5.6: live-tolking med Gemini (agent D)
KI_UGYLDIG_SVAR = "KI-en gav eit svar som ikkje kunne lesast. Prøv igjen, eller registrer varene manuelt."
KI_TIDSGRENSE = "KI-en svarte ikkje innan 60 sekund. Prøv igjen, eller registrer varene manuelt."


def ki_modell_finst_ikkje(modell: str, modelliste: str) -> str:
    return (
        f"Fann ikkje KI-modellen «{modell}». Sjekk GEMINI_MODEL i .env "
        f"mot modellista til Google: {modelliste}"
    )


def ki_kallet_feila(modelliste: str) -> str:
    return (
        "Kallet til KI-en feila. Sjekk nettverket, GEMINI_API_KEY og GEMINI_MODEL i .env "
        f"(modellista til Google: {modelliste}). Du kan registrere varene manuelt."
    )

KV_BERRE_EKSEMPEL = "I testmodus kan berre eksempelkvitteringane lesast."
KV_INGEN_LINJER = "Fann ingen varer på bildet."
KV_LASTA_OPP_FOR = "Denne kvitteringa er lasta opp før."
KV_VEL_FIL = "Vel eit bilde av kvitteringa."
KV_FEIL_FILTYPE = "Fila må vere eit JPEG- eller PNG-bilde."
KV_FOR_STOR = "Bildet er for stort. Maks er 10 MB."
KV_UGYLDIG_FILNAMN = "Filnamnet er ugyldig. Gi fila eit vanleg namn og prøv igjen."
KV_AVBROTEN = "Opplastinga er avbroten."
KV_INGEN_VENTANDE = "Fann ingen opplasting å halde fram med. Last opp bildet på nytt."
KV_ALT_GODKJEND = "Kvitteringa er alt godkjend og kan ikkje endrast."
KV_TRENG_SVAR = "{n} linjer treng svar."
KV_VEL_VARE = "Vel ei vare før du godkjenner linja."
KV_LINJE_RETTA = "Linja er retta og klar til lageret."
KV_LINJE_GODKJEND = "Linja er klar til lageret."
KV_LINJE_FORKASTA = "Linja blir forkasta."
KV_LAGT_TIL = "{n} varer lagde til lageret."
KV_USIKKER_LINJE = "Vi er usikre på denne linja. Vel rett vare."
