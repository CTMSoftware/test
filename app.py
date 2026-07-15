from __future__ import annotations

import argparse
import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import unquote, urlparse
from urllib.request import Request, urlopen

from checks import catalog, disk_detail, load_detail, memory_detail, run_all, run_one, to_json


ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
VERSION = os.getenv("APP_VERSION", (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").exists() else "0.1.0")
APP_ENV = os.getenv("APP_ENV", "production")
AUTH_URL = os.getenv("CTMIA_AUTH_URL", "http://127.0.0.1:8098")
PROJECT_SLUG = os.getenv("CTMIA_PROJECT_SLUG", "test-center")
PUBLIC_BASE = os.getenv("CTMIA_PUBLIC_BASE", "/")


class Handler(BaseHTTPRequestHandler):
    server_version = "CTMIATestCenter/1.0"

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.send_json({"ok": True, "version": VERSION, "environment": APP_ENV})
        if path == "/api/version":
            return self.send_json({"application": "test-center", "version": VERSION, "environment": APP_ENV})
        if not self.authorized(path):
            return
        if path == "/":
            return self.send_file(STATIC / "index.html", "text/html; charset=utf-8")
        if path == "/api/status":
            return self.send_json(run_all())
        if path == "/api/server/disk":
            return self.send_json(disk_detail())
        if path == "/api/server/memory":
            return self.send_json(memory_detail())
        if path == "/api/server/load":
            return self.send_json(load_detail())
        if path == "/api/projects":
            return self.send_json({"projects": catalog()})
        if path.startswith("/api/check/"):
            check_id = unquote(path.removeprefix("/api/check/"))
            result = run_one(check_id)
            if result is None:
                return self.send_json({"error": "check no encontrado"}, status=404)
            return self.send_json(result)
        if path.startswith("/static/"):
            rel = path.removeprefix("/static/")
            return self.send_static(rel)
        return self.send_json({"error": "no encontrado"}, status=404)

    def authorized(self, path: str) -> bool:
        token = self.session_token()
        if not token:
            return self.reject_unauthorized(path)
        url = f"{AUTH_URL}/api/auth/authorize?project={PROJECT_SLUG}"
        request = Request(url, headers={"Authorization": f"Bearer {token}"})
        try:
            with urlopen(request, timeout=4) as response:
                data = json.loads(response.read().decode("utf-8") or "{}")
            if data.get("ok") and data.get("authorized"):
                return True
        except Exception:
            pass
        return self.reject_unauthorized(path)

    def session_token(self) -> str:
        cookie = SimpleCookie(self.headers.get("Cookie") or "")
        if "ctmia_session" in cookie:
            return cookie["ctmia_session"].value.strip()
        return ""

    def reject_unauthorized(self, path: str) -> bool:
        if path.startswith("/api/"):
            return self.send_json({"error": "login requerido", "login": PUBLIC_BASE}, status=401)
        self.send_response(302)
        self.send_header("Location", f"{PUBLIC_BASE}?next=/test-center/")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        return False

    def log_message(self, fmt: str, *args: object) -> None:
        return

    def send_json(self, data: object, status: int = 200) -> None:
        body = to_json(data)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_static(self, rel: str) -> None:
        path = (STATIC / rel).resolve()
        if not str(path).startswith(str(STATIC.resolve())) or not path.exists():
            return self.send_json({"error": "no encontrado"}, status=404)
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send_file(path, mime)

    def send_file(self, path: Path, content_type: str) -> None:
        body = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8100, type=int)
    args = parser.parse_args()

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"CTMIA Test Center en http://{args.host}:{args.port}/")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
