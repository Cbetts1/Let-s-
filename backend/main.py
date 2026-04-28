"""
main.py – FastAPI application entry point.
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import logging

from config import BASE_DIR, API_TOKEN
from routers import projects, files, ai, builds

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="VPS Builder", version="1.0.0", docs_url="/api/docs")

# CORS – restrict to same origin in production; loosen only during local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Optional bearer-token auth middleware ────────────────────────────────────
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    if not API_TOKEN:
        return await call_next(request)
    if request.url.path.startswith("/api"):
        auth = request.headers.get("Authorization", "")
        if auth != f"Bearer {API_TOKEN}":
            return HTTPException(status_code=401, detail="Unauthorized").__class__(
                status_code=401
            )
    return await call_next(request)


# ── API routers ───────────────────────────────────────────────────────────────
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(files.router,    prefix="/api/projects", tags=["files"])
app.include_router(ai.router,       prefix="/api/projects", tags=["ai"])
app.include_router(builds.router,   prefix="/api/projects", tags=["builds"])


# ── Serve the SPA ─────────────────────────────────────────────────────────────
FRONTEND_DIR = BASE_DIR / "frontend"

if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets" if (FRONTEND_DIR / "assets").exists() else FRONTEND_DIR)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        index = FRONTEND_DIR / "index.html"
        if index.exists():
            return FileResponse(str(index))
        return FileResponse(str(FRONTEND_DIR / "index.html"))


if __name__ == "__main__":
    import uvicorn
    from config import HOST, PORT
    uvicorn.run("main:app", host=HOST, port=PORT, reload=False)
