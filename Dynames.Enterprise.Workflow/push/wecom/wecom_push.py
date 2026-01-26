# -*- coding: utf-8 -*-
"""
WeCom 客户联系 · 1‑v‑1 群发脚本
2025‑06‑18  tested on Python 3.11

核心流程
1) /cgi-bin/gettoken                    → access_token
2) /cgi-bin/externalcontact/list        → 拉取客户 external_userid
3) /cgi-bin/externalcontact/add_msg_template
      - chat_type = single              → 创建企业群发任务
4) （可选）/cgi-bin/externalcontact/get_groupmsg_result → 轮询发送结果

本脚本支持两种图片发送方式：
* 直接使用公网 pic_url
* 先上传到素材库获得 media_id（更安全，可复用 72h）
同时支持 preview 预演，不真正触达客户。
"""

from __future__ import annotations

import itertools
import time
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple
from lib.db.pg_orm import postgres_utils
from models.entity.models_entity import (
    MemberExternalMapping,
    ContentAllEntity,
    PushRGMRecordEntity,
)
import requests
import json
from collections import defaultdict
from sqlalchemy.exc import SQLAlchemyError
import datetime
from lib.utils.tokenUtil import TokenUtil
from lib.config import wecom_secrets

# --------------------------------------------------------------------------- #
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
# --------------------------------------------------------------------------- #
# 账号配置                                                                    #
# --------------------------------------------------------------------------- #

# 请自行实现/引入

# CORP_ID = "wxbf5468b3ff6e319e"#"wx5450d692aae83767"
# 客户联系‑客户数据接口 Secret
SENDER = (
    "LinHaoDong"  # "bds_tech_bin.e                       # 开通客户联系的成员 userId
)

TOKEN_URL = "https://qyapi.weixin.qq.com/cgi-bin/gettoken"
LIST_URL = "https://qyapi.weixin.qq.com/cgi-bin/externalcontact/list"
ADD_TEMPLATE_URL = (
    "https://qyapi.weixin.qq.com/cgi-bin/externalcontact/add_msg_template"
)
RESULT_URL = "https://qyapi.weixin.qq.com/cgi-bin/externalcontact/get_groupmsg_result"
UPLOAD_TEMP_URL = "https://qyapi.weixin.qq.com/cgi-bin/media/upload"


# --------------------------------------------------------------------------- #
# 工具函数                                                                    #
# --------------------------------------------------------------------------- #
tokenUtil = TokenUtil()


def get_access_token(corp_id: str, secret: str) -> str:
    """获取 access_token，5 秒超时。"""
    # CONTACT_SECRET = wecom_secrets[corp_id]

    return tokenUtil.get_wecom_token(corp_id, secret)


def list_external_ids(token: str, owner_uid: str) -> List[str]:
    """拉取某成员的全部客户 external_userid 列表。"""
    r = requests.get(
        LIST_URL,
        params={"access_token": token, "userid": owner_uid},
        timeout=5,
    ).json()
    if r["errcode"]:
        raise RuntimeError(f"拉客户失败({owner_uid}): {r}")
    return r.get("external_userid", [])


def chunk_iterable(iterable, size: int = 100):
    """把可迭代对象按固定大小切片生成器。"""
    it = iter(iterable)
    while True:
        chunk = list(itertools.islice(it, size))
        if not chunk:
            return
        yield chunk


# --------------------------------------------------------------------------- #


def upload_temp_image(token: str, url: str) -> str:
    """把公网图片上传为 *临时素材*，返回 media_id（72h 内有效）"""
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()

    files = {"media": ("image.jpg", resp.content)}  # filename 任意，但需 >=5B
    r = requests.post(
        UPLOAD_TEMP_URL,
        params={"access_token": token, "type": "image"},
        files=files,
        timeout=10,
    ).json()

    if r["errcode"]:
        raise RuntimeError(f"media/upload 失败: {r}")
    return r["media_id"]


def add_mass_template(
    token: str,
    sender: str,
    *,
    ext_ids: List[str],
    text: Optional[str] = None,
    image_pic_url: Optional[str] = None,
    link_meta: Optional[Dict[str, Any]] = None,
    dry_run: bool = False,  # ✅ 新增参数：是否为模拟发送
) -> str:
    """
    构建并创建企业微信 1v1 群发任务，返回 msgid（或模拟 ID）。
    支持：
    - 文案
    - 图片
    - 小程序
    - 文案 + 小程序
    - 图片 + 小程序

    参数：
        dry_run=True 时，不会发送请求，只打印 payload 模拟。
    """
    if not ext_ids or len(ext_ids) > 100:
        raise ValueError("ext_ids 不能为空且数量不能超过 100")

    payload: Dict[str, Any] = {
        "chat_type": "single",
        "external_userid": ext_ids,
        "sender": sender,
    }

    attachments: List[Dict[str, Any]] = []

    # 1️⃣ 文案
    if text:
        payload["text"] = {"content": text}

    if image_pic_url:
        media_id = upload_temp_image(token, image_pic_url)
        attachments.append({"msgtype": "image", "image": {"media_id": media_id}})

    # 3️⃣ 小程序（作为 link 结构）
    if link_meta:
        attachments.append({"msgtype": "link", "link": link_meta})

    if attachments:
        payload["attachments"] = attachments

    if dry_run:
        logging.info("🚧 [DRY RUN] 群发模板构建完成，未实际发送。Payload 如下：")
        logging.info(payload)
        return "dry_run_msgid"

    # 请求发送
    r = requests.post(
        ADD_TEMPLATE_URL, params={"access_token": token}, json=payload, timeout=5
    ).json()
    if r.get("errcode", 0):
        raise RuntimeError(f"add_msg_template 失败: {r}")
    return r["msgid"]


# --------------------------------------------------------------------------- #
# 查询发送结果（可选）                                                         #
# --------------------------------------------------------------------------- #


def get_send_result(token: str, msgid: str):
    """查询异步发送效果，返回完整 JSON。"""
    r = requests.post(
        RESULT_URL,
        params={"access_token": token},
        json={"msgid": msgid, "limit": 1000, "cursor": ""},
        timeout=5,
    ).json()
    if r["errcode"]:
        raise RuntimeError(f"查询发送结果失败: {r}")
    return r


def send_single_message(
    token: str,
    sender: str,
    ext_id: str,
    text: str,
    pic_url: str,
    link_meta: dict,
    dry_run: bool = False,
) -> str:
    """
    给单个外部联系人发送消息。成功返回 True，失败返回 False。
    dry_run=True 时仅打印日志。
    """
    if dry_run:
        logging.info("[DRY-RUN] pretend to send to %s (sender=%s)", ext_id, sender)
        return "True"

    try:
        resp = add_mass_template(  # 你也可以换成真正的「单发」接口
            token=token,
            sender=sender,
            ext_ids=[ext_id],  # ⚠️ 只传一个
            text=text,
            image_pic_url=pic_url,
            link_meta=link_meta,
            dry_run=False,
        )
        return resp
    except Exception as e:
        logging.warning("❌ 发送失败 ext_id=%s sender=%s err=%s", ext_id, sender, e)
        return "False"


# --------------------------------------------------------------------------- #
# CLI 演示                                                                    #
# --------------------------------------------------------------------------- #


def test_local():
    """示例调用：按需替换 ContentService / payload 获取逻辑。"""

    payload = postgres_utils.get_one(
        ContentAllEntity,
        [
            ContentAllEntity.TenantId == "8u61crc4led43mk4k6pupnk8mhkwn3jk",
            ContentAllEntity.ContentId == "2506171609402423",
        ],
    )
    title = payload.content_name
    link = payload.link
    desc = payload.content

    text = payload.content  # 文本内容
    pic_url = payload.imgurl  # OSS 公网地址（或直接用 payload.media_id）

    link_meta = {"title": title, "picurl": pic_url, "desc": desc, "url": link}
    token = get_access_token(corp_id="wxbf5468b3ff6e319e")
    ext_ids = list_external_ids(token, SENDER)
    add_mass_template(
        token=token,
        ext_ids=ext_ids,
        text=text,
        dry_run=False,
        # image_media_id=None,
        image_pic_url=pic_url,
        link_meta=link_meta,
    )


# ... 其余 import 保留 ...


def test_mjn(dry_run: bool = False) -> None:
    logging.info("📌 查询外部联系人 …")
    cnd = [MemberExternalMapping.Status == 0]
    members = postgres_utils.filter(MemberExternalMapping, cnd)

    # 🔑 ① 按 Sender 分组
    sender_map: dict[str, list[str]] = defaultdict(list)
    for m in members:
        sender_map[m.Sender].append(m.ExternalUserId)

    logging.info("✔️ 共 %d 位客户，涉及 %d 个 Sender", len(members), len(sender_map))

    # ② 拉取一次内容

    payload = postgres_utils.get_one(
        ContentAllEntity,
        [
            ContentAllEntity.TenantId == "8u61crc4led43mk4k6pupnk8mhkwn3jk",
            ContentAllEntity.ContentId == "2506171609402423",
        ],
    )
    # payload = ContentService().get_content_detail(
    #     tenantId="8u61crc4led43mk4k6pupnk8mhkwn3jk",
    #     contentId="2506171609402423",
    # )["data"]
    text = payload.content
    pic_url = payload.imgurl
    link_meta = {
        "title": payload.content_name,
        "picurl": pic_url,
        "desc": payload.content,
        "url": payload.link,
    }

    # ③ 获取 token
    token = get_access_token(corp_id="wx5450d692aae83767")
    logging.info("token:%s", token)

    # ④ 逐 Sender / 逐 ExternalUserId 单发
    for sender, ext_ids in sender_map.items():
        logging.info("🚀 [%s] 开始发送，目标 %d 人", sender, len(ext_ids))

        batch_updates = []
        for ext_id in ext_ids:
            ok = send_single_message(
                token=token,
                sender=sender,
                ext_id=ext_id,
                text=text,
                pic_url=pic_url,
                link_meta=link_meta,
                dry_run=dry_run,
            )
            new_status = 2 if ok else 3
            batch_updates.append((ext_id, sender, new_status))

        # ⑤ 批量更新状态（成功-2，失败-3）
        if not dry_run and batch_updates:
            try:
                with postgres_utils.Session() as session, session.begin():
                    for ext_id, sender, status in batch_updates:
                        session.query(MemberExternalMapping).filter_by(
                            ExternalUserId=ext_id, Sender=sender
                        ).update({"Status": status})
                logging.info(
                    "✅ [%s] 状态已批量更新，共 %d 条", sender, len(batch_updates)
                )
            except SQLAlchemyError as e:
                logging.error("💥 [%s] 批量更新失败：%s", sender, e)
                # 发生错误时事务自动回滚

        logging.info("🎉 [%s] 发送&更新流程完成", sender)

    logging.info("🏁 test_mjn 全部完成 (dry_run=%s)", dry_run)


# —— 省略其余 import，如 postgres_utils、send_single_message、模型类等 ——



    


def push_wecom1v1(
    *,
    tenant_id: str,
    schedule_id: Optional[int] = None,
    dry_run: bool = False,
    member_ids: Optional[List[str]] = None,
    content: Optional[ContentAllEntity] = None,
) -> None:
    """
    企业微信 1v1 群发
    :param tenant_id: 当前租户 ID，用于 PushRGMRecord.TenantId
    :param schedule_id: 调度任务 ID（如有），写入 PushRGMRecord.ScheduleId
    :param dry_run:    是否模拟发送
    :param member_ids: 目标成员 ID 列表
    :param content:    ContentAllEntity，含文本 / 图片 / 链接
    """
    # 0️⃣ 基本校验
    if not member_ids:
        logging.warning("⚠️ member_ids 为空，结束执行")
        return
    if content is None:
        logging.error("💥 content 为空，无法发送")
        return

    # 1️⃣ 查询外部联系人
    logging.info("📌 查询外部联系人 …")
    cnd = [MemberExternalMapping.MemberId.in_(member_ids)]
    members = postgres_utils.filter(MemberExternalMapping, cnd)

    if not members:
        logging.error("⚠️ 未找到任何外部联系人，结束执行")
        return

    # 2️⃣ 按 Sender 分组
    sender_map: dict[str, list[str]] = defaultdict(list)
    for m in members:
        sender_map[m.Sender].append(m.ExternalUserId)
    logging.info("✔️ 共 %d 位客户，涉及 %d 个 Sender", len(members), len(sender_map))

    # 3️⃣ 解析内容
    text = content.Content
    pic_url = content.ImageUrl
    link_ok = bool(getattr(content, "Link", None))
    pic_ok = bool(pic_url)

    link_meta = (
        {
            "title": content.ContentName,
            "picurl": pic_url,
            "desc": text,
            "url": content.Link,
        }
        if link_ok and pic_ok
        else None
    )
    if not (link_ok and pic_ok):
        pic_url = None  # 与 link_meta 保持一致

    # 4️⃣ 获取 token

    # 解析Token数据
    corp_id = wecom_secrets.get("corp_id")
    corp_secret = wecom_secrets.get("corp_secret")
    token = get_access_token(corp_id=corp_id, corp_secret=corp_secret)
    logging.info("token:%s", token)

    # 5️⃣ 逐 Sender / ExternalUserId 发送
    for sender, ext_ids in sender_map.items():
        logging.info("🚀 [%s] 开始发送，目标 %d 人", sender, len(ext_ids))

        batch_updates = []
        records_to_persist: list[PushRGMRecordEntity] = []

        for ext_id in ext_ids:
            # —— 调用发送接口 —— #
            try:
                res: Any | Tuple[bool, Any] = send_single_message(
                    token=token,
                    sender=sender,
                    ext_id=ext_id,
                    text=text,
                    pic_url=pic_url,
                    link_meta=link_meta,
                    dry_run=dry_run,
                )
                # 兼容 (ok, resp) 或仅 ok

            except Exception as e:  # 网络 / SDK 异常
                logging.error("💥 发送异常 sender=%s ext=%s err=%s", sender, ext_id, e)

            # —— 状态码 2=成功 3=失败 —— #
            new_status = 2 if res else 3
            batch_updates.append((ext_id, sender, new_status))

            # —— 记录 PushRGMRecord —— #
            resp_body = json.dumps(res, ensure_ascii=False)
            resp_status = 2
            push_record_id = res if res else None

            queue_body = json.dumps(
                {
                    "sender": sender,
                    "ext_id": ext_id,
                    "text": text,
                    "pic_url": pic_url,
                    "link_meta": link_meta,
                },
                ensure_ascii=False,
            )

            record = PushRGMRecordEntity(
                TenantId=tenant_id,
                ScheduleId=schedule_id,
                PushRecordId=push_record_id,
                ResponseBody=resp_body,
                ResponseStatus=resp_status,
                Status=2 if res else 3,  # 成功-2，失败-3
                CreatedAt=datetime.now(),
                QueueBody=queue_body,
            )
            records_to_persist.append(record)

        # 6️⃣ 批量写库（状态更新 + PushRGMRecord 插入）
        if not dry_run and (batch_updates or records_to_persist):
            try:
                with postgres_utils.Session() as session, session.begin():
                    session.add_all(records_to_persist)

                logging.info(
                    "✅ [%s] 更新 %d 条，插入记录 %d 条",
                    sender,
                    len(batch_updates),
                    len(records_to_persist),
                )
            except SQLAlchemyError as e:
                logging.error("💥 [%s] DB 写入失败：%s", sender, e)

        logging.info("🎉 [%s] 完成", sender)

    logging.info("🏁 push_wecom1v1 全部完成 (dry_run=%s)", dry_run)


if __name__ == "__main__":
    test_mjn(dry_run=False)
    # test_local()
