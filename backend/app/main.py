"""LimbO2 API - entry point.

Run locally:  uvicorn app.main:app --reload   (from the backend/ folder)
Interactive API docs: http://localhost:8000/docs
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import models  # noqa: F401  (registers the tables)
from .config import CORS_ORIGINS, FRONTEND_DIST
from .database import Base, engine
from .routers import auth, measurements, patients

@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)  # create tables on first start
    yield


app = FastAPI(
    lifespan=lifespan,
    title="LimbO2 API",
    version="1.0.0",
    description=(
        "Tissue-oxygenation monitoring for limb perfusion follow-up. "
        "LimbO2 complements, and does not replace, clinical assessment."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["system"])
def health():
    return {"status": "ok", "service": "LimbO2"}


app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(measurements.router)

# ---- Serve the built React app (single-service deployment) ---------------
_dist = os.path.abspath(FRONTEND_DIST)
if os.path.isdir(_dist):
    _assets = os.path.join(_dist, "assets")
    if os.path.isdir(_assets):
        app.mount("/assets", StaticFiles(directory=_assets), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = os.path.join(_dist, full_path)
        if full_path and os.path.isfile(candidate) and os.path.abspath(candidate).startswith(_dist):
            return FileResponse(candidate)
        return FileResponse(os.path.join(_dist, "index.html"))
