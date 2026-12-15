"""HTTPS lokalt med sjølvsignert sertifikat (scripts/lag_sertifikat.py)."""
from __future__ import annotations

import ipaddress
import ssl

from cryptography import x509

from scripts.lag_sertifikat import lag


def test_https_sertifikat_gjeld_for_localhost_og_ip(tmp_path):
    nokkel, sert = lag(tmp_path, ["192.168.1.20"])
    s = x509.load_pem_x509_certificate(sert.read_bytes())
    san = s.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    assert "localhost" in san.get_values_for_type(x509.DNSName)
    ip_ar = san.get_values_for_type(x509.IPAddress)
    assert ipaddress.ip_address("127.0.0.1") in ip_ar and ipaddress.ip_address("192.168.1.20") in ip_ar
    assert (s.not_valid_after_utc - s.not_valid_before_utc).days <= 398  # nettlesargrense


def test_https_sertifikat_og_nokkel_kan_lastast_av_tls(tmp_path):
    nokkel, sert = lag(tmp_path, [])
    kontekst = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    kontekst.load_cert_chain(certfile=str(sert), keyfile=str(nokkel))


def test_https_sertifikatmappa_er_i_gitignore():
    from pathlib import Path
    gi = Path(".gitignore").read_text(encoding="utf-8")
    assert "sertifikat/" in gi and "*.pem" in gi
