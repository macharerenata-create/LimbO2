"""Application settings, read from environment variables.

Every value has a safe default for local development, so the app runs
without any configuration (SQLite file database). In Docker / Render the
variables below are set to use PostgreSQL.
"""
import os


def _normalize_db_url(url: str) -> str:
    # Render and Heroku give "postgres://..."; SQLAlchemy + psycopg 3 need
    # "postgresql+psycopg://...".
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


DATABASE_URL = _normalize_db_url(os.getenv("DATABASE_URL", "sqlite:///./limbo2.db"))

# Used to sign login tokens. MUST be changed in production.
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me-in-production-0123456789")
ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "480"))  # one 8 h shift

# Comma-separated list of allowed frontend origins (only needed when the
# frontend runs on a different host, e.g. the Vite dev server).
CORS_ORIGINS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if o.strip()
]

# Folder with the built React app (frontend/dist). If it exists, the API also
# serves the web app, so a single service runs the whole product.
FRONTEND_DIST = os.getenv(
    "FRONTEND_DIST",
    os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"),
)
