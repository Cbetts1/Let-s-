"""
services/ai_service.py – Pluggable AI backend.

Supports three providers (set AI_PROVIDER env var):
  stub   – returns a canned response; zero external dependencies
  openai – calls any OpenAI-compatible REST API (OpenAI, LM Studio, Ollama /v1)
  ollama – calls Ollama's native /api/chat endpoint

AI responses MUST be a JSON block embedded in the assistant message:
  ```json
  {
    "message": "Explanation for the user",
    "actions": [
      {"type": "write_file", "path": "src/app.py", "content": "..."},
      {"type": "delete_file", "path": "old.txt"},
      {"type": "build"},
      {"type": "deploy"}
    ]
  }
  ```
If the model returns plain text the service wraps it in a message-only response.
"""
from __future__ import annotations
import json
import re
import logging
from typing import Any

import httpx

from config import (
    AI_PROVIDER,
    OPENAI_BASE_URL, OPENAI_API_KEY, OPENAI_MODEL,
    OLLAMA_BASE_URL, OLLAMA_MODEL,
)
from models import ChatMessage, ChatResponse, AIFileAction

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are an expert full-stack developer assisting the owner of a VPS builder platform.
You have access to the project's files (provided in the user messages).
When asked to make changes, respond with a JSON block in the following exact format:

```json
{
  "message": "<clear explanation of what you did or are doing>",
  "actions": [
    {"type": "write_file", "path": "<project-relative path>", "content": "<full file content>"},
    {"type": "delete_file", "path": "<project-relative path>"},
    {"type": "build"},
    {"type": "deploy"}
  ]
}
```

Rules:
- "actions" may be an empty list if no file changes are needed.
- Always include "message".
- For write_file, always provide the FULL file content, not a diff.
- Paths must be relative to the project root (e.g. "src/index.js", not "/src/index.js").
- Only include build/deploy actions when the user explicitly requests it.
"""


def _parse_response(raw: str) -> ChatResponse:
    """Extract JSON block from model output; fall back to plain-text message."""
    match = re.search(r"```json\s*(.*?)\s*```", raw, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(1))
            actions = [AIFileAction(**a) for a in data.get("actions", [])]
            return ChatResponse(message=data.get("message", raw), actions=actions, raw=data)
        except Exception as exc:
            log.warning("Failed to parse AI JSON block: %s", exc)
    return ChatResponse(message=raw, actions=[])


# ── Stub provider ─────────────────────────────────────────────────────────────

def _stub_chat(messages: list[ChatMessage]) -> ChatResponse:
    last = messages[-1].content if messages else ""
    reply = (
        "I'm the **stub AI** — no real LLM is configured yet.\n\n"
        f"You said: _{last}_\n\n"
        "Set `AI_PROVIDER=openai` (or `ollama`) and the matching env vars to enable a real model."
    )
    return ChatResponse(message=reply, actions=[])


# ── OpenAI-compatible provider ────────────────────────────────────────────────

def _openai_chat(messages: list[ChatMessage]) -> ChatResponse:
    headers = {"Content-Type": "application/json"}
    if OPENAI_API_KEY:
        headers["Authorization"] = f"Bearer {OPENAI_API_KEY}"

    payload = {
        "model": OPENAI_MODEL,
        "messages": [{"role": m.role, "content": m.content} for m in messages],
        "temperature": 0.3,
    }
    with httpx.Client(timeout=120) as client:
        resp = client.post(f"{OPENAI_BASE_URL}/chat/completions", json=payload, headers=headers)
        resp.raise_for_status()
    raw = resp.json()["choices"][0]["message"]["content"]
    return _parse_response(raw)


# ── Ollama native provider ────────────────────────────────────────────────────

def _ollama_chat(messages: list[ChatMessage]) -> ChatResponse:
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": m.role, "content": m.content} for m in messages],
        "stream": False,
    }
    with httpx.Client(timeout=300) as client:
        resp = client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
        resp.raise_for_status()
    raw = resp.json()["message"]["content"]
    return _parse_response(raw)


# ── Public entry point ────────────────────────────────────────────────────────

def run_chat(messages: list[ChatMessage], context_files: dict[str, str]) -> ChatResponse:
    """
    messages      – conversation history (role/content pairs)
    context_files – {path: content} map of files to inject into the system message
    """
    augmented: list[ChatMessage] = [ChatMessage(role="system", content=SYSTEM_PROMPT)]

    if context_files:
        file_block = "\n\n".join(
            f"### {path}\n```\n{content}\n```"
            for path, content in context_files.items()
        )
        augmented.append(ChatMessage(
            role="system",
            content=f"Here are the project files the user has selected for context:\n\n{file_block}",
        ))

    augmented.extend(messages)

    if AI_PROVIDER == "openai":
        return _openai_chat(augmented)
    if AI_PROVIDER == "ollama":
        return _ollama_chat(augmented)
    return _stub_chat(augmented)
