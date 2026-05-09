import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import AdjustmentLog, InboundRecord, InventoryCheck, Material, OutboundRecord, StockWarning, Supplier, TransferRequest, User
from app.services.inventory_service import seed_demo_data


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        stream=sys.stdout,
    )


logger = logging.getLogger("warehouse-platform")


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    settings = get_settings()
    settings.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_demo_data(db)
        db.commit()
    logger.info("应用启动完成，数据库文件：%s", settings.sqlite_path)
    yield
    logger.info("应用已停止")


settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "请求处理失败"
    if exc.status_code == 200:
        code = 401 if "登录" in message else 400
        return JSONResponse({"code": code, "message": message, "data": {}}, status_code=200)
    return JSONResponse({"code": exc.status_code, "message": message, "data": {}}, status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning("参数校验失败: %s", exc.errors())
    return JSONResponse({"code": 422, "message": "请求参数不完整或格式不正确", "data": {}}, status_code=200)


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("未处理异常: %s", exc)
    return JSONResponse({"code": 500, "message": "服务器错误，请稍后重试", "data": {}}, status_code=500)


@app.get("/health")
def health():
    return {"code": 200, "message": "ok", "data": {"status": "healthy"}}


app.include_router(api_router)

