# DSV AI Voice Assistant V1 - backend using only the Python standard library.
# No pip packages are needed (works with Windows Smart App Control on).
# Run:  python server.txt   (from the backend folder)   then open http://localhost:8000

import json
import os
import sys
import threading
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from prompts import MODES  # noqa: E402

DIST = BASE.parent / "frontend" / "dist"
PORT = int(os.environ.get("PORT", "8000"))
HOST = "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1"


def load_env():
    env = {k: v for k, v in os.environ.items()}
    f = BASE / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return env


ENV = load_env()
API_KEY = ENV.get("OPENAI_API_KEY", "")
if API_KEY in ("", "sk-..."):
    API_KEY = ""
MODEL = ENV.get("REALTIME_MODEL") or "gpt-realtime-2.1"
VOICE = ENV.get("REALTIME_VOICE") or "marin"
TRANSCRIBE = ENV.get("TRANSCRIBE_MODEL") or "gpt-4o-transcribe"
ACCESS_CODE = ENV.get("APP_ACCESS_CODE", "")

TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
    ".json": "application/json",
}


def create_client_secret(mode):
    body = {
        "expires_after": {"anchor": "created_at", "seconds": 600},
        "session": {
            "type": "realtime",
            "model": MODEL,
            "instructions": MODES[mode],
            "audio": {
                "input": {
                    "transcription": {"model": TRANSCRIBE, "language": "ta"},
                    "turn_detection": {"type": "server_vad", "silence_duration_ms": 700},
                },
                "output": {"voice": VOICE},
            },
        },
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/realtime/client_secrets",
        data=json.dumps(body).encode("utf-8"),
        headers={"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read().decode("utf-8")).get("error", {}).get("message", str(e))
        except Exception:
            msg = str(e)
        return 502, {"detail": "OpenAI: " + msg}
    except Exception as e:
        return 502, {"detail": "OpenAI connection failed: " + str(e)}
    secret = data.get("value") or (data.get("client_secret") or {}).get("value")
    if not secret:
        return 502, {"detail": "Client secret not received"}
    return 200, {"client_secret": secret, "expires_at": data.get("expires_at"), "model": MODEL}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code, obj):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/health":
            return self._json(200, {
                "ok": True,
                "model": MODEL,
                "key_configured": bool(API_KEY),
                "access_code_required": bool(ACCESS_CODE),
            })
        rel = "index.html" if path in ("", "/") else path.lstrip("/")
        target = (DIST / rel).resolve()
        if DIST.resolve() not in target.parents and target != DIST.resolve():
            return self._send(404, b"Not found", "text/plain")
        if not target.is_file():
            target = DIST / "index.html"
        if not target.is_file():
            return self._send(500, b"frontend/dist missing", "text/plain")
        self._send(200, target.read_bytes(), TYPES.get(target.suffix.lower(), "application/octet-stream"))

    def do_POST(self):
        if self.path.split("?", 1)[0] != "/api/session":
            return self._json(404, {"detail": "Not found"})
        if ACCESS_CODE and self.headers.get("X-Access-Code", "") != ACCESS_CODE:
            return self._json(401, {"detail": "Access code wrong"})
        if not API_KEY:
            return self._json(500, {"detail": "OPENAI_API_KEY missing in backend .env"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            payload = {}
        mode = payload.get("mode", "personal")
        if mode not in MODES:
            return self._json(400, {"detail": "Unknown mode"})
        code, obj = create_client_secret(mode)
        self._json(code, obj)

    def log_message(self, fmt, *args):
        if args and str(args[1]).startswith(("4", "5")):
            sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print("=" * 50)
    print(" DSV AI Voice Assistant V1")
    print(" App: http://localhost:%d" % PORT)
    print(" OpenAI key: %s" % ("OK" if API_KEY else "MISSING - backend\\.env"))
    print(" Niruththa indha window-ai moodavum (close this window to stop)")
    print("=" * 50)
    if HOST == "127.0.0.1":
        threading.Timer(1.0, lambda: webbrowser.open("http://localhost:%d" % PORT)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
