import uuid
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.api.routes import router
from app.core.config import settings

app = FastAPI(title=settings.app_name, version=settings.version)
app.include_router(router)

# 允许前端（如 localhost:8080）跨域请求，否则浏览器会报 Failed to fetch
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "http://127.0.0.1:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    """访问根路径时提示：API 文档在 /docs，前端请用前端 dev 地址（如 8080）"""
    return {
        "message": "Serai Backend API",
        "docs": "http://127.0.0.1:8000/docs",
        "health": "http://127.0.0.1:8000/health",
    }

import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("serai")


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    rid = request.headers.get("X-Request-Id") or str(uuid.uuid4())
    request.state.request_id = rid

    start = time.time()
    response = await call_next(request)
    ms = int((time.time() - start) * 1000)

    response.headers["X-Request-Id"] = rid
    logger.info("%s %s %s %dms rid=%s", request.method, request.url.path, response.status_code, ms, rid)
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    rid = getattr(request.state, "request_id", "unknown")
    logger.warning("validation_error rid=%s detail=%s", rid, exc.errors())
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "invalid request body",
                "request_id": rid,
            }
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    rid = getattr(request.state, "request_id", "unknown")
    logger.exception("unhandled_error rid=%s", rid)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "internal error",
                "request_id": rid,
            }
        },
    )