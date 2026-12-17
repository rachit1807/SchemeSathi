from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.routing import APIRouter

from app.config import APP_ENV, CORS_ORIGINS
from app.models import Base, engine
from app.routers import admin, auth, schemes, workspace
from app.services.catalog import catalog


@asynccontextmanager
async def lifespan(_app: FastAPI):
    catalog()
    if APP_ENV != "production":
        Base.metadata.create_all(engine)
    yield


app = FastAPI(title="SchemeSathi API", version="0.1.0", lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=1024)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
api = APIRouter(prefix="/api")
for router in (auth.router, schemes.router, workspace.router, admin.router):
    api.include_router(router)


@api.get("/health")
def health():
    return {"status": "ok"}


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, error: RequestValidationError):
    issues = [{"loc": item["loc"], "type": item["type"]} for item in error.errors()]
    return JSONResponse(
        status_code=422,
        content={"detail": "Check the supplied values.", "issues": issues},
    )


@app.middleware("http")
async def private_cache_control(request: Request, call_next):
    response = await call_next(request)
    if request.url.path.startswith("/api") and (
        request.method != "GET" or request.headers.get("authorization")
    ):
        response.headers["Cache-Control"] = "no-store"
    return response


app.include_router(api)
