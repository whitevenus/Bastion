# from lib.utils.tokenUtil import  TokenUtil   
# from lib.config import wecom_secrets, default_timezone,parentId, app_instance_id, merchant_private_key, UAT_TOKEN_API_URL
# from lib.utils.token_api_util import UatToken
# from zoneinfo import ZoneInfo
# from pathlib import Path
# from datetime import datetime, timezone
import logging

from push.wechat.wx_subscribe_push import WXSubscribeMessageSender
# 配置管理（建议从环境变量或配置文件读取，避免硬编码）




if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


    send = WXSubscribeMessageSender()

    send.send_subscribe_message(
                member_id='3718178846000546746',
                template_id='aGqSWriP-Nl-pScHnzt-gG53dofFW9yx0IYKQhefR5w',
                touser='ofpaD61XtwliWh46HzI49SOgHjuo',
                raw_fields={'thing1': {'value': '早餐卡'}, 'thing2': {'value': '续卡享0元现磨咖啡早餐两件套'}, 'thing5': {'value': '速来续卡一单回本，天天9.9元起畅吃！'}, 'time4': {'value': '2025-08-17'}},
                link='pages/index/index?'
            )


    # tokenUtil = TokenUtil()

    
    # TokenUtil.get_wechat_token(appid ="wxbd4b1924bbc9595a")
    # TokenUtil.get_wecom_token(corp_id="wxbf5468b3ff6e319e")

  

    

    # sh_tz = ZoneInfo("Asia/Shanghai")
    # scheduler = BlockingScheduler(timezone=sh_tz)
    # scheduler.add_job(refresh_job, "interval", minutes=110, next_run_time=datetime.now(sh_tz))
    # logging.info("Scheduler started: refresh every 110 minutes …")
    # scheduler.start()
