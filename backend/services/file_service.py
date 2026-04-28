"""
services/file_service.py – File read/write/delete inside a project directory.
All paths are validated to stay within the project root (no path traversal).
"""
from __future__ import annotations
import os
from pathlib import Path
from typing import Optional

from config import PROJECTS_DIR
from models import FileNode


# ── Helpers ──────────────────────────────────────────────────────────────────

def _project_root(project_id: str) -> Path:
    root = PROJECTS_DIR / project_id
    if not root.exists():
        raise FileNotFoundError(f"Project {project_id!r} not found")
    return root


def _safe_path(project_id: str, rel_path: str) -> Path:
    """Resolve rel_path inside the project dir; raise if it escapes."""
    root = _project_root(project_id)
    # Strip leading slashes/dots so join works correctly
    clean = rel_path.lstrip("/")
    resolved = (root / clean).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        raise PermissionError(f"Path {rel_path!r} is outside the project directory")
    return resolved


# ── Directory tree ────────────────────────────────────────────────────────────

IGNORED = {"meta.json", ".git", "__pycache__", "node_modules", ".next"}


def _build_tree(base: Path, rel: str = "") -> list[FileNode]:
    nodes: list[FileNode] = []
    try:
        entries = sorted(base.iterdir(), key=lambda e: (e.is_file(), e.name.lower()))
    except PermissionError:
        return nodes

    for entry in entries:
        if entry.name in IGNORED or entry.name.startswith("."):
            continue
        node_path = f"{rel}/{entry.name}".lstrip("/")
        if entry.is_dir():
            children = _build_tree(entry, node_path)
            nodes.append(FileNode(name=entry.name, path=node_path, type="dir", children=children))
        else:
            nodes.append(FileNode(name=entry.name, path=node_path, type="file"))
    return nodes


def get_file_tree(project_id: str) -> list[FileNode]:
    root = _project_root(project_id)
    return _build_tree(root)


# ── Read / Write / Delete ─────────────────────────────────────────────────────

def read_file(project_id: str, rel_path: str) -> str:
    path = _safe_path(project_id, rel_path)
    if not path.exists():
        raise FileNotFoundError(f"{rel_path!r} not found")
    if path.is_dir():
        raise IsADirectoryError(f"{rel_path!r} is a directory")
    return path.read_text(errors="replace")


def write_file(project_id: str, rel_path: str, content: str) -> None:
    path = _safe_path(project_id, rel_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def delete_file(project_id: str, rel_path: str) -> None:
    path = _safe_path(project_id, rel_path)
    if not path.exists():
        raise FileNotFoundError(f"{rel_path!r} not found")
    if path.is_dir():
        import shutil
        shutil.rmtree(path)
    else:
        path.unlink()


def create_folder(project_id: str, rel_path: str) -> None:
    path = _safe_path(project_id, rel_path)
    path.mkdir(parents=True, exist_ok=True)
