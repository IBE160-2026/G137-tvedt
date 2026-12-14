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
VEL_VARE = "Vel ei vare frå lista, eller skriv eit eige namn."
NAMN_FOR_LANGT = "Namnet er for langt. Bruk maks 120 teikn."
VEL_EINING = "Vel ei eining: stk, l, kg eller pakke."
UKJEND_KATALOGVARE = "Fann ikkje vara i katalogen. Vel ei anna vare."
VARE_ENDRA = "{namn}: {gammal} → {ny} {eining}"
GRENSE_ENDRA = "Grensa for {namn} er {grense} {eining}."
INGA_ENDRING = "Ingenting er endra."
VARE_SLETTA = "{namn} er sletta."

# --- Epic 3: forbruk (agent B) ---

# --- Epic 4: varsling og innboks (agent B) ---

# --- Epic 5: kvitteringar (agent C og D) ---

# Story 5.6: live-tolking med Gemini (agent D)
KI_UGYLDIG_SVAR = "KI-en gav eit svar som ikkje kunne lesast. Prøv igjen, eller registrer varene manuelt."
KI_TIDSGRENSE = "KI-en svarte ikkje innan 30 sekund. Prøv igjen, eller registrer varene manuelt."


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
