#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
main_fastapi_app.py
──────────────────────────────────────────────────────────────
• 整合业务路由、静态资源、鉴权中间件
• CORS 全开放（仅建议在开发 / 测试环境）
• 过滤掉 K8s / SLB 健康探针产生的 "HEAD /" 访问日志
• 自定义 422 参数校验异常返回格式

运行：
    python main_fastapi_app.py           # 本地调试
或：
    uvicorn main_fastapi_app:app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations
import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from loguru import logger
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from uvicorn import Config, Server

from lib.log.AppLogger import AppLogger
from routers import (
    audience_router,
    authority_router,
    category_router,
    content_router,
    coupon_router,
    conversion_router,
    label_router,
    setting_router,
    strategy_router,
    test_router,
    unsubscribe_router,
    operation_log_router,
    security_audit_router,
    security_config_router,
    channel_route_router,
)  # 初始化 Loguru 输出格式
AppLogger.configure()  # 配置 Loguru 输出格式


# ─────────────────────────── 创建应用 ───────────────────────────────
app = FastAPI()

# ---------- CORS ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # 开发环境允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- 业务路由 ----------
app.include_router(strategy_router.router)
app.include_router(authority_router.router)
app.include_router(audience_router.router)
app.include_router(setting_router.router)
app.include_router(coupon_router.router)
app.include_router(content_router.router)
app.include_router(conversion_router.router)
app.include_router(label_router.router)
app.include_router(unsubscribe_router.router)
app.include_router(test_router.router)
app.include_router(category_router.router)
# 系统功能增强路由
app.include_router(operation_log_router.router)
app.include_router(security_audit_router.router)
app.include_router(security_config_router.router)
app.include_router(channel_route_router.router)

# ---------- 操作日志中间件（需要在认证中间件之前注册，以便在响应阶段获取用户信息）----------
from lib.middleware.operation_log_middleware import OperationLogMiddleware
app.add_middleware(OperationLogMiddleware)

# ---------- 权限中间件 ----------
app.middleware("http")(authority_router.auth_middleware)

# ---------- 静态文件（前端构建产物） ----------
DIST_DIR = Path(__file__).with_name("dist")  # 与脚本同目录下的 dist/
app.mount("/", StaticFiles(directory=DIST_DIR, html=True), name="static")

# ─────────────────────────── 全局异常处理 ───────────────────────────
@app.exception_handler(RequestValidationError)
# async def validation_exception_handler(request: Request, exc: RequestValidationError):
#     logger.error("❌ ValidationError %s %s: %s", request.method, request.url, exc.errors())
#     return JSONResponse(status_code=422, content={"detail": exc.errors()})
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    try:
        # 将错误信息转换为可序列化的格式
        error_details = []
        for error in exc.errors():
            # 确保所有值都是可序列化的
            error_detail = {
                "loc": [str(loc) for loc in error.get("loc", [])],  # 转换为字符串
                "msg": str(error.get("msg", "")),  # 确保是字符串
                "type": str(error.get("type", ""))  # 确保是字符串
            }
            # 添加input字段（如果存在）
            if "input" in error:
                error_detail["input"] = str(error["input"])
            error_details.append(error_detail)

        logger.error("❌ ValidationError {} {}", request.method, request.url)
        logger.error("   错误详情: {}", error_details)
        # 尝试获取请求体（如果是 POST 请求）
        try:
            if request.method == "POST":
                body = await request.body()
                if body:
                    body_str = body.decode('utf-8', errors='ignore')[:500]
                    logger.error("   请求体: {}", body_str)
        except Exception as e:
            logger.debug("   无法读取请求体: {}", str(e))

        return JSONResponse(
            status_code=422,
            content={"detail": error_details}
        )
    except Exception as e:
        # 如果转换过程中出错，返回简单的错误信息
        logger.error("❌ Error in validation exception handler: %s", str(e))
        return JSONResponse(
            status_code=422,
            content={"detail": "Request validation failed"}
        )

# ─────────────────────────── 访问日志过滤 ────────────────────────────
# ───────── 访问日志过滤 ──────────
class SkipHeadFilter(logging.Filter):
    """
    过滤掉 K8s / SLB 健康探针 (HEAD /) 产生的 access 日志
    兼容 uvicorn 旧版(dict) 与新版本(tuple) 两种 record.args 结构
    """

    def filter(self, record: logging.LogRecord) -> bool:  # noqa: D401
        # ----- ① 新版 uvicorn：record.args 是 5-tuple -----
        if isinstance(record.args, tuple) and len(record.args) >= 3:
            method, path = record.args[1], record.args[2]
            if method == "HEAD" and path == "/":
                return False

        # ----- ② 旧版 uvicorn：record.args 是 dict -----
        if isinstance(record.args, dict):
            req_line: str = record.args.get("request_line", "")
            if req_line.startswith("HEAD /"):
                return False

        return True


logging.getLogger("uvicorn.access").addFilter(SkipHeadFilter())


# ─────────────────────────── 健康检查路由 ───────────────────────────
@app.head("/healthz")
async def healthz():
    """Container / ALB 健康探针使用"""
    return JSONResponse(status_code=204)

# ─────────────────────────── 默认首页测试 ────────────────────────────
@app.get("/api/ping")
async def ping():
    return {"msg": "pong"}

# ─────────────────────────── 主入口 ────────────────────────────────
if __name__ == "__main__":
    logger.info("🚀 Service starting at http://0.0.0.0:8000 …")

    cfg = Config(app, host="0.0.0.0", port=8000, access_log=True)
    server = Server(cfg)
    server.run()
