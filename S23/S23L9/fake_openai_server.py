"""A practice stand-in for an OpenAI-compatible server (NOT a model): streams canned helpdesk answers word by word.

Lets you try bench.py on a laptop without a GPU. Delays imitate a server: --first-token-ms, then --token-ms per word.
Usage: python fake_openai_server.py --port 9641
"""
from __future__ import annotations

import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ANSWERS = {
    "password": "1. At least 14 characters. 2. Use a passphrase of three or four words. 3. Not one of your last 10 passwords.",
    "vpn": "1. Connect once from an office network so the certificate renews. 2. Or run Renew certificate from the Software Center. 3. Restart the VPN client.",
    "access": "1. Request the Projects SharePoint site in the access portal. 2. Your manager approves. 3. Access arrives within one working day.",
    "calendar": "1. In Outlook choose Add calendar > From directory. 2. Search for Support Team and add it. 3. Ask the owner to share it if it does not appear.",
}
DEFAULT = "1. Restart the app. 2. Check the Software Center for updates. 3. Raise a ticket if the problem stays."


def answer_for(messages: list[dict]) -> str:
    text = " ".join(m.get("content", "") for m in messages if m.get("role") == "user").lower()
    return next((a for k, a in ANSWERS.items() if k in text), DEFAULT)


class Handler(BaseHTTPRequestHandler):
    first_token_ms = 40
    token_ms = 4

    def log_message(self, *args):  # keep the console quiet
        pass

    def _json(self, code: int, obj: dict) -> None:
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/v1/models":
            return self._json(200, {"object": "list", "data": [{"id": "pm-helpdesk", "object": "model"}]})
        self._json(404, {"error": {"message": "not found"}})

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            return self._json(404, {"error": {"message": "not found"}})
        req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        words = answer_for(req.get("messages", [])).split(" ")[: req.get("max_tokens", 200)]
        if not req.get("stream"):
            time.sleep((self.first_token_ms + self.token_ms * len(words)) / 1000)
            return self._json(200, {"id": "chatcmpl-practice", "object": "chat.completion", "model": req.get("model"),
                                    "choices": [{"index": 0, "message": {"role": "assistant", "content": " ".join(words)}, "finish_reason": "stop"}],
                                    "usage": {"prompt_tokens": 20, "completion_tokens": len(words), "total_tokens": 20 + len(words)}})
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        time.sleep(self.first_token_ms / 1000)
        for i, w in enumerate(words):
            chunk = {"id": "chatcmpl-practice", "object": "chat.completion.chunk", "model": req.get("model"),
                     "choices": [{"index": 0, "delta": {"content": (" " if i else "") + w}, "finish_reason": None}]}
            self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())
            time.sleep(self.token_ms / 1000)
        if (req.get("stream_options") or {}).get("include_usage"):
            usage = {"prompt_tokens": 20, "completion_tokens": len(words), "total_tokens": 20 + len(words)}
            self.wfile.write(f"data: {json.dumps({'choices': [], 'usage': usage})}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")


def serve(port: int, first_token_ms: int = 40, token_ms: int = 4) -> ThreadingHTTPServer:
    Handler.first_token_ms, Handler.token_ms = first_token_ms, token_ms
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.daemon_threads = True
    return srv


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=9641)
    ap.add_argument("--first-token-ms", type=int, default=40)
    ap.add_argument("--token-ms", type=int, default=4)
    a = ap.parse_args()
    print(f"practice server on http://127.0.0.1:{a.port}/v1 (Ctrl+C to stop)", flush=True)
    serve(a.port, a.first_token_ms, a.token_ms).serve_forever()
