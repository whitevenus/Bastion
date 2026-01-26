# services/wecom_token_service.py
import time, requests
from datetime import datetime
from lib.config import wecom_secrets
from loguru import logger
from lib.db.pg_orm import postgres_utils
from models.entity.wecom.wecom_token_entity import WeComAccessTokenEntity

class WeComTokenService:
    """企业微信 access_token 持久化 + 自动续期"""

    SAFE_GAP = 100          # 提前 N 秒刷新，防止边界过期

    @staticmethod
    def _call_api(corp_id: str, secret: str) -> tuple[str, int]:
        """真正去调 /gettoken"""
        url = ("https://qyapi.weixin.qq.com/cgi-bin/gettoken"
               f"?corpid={corp_id}&corpsecret={secret}")
        r = requests.get(url, timeout=5).json()
        if r.get("errcode") != 0:
            raise RuntimeError(f"gettoken error: {r}")
        expires_at = int(time.time()) + r["expires_in"] - WeComTokenService.SAFE_GAP
        return r["access_token"], expires_at

    # -----------------------------------------------------------------
    # 业务层 **唯一** 调用入口
    # -----------------------------------------------------------------
    @classmethod
    def get_token(cls, corp_id: str, secret: str) -> str:
        """
        1. 查询 wecom_access_token 表  
        2. 若不存在或过期 → 调 API → INSERT/UPDATE  
        3. 返回 token
        """
        with postgres_utils.Session() as ses:
            rec = (
                ses.query(WeComAccessTokenEntity)
                .filter_by(corp_id=corp_id)
                .one_or_none()
            )

            now = int(time.time())
            if rec and rec.expires_at > now:
                return rec.token     # 命中缓存

            # 需刷新
            token, exp = cls._call_api(corp_id, secret)
            if rec:
                rec.token, rec.expires_at = token, exp
            else:
                ses.add(WeComAccessTokenEntity(
                    corp_id=corp_id, token=token, expires_at=exp
                ))
            ses.commit()
            logger.info("Refreshed token for corp %s, exp=%s", corp_id, exp)
            return token

    # -----------------------------------------------------------------
    # 可选：主动刷新所有记录（给 APScheduler / cron 用）
    # -----------------------------------------------------------------
    @classmethod
    def refresh_all(cls):
        """
        遍历表中所有 Corp，发现将过期或已过期则刷新。
        建议用定时任务 1h 跑一次。
        """
        with postgres_utils.Session() as ses:
            corps = ses.query(WeComAccessTokenEntity).first()
            if not corps:
                logger.warning("No WeComAccessTokenEntity records found.")
                return
            try:
                # 若剩余不到 30 分钟则刷新
                secret = wecom_secrets.get("corp_secret")
                if corps.expires_at - int(time.time()) < 1800:
                    cls.get_token(corps.corp_id, secret=secret)
            except Exception as ex:
                logger.error("refresh_all failed for %s: %s", corps.corp_id, ex)

    # @staticmethod
    # def _get_secret_by_corp(corp_id: str) -> str:
    #     """
    #     根据 corp_id 取对应 secret。可放配置文件 / 数据库 / KMS。
    #     这里只做演示：
    #     """
    #     from lib.config import wecom_secrets          # dict: {corp_id: secret}
    #     return wecom_secrets[corp_id]

def log(msg: str):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")

def test_normal_case(corp_id: str, secret: str):
        log("测试：正常获取 token（未过期）")
        try:
            token = WeComTokenService.get_token(corp_id, secret)
            assert token, "token 为空（正常场景失败）"
            log(f"正常获取成功，token: {token}")
        except Exception as e:
            log(f" 正常场景测试失败: {str(e)}")
# ---------------------------------------------------------------------------
# ⬇️ 仅供手动运行验证；业务代码应通过 WeComTokenService.get_token 调用 ⬇️
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import sys
    from pathlib import Path
    corp_id='wxbf5468b3ff6e319e'
    wecom_secret =  "FX8yKG177Ev_vmzp4Dt_4HupTM1dUg4ipdcVCaZBg2g"
    test_normal_case(corp_id=corp_id,secret=wecom_secret )

    USAGE = (
        "用法:\n"
        "  python services/wecom_token_service.py <corp_id> [secret]\n\n"
        "参数说明:\n"
        "  corp_id  企业微信「企业 ID」\n"
        "  secret   (可选) 对应应用的 Secret，若省略则从 lib.config.wecom_secrets 查找\n"
    )

    # ① 参数解析
    if len(sys.argv) < 2:
        print(USAGE)
        sys.exit(1)

    corp_id = sys.argv[1]

    if len(sys.argv) >= 3:
        secret = sys.argv[2]
    else:
        try:
            from lib.config import wecom_secrets
            secret = wecom_secrets[corp_id]
        except (ImportError, KeyError):
            print(
                "❌ 未提供 secret，且配置文件中也找不到。\n"
                "   请在命令行第二个参数传入 secret，或在 lib.config.wecom_secrets 中配置。"
            )
            sys.exit(1)

    # ② 获取 token
    try:
        token = WeComTokenService.get_token(corp_id, secret)
        print(f"✅ access_token: {token}")
    except Exception as e:
        logger.exception("获取 token 失败: %s", e)
        sys.exit(2)
