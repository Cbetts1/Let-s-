"""
models.py – Pydantic request/response models.
"""
from __future__ import annotations
from typing import Any, Optional
from pydantic import BaseModel, Field


# ── Projects ─────────────────────────────────────────────────────────────────

class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=64, pattern=r"^[a-zA-Z0-9_\-]+$")
    description: str = ""
    build_command: str = ""
    output_dir: str = "dist"


class ProjectUpdate(BaseModel):
    description: Optional[str] = None
    build_command: Optional[str] = None
    output_dir: Optional[str] = None


class ProjectMeta(BaseModel):
    id: str
    name: str
    description: str
    build_command: str
    output_dir: str
    created_at: str
    updated_at: str


# ── Files ─────────────────────────────────────────────────────────────────────

class FileWrite(BaseModel):
    content: str


class FileNode(BaseModel):
    name: str
    path: str
    type: str   # "file" | "dir"
    children: list[FileNode] = []


FileNode.model_rebuild()


# ── AI ────────────────────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str           # "user" | "assistant" | "system"
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    context_files: list[str] = []   # project-relative paths to include as context


class AIFileAction(BaseModel):
    type: str           # "write_file" | "delete_file" | "build" | "deploy"
    path: Optional[str] = None
    content: Optional[str] = None


class ChatResponse(BaseModel):
    message: str
    actions: list[AIFileAction] = []
    raw: Any = None


# ── Builds ────────────────────────────────────────────────────────────────────

class BuildRecord(BaseModel):
    id: str
    project_id: str
    triggered_at: str
    status: str         # "running" | "success" | "failed"
    log: str = ""
    deployed: bool = False
