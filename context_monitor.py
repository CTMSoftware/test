from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


BASE = Path("/home/ubuntu/.openclaw/workspace/maintenance/context-monitor")
HISTORY = BASE / "history.jsonl"
PROJECTS = BASE / "projects.yaml"
MADRID = ZoneInfo("Europe/Madrid")


def weekly_context_for(item: dict) -> dict:
    if item.get("id") == "server":
        return general_context()
    project = project_for_item(item)
    if not project:
        return unavailable_context("Sin topic de contexto semanal asociado.")
    row = latest_history_row(project.get("project_name"), int(project.get("thread_id", 0)))
    if not row:
        return unavailable_context("Sin medicion semanal registrada todavia.")
    return project_context(row)


def general_context() -> dict:
    general = latest_history_row("General", 1)
    rows = latest_project_rows()
    if not general:
        return unavailable_context("Sin medicion semanal general registrada todavia.", title="Contexto semanal - General")
    measurable = [row for row in rows if row.get("context_used_tokens") is not None]
    counts = {
        "priority": sum(1 for row in rows if "PRIORITARIA" in str(row.get("status"))),
        "recommended": sum(1 for row in rows if "RECOMENDADA" in str(row.get("status"))),
        "watch": sum(1 for row in rows if "VIGILAR" in str(row.get("status"))),
        "normal": sum(1 for row in rows if "NORMAL" in str(row.get("status"))),
        "unknown": sum(1 for row in rows if "NO MEDIBLE" in str(row.get("status"))),
    }
    top = sorted(measurable, key=lambda row: row.get("context_percentage") or 0, reverse=True)[:3]
    return {
        "available": True,
        "kind": "general",
        "title": "Contexto semanal - General",
        "measured_at": madrid_dt(general.get("measured_at_utc")),
        "usage": format_usage(general, "Uso activo General"),
        "status": f"Estado General: {general.get('status') or 'no disponible'}",
        "lines": [
            f"Proyectos monitorizados: {len(rows)} ({len(measurable)} medibles, {len(rows) - len(measurable)} no medibles)",
            f"Resumen: 🔴 {counts['priority']} · 🟠 {counts['recommended']} · 🟡 {counts['watch']} · 🟢 {counts['normal']} · ⚪ {counts['unknown']}",
            "Mas cargados: " + (", ".join(f"{row.get('project_name')} {fmt_pct(row.get('context_percentage'))} %" for row in top) or "sin datos"),
            "Accion: revisar prioritarios y no medibles; el detalle esta en cada topic.",
        ],
        "raw": slim_row(general),
    }


def project_context(row: dict) -> dict:
    return {
        "available": True,
        "kind": "project",
        "title": f"Contexto semanal - {row.get('project_name')}",
        "measured_at": madrid_dt(row.get("measured_at_utc")),
        "usage": format_usage(row, "Uso activo"),
        "status": f"Estado: {row.get('status') or 'no disponible'}",
        "lines": [
            "Variacion semanal: " + format_delta(row),
            f"Transcript: {fmt_size(row.get('transcript_bytes'))}, dato informativo",
            f"Ultima actividad: {madrid_dt(row.get('last_activity_utc')) or 'no disponible'}",
            f"Accion: {recommendation(row.get('status') or '')}",
        ],
        "raw": slim_row(row),
    }


def unavailable_context(reason: str, title: str = "Contexto semanal") -> dict:
    return {"available": False, "kind": "missing", "title": title, "reason": reason, "lines": []}


def project_for_item(item: dict) -> dict | None:
    topic = str(item.get("topic") or "").lower()
    name = str(item.get("name") or "").lower()
    item_id = str(item.get("id") or "").lower()
    for project in load_projects():
        haystack = " ".join(
            str(project.get(key, "")).lower()
            for key in ("project_name", "evidence", "notes", "session_key")
        )
        if topic and topic.lower() in haystack:
            return project
        if name and name in haystack:
            return project
        if item_id and item_id in haystack:
            return project
    return None


def load_projects() -> list[dict]:
    if not PROJECTS.exists():
        return []
    projects: list[dict] = []
    current: dict | None = None
    for raw in PROJECTS.read_text(encoding="utf-8").splitlines():
        if raw.startswith("  - "):
            if current:
                projects.append(current)
            current = {}
            raw = "    " + raw[4:]
        if current is None:
            continue
        match = re.match(r"\s+([a-zA-Z0-9_]+):\s*(.*)$", raw)
        if not match:
            continue
        key, value = match.groups()
        value = value.strip().strip('"')
        if value in ("true", "false"):
            current[key] = value == "true"
        else:
            try:
                current[key] = int(value)
            except ValueError:
                current[key] = value
    if current:
        projects.append(current)
    return projects


def latest_project_rows() -> list[dict]:
    rows = []
    for project in load_projects():
        if not project.get("enabled", True):
            continue
        row = latest_history_row(project.get("project_name"), int(project.get("thread_id") or 0))
        if row:
            rows.append(row)
    return rows


def latest_history_row(project_name: str | None, thread_id: int | None) -> dict | None:
    best = None
    for row in history_rows():
        if project_name and row.get("project_name") != project_name:
            continue
        if thread_id and int(row.get("thread_id") or 0) != int(thread_id):
            continue
        best = row
    return best


def history_rows() -> list[dict]:
    if not HISTORY.exists():
        return []
    rows = []
    with HISTORY.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    rows.sort(key=lambda row: row.get("measured_at_utc") or "")
    return rows


def format_usage(row: dict, label: str) -> str:
    used = row.get("context_used_tokens")
    window = row.get("context_window_tokens")
    pct = row.get("context_percentage")
    if used is None:
        return f"{label}: no disponible"
    return f"{label}: {fmt_int(used)} / {fmt_int(window)} tokens ({fmt_pct(pct)} %)"


def format_delta(row: dict) -> str:
    delta = row.get("delta_tokens")
    if delta is None:
        return "sin medicion previa"
    return f"{fmt_signed_int(delta)} tokens ({fmt_pct(row.get('delta_percentage'))} %)"


def recommendation(status: str) -> str:
    if "NORMAL" in status:
        return "ninguna intervencion necesaria."
    if "VIGILAR" in status:
        return "revisar tendencia y evitar cargar historiales completos."
    if "RECOMENDADA" in status:
        return "crear checkpoint y separar contexto activo de historico."
    if "PRIORITARIA" in status:
        return "intervenir antes de iniciar nuevos trabajos extensos."
    return "revisar la recogida de metricas."


def madrid_dt(value: str | None) -> str:
    if not value:
        return ""
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value
    return dt.astimezone(MADRID).strftime("%d/%m/%Y %H:%M")


def fmt_int(value: int | float | None) -> str:
    if value is None:
        return "no disponible"
    return f"{int(value):,}".replace(",", ".")


def fmt_signed_int(value: int | float) -> str:
    sign = "+" if value >= 0 else "-"
    return sign + fmt_int(abs(value))


def fmt_pct(value: int | float | None) -> str:
    if value is None:
        return "no disponible"
    return f"{float(value):.1f}".replace(".", ",")


def fmt_size(value: int | None) -> str:
    if value is None:
        return "no disponible"
    if value >= 1024 * 1024:
        return f"{value / (1024 * 1024):.1f} MB".replace(".", ",")
    return f"{round(value / 1024)} KB"


def slim_row(row: dict) -> dict:
    keys = (
        "project_name",
        "thread_id",
        "context_used_tokens",
        "context_window_tokens",
        "context_percentage",
        "status",
        "measured_at_utc",
        "last_activity_utc",
    )
    return {key: row.get(key) for key in keys}
