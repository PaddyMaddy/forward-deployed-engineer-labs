"""Serve the three lab certificates on three local HTTPS ports so curl and openssl can show each failure.

  8443 good       8444 expired       8445 wrong host name        (Ctrl+C to stop)
"""
from __future__ import annotations

import http.server
import ssl
import threading

PORTS = {8443: "good", 8444: "expired", 8445: "wronghost"}


class Hello(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"hello from the PaddyMaddy lab\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class QuietServer(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        pass  # clients that drop the connection on purpose (certificate checks) are normal in this lab


def serve(port: int, name: str) -> http.server.HTTPServer:
    httpd = QuietServer(("127.0.0.1", port), Hello)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(f"certs/{name}.crt", f"certs/{name}.key")
    httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


if __name__ == "__main__":
    servers = [serve(p, n) for p, n in PORTS.items()]
    for p, n in PORTS.items():
        print(f"listening on https://localhost:{p} ({n})", flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        for s in servers:
            s.shutdown()
