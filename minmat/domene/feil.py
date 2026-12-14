class DomeneFeil(Exception):
    """Feil med ei melding på nynorsk som kan visast til brukaren."""

    def __init__(self, melding: str):
        super().__init__(melding)
        self.melding = melding


class IkkjeFunne(DomeneFeil):
    """Ressursen finst ikkje, eller høyrer til ein annan brukar (AD-5). Gir 404."""

    def __init__(self, melding: str = "Fann ikkje det du leita etter."):
        super().__init__(melding)
