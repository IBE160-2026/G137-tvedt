"""Lag eit sjølvsignert TLS-sertifikat for lokal HTTPS-køyring av MinMat.

Køyr:  python -m scripts.lag_sertifikat [--ip 192.168.1.20 ...] [--mappe sertifikat]

Sertifikatet gjeld for localhost, 127.0.0.1, ::1 og IP-adressene til maskina (eller dei du
oppgir med --ip), slik at appen også kan opnast frå mobilen på same nett. Det er sjølvsignert:
trafikken blir kryptert, men nettlesaren åtvarar første gong fordi ingen kjend instans har
utstedt det. Filene blir lagra i `sertifikat/`, som er i .gitignore. Nøkkelen skal aldri
committast.

Start deretter appen med HTTPS (sjå README, «Køyr med HTTPS»):
  uvicorn minmat.main:app --host 0.0.0.0 --port 8443 \
      --ssl-keyfile sertifikat/minmat-nokkel.pem --ssl-certfile sertifikat/minmat-sertifikat.pem
"""
from __future__ import annotations

import argparse
import ipaddress
import socket
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

ROT = Path(__file__).resolve().parent.parent
GYLDIG_DAGAR = 397  # nettlesarar godtek ikkje sertifikat som er gyldige lenger


def lokale_ip_adresser() -> list[str]:
    """IPv4-adressene til maskina på lokalnettet (for mobiltest), utan loopback."""
    adresser: set[str] = set()
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            adresser.add(info[4][0])
    except OSError:
        pass
    return sorted(a for a in adresser if not a.startswith("127."))


def lag(mappe: Path, ekstra_ip: list[str]) -> tuple[Path, Path]:
    mappe.mkdir(parents=True, exist_ok=True)
    nokkel = ec.generate_private_key(ec.SECP256R1())
    namn = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "MinMat lokal HTTPS")])
    ip_ar = ["127.0.0.1", "::1", *lokale_ip_adresser(), *ekstra_ip]
    san = x509.SubjectAlternativeName(
        [x509.DNSName("localhost")] + [x509.IPAddress(ipaddress.ip_address(ip)) for ip in dict.fromkeys(ip_ar)]
    )
    no = datetime.now(timezone.utc)
    sertifikat = (
        x509.CertificateBuilder()
        .subject_name(namn)
        .issuer_name(namn)
        .public_key(nokkel.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(no - timedelta(minutes=5))
        .not_valid_after(no + timedelta(days=GYLDIG_DAGAR))
        .add_extension(san, critical=False)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
        .sign(nokkel, hashes.SHA256())
    )
    nokkel_fil = mappe / "minmat-nokkel.pem"
    sert_fil = mappe / "minmat-sertifikat.pem"
    nokkel_fil.write_bytes(
        nokkel.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
        )
    )
    sert_fil.write_bytes(sertifikat.public_bytes(serialization.Encoding.PEM))
    try:
        nokkel_fil.chmod(0o600)
    except OSError:  # pragma: no cover - Windows
        pass
    return nokkel_fil, sert_fil


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mappe", type=Path, default=ROT / "sertifikat")
    parser.add_argument("--ip", action="append", default=[], help="ekstra IP-adresse sertifikatet skal gjelde for")
    args = parser.parse_args()
    nokkel, sert = lag(args.mappe, args.ip)
    print(f"Laga {sert} og {nokkel} (gyldig i {GYLDIG_DAGAR} dagar).")
    print("Gjeld for: localhost, 127.0.0.1, ::1, " + ", ".join(lokale_ip_adresser() + args.ip))


if __name__ == "__main__":
    main()
