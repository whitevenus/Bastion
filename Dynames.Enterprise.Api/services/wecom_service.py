"""
微信企业号（WeCom）素材上传与缓存管理
--------------------------------------------------
• 自动读取/写入 Postgres 表 wecom_media，避免重复上传
• 自动判断过期（默认 3 天）并重新上传
• 支持为每条素材记录保存文案 title 字段
• 新增：同步文件到阿里云 OSS (bucket: atom-scrm, folder: subway) 并记录 oss_url
• 支持 file_path 为 HTTP(S) URL 或本地路径

依赖:
    pip install oss2 loguru requests sqlalchemy

环境变量:
    ALIYUN_ACCESS_KEY_ID, ALIYUN_ACCESS_KEY_SECRET, WECOM_SECRET
"""

from __future__ import annotations

import logging
import mimetypes
import os
import time
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Tuple
from urllib.parse import urlparse

import math
import requests
import oss2
from loguru import logger
from sqlalchemy import select

from lib.db.pg_orm import postgres_utils
from lib.config import wecom_secrets
from models.input.content_input import WecomMediaInput
from models.entity.content.wecom_media_entity import WeComMediaEntity
from models.entity.wecom.wecom_token_entity import WeComAccessTokenEntity
from services.wecom_token import WeComTokenService
from models.view.content_view import WecomMediaView,WecomMediaUploadView
from models.response import RespData
from lib.utils.wecomUtil import WecomUtil
import uuid
# 减少 requests 库 DEBUG 输出
logging.getLogger("requests").setLevel(logging.WARNING)


class WeComMediaManagerSA:
    # ------------------------------------------------------------------ #
    # 基本配置                                                            #
    # ------------------------------------------------------------------ #
    TTL_SECONDS: int = 3 * 24 * 60 * 60  # 微信素材有效期 3 天

    WX_UPLOAD: str = (
        "https://qyapi.weixin.qq.com/cgi-bin/media/upload"
        "?access_token={token}&type={media_type}"
    )
    # CORP_ID = "wxbf5468b3ff6e319e"
    TOKEN_BUFFER = 60  # s

    # OSS 配置
    # OSS_ENDPOINT: str = "http://oss-cn-shanghai.aliyuncs.com"
    OSS_ENDPOINT: str = "https://oss-accelerate.aliyuncs.com"
    OSS_BUCKET: str = "atom-scrm"
    OSS_FOLDER: str = "subway"

    def __init__(self, http_timeout: int = 30) -> None:
     
        self._timeout = http_timeout
        self._session = requests.Session()

   
    """Enterprise WeChat media manager backed by SQLAlchemy Session."""
    def _ensure_valid_token(self) -> str:
        corp_secret = wecom_secrets.get("corp_secret")
        corp_id = wecom_secrets.get("corp_id")
        token = WecomUtil._call_api(corp_id,corp_secret)  # 确保 wecom_secrets 已加载
        

        return token
    

   

    # ------------------------------------------------------------------ #
    # 对外主接口                                                          #
    # ------------------------------------------------------------------ #
    def upload_media(
        self,
        file_path: str | Path,
        media_type: str = "file"
    ) -> RespData:
        """获取可用的 media_id；缓存过期自动重新上传。"""
        file_path = str(Path(file_path).expanduser())
        now = int(time.time())
        resp = RespData()
       

        file_id, oss_url = self._upload(file_path, media_type)

          
        ret = WecomMediaUploadView(fileId=file_id,  ossUrl=oss_url)
        logger.info(
            "已上传 %s → media_id=%s, expires_at=%s, oss_url=%s",
            os.path.basename(file_path),
            file_id,
        
            oss_url,
        )
        resp = resp.success(ret)
        return resp
    

    def add_wecom_media(
        self,
        item:WecomMediaInput
    ) -> RespData:
        """获取可用的 media_id；缓存过期自动重新上传。"""
       
     
        resp = RespData()
        with postgres_utils.Session() as ses:
            record = WeComMediaEntity(
                file_id=item.fileId,
                oss_url=item.ossUrl,
                title=item.title,
                type=item.url_type
            )
            ses.add(record)

            ses.commit()
      
        
        resp = resp.success("添加成功")
        return resp
    
    def delete_media(self,file_id:str)->RespData:
        resp = RespData()
        with postgres_utils.Session() as ses:
            ses.query(WeComMediaEntity).filter(WeComMediaEntity.file_id == file_id).delete()
            ses.commit()
        resp = resp.success("删除成功")
        return resp


    # ------------------------------------------------------------------ #
    # 列表分页                                                             #
    # ------------------------------------------------------------------ #
    def list_media(self, page: int, page_size: int):
        resp = RespData()
        token = self._ensure_valid_token
        items = []
        with postgres_utils.Session() as ses:
            total = ses.query(WeComMediaEntity).count()
            items = (
                ses.query(WeComMediaEntity)
                .order_by(WeComMediaEntity.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
                .all()
            )

       
        content_list_view = WecomMediaView.toViewList(items)
        resp = resp.success(content_list_view)
        resp["totalCount"] = total
        resp["curPage"] = page
        resp["pageSize"] = page_size
        return resp
    


    def list_media_options(self,url_type):
        resp = RespData()
        token = self._ensure_valid_token
        items = []
        with postgres_utils.Session() as ses:
            total = ses.query(WeComMediaEntity).count()
            items = (
                ses.query(WeComMediaEntity).where(
                    WeComMediaEntity.type == url_type)
                .order_by(WeComMediaEntity.created_at.desc())
                .all()
            )
        


        # Convert the result dictionaries to a content list view
        content_list_view = WecomMediaView.toViewList(items)
        resp = resp.success(content_list_view)
     
        return resp
        

    # ------------------------------------------------------------------ #
    # 内部实现：上传                                                       #
    # ------------------------------------------------------------------ #
    def _upload(self, file_path: str, media_type: str) -> Tuple[str, int, str]:
      
      

        # 读取文件
        if file_path.startswith(("http://", "https://")):
            resp = self._session.get(file_path, timeout=self._timeout)
            resp.raise_for_status()
            content = resp.content
            filename = Path(urlparse(file_path).path).name
        else:
            with open(file_path, "rb") as fp:
                content = fp.read()
            filename = os.path.basename(file_path)

       
        fileid = uuid.uuid4().hex 
        # 若 file_path 已位于目标 OSS 前缀，则直接复用；否则上传并生成新链接
        target_prefix = f"https://{self.OSS_BUCKET}.{self.OSS_ENDPOINT.replace('https://', '')}/{self.OSS_FOLDER}/"
        if str(file_path).startswith(target_prefix):
            ossUrl = file_path
        else:
            ossUrl = self._upload_to_oss(content, filename)
        
        return fileid, ossUrl

    # --------------------------- OSS ----------------------------------- #
    @property
    def _oss_bucket(self):
        if not hasattr(self, "_bucket"):
            self._bucket = oss2.Bucket(
                oss2.Auth(
                    os.getenv("ALIYUN_ACCESS_KEY_ID", ""),
                    os.getenv("ALIYUN_ACCESS_KEY_SECRET", "")
                ),
                self.OSS_ENDPOINT,
                self.OSS_BUCKET,
            )
        return self._bucket

    def _upload_to_oss(self, content: bytes, filename: str) -> str:
        object_name = f"{self.OSS_FOLDER}/{int(time.time())}_{filename}"
        self._oss_bucket.put_object(object_name, content)
        domain = f"{self.OSS_BUCKET}.{self.OSS_ENDPOINT.replace('https://', '')}"
        return f"https://{domain}/{object_name}"
    

def test_upload_oss(
    file_path: str,
    endpoint: str = "https://oss-cn-shanghai.aliyuncs.com",
    bucket_name: str = "atom-scrm",
    object_name: str | None = None,
):
    """
    将本地文件上传到 OSS 并验证上传成功。

    :param file_path: 本地文件绝对路径
    :param endpoint: OSS 访问域名，形如 https://oss-cn-hangzhou.aliyuncs.com
    :param bucket_name: 目标 Bucket 名称
    :param object_name: 上传到 OSS 后的对象名（Key），默认为文件名
    """
    # ------- 1. 准备认证与 Bucket 对象 -------
    access_key_id = os.getenv("ALIYUN_ACCESS_KEY_ID", "")
    access_key_secret = os.getenv("ALIYUN_ACCESS_KEY_SECRET", "")
    if not (access_key_id and access_key_secret):
        raise RuntimeError("请先把 AK/SK 写到环境变量 ALIYUN_ACCESS_KEY_ID / ALIYUN_ACCESS_KEY_SECRET")

    auth = oss2.Auth(access_key_id, access_key_secret)
    bucket = oss2.Bucket(auth, endpoint, bucket_name)

    # ------- 2. 执行上传 -------
    file_path = Path(file_path).expanduser().resolve()
    if not file_path.is_file():
        raise FileNotFoundError(file_path)

    object_name = object_name or file_path.name
    resp = bucket.put_object_from_file(object_name, str(file_path))

    print(f"⇧ 上传完成：{object_name} → oss://{bucket_name}/{object_name}")
    print(f"   • HTTP status : {resp.status}")
    print(f"   • ETag        : {resp.etag}")

    # ------- 3. 校验上传结果 -------
    if bucket.object_exists(object_name):
        print("✓ OSS 已确认对象存在，测试通过")
    else:
        raise RuntimeError("上传后校验失败：对象不存在")


# ------------------------------------------------------------------------- #
# CLI test                                                                  #
# ------------------------------------------------------------------------- #
if __name__ == "__main__":
    test_upload_oss(Path("C:/Users/Administrator/Desktop/subway/微信图片_2025-05-26_083000_393.png"))
    # """简单 CLI：python -m services.media_manager <file_path> [media_type] [title]"""
    # import sys

    # if len(sys.argv) < 2:
    #     print(
    #         "用法: python -m services.media_manager <file_path> [media_type] [title]"
    #     )
    #     sys.exit(1)

    # path = sys.argv[1]
    # mtype = sys.argv[2] if len(sys.argv) >= 3 else "file"
    # cap = sys.argv[3] if len(sys.argv) >= 4 else None

    # mgr = WeComMediaManagerSA()
    # try:
    #     mid = mgr.get_valid_media_id(path, mtype, cap)
    #     print("✅ media_id:", mid)
    # except Exception as e:
    #     logger.exception("上传出错: %s", e)
    #     sys.exit(2)
