from __future__ import annotations

import argparse
import json
import mimetypes
import os
import subprocess
import time
import uuid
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
CARD_REPORT_QUEUE = Path(os.getenv("CTMIA_CARD_REPORT_QUEUE", "/var/tmp/ctmia-test-center-card-requests.jsonl"))
CONTEXT_REQUEST_QUEUE = Path(os.getenv("CTMIA_CONTEXT_REQUEST_QUEUE", "/var/tmp/ctmia-test-center-context-requests.jsonl"))
CARD_REPORT_REPLY_TO = os.getenv("CTMIA_CARD_REPORT_REPLY_TO", "telegram:315422232")
CARD_REPORT_AGENT_ENABLED = os.getenv("CTMIA_CARD_REPORT_AGENT_ENABLED", "1") == "1"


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

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        auth = self.authorization_context()
        if not auth:
            return
        if path == "/api/card-report":
            payload = self.read_json()
            return self.create_card_report(payload, auth)
        if path == "/api/context-request":
            payload = self.read_json()
            return self.create_context_request(payload, auth)
        return self.send_json({"error": "no encontrado"}, status=404)

    def authorized(self, path: str) -> bool:
        return bool(self.authorization_context(path))

    def authorization_context(self, path: str = "/api/") -> dict | None:
        token = self.session_token()
        if not token:
            return self.reject_unauthorized(path)
        url = f"{AUTH_URL}/api/auth/authorize?project={PROJECT_SLUG}"
        request = Request(url, headers={"Authorization": f"Bearer {token}"})
        try:
            with urlopen(request, timeout=4) as response:
                data = json.loads(response.read().decode("utf-8") or "{}")
            if data.get("ok") and data.get("authorized"):
                return data
        except Exception:
            pass
        return self.reject_unauthorized(path)

    def create_card_report(self, payload: dict, auth: dict) -> None:
        check_id = str(payload.get("id") or "").strip()
        request_text = str(payload.get("request") or "").strip()
        if len(request_text) < 10:
            return self.send_json({"ok": False, "error": "Indica que quieres que mire con mas detalle."}, status=400)
        if len(request_text) > 1200:
            return self.send_json({"ok": False, "error": "Peticion demasiado larga."}, status=400)

        check = run_one(check_id)
        if not check:
            return self.send_json({"ok": False, "error": "Tarjeta no encontrada."}, status=404)

        record = {
            "id": uuid.uuid4().hex,
            "created_at": int(time.time()),
            "reply_to": CARD_REPORT_REPLY_TO,
            "user": auth.get("user") or {},
            "project": auth.get("project") or {},
            "request": request_text,
            "card": card_report_payload(check),
        }
        append_card_report(record)
        delivered = launch_card_report_agent(record)
        return self.send_json({"ok": True, "request_id": record["id"], "delivered": delivered})

    def create_context_request(self, payload: dict, auth: dict) -> None:
        check_id = str(payload.get("id") or "").strip()
        request_text = str(payload.get("request") or "").strip()
        mode = str(payload.get("mode") or "now").strip()
        if mode not in {"now", "instructions"}:
            mode = "now"
        if mode == "instructions" and len(request_text) < 10:
            return self.send_json({"ok": False, "error": "Indica las instrucciones para el contexto."}, status=400)
        if len(request_text) > 1200:
            return self.send_json({"ok": False, "error": "Peticion demasiado larga."}, status=400)

        check = run_one(check_id)
        if not check:
            return self.send_json({"ok": False, "error": "Tarjeta no encontrada."}, status=404)

        record = {
            "id": uuid.uuid4().hex,
            "created_at": int(time.time()),
            "reply_to": CARD_REPORT_REPLY_TO,
            "user": auth.get("user") or {},
            "project": auth.get("project") or {},
            "mode": mode,
            "request": request_text,
            "card": card_report_payload(check),
            "weekly_context": check.get("weekly_context") or {},
        }
        append_jsonl(CONTEXT_REQUEST_QUEUE, record)
        delivered = launch_context_agent(record)
        return self.send_json({"ok": True, "request_id": record["id"], "delivered": delivered})

    def read_json(self) -> dict:
        length = int(self.headers.get("Content-Length") or "0")
        if length <= 0 or length > 20000:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return {}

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
    print(f"Panel de control central CTMIA en http://{args.host}:{args.port}/")
    httpd.serve_forever()


def card_report_payload(check: dict) -> dict:
    return {
        "id": check["id"],
        "name": check["name"],
        "status": check["status"],
        "project": check.get("topic") or "",
        "description": check.get("description") or "",
        "version": check.get("version") or "",
        "repository": check.get("repository") or "",
        "disk_usage": check.get("disk_usage") or {},
        "depends_on": check.get("depends_on") or [],
        "environments": check.get("environments") or [],
        "results": check.get("results") or [],
    }


def append_card_report(record: dict) -> None:
    append_jsonl(CARD_REPORT_QUEUE, record)


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    path.chmod(0o600)


def launch_card_report_agent(record: dict) -> bool:
    if not CARD_REPORT_AGENT_ENABLED:
        return False
    message = format_card_report_agent_message(record)
    command = [
        "sudo",
        "-u",
        "ubuntu",
        "openclaw",
        "agent",
        "--session-key",
        "agent:main:telegram:direct:315422232",
        "--channel",
        "telegram",
        "--reply-channel",
        "telegram",
        "--reply-to",
        CARD_REPORT_REPLY_TO,
        "--deliver",
        "--thinking",
        "low",
        "--message",
        message,
    ]
    try:
        subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


def launch_context_agent(record: dict) -> bool:
    if not CARD_REPORT_AGENT_ENABLED:
        return False
    message = format_context_agent_message(record)
    command = [
        "sudo",
        "-u",
        "ubuntu",
        "openclaw",
        "agent",
        "--session-key",
        "agent:main:telegram:direct:315422232",
        "--channel",
        "telegram",
        "--reply-channel",
        "telegram",
        "--reply-to",
        CARD_REPORT_REPLY_TO,
        "--deliver",
        "--thinking",
        "low",
        "--message",
        message,
    ]
    try:
        subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False


def format_card_report_agent_message(record: dict) -> str:
    card = record["card"]
    results = "\n".join(
        f"- {item.get('name')}: {item.get('status')} · {item.get('kind')} · {item.get('detail', '')}"
        for item in card.get("results", [])[:30]
    )
    user = record.get("user") or {}
    disk = card.get("disk_usage") or {}
    return f"""Solicitud autorizada desde Panel de control central CTMIA.

Usuario: {user.get('name') or user.get('email') or 'usuario autorizado'}
Tarjeta: {card.get('name')} ({card.get('id')})
Estado: {card.get('status')}
Proyecto: {card.get('project')}
Version: {card.get('version')}
Repositorio: {card.get('repository') or 'sin repositorio'}
Ocupacion: {disk.get('gb', 0)} GB

El usuario pide:
{record.get('request')}

Resultados actuales:
{results or '- Sin resultados'}

Responde en Telegram al usuario con un informe corto: que se ve, que conviene mirar y si hace falta autorizacion adicional antes de tocar servicios, produccion o datos."""


def format_context_agent_message(record: dict) -> str:
    card = record["card"]
    user = record.get("user") or {}
    context = record.get("weekly_context") or {}
    mode = record.get("mode")
    action = "generar/solicitar contexto semanal ahora" if mode == "now" else "aplicar instrucciones al contexto semanal"
    return f"""Solicitud autorizada desde Panel de control central CTMIA.

Usuario: {user.get('name') or user.get('email') or 'usuario autorizado'}
Tarjeta: {card.get('name')} ({card.get('id')})
Proyecto: {card.get('project')}
Accion solicitada: {action}

Contexto semanal actual en panel:
{json.dumps(context, ensure_ascii=False, indent=2)}

Instrucciones del usuario:
{record.get('request') or 'Solicitar medicion/contexto semanal en este instante.'}

Responde en Telegram al usuario con informe corto. Si hace falta lanzar medicion real, usa el monitor de contexto semanal existente y no toques servicios, produccion ni datos sin autorizacion adicional."""


if __name__ == "__main__":
    main()
