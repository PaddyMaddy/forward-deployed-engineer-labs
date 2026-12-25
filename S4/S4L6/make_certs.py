"""Create a tiny lab PKI: a CA, a good certificate for localhost, an expired one and one for the wrong host.

Usage: python make_certs.py   -> files in certs/
"""
from __future__ import annotations

import datetime as dt
import ipaddress
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

OUT = Path("certs")
NOW = dt.datetime.now(dt.timezone.utc)


def key():
    return ec.generate_private_key(ec.SECP256R1())


def save(name: str, k, cert: x509.Certificate) -> None:
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.key").write_bytes(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                      serialization.NoEncryption()))
    (OUT / f"{name}.crt").write_bytes(cert.public_bytes(serialization.Encoding.PEM))


def make_ca():
    k = key()
    name = x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "PaddyMaddy Lab"),
                      x509.NameAttribute(NameOID.COMMON_NAME, "PaddyMaddy Lab Root CA")])
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(k.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(NOW - dt.timedelta(days=1))
            .not_valid_after(NOW + dt.timedelta(days=365))
            .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
            .add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(k.public_key()), critical=False)
            .sign(k, hashes.SHA256()))
    save("ca", k, cert)
    return k, cert


def make_leaf(ca_key, ca_cert, name: str, host: str, start: dt.datetime, end: dt.datetime) -> None:
    k = key()
    san = [x509.DNSName(host)] + ([x509.IPAddress(ipaddress.ip_address("127.0.0.1"))] if host == "localhost" else [])
    cert = (x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, host)]))
            .issuer_name(ca_cert.subject).public_key(k.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(start).not_valid_after(end)
            .add_extension(x509.SubjectAlternativeName(san), critical=False)
            .add_extension(x509.ExtendedKeyUsage([x509.oid.ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()), critical=False)
            .sign(ca_key, hashes.SHA256()))
    save(name, k, cert)


if __name__ == "__main__":
    ca_key, ca_cert = make_ca()
    make_leaf(ca_key, ca_cert, "good", "localhost", NOW - dt.timedelta(days=1), NOW + dt.timedelta(days=90))
    make_leaf(ca_key, ca_cert, "expired", "localhost", NOW - dt.timedelta(days=120), NOW - dt.timedelta(days=30))
    make_leaf(ca_key, ca_cert, "wronghost", "intranet.paddymaddy.example", NOW - dt.timedelta(days=1), NOW + dt.timedelta(days=90))
    print("wrote", ", ".join(sorted(p.name for p in OUT.iterdir())))
