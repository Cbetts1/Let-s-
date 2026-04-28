"""
config.py – Central configuration for VPS Builder.
All paths and tunables live here; edit to suit your VPS.
"""
import os
from pathlib import Path

# ── Directories ─────────────────────────────────────────────────────────────
BASE_DIR      = Path(os.getenv("VPSBUILDER_BASE", "/opt/vpsbuilder"))
DATA_DIR      = Path(os.getenv("VPSBUILDER_DATA", "/opt/vpsbuilder/data"))
PROJECTS_DIR  = DATA_DIR / "projects"
LIVE_DIR      = Path(os.getenv("VPSBUILDER_LIVE", "/var/www/bettsfoundations.org/live"))

# ── Server ───────────────────────────────────────────────────────────────────
HOST          = os.getenv("VPSBUILDER_HOST", "127.0.0.1")
PORT          = int(os.getenv("VPSBUILDER_PORT", "8765"))

# ── AI provider ──────────────────────────────────────────────────────────────
# Set AI_PROVIDER to "openai", "ollama", or "stub"
AI_PROVIDER   = os.getenv("AI_PROVIDER", "stub")

# OpenAI-compatible base URL (works with OpenAI, LM Studio, or any OpenAI-compat server)
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_API_KEY  = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL    = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Ollama settings (if AI_PROVIDER=ollama)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL    = os.getenv("OLLAMA_MODEL", "llama3")

# ── Security ─────────────────────────────────────────────────────────────────
# Simple bearer token; set via env var or edit here.
# Leave empty to disable auth (only safe behind NGINX on localhost).
API_TOKEN     = os.getenv("VPSBUILDER_TOKEN", "")
