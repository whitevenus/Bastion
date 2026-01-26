"""myaiwecom_sdk.py
──────────────────────────────────────────────────────────────────────────────
Light‑weight Python client (SDK) for YSY (营食亿) Open‑API **with detailed
request/response logging**.

Changelog
~~~~~~~~~
• NEW: `_log_request()` helper → logs method, URL, masked headers, JSON body &
  query params.
• NEW: `_log_response()` helper → logs status‑code, elapsed, first 1 kB of
  response body.
• `_request()` now calls those helpers around every HTTP call.
• Added `log_level` param to `__init__`.  Pass `logging.DEBUG` for verbos e.
• Masked `Authorization` header & client_secret when logging (GDPR‑friendly).
• Existing public API remains 100 % backward compatible.

Usage example at bottom shows debug‑level output.
"""

from __future__ import annotations

import json as _json
import logging
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
import os

import requests

__all__ = ["MyAiWeComClient", "ApiError"]

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
log = logging.getLogger("myaiwecom-sdk")
if not log.handlers:  # only configure root once
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------
class ApiError(RuntimeError):
    """Raised when Open‑API returns non‑zero *code*."""


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------
class MyAiWeComClient:
    """Minimal SDK for 营食亿 Open‑API (now with verbose logging)."""

    def __init__(
            self,
            client_id: str,
            client_secret: str,
            base_url: str = "https://api-fat.myaiwecom.com",
            token_endpoint: str = "/open-api/v1/getToken",
            timeout: int = 10,
            verify_ssl: bool = True,
            auto_refresh: bool = True,
            log_level: int = logging.INFO,
    ) -> None:
        # ------------------------------------------------------------------
        # Core config
        # ------------------------------------------------------------------
        self.client_id = client_id
        self.client_secret = client_secret
        self.base_url = base_url.rstrip("/")
        self.token_endpoint = token_endpoint
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.auto_refresh = auto_refresh

        # ------------------------------------------------------------------
        # Logging config
        # ------------------------------------------------------------------
        log.setLevel(log_level)
        self._log_level = log_level

        # ------------------------------------------------------------------
        # HTTP session
        # ------------------------------------------------------------------
        self.session = requests.Session()

        # ------------------------------------------------------------------
        # Token cache
        # ------------------------------------------------------------------
        self._access_token: Optional[str] = None
        self._token_expire_ts: Optional[float] = None

    # --------------------------------------------------------------------- #
    # Low‑level helpers
    # --------------------------------------------------------------------- #
    @staticmethod
    def _mask_headers(headers: Dict[str, str]) -> Dict[str, str]:
        """Hide sensitive header values before printing to log."""
        masked = {}
        for k, v in headers.items():
            if k.lower() == "authorization":
                masked[k] = "Bearer ***REDACTED***"
            else:
                masked[k] = v
        return masked

    def _log_request(
            self,
            method: str,
            url: str,
            headers: Dict[str, str],
            json: Optional[Dict[str, Any]],
            params: Optional[Dict[str, Any]],
    ) -> None:
        if log.isEnabledFor(logging.DEBUG):
            log.debug("→ %s %s", method.upper(), url)
            log.debug("  headers: %s", self._mask_headers(headers))
            if params:
                log.debug("  params : %s", params)
            if json is not None:
                pretty = _json.dumps(json, ensure_ascii=False, separators=(",", ":"))
                log.debug("  json   : %s", pretty)

    def _log_response(self, resp: requests.Response, start_ts: float) -> None:
        if log.isEnabledFor(logging.DEBUG):
            elapsed_ms = (time.time() - start_ts) * 1000
            body_preview = resp.text[:1024].replace("\n", " ").replace("\r", " ")
            log.debug(
                "← %s %s (%d ms) body=%s...",
                resp.request.method,
                resp.status_code,
                elapsed_ms,
                body_preview,
            )

    def _request(
            self,
            method: str,
            path: str,
            *,
            json: Optional[Dict[str, Any]] = None,
            params: Optional[Dict[str, Any]] = None,
            headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        hdrs = {"Content-Type": "application/json"}
        if headers:
            hdrs.update(headers)
        if self._access_token:
            hdrs["Authorization"] = f"Bearer {self._access_token}"

        # --- log request --------------------------------------------------
        self._log_request(method, url, hdrs, json, params)

        start_ts = time.time()
        resp = self.session.request(
            method.upper(),
            url,
            json=json,
            params=params,
            headers=hdrs,
            timeout=self.timeout,
            verify=self.verify_ssl,
        )
        # --- log response -------------------------------------------------
        self._log_response(resp, start_ts)

        resp.raise_for_status()
        data = resp.json()
        if data.get("code") != 0:
            raise ApiError(f"API error {data.get('code')}: {data.get('message')}")
        return data

    def _get_token(self) -> None:
        """Fetch & cache merchant access‑token."""
        url = f"{self.base_url}{self.token_endpoint}"
        payload = {"clientId": self.client_id, "secret": self.client_secret}
        log.info("Fetching new access‑token → %s", url)
        start_ts = time.time()
        resp = self.session.post(
            url,
            json=payload,
            timeout=self.timeout,
            verify=self.verify_ssl,
        )
        self._log_response(resp, start_ts)
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") != 0:
            raise ApiError(f"Token error {data.get('code')}: {data.get('message')}")
        token_info = data.get("data", {})
        self._access_token = token_info.get("accessToken") or token_info.get("token")
        expire_in = token_info.get("expiresIn") or 7000  # fallback 7000s
        self._token_expire_ts = time.time() + expire_in - 60  # refresh 1 min early
        log.info("Got token (expires in %s s)", expire_in)

    def _ensure_token(self) -> None:
        if not self._access_token:
            self._get_token()
        elif self.auto_refresh and self._token_expire_ts and time.time() > self._token_expire_ts:
            self._get_token()

    # --------------------------------------------------------------------- #
    # Public end‑points
    # --------------------------------------------------------------------- #
    def create_crowd_package(self, name: str, period_type: str = "SINGLE") -> Dict[str, Any]:
        """POST /open-api/v1/crowd-packages/add"""
        self._ensure_token()
        payload = {"name": name, "periodType": period_type.upper()}
        return self._request("POST", "/open-api/v1/crowd-packages/add", json=payload)

    def add_crowd_members(
            self,
            crowd_pack_id: str,
            members: List[Dict[str, str]],
            has_more: bool = False,
    ) -> Dict[str, Any]:
        """POST /open-api/v1/crowd-packages/members/add"""
        if len(members) > 10_000:
            raise ValueError("Upload ≤ 10 000 members at a time")
        self._ensure_token()
        payload = {
            "crowdPackId": crowd_pack_id,
            "members": members,
            "hasMore": bool(has_more),
        }
        log.info(f'人群包发送参数：{payload}')
        return self._request("POST", "/open-api/v1/crowd-packages/members/add", json=payload)

    # --------------------------------------------------------------------- #
    # Convenience helpers
    # --------------------------------------------------------------------- #
    def upload_members_in_batches(
            self,
            crowd_pack_id: str,
            members: List[Dict[str, str]],
            batch_size: int = 10_000,
    ):
        list = []
        total = len(members)
        for i in range(0, total, batch_size):
            chunk = members[i: i + batch_size]
            has_more = i + batch_size < total
            log.info("Uploading %s‑%s/%s (hasMore=%s)", i + 1, i + len(chunk), total, has_more)
            resp = self.add_crowd_members(crowd_pack_id, chunk, has_more=has_more)
            list.append(resp)
        return list

    # send one by one task
    def send_task_data(
            self,
            data_json: Dict[str, str],
            Uuid: str,
            Senior_Copywriter,
            send_time,
            CrowdPack_id,
            get_uuid_name):
        """
        "/open-api/v2/task/add" 创建任务接口
        """
        self._ensure_token()
        attachments = []
        # 暂时注释，图片等企微优化
        logging.info('构建企微发送参数')
        if Senior_Copywriter['ImageUrl']:
            image_data = {"msgtype": "image",
                                "image": {
                                    "url": Senior_Copywriter['ImageUrl']}}
            attachments.append(image_data)
        if Senior_Copywriter['MsgType']  == '1':
            link_data = {"msgtype": "link",
                                "link": {
                                    "title":Senior_Copywriter['ContentName'],
                                    "url": Senior_Copywriter['Link'],
                                    "desc":Senior_Copywriter['ContentValue'].get('decs','无描述'),
                                    "picUrl":Senior_Copywriter['LinkImgUrl']}}
            attachments.append(link_data)
        elif Senior_Copywriter['MsgType']  == '2':
            mini_program = { "msgtype": "miniprogram",
                             "miniprogram":{
                                 "title":Senior_Copywriter['ContentName'],
                                 "appid":os.environ.get("APP_ID"),
                                 "page":Senior_Copywriter['Link'],
                                 "imgUrl":Senior_Copywriter['LinkImgUrl'],
                                 "username":os.environ.get("APP_ORIGINAL"),
                                 "headImg":Senior_Copywriter["MinHeadImg"],
                                 "nickname":os.environ.get("APP_NICKNAME"),
                             }

            }
            attachments.append(mini_program)

        payload = {
            "transactionId": Uuid,
            "name": get_uuid_name,
            "type": 'ENTERPRISE',
            "isRequired": True,
            "isTop": False,
            "taskMaterial": {"text": {"content": Senior_Copywriter['Content']}, "attachments": attachments},
            "receiveRule": {
                "subType": "CUSTOMER",
                "crowdPackId": CrowdPack_id,
                "pushModel": "REACHABLE",
                "filterType": "CUSTOMER_PKG",
            },
            "pushRule": {
                "isImmediate": True,
                "periodType": "SINGLE",
                "executionMode": "YG_BOT"
            },
            "executeRule": {
                "executeEndTime": send_time
            }
        }
        logging.info('企微发送参数构建完成，准备发送')
        return self._request("POST", "/open-api/v2/task/add", json=payload)

    def send_task_data_nopic(
            self,
            data_json: Dict[str, str],
            Uuid: str,
            Senior_Copywriter,
            send_time,
            CrowdPack_id):
        self._ensure_token()
        attachments = []
        # 暂时注释，图片等企微优化
        # if Senior_Copywriter['ImageUrl']:
        #     image_data = {"msgtype": "image",
        #                         "image": {
        #                             "url": Senior_Copywriter['ImageUrl']}}
        #     attachments.append(image_data)
        if Senior_Copywriter['Link']:
            image_data = {"msgtype": "link",
                          "link": {
                              "title": Senior_Copywriter['ContentName'],
                              "url": Senior_Copywriter['Link'],
                              "desc": Senior_Copywriter['ContentValue'].get('decs', '无描述'),
                              "picUrl": Senior_Copywriter['ImageUrl']}}
            attachments.append(image_data)
        payload = {
            "transactionId": Uuid + '1',
            "name": (str(data_json.get('strategy_StrategyName')) + "_" + datetime.now().strftime(
                "%Y%m%d_%H%M%S") + '1'),
            "type": 'ENTERPRISE',
            "isRequired": True,
            "isTop": False,
            "taskMaterial": {"text": {"content": Senior_Copywriter['Content'] + "__nopic"}, "attachments": attachments},
            "receiveRule": {
                "subType": "CUSTOMER",
                "crowdPackId": CrowdPack_id,
                "pushModel": "REACHABLE",
                "filterType": "CUSTOMER_PKG",
            },
            "pushRule": {
                "isImmediate": True,
                "periodType": "SINGLE",
                "executionMode": "YG_BOT"
            },
            "executeRule": {
                "executeEndTime": send_time
            }
        }
        print(payload, 'payload')
        return self._request("POST", "/open-api/v2/task/add", json=payload)

    def send_task_data_nolink(
            self,
            data_json: Dict[str, str],
            Uuid: str,
            Senior_Copywriter,
            send_time,
            CrowdPack_id):
        self._ensure_token()
        attachments = []
        # 暂时注释，图片等企微优化
        if Senior_Copywriter['ImageUrl']:
            image_data = {"msgtype": "image",
                          "image": {
                              "url": Senior_Copywriter['ImageUrl']}}
            attachments.append(image_data)
        # if Senior_Copywriter['Link']:
        #     image_data = {"msgtype": "link",
        #                         "link": {
        #                             "title":Senior_Copywriter['ContentName'],
        #                             "url": Senior_Copywriter['Link'],
        #                             "desc":Senior_Copywriter['ContentValue'].get('decs','无描述'),
        #                             "picUrl":Senior_Copywriter['ImageUrl']}}
        #     attachments.append(image_data)
        payload = {
            "transactionId": Uuid + '2',
            "name": (str(data_json.get('strategy_StrategyName')) + "_" + datetime.now().strftime(
                "%Y%m%d_%H%M%S") + '2'),
            "type": 'ENTERPRISE',
            "isRequired": True,
            "isTop": False,
            "taskMaterial": {"text": {"content": Senior_Copywriter['Content'] + "__nolink"},
                             "attachments": attachments},
            "receiveRule": {
                "subType": "CUSTOMER",
                "crowdPackId": CrowdPack_id,
                "pushModel": "REACHABLE",
                "filterType": "CUSTOMER_PKG",
            },
            "pushRule": {
                "isImmediate": True,
                "periodType": "SINGLE",
                "executionMode": "YG_BOT"
            },
            "executeRule": {
                "executeEndTime": send_time
            }
        }
        return self._request("POST", "/open-api/v2/task/add", json=payload)

    def send_task_data_all(
            self,
            data_json: Dict[str, str],
            Uuid: str,
            Senior_Copywriter,
            send_time,
            CrowdPack_id):
        self._ensure_token()
        attachments = []
        # 暂时注释，图片等企微优化
        if Senior_Copywriter['ImageUrl']:
            image_data = {"msgtype": "image",
                          "image": {
                              "url": Senior_Copywriter['ImageUrl']}}
            attachments.append(image_data)
        if Senior_Copywriter['Link']:
            image_data = {"msgtype": "link",
                          "link": {
                              "title": Senior_Copywriter['ContentName'],
                              "url": Senior_Copywriter['Link'],
                              "desc": Senior_Copywriter['ContentValue'].get('decs', '无描述'),
                              "picUrl": Senior_Copywriter['ImageUrl']}}
            attachments.append(image_data)
        payload = {
            "transactionId": Uuid + '3',
            "name": (str(data_json.get('strategy_StrategyName')) + "_" + datetime.now().strftime(
                "%Y%m%d_%H%M%S") + '3'),
            "type": 'ENTERPRISE',
            "isRequired": True,
            "isTop": False,
            "taskMaterial": {"text": {"content": Senior_Copywriter['Content'] + "__all"}, "attachments": attachments},
            "receiveRule": {
                "subType": "CUSTOMER",
                "crowdPackId": CrowdPack_id,
                "pushModel": "REACHABLE",
                "filterType": "CUSTOMER_PKG",
            },
            "pushRule": {
                "isImmediate": True,
                "periodType": "SINGLE",
                "executionMode": "YG_BOT"
            },
            "executeRule": {
                "executeEndTime": send_time
            }
        }
        print(payload, 'payload')
        return self._request("POST", "/open-api/v2/task/add", json=payload)

    def inquire_crowd_pack(self, crowdPackId):
        self._ensure_token()
        return self._request("get", f"/open-api/v1/crowd-packages/detail?crowdPackId={str(crowdPackId)}")


# ---------------------------------------------------------------------------
# Smoke‑test
# ---------------------------------------------------------------------------
if __name__ == "__main__":  # will fail without valid creds
    logging.basicConfig(level=logging.DEBUG)
    cli = MyAiWeComClient(
        client_id="sF0iP1SeriPF1UwHTjIdgvna2R0UhtPVWXWS07w6j1U",
        client_secret="VbJ2LW9DuoQb2ezuNz31DWy9nG9g70yW2fLqqUTX-MMa23h4k8NFM3F0Iygj5klS",
        base_url="https://api-fat.myaiwecom.com",
        log_level=logging.INFO,
    )

    members = [
        {"unionId": "oBrZ56DVvf_fufpC7NhtwUXhickA"},
        {"unionId": "oBrZ56E79lQh-nJOwL8l3E1sEQqc"},
        {"unionId": "oBrZ56D-MPFd82S0hrv1lkGQgeDI"},
        {"unionId": "oBrZ56IfTnxVUDLylohF7SfklFo4"},
        {"unionId": "oBrZ56DVLaWw9zrdoQvVqtkNvC5I"},
    ]

    # Real call will 401/403 unless creds valid — but you can inspect debug log.
    cli.upload_members_in_batches(crowd_pack_id="565346410430465", members=members)
