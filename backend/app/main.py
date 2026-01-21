import uvicorn
from app.config.env import AppConfig

if __name__ == '__main__':
    uvicorn.run(
        app='app.server:app',
        host=AppConfig.host,
        port=AppConfig.port,
        reload=AppConfig.reload
    )