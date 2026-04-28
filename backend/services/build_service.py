"""
services/build_service.py – Run project build commands and deploy outputs.
"""
from __future__ import annotations
import json
import shutil
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

from config import PROJECTS_DIR, LIVE_DIR
from models import BuildRecord


def _builds_dir(project_id: str) -> Path:
    d = PROJECTS_DIR / project_id / ".builds"
    d.mkdir(exist_ok=True)
    return d


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def list_builds(project_id: str) -> list[BuildRecord]:
    d = _builds_dir(project_id)
    records = []
    for f in sorted(d.glob("*.json"), reverse=True):
        try:
            records.append(BuildRecord(**json.loads(f.read_text())))
        except Exception:
            pass
    return records


def get_build(project_id: str, build_id: str) -> BuildRecord:
    path = _builds_dir(project_id) / f"{build_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"Build {build_id!r} not found")
    return BuildRecord(**json.loads(path.read_text()))


def _save_build(record: BuildRecord) -> None:
    path = _builds_dir(record.project_id) / f"{record.id}.json"
    path.write_text(json.dumps(record.model_dump(), indent=2))


def run_build(project_id: str, build_command: str) -> BuildRecord:
    build_id = str(uuid.uuid4())
    record = BuildRecord(
        id=build_id,
        project_id=project_id,
        triggered_at=_now(),
        status="running",
    )
    _save_build(record)

    project_dir = PROJECTS_DIR / project_id

    try:
        if not build_command.strip():
            raise ValueError("No build command configured for this project")

        result = subprocess.run(
            build_command,
            shell=True,
            cwd=str(project_dir),
            capture_output=True,
            text=True,
            timeout=300,
        )
        log = result.stdout + result.stderr
        if result.returncode == 0:
            record.status = "success"
        else:
            record.status = "failed"
        record.log = log
    except subprocess.TimeoutExpired:
        record.status = "failed"
        record.log = "Build timed out after 300 seconds."
    except Exception as exc:
        record.status = "failed"
        record.log = str(exc)

    _save_build(record)
    return record


def deploy_build(project_id: str, project_name: str, output_dir: str, build_id: str) -> BuildRecord:
    record = get_build(project_id, build_id)
    if record.status != "success":
        raise ValueError("Can only deploy a successful build")

    src = PROJECTS_DIR / project_id / output_dir
    if not src.exists():
        raise FileNotFoundError(f"Output directory {output_dir!r} does not exist after build")

    dest = LIVE_DIR / project_name
    dest.parent.mkdir(parents=True, exist_ok=True)

    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)

    record.deployed = True
    record.log += f"\n\nDeployed to {dest}"
    _save_build(record)
    return record
