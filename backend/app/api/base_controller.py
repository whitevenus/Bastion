from fastapi import APIRouter
from fastapi.openapi.docs import get_swagger_ui_html

from app.config.env import AppConfig, FileConfig


baseController = APIRouter()


@baseController.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=AppConfig.name + " - Swagger UI",
        swagger_js_url=f"{FileConfig.PREFIX}/swagger-ui-bundle.js",
        swagger_css_url=f"{FileConfig.PREFIX}/swagger-ui.css",
        swagger_favicon_url="https://fastapi.tiangolo.com/img/favicon.png",
    )