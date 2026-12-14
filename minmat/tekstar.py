"""Alle meldingar frå Python-koden på eitt stad (gjer bokmål i story 6.6 billig)."""

REGISTRERT = "Velkomen! Kontoen er oppretta."
INNLOGGA = "Du er logga inn."
UTLOGGA = "Du er logga ut."
EPOST_FINST = "Det finst alt ein konto med denne e-postadressa."
EPOST_UGYLDIG = "Skriv ei gyldig e-postadresse."
PASSORD_KORT = "Passordet må ha minst 8 teikn."
PASSORD_LANGT = "Passordet er for langt. Bruk maks 72 teikn."
FEIL_INNLOGGING = "Feil e-post eller passord."
FOR_MANGE_FORSOK = "For mange forsøk. Vent 5 minutt og prøv igjen."
KJEM_SNART = "Denne delen kjem snart."

# --- Epic 2: lager (agent A) ---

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
