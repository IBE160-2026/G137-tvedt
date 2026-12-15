"""Ikon for varer: emoji per vare, elles per kategori (design 2026-12-15).

Emoji er tekst, så dei treng ingen nedlasting, fungerer med CSP og blir lesne av skjermlesarar
som pynt (malane set aria-hidden). Registrert som Jinja-filter `ikon` i main.py.
"""
from __future__ import annotations

KATEGORI = {
    "Meieri": "🥛",
    "Kjøt og fisk": "🥩",
    "Frukt og grønt": "🥦",
    "Brød og bakevarer": "🍞",
    "Tørrvarer": "🌾",
    "Hermetikk": "🥫",
    "Frysevarer": "🧊",
    "Drikke": "🥤",
    "Pålegg": "🧀",
    "Krydder og sausar": "🧂",
    "Snacks og godteri": "🍿",
    "Husholdning": "🧻",
}

VARE = {
    "egg": "🥚", "smor": "🧈", "kvitost": "🧀", "brunost": "🧀", "revet-ost": "🧀", "yoghurt": "🥣",
    "banan": "🍌", "eple": "🍎", "appelsin": "🍊", "paere": "🍐", "sitron": "🍋", "lime": "🍋",
    "melon": "🍈", "ananas": "🍍", "mango": "🥭", "avokado": "🥑", "kiwifrukt": "🥝", "agurk": "🥒",
    "paprika": "🫑", "salat": "🥬", "brokkoli": "🥦", "lok": "🧅", "kvitlauk": "🧄", "gulrot": "🥕",
    "potet": "🥔", "tomat": "🍅", "maiskolbe": "🌽", "chili": "🌶️", "sopp": "🍄", "druer": "🍇",
    "jordbaer": "🍓", "bringebaer": "🍓", "blabaer": "🫐", "kyllingfilet": "🍗", "kjottdeig": "🥩",
    "bacon": "🥓", "grillpolser": "🌭", "laksefilet": "🐟", "reker": "🦐", "grovbrod": "🍞",
    "kneippbrod": "🍞", "loff": "🍞", "baguett": "🥖", "croissant": "🥐", "rundstykke": "🥯",
    "boller": "🥯", "kanelbolle": "🥐", "kake": "🍰", "pasta": "🍝", "spaghetti": "🍝", "ris": "🍚",
    "havregryn": "🥣", "frokostblanding": "🥣", "cornflakes": "🥣", "mjol": "🌾", "sukker": "🍬",
    "kaffe": "☕", "te": "🍵", "cola": "🥤", "brus": "🥤", "appelsinjuice": "🧃", "mineralvatn": "💧",
    "ol": "🍺", "potetgull": "🍟", "popcorn": "🍿", "sjokolade": "🍫", "mork-sjokolade": "🍫",
    "kjeks": "🍪", "iskrem": "🍨", "frossenpizza": "🍕", "honning": "🍯", "salt": "🧂",
    "toalettpapir": "🧻", "torkerull": "🧻", "oppvaskmiddel": "🧴", "klesvask": "🧺",
    "lettmjolk": "🥛", "heilmjolk": "🥛", "laktosefri-mjolk": "🥛", "skummamjolk": "🥛",
}

STANDARD = "🛒"


def ikon(vare) -> str:
    """Ikon for ei vare (Vare, Katalogvare eller noko med `katalogvare_id`/`id` og `kategori`)."""
    if isinstance(vare, str):  # katalog-id, t.d. på godkjenningsskjermen
        return VARE.get(vare, STANDARD)
    vid = getattr(vare, "katalogvare_id", None) or getattr(vare, "id", None)
    if isinstance(vid, str) and vid in VARE:
        return VARE[vid]
    return KATEGORI.get(getattr(vare, "kategori", ""), STANDARD)


def kategori_ikon(kategori: str) -> str:
    return KATEGORI.get(kategori, STANDARD)


def kategori_klasse(kategori: str) -> str:
    """CSS-klasse for kategoriikon, t.d. «Frukt og grønt» -> «frukt-og-gront»."""
    tabell = str.maketrans({"æ": "ae", "ø": "o", "å": "a", " ": "-"})
    return kategori.lower().translate(tabell)
