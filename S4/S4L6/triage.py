"""triage.py: find the first broken layer of a web service (DNS, TCP, TLS, HTTP) and say what to check next.

Usage: python triage.py https://localhost:8444/health [--ca certs/ca.crt]
"""
from __future__ import annotations

import argparse
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

NEXT = {
    "dns": "Check the host name, the DNS record (dig), and /etc/hosts or the Windows hosts file.",
    "tcp": "Is the service running? Is it listening on this port and on 0.0.0.0, not only 127.0.0.1? Firewall / security group?",
    "tls": "Check the certificate dates, the host names in subjectAltName and the CA chain (openssl s_client).",
    "http": "The network is fine: read the application and proxy logs for this status code.",
}


def check(url: str, ca: str | None) -> tuple[str, bool, str]:
    u = urlparse(url)
    host, port = u.hostname or "", u.port or (443 if u.scheme == "https" else 80)
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        addr = sorted(infos, key=lambda i: i[0] != socket.AF_INET)[0][4][0]  # IPv4 first
    except socket.gaierror as e:
        return "dns", False, f"{host} does not resolve ({e.strerror})"
    try:
        socket.create_connection((addr, port), timeout=3).close()
    except OSError as e:
        return "tcp", False, f"cannot connect to {addr}:{port} ({e.strerror or e})"
    ctx = ssl.create_default_context(cafile=ca) if ca else ssl.create_default_context()
    if u.scheme == "https":
        try:
            with socket.create_connection((addr, port), timeout=5) as raw, ctx.wrap_socket(raw, server_hostname=host) as s:
                not_after = s.getpeercert()["notAfter"]
        except ssl.SSLCertVerificationError as e:
            return "tls", False, e.verify_message
        except (ssl.SSLError, OSError) as e:
            return "tls", False, str(e)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, context=ctx if u.scheme == "https" else None, timeout=10) as r:
            status = r.status
    except urllib.error.HTTPError as e:
        status = e.code
    except urllib.error.URLError as e:
        return "http", False, str(e.reason)
    ms = (time.perf_counter() - t0) * 1000
    ok = status < 500
    extra = f", certificate valid until {not_after}" if u.scheme == "https" else ""
    return "http", ok, f"HTTP {status} in {ms:.0f} ms{extra}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--ca")
    a = ap.parse_args(argv)
    layer, ok, detail = check(a.url, a.ca)
    print(f"{'OK  ' if ok else 'FAIL'} layer={layer}: {detail}")
    if not ok:
        print(f"next: {NEXT[layer]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
