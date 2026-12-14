"""Faste reglar og statusverdiar. Terskelen er definert berre her (AD-7)."""

USIKKER_TERSKEL = 0.8

EININGAR = ("stk", "l", "kg", "pakke")

# Kvitteringslinje
LINJE_FORESLATT = "foreslatt"
LINJE_USIKKER = "usikker"
LINJE_GODKJEND = "godkjend"
LINJE_FORKASTA = "forkasta"

# Kvittering
KVITTERING_TIL_GODKJENNING = "til_godkjenning"
KVITTERING_GODKJEND = "godkjend"


def er_lita(beholdning_milli: int, grense_milli: int) -> bool:
    """Ei vare er lita når beholdninga er lik eller under grensa (PRD kap. 3)."""
    return beholdning_milli <= grense_milli
