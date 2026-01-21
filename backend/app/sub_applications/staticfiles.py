from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.config.env import FileConfig


def mount_staticfiles(app: FastAPI):
    """
    挂载静态文件
    """
    app.mount(f'{FileConfig.PREFIX}', StaticFiles(
        directory=f'{FileConfig.DOWNLOAD_PATH}'), name='static')
