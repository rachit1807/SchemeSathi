from os import environ
from secrets import token_urlsafe


APP_ENV = environ.get("APP_ENV", "development")
CORS_ORIGINS = [
    origin.strip()
    for origin in environ.get(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
]
DATABASE_URL = environ.get("DATABASE_URL", "sqlite:///./schemesathi.sqlite3")
if DATABASE_URL.startswith(("postgres://", "postgresql://")):
    DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL.split("://", 1)[1]

JWT_SECRET = environ.get("JWT_SECRET") or ""
if APP_ENV == "production" and len(JWT_SECRET) < 32:
    raise RuntimeError("Set a stable JWT_SECRET of at least 32 characters.")
JWT_SECRET = JWT_SECRET or token_urlsafe(48)
SEMANTIC_MODEL_PATH = environ.get("SEMANTIC_MODEL_PATH", "")
