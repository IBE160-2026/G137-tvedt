"""Éin konfigurasjon for heile appen (AD-11). Testmodus er standard."""
from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent

AI_MODUSAR = ("mock", "live")
EPOST_MODUSAR = ("log", "smtp")


class KonfigFeil(RuntimeError):
    """Ugyldig konfigurasjon. Stoppar oppstarten med ei tydeleg melding."""


def _les_env_fil(sti: Path) -> dict[str, str]:
    verdiar: dict[str, str] = {}
    if not sti.exists():
        return verdiar
    for linje in sti.read_text(encoding="utf-8").splitlines():
        linje = linje.strip()
        if not linje or linje.startswith("#") or "=" not in linje:
            continue
        nøkkel, verdi = linje.split("=", 1)
        verdiar[nøkkel.strip()] = verdi.strip().strip('"').strip("'")
    return verdiar


@dataclass(frozen=True)
class Settings:
    ai_mode: str = "mock"
    email_mode: str = "log"
    database_url: str = "sqlite:///minmat.db"
    secret_key: str = field(default_factory=lambda: secrets.token_urlsafe(48))
    secret_key_generert: bool = True
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.8-flash"  # L1: stadfesta mot modellista 2026-12-15
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from: str = "minmat@localhost"
    base_url: str = "http://127.0.0.1:8000"
    https_only: bool = False  # SEC-2: set til true bak HTTPS
    uploads_dir: Path = ROT / "uploads"
    testdata_dir: Path = ROT / "testdata"
    katalog_fil: Path = ROT / "data" / "varekatalog.csv"


def _les_bool(namn: str, verdi: str) -> bool:
    """K12: godtek vanlege skrivemåtar, og stoppar oppstarten ved ukjende verdiar."""
    v = verdi.strip().lower()
    if v in ("1", "true", "ja", "yes", "on"):
        return True
    if v in ("0", "false", "nei", "no", "off", ""):
        return False
    raise KonfigFeil(f"{namn} må vere true eller false, ikkje «{verdi}».")


def hent_settings(miljø: dict[str, str] | None = None, env_fil: Path | None = None) -> Settings:
    """Les miljøet og `.env`. Miljøvariablar vinn over `.env`."""
    verdiar = _les_env_fil(env_fil if env_fil is not None else ROT / ".env")
    verdiar.update(os.environ if miljø is None else miljø)

    def hent(nøkkel: str, standard: str | None = None) -> str | None:
        verdi = verdiar.get(nøkkel)
        return verdi if verdi not in (None, "") else standard

    ai_mode = (hent("AI_MODE", "mock") or "mock").lower()
    email_mode = (hent("EMAIL_MODE", "log") or "log").lower()
    if ai_mode not in AI_MODUSAR:
        raise KonfigFeil(f"AI_MODE må vere ein av {AI_MODUSAR}, ikkje «{ai_mode}».")
    if email_mode not in EPOST_MODUSAR:
        raise KonfigFeil(f"EMAIL_MODE må vere ein av {EPOST_MODUSAR}, ikkje «{email_mode}».")
    gemini_key = hent("GEMINI_API_KEY")
    if ai_mode == "live" and not gemini_key:
        raise KonfigFeil("AI_MODE=live krev GEMINI_API_KEY i .env. Bruk AI_MODE=mock for testmodus.")
    if email_mode == "smtp" and not hent("SMTP_HOST"):
        raise KonfigFeil("EMAIL_MODE=smtp krev SMTP_HOST i .env. Bruk EMAIL_MODE=log for testmodus.")

    secret = hent("SECRET_KEY")
    ekstra: dict = {}
    if secret:
        ekstra["secret_key"] = secret
        ekstra["secret_key_generert"] = False
    if hent("UPLOADS_DIR"):
        ekstra["uploads_dir"] = Path(hent("UPLOADS_DIR"))  # type: ignore[arg-type]
    return Settings(
        ai_mode=ai_mode,
        email_mode=email_mode,
        database_url=hent("DATABASE_URL", "sqlite:///minmat.db") or "sqlite:///minmat.db",
        gemini_api_key=gemini_key,
        gemini_model=hent("GEMINI_MODEL", "gemini-3.8-flash") or "gemini-3.8-flash",
        smtp_host=hent("SMTP_HOST"),
        smtp_port=int(hent("SMTP_PORT", "587") or 587),
        smtp_user=hent("SMTP_USER"),
        smtp_password=hent("SMTP_PASSWORD"),
        smtp_from=hent("SMTP_FROM", "minmat@localhost") or "minmat@localhost",
        base_url=hent("BASE_URL", "http://127.0.0.1:8000") or "http://127.0.0.1:8000",
        https_only=_les_bool("HTTPS_ONLY", hent("HTTPS_ONLY", "false") or "false"),
        **ekstra,
    )
