"""
services/project_service.py – CRUD for projects stored as JSON on disk.
"""
from __future__ import annotations
import json
import uuid
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from config import PROJECTS_DIR
from models import ProjectCreate, ProjectMeta, ProjectUpdate


def _meta_path(project_id: str) -> Path:
    return PROJECTS_DIR / project_id / "meta.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_meta(project_id: str) -> dict:
    path = _meta_path(project_id)
    if not path.exists():
        raise FileNotFoundError(f"Project {project_id!r} not found")
    return json.loads(path.read_text())


def list_projects() -> list[ProjectMeta]:
    if not PROJECTS_DIR.exists():
        return []
    result = []
    for p in sorted(PROJECTS_DIR.iterdir()):
        meta_file = p / "meta.json"
        if p.is_dir() and meta_file.exists():
            try:
                result.append(ProjectMeta(**json.loads(meta_file.read_text())))
            except Exception:
                pass
    return result


def create_project(data: ProjectCreate) -> ProjectMeta:
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    project_id = str(uuid.uuid4())
    project_dir = PROJECTS_DIR / project_id
    project_dir.mkdir(parents=True)
    (project_dir / "src").mkdir()

    now = _now()
    meta = {
        "id": project_id,
        "name": data.name,
        "description": data.description,
        "build_command": data.build_command,
        "output_dir": data.output_dir,
        "created_at": now,
        "updated_at": now,
    }
    _meta_path(project_id).write_text(json.dumps(meta, indent=2))
    return ProjectMeta(**meta)


def get_project(project_id: str) -> ProjectMeta:
    return ProjectMeta(**_load_meta(project_id))


def update_project(project_id: str, data: ProjectUpdate) -> ProjectMeta:
    meta = _load_meta(project_id)
    for field, value in data.model_dump(exclude_none=True).items():
        meta[field] = value
    meta["updated_at"] = _now()
    _meta_path(project_id).write_text(json.dumps(meta, indent=2))
    return ProjectMeta(**meta)


def delete_project(project_id: str) -> None:
    project_dir = PROJECTS_DIR / project_id
    if not project_dir.exists():
        raise FileNotFoundError(f"Project {project_id!r} not found")
    shutil.rmtree(project_dir)
