

import time

import os
from loguru import logger

from lib.db.pg_orm import PostgresORM                  # <- 复用你的工具类
from models.entity.models_entity import WechatAccessTokenEntity,TenantEntity
from lib.config import wechat_secrets
from lib.config import  ENV

from lib.utils.tokenUtil import TokenUtil
from lib.utils.token_api_util import SubwayToken
from service.scheduler_manager import sched 
from lib.config import  subway_token_config
pg_conn = PostgresORM()
tokenUtil = TokenUtil()


LOG_DIR = os.getenv("LOG_DIR", "./logs")
os.makedirs(LOG_DIR, exist_ok=True)

logger.remove()   # 移除默认控制台 handler（可选）
logger.add(
    f"{LOG_DIR}/push_service.log",
    rotation="10 MB",        # ⽂件到 10 MB ⾃动切
    retention="14 days",     # 保留 14 天
    enqueue=True,            # 多线程/多进程安全
    backtrace=True,          # 捕获堆栈
    level="DEBUG",           # 调整全局级别
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
           "<level>{level:8}</level> | "
           "{name}:{line} - <cyan>{function}</cyan> - {message}",
)
class TokenService:
    @staticmethod
    @sched.scheduled_interval(minutes=10, id="refresh_token")
    def refresh():
        """
        定时刷新Token并更新数据库
        """
        try:
            logger.info("开始刷新Token")


            with pg_conn.Session() as session:
                # 查询现有记录
                tenant = session.query(TenantEntity).filter(
                    TenantEntity.TenantId == '8u61crc4led43mk4k6pupnk8mhkwn3jk'
                ).first()
            
            if tenant.Domain=='subway' and ENV == 'uat' or ENV == 'prod':
              
              
                appid = subway_token_config.get("app_instance_id")
                subwayToken=SubwayToken(subway_token_config)
                token_data =  subwayToken.get_token()
                access_token =token_data
                expires_in = 7200  # 假设有效期为2小时，实际应根据API返回值调整
            else:

                # 获取微信凭证
                appid = wechat_secrets.get("app_id")
                secret = wechat_secrets.get("app_secret")
                
                # 获取最新Token
                token_data = tokenUtil.get_wechat_token(appid, secret)
                if not token_data:
                    logger.warning("Token刷新失败，未获取到有效Token")
                    return
                
                # 解析Token数据
                access_token = token_data[0]
                expires_in = token_data[1]
                
            if not access_token or not expires_in:
                logger.error("获取的Token数据不完整: {}", token_data)
                return
                
            # 计算过期时间戳（当前时间 + 有效期 - 安全缓冲60秒）
            expires_at = int(time.time()) + int(expires_in) - 60
            logger.info("Token刷新成功，有效期至: {}", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(expires_at)))
            
            # 数据库操作
            with pg_conn.Session() as session:
                # 查询现有记录
                entity = session.query(WechatAccessTokenEntity).filter(
                    WechatAccessTokenEntity.app_id == appid
                ).first()
                
                if entity:
                    # 更新现有记录
                    entity.token = access_token
                    entity.expires_at = expires_at
                    logger.debug("更新Token记录: app_id={}", appid)
                else:
                    # 创建新记录
                    new_entity = WechatAccessTokenEntity(
                        app_id=appid,
                        token=access_token,
                        expires_at=expires_at
                    )
                    session.add(new_entity)
                    logger.debug("创建新Token记录: app_id={}", appid)
                
                # 提交事务
                session.commit()
                logger.success("Token记录保存成功")
                    
        except Exception as e:
            logger.exception("Token刷新过程中发生异常: {}", str(e))