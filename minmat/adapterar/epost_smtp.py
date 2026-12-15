"""Ekte e-post via SMTP (story 4.3, FR-23). Vald i avhengigheiter.py når EMAIL_MODE=smtp (AD-6)."""
from __future__ import annotations

import smtplib
import ssl
from email.message import EmailMessage

from minmat.config import Settings

TIDSAVBROT_SEK = 10


def _rens_hovud(tekst: str) -> str:
    """S7: fjern CR/LF og andre kontrollteikn, slik at ingen kan leggje til e-posthovud."""
    return " ".join("".join(t if t.isprintable() else " " for t in (tekst or "")).split())


class SmtpEpostSendar:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.base_url = settings.base_url

    def lag_melding(self, til: str, emne: str, tekst: str) -> EmailMessage:
        melding = EmailMessage()
        melding["From"] = _rens_hovud(self.settings.smtp_from)
        melding["To"] = _rens_hovud(til)
        melding["Subject"] = _rens_hovud(emne)
        melding.set_content(tekst)
        return melding

    def send(self, til: str, emne: str, tekst: str) -> None:
        """Kastar unntak ved feil (AD-6). Kallaren loggar og held fram (FR-21)."""
        s = self.settings
        if not s.smtp_host:
            raise RuntimeError("SMTP_HOST manglar.")
        melding = self.lag_melding(til, emne, tekst)
        kontekst = ssl.create_default_context()
        if s.smtp_port == 465:  # SEC-10: SMTPS
            tilkopling = smtplib.SMTP_SSL(s.smtp_host, s.smtp_port, timeout=TIDSAVBROT_SEK, context=kontekst)
        else:
            tilkopling = smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=TIDSAVBROT_SEK)
        with tilkopling as smtp:
            smtp.ehlo()
            if s.smtp_port != 465:
                if not smtp.has_extn("starttls"):  # SEC-10: aldri passord i klartekst
                    raise RuntimeError("SMTP-tenaren tilbyr ikkje STARTTLS. E-post blir ikkje send ukryptert.")
                smtp.starttls(context=kontekst)
                smtp.ehlo()
            if s.smtp_user:
                smtp.login(s.smtp_user, s.smtp_password or "")
            smtp.send_message(melding)
