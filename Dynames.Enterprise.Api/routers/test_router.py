from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from app_test import test_mjn


BASE_DIR = "./"
router = APIRouter()

from loguru import logger


@router.api_route(
    "/dynames/v1/test/mjn",
    methods=["OPTIONS", "GET"],
    tags=["test"],
)
async def testMJNRouter(dry_run: str = "1"):
    logger.info("get request:/dynames/v1/test/mjn")

    is_run = dry_run == "0"

    resp = test_mjn(is_run)
    return resp


@router.api_route(
    "/dynames/v1/test/local",
    methods=["OPTIONS", "GET"],
    tags=["test"],
)
async def testLocalRouter():
    logger.debug("get request:/dynames/v1/test/local")

    resp = JSONResponse(content={"message": "test local"})
    # resp.headers["Access-Control-Allow-Origin"] = "*"  # 打开此行代码
    logger.debug(f"All headers: {dict(resp.headers)}")  # 打印当前所有头信息
    return resp
