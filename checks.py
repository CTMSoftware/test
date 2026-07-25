from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from config import PROJECTS, SERVER_CHECKS, WORKSPACE
from context_monitor import weekly_context_for


HTTP_TIMEOUT = 4
COMMAND_TIMEOUT = 6
SYSTEM_SCAN_ROOTS = [
    Path("/srv/ctmia/test-center/dev"),
    Path("/var/log"),
    Path("/tmp"),
]
TRASH_ROOTS = [
    Path.home() / ".local/share/Trash/files",
    WORKSPACE / ".trash",
    Path.home() / ".Trash",
]
DATABASE_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".sql", ".dump"}


def visible_projects() -> list[dict[str, Any]]:
    if os.getenv("CTMIA_INCLUDE_DEPRECATED") == "1":
        return PROJECTS
    return [item for item in PROJECTS if not item.get("deprecated")]


def public_project_fields(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": item["id"],
        "name": item["name"],
        "description": item.get("description", ""),
        "version": project_version(item),
        "repository": project_repository(item),
        "external_link_only": bool(item.get("external_link_only")),
        "topic": item.get("topic"),
        "depends_on": item.get("depends_on", []),
    }


def run_all() -> dict[str, Any]:
    started = time.time()
    checks = [run_target(item) for item in SERVER_CHECKS + visible_projects()]
    return {
        "generated_at": utc_now(),
        "duration_ms": round((time.time() - started) * 1000),
        "summary": summarize(checks),
        "server": server_metrics(),
        "checks": checks,
    }


def run_one(check_id: str) -> dict[str, Any] | None:
    for item in SERVER_CHECKS + visible_projects():
        if item["id"] == check_id:
            return run_target(item)
    return None


def catalog() -> list[dict[str, Any]]:
    rows = []
    for item in SERVER_CHECKS + visible_projects():
        row = public_project_fields(item)
        row.update(
            {
                "deprecated": bool(item.get("deprecated")),
                "paths": item.get("paths", []),
                "urls": item.get("urls", []),
                "environments": item.get("environments", []),
                "ports": item.get("ports", []),
                "services": item.get("services", []),
            }
        )
        rows.append(row)
    return rows


def run_target(item: dict[str, Any]) -> dict[str, Any]:
    started = time.time()
    results: list[dict[str, Any]] = []
    disk_usage = project_disk_usage(item)

    for rel_path in item.get("paths", []):
        results.append(check_path(rel_path))
        git_result = check_git(rel_path)
        if git_result:
            results.append(git_result)

    if disk_usage["bytes"] > 0:
        results.append(
            {
                "kind": "disk",
                "name": "Ocupacion en disco",
                "status": "ok",
                "detail": f'{disk_usage["gb"]:.2f} GB',
                "data": disk_usage,
            }
        )

    for manual in item.get("manual_checks", []):
        results.append(
            {
                "kind": "manual",
                "name": manual.get("name", "Registro"),
                "status": manual.get("status", "warn"),
                "detail": manual.get("detail", ""),
            }
        )

    for port in item.get("ports", []):
        results.append(check_port(port["name"], port["host"], int(port["port"])))

    for url in item.get("urls", []):
        results.append(check_url(url["name"], url["url"]))

    for service in item.get("services", []):
        results.append(check_service(service))

    status = worst_status([result["status"] for result in results])
    payload = public_project_fields(item)
    payload.update(
        {
            "environments": item.get("environments", []),
            "disk_usage": disk_usage,
            "status": status,
            "duration_ms": round((time.time() - started) * 1000),
            "weekly_context": weekly_context_for(item),
            "results": results,
        }
    )
    return payload


def project_disk_usage(item: dict[str, Any]) -> dict[str, Any]:
    entries = []
    for rel_path in item.get("paths", []):
        path = (WORKSPACE / rel_path).resolve()
        if not path.exists():
            continue
        size = path_size(path)
        entries.append({"name": rel_path, "path": str(path), "bytes": size, "gb": bytes_to_gb(size)})
    total = sum(entry["bytes"] for entry in entries)
    return {"bytes": total, "gb": bytes_to_gb(total), "paths": entries}


def check_path(rel_path: str) -> dict[str, Any]:
    path = WORKSPACE / rel_path
    exists = path.exists()
    return {
        "kind": "path",
        "name": rel_path,
        "status": "ok" if exists else "down",
        "detail": "existe" if exists else "no existe",
    }


def check_git(rel_path: str) -> dict[str, Any] | None:
    path = WORKSPACE / rel_path
    if not (path / ".git").exists():
        return None

    proc = run_git(path, ["status", "--short"])
    if proc["returncode"] != 0:
        return {
            "kind": "git",
            "name": rel_path,
            "status": "warn",
            "detail": proc["stderr"] or proc["stdout"] or "git status fallo",
        }

    lines = [line for line in proc["stdout"].splitlines() if line.strip()]
    return {
        "kind": "git",
        "name": rel_path,
        "status": "warn" if lines else "ok",
        "detail": f"{len(lines)} cambio(s) local(es)" if lines else "limpio",
        "data": {"changes": lines[:20], "truncated": len(lines) > 20},
    }


def project_version(item: dict[str, Any]) -> str:
    if item.get("version"):
        return str(item["version"])
    for rel_path in item.get("paths", []):
        path = WORKSPACE / rel_path
        version = read_project_version(path)
        if version:
            return version
    return "sin version registrada"


def read_project_version(path: Path) -> str:
    version_file = path / "VERSION"
    if version_file.exists():
        return read_first_line(str(version_file)) or ""

    package_file = path / "package.json"
    if package_file.exists():
        try:
            data = json.loads(package_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return ""
        if data.get("version"):
            return str(data["version"])

    pyproject_file = path / "pyproject.toml"
    if pyproject_file.exists():
        try:
            for line in pyproject_file.read_text(encoding="utf-8").splitlines():
                if line.strip().startswith("version"):
                    return line.split("=", 1)[1].strip().strip('"')
        except OSError:
            return ""
    return ""


def project_repository(item: dict[str, Any]) -> str:
    if item.get("repository"):
        return str(item["repository"])
    for rel_path in item.get("paths", []):
        path = WORKSPACE / rel_path
        if not (path / ".git").exists():
            continue
        proc = run_git(path, ["remote", "get-url", "origin"])
        if proc["returncode"] == 0 and proc["stdout"].strip():
            return proc["stdout"].strip()
    return ""


def run_git(path: Path, args: list[str]) -> dict[str, Any]:
    repo = str(path.resolve())
    return run_command(["git", "-c", f"safe.directory={repo}", "-C", repo, *args])


def check_port(name: str, host: str, port: int) -> dict[str, Any]:
    started = time.time()
    try:
        with socket.create_connection((host, port), timeout=3):
            detail = f"{host}:{port} abierto"
            status = "ok"
    except OSError as exc:
        detail = f"{host}:{port} no responde ({exc})"
        status = "down"
    return {
        "kind": "port",
        "name": name,
        "status": status,
        "detail": detail,
        "duration_ms": round((time.time() - started) * 1000),
    }


def check_url(name: str, url: str) -> dict[str, Any]:
    started = time.time()
    request = urllib.request.Request(url, headers={"User-Agent": "ctmia-test-center/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT) as response:
            code = response.getcode()
            body = response.read(512)
            status = "ok" if 200 <= code < 400 else "warn"
            detail = f"HTTP {code}"
            data = {"sample": body.decode("utf-8", errors="replace")[:160]}
    except urllib.error.HTTPError as exc:
        status = "warn" if exc.code < 500 else "down"
        detail = f"HTTP {exc.code}"
        data = {}
    except Exception as exc:
        status = "down"
        detail = str(exc)
        data = {}

    return {
        "kind": "url",
        "name": name,
        "status": status,
        "detail": detail,
        "duration_ms": round((time.time() - started) * 1000),
        "data": data,
    }


def check_service(service: str) -> dict[str, Any]:
    if not shutil.which("systemctl"):
        return {"kind": "service", "name": service, "status": "warn", "detail": "systemctl no disponible"}

    proc = run_command(["systemctl", "is-active", service])
    active = proc["stdout"].strip()
    return {
        "kind": "service",
        "name": service,
        "status": "ok" if active == "active" else "warn",
        "detail": active or proc["stderr"] or "sin respuesta",
    }


def server_metrics() -> dict[str, Any]:
    return {
        "disk": disk_metrics(),
        "memory": memory_metrics(),
        "load": os.getloadavg() if hasattr(os, "getloadavg") else None,
        "uptime": read_first_line("/proc/uptime"),
    }


def disk_detail() -> dict[str, Any]:
    usage = disk_metrics()
    return {
        "scope": str(WORKSPACE),
        "usage": usage,
        "projects": project_disk_blocks(),
        "system": system_disk_block(),
        "trash": trash_disk_block(),
    }


def project_disk_blocks() -> list[dict[str, Any]]:
    blocks: list[dict[str, Any]] = []
    for project in visible_projects():
        entries = []
        for rel_path in project.get("paths", []):
            path = (WORKSPACE / rel_path).resolve()
            if not path.exists():
                continue
            entries.append(
                {
                    "name": rel_path,
                    "path": str(path),
                    "bytes": path_size(path),
                    "databases": largest_files(path, DATABASE_SUFFIXES, limit=5),
                }
            )
        if not entries:
            continue
        total = sum(item["bytes"] for item in entries)
        blocks.append(
            {
                "id": project["id"],
                "name": project["name"],
                "topic": project.get("topic", ""),
                "bytes": total,
                "gb": bytes_to_gb(total),
                "paths": sorted(entries, key=lambda item: item["bytes"], reverse=True),
            }
        )
    blocks.sort(key=lambda item: item["bytes"], reverse=True)
    return blocks


def system_disk_block() -> dict[str, Any]:
    project_roots = []
    for project in visible_projects():
        for rel_path in project.get("paths", []):
            path = (WORKSPACE / rel_path).resolve()
            if path.exists():
                project_roots.append(path)
    roots = [WORKSPACE, *SYSTEM_SCAN_ROOTS]
    files: list[dict[str, Any]] = []
    for root in roots:
        if root.exists():
            files.extend(largest_files(root, limit=30, exclude_roots=project_roots))
    files.sort(key=lambda item: item["bytes"], reverse=True)
    return {"files": files[:20]}


def trash_disk_block() -> dict[str, Any]:
    entries = []
    for root in TRASH_ROOTS:
        if not root.exists():
            continue
        size = path_size(root)
        entries.append({"name": root.name, "path": str(root), "bytes": size, "gb": bytes_to_gb(size)})
    total = sum(item["bytes"] for item in entries)
    return {"bytes": total, "gb": bytes_to_gb(total), "entries": sorted(entries, key=lambda item: item["bytes"], reverse=True)}


def path_size(path: Path) -> int:
    proc = run_command(["du", "-x", "-B1", "-s", str(path)])
    first = proc["stdout"].splitlines()[0] if proc["stdout"].splitlines() else ""
    try:
        return int(first.split("\t", 1)[0])
    except (IndexError, ValueError):
        return 0


def largest_files(
    root: Path,
    suffixes: set[str] | None = None,
    limit: int = 10,
    exclude_roots: list[Path] | None = None,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    excludes = exclude_roots or []
    for dirpath, dirnames, filenames in os.walk(root):
        current = Path(dirpath).resolve()
        if any(current == excluded or excluded in current.parents for excluded in excludes):
            dirnames[:] = []
            continue
        dirnames[:] = [name for name in dirnames if name not in {".git", "__pycache__", "node_modules", ".venv"}]
        for filename in filenames:
            path = current / filename
            if suffixes and path.suffix.lower() not in suffixes:
                continue
            try:
                stat = path.stat()
            except OSError:
                continue
            rows.append({"name": filename, "path": str(path), "bytes": stat.st_size, "gb": bytes_to_gb(stat.st_size)})
    rows.sort(key=lambda item: item["bytes"], reverse=True)
    return rows[:limit]


def bytes_to_gb(value: int) -> float:
    return round(value / 1024**3, 2)


def disk_metrics() -> dict[str, Any]:
    usage = shutil.disk_usage(str(WORKSPACE))
    return {
        "total_gb": round(usage.total / 1024**3, 2),
        "used_gb": round(usage.used / 1024**3, 2),
        "free_gb": round(usage.free / 1024**3, 2),
        "used_percent": round(usage.used * 100 / usage.total, 1),
    }


def memory_metrics() -> dict[str, Any]:
    meminfo: dict[str, int] = {}
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as handle:
            for line in handle:
                key, value = line.split(":", 1)
                meminfo[key] = int(value.strip().split()[0])
    except OSError:
        return {}

    total = meminfo.get("MemTotal", 0)
    available = meminfo.get("MemAvailable", 0)
    used = max(total - available, 0)
    return {
        "total_mb": round(total / 1024),
        "available_mb": round(available / 1024),
        "used_mb": round(used / 1024),
        "used_percent": round(used * 100 / total, 1) if total else None,
    }


def memory_detail() -> dict[str, Any]:
    proc = run_command(["ps", "-eo", "pid,comm,%mem,rss,args", "--sort=-rss"])
    processes: list[dict[str, Any]] = []
    for line in proc["stdout"].splitlines()[1:]:
        parts = line.split(None, 4)
        if len(parts) < 5:
            continue
        pid, command, mem_percent, rss, args = parts
        try:
            rss_kb = int(rss)
            mem_value = float(mem_percent)
        except ValueError:
            continue
        processes.append(
            {
                "pid": int(pid) if pid.isdigit() else pid,
                "command": command,
                "mem_percent": mem_value,
                "rss_mb": round(rss_kb / 1024, 1),
                "args": args[:180],
            }
        )
    return {
        "generated_at": utc_now(),
        "memory": memory_metrics(),
        "processes": processes[:5],
        "error": proc["stderr"].strip() if proc["returncode"] != 0 else "",
    }


def load_detail() -> dict[str, Any]:
    cpus = os.cpu_count() or 1
    load = os.getloadavg() if hasattr(os, "getloadavg") else None
    return {
        "load": load,
        "cpus": cpus,
        "explanation": "Carga media del sistema durante 1, 5 y 15 minutos. Compara tareas esperando CPU/IO frente a CPU disponibles.",
    }


def summarize(checks: list[dict[str, Any]]) -> dict[str, int]:
    summary = {"ok": 0, "warn": 0, "down": 0}
    for check in checks:
        summary[check["status"]] = summary.get(check["status"], 0) + 1
    return summary


def worst_status(statuses: list[str]) -> str:
    if "down" in statuses:
        return "down"
    if "warn" in statuses:
        return "warn"
    return "ok"


def run_command(args: list[str]) -> dict[str, Any]:
    try:
        proc = subprocess.run(
            args,
            cwd=str(WORKSPACE),
            text=True,
            capture_output=True,
            timeout=COMMAND_TIMEOUT,
            check=False,
        )
        return {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
    except Exception as exc:
        return {"returncode": 1, "stdout": "", "stderr": str(exc)}


def read_first_line(path: str) -> str | None:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return handle.readline().strip()
    except OSError:
        return None


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def to_json(data: Any) -> bytes:
    return json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
