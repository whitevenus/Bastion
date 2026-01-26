#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
面向对象封装：微信公众号模板消息发送器
Author: <your name>, 2025-07-07
依赖：requests（pip install requests）
"""

from __future__ import annotations
import json
import time
import logging
from pathlib import Path
from typing import Any, Dict, Optional

import requests

log = logging.getLogger("wx_template")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)


class WxTemplateClient:
    """
    微信公众号模板消息客户端

    Parameters
    ----------
    appid : str
        公众号 AppID
    secret : str
        公众号 AppSecret
    cache_file : str | Path, optional
        access_token 缓存文件路径，默认 `.access_token`
    timeout : int, optional
        HTTP 请求超时（秒），默认 10
    """

    def __init__(
        self,
        appid: str,
        secret: str,
        cache_file: str | Path = ".access_token",
        timeout: int = 10,
    ) -> None:
        self.appid = appid
        self.secret = secret
        self.cache_file = Path(cache_file)
        self.timeout = timeout

    # ---------- 私有工具 ---------- #
    def _load_cached_token(self) -> Optional[tuple[str, int]]:
        if not self.cache_file.exists():
            return None
        try:
            token, exp = self.cache_file.read_text().split(",")
            if int(exp) > int(time.time()):
                return token, int(exp)
        except Exception:
            pass
        return None

    def _save_token(self, token: str, expires_in: int) -> None:
        exp_ts = int(time.time()) + expires_in - 300  # 提前 5 分钟失效
        self.cache_file.write_text(f"{token},{exp_ts}")

    # ---------- 公共接口 ---------- #
    def get_access_token(self, force_refresh: bool = False) -> str:
        """
        获取 access_token（自动缓存）

        Parameters
        ----------
        force_refresh : bool, optional
            True 则忽略缓存强制刷新
        """
        if not force_refresh:
            cached = self._load_cached_token()
            if cached:
                return cached[0]

        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.appid,
            "secret": self.secret,
        }
        resp = requests.get(url, params=params, timeout=self.timeout)
        data = resp.json()
        if data.get("errcode"):
            raise RuntimeError(f"get_access_token error: {data}")
        token = data["access_token"]
        self._save_token(token, data.get("expires_in", 7200))
        log.info("刷新 access_token 成功")
        return token

    def send_template(
        self,
        openid: str,
        template_id: str,
        data: Dict[str, Dict[str, str]],
        url: str | None = None,
        miniprogram: Dict[str, str] | None = None,
        client_msg_id: str | None = None,
    ) -> Dict[str, Any]:
        """
        发送模板消息

        Returns
        -------
        dict : 微信返回 JSON
        """
        payload: Dict[str, Any] = {
            "touser": openid,
            "template_id": template_id,
            "data": data,
        }
        if url:
            payload["url"] = url
        if miniprogram:
            payload["miniprogram"] = miniprogram
        if client_msg_id:
            payload["client_msg_id"] = client_msg_id

        access_token = self.get_access_token()
        api = (
            "https://api.weixin.qq.com/cgi-bin/message/template/send"
            f"?access_token={access_token}"
        )
        resp = requests.post(api, json=payload, timeout=self.timeout)
        result = resp.json()

        if result.get("errcode") != 0:
            log.error("发送失败：%s", result)
        else:
            log.info("发送成功，msgid=%s", result.get("msgid"))
        return result


# ---------------- 示例 ---------------- #
if __name__ == "__main__":
    # 把这些参数换成你自己的 ↓↓↓
    APPID = "LTAI5t8CB9GUs4RhgKV5Wd4F"
    APPSECRET = "xxxxxxxxxxxxxxxxxxxxxx"
    OPENID = "oW0VTxKCxxxxxxxxxxxxxxx"
    TEMPLATE_ID = "ngqIpbwh8bUfcSsECmogfXcV14J0tQlEpBO27izEYtY"

    message_data = {
        "first": {"value": "您好，您的订单已支付成功！"},
        "keyword1": {"value": "20250707-0001"},
        "keyword2": {"value": "￥39.90"},
        "keyword3": {"value": "2025-07-07 09:08"},
        "remark": {"value": "感谢您的购买，祝您生活愉快！"},
    }

    mini_cfg = {
        "appid": "wx9876543210fedcba",
        "pagepath": "pages/order/detail?id=123",
    }

    client = WxTemplateClient(APPID, APPSECRET)
    resp = client.send_template(
        openid=OPENID,
        template_id=TEMPLATE_ID,
        data=message_data,
        miniprogram=mini_cfg,
        client_msg_id="ORDER_20250707_0001",
    )
    print(json.dumps(resp, ensure_ascii=False, indent=2))
