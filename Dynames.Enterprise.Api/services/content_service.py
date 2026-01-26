"""content_service.py – cleaned‑up version (public API unchanged)
==============================================================
本文件在保持 **方法名与参数签名** 完全不变的前提下，对原逻辑进行整理：
- 统一数据库访问入口 `self.conn = postgres_utils`。
- 把共用工具、常量、分页与异常处理提炼为私有辅助方法。
- `get_coupon_types()` 改用 SQLAlchemy 构造式查询。
- 其它业务流程/返回格式与旧版保持一致，仅减少重复代码、增强可读性。

如有遗留引用，现有方法及参数仍然兼容。
"""

from __future__ import annotations

from typing import List, Any

from loguru import logger
from sqlalchemy import select, func, distinct


from models.entity.content.contentall_entity import ContentAllEntity, ContentTemplateEntity
from models.entity.content.wecom_media_entity import WeComMediaEntity
from models.entity.user_entity import UserEntity
from models.view.content_view import (
    ContentView, ContentListView, ContentDetailView, ContentTemplateView,
)
from models.entity.wechat.wechat_token_entity import WechatAccessTokenEntity
from models.response import RespData
from lib.utils.date_util import DateUtils
from lib.utils.id_util import IDUtils
from lib.db.pg_orm import postgres_utils
import json
import os
import requests

PRIVATE_TEMPLATA = "https://api.weixin.qq.com/cgi-bin/template/get_all_private_template"

class ContentService:
    """业务层：内容管理（保持旧版接口签名）。"""

    # ----- lifecycle ---------------------------------------------------
    def __init__(self):
        super().__init__()
        self.conn = postgres_utils  # 与旧版一致，供外部直接替换

    # ----- 私有工具 -----------------------------------------------------
    @staticmethod
    def _now() -> str:
        return DateUtils.new_to_yyyy_mm_ddhhmmss()

    @staticmethod
    def _ok(data: Any | None = None) -> RespData:
        return RespData().success(data=data or [])

    @staticmethod
    def _fail(err: Exception | str) -> RespData:
        msg = str(err)
        logger.error(msg)
        return RespData().fail(errorCode="500", errorMessage=msg)

    # ----- 公共方法（名称/参数保持不变） --------------------------------
    def get_content_option_list(self, tenantId, channel: int = 0):
        resp = RespData()
        try:
            condition = [
                ContentAllEntity.TenantId == tenantId,
                ContentAllEntity.IsDelete == 0,
                ContentAllEntity.ChannelId == channel,
            ]
            rows = self.conn.filter(ContentAllEntity, condition, ContentAllEntity.CreatedAt.desc())
            view = ContentView.toViewList(rows)
            return resp.success(view)
        except Exception as e:
            return resp.fail("500", str(e))

    def get_content_list(self, tenantId, channelId = None,
                     contentName=None, curPage=1, pageSize=10):
        try:
            # 1️⃣ 查询条件


            logger.info(f"Querying content list for tenant {tenantId}, channel {channelId}, name {contentName}, page {curPage}, size {pageSize}")
            condition = [ ContentAllEntity.TenantId == tenantId, ContentAllEntity.IsDelete == 0  ]
            if channelId is not None and channelId != '':
                condition.append(ContentAllEntity.ChannelId == channelId)
            if contentName:
                condition.append(ContentAllEntity.ContentName.like(f"%{contentName}%"))

            # 2️⃣ 分页查询
            data_stmt = (
                select(
                    ContentAllEntity.Id,
                    ContentAllEntity.TenantId,
                    ContentAllEntity.ContentId,
                    ContentAllEntity.ContentName,
                    ContentAllEntity.CreatedAt,
                    ContentAllEntity.ContentValue,
                    ContentAllEntity.TemplateCode,
                    ContentAllEntity.TemplateStatus,
                    UserEntity.UserName.label("CreatedUserName"),
                )
                .outerjoin(UserEntity,
                        UserEntity.UserId == ContentAllEntity.CreatedUserId)
                .where(*condition)
                .order_by(ContentAllEntity.CreatedAt.desc())
                .offset((curPage - 1) * pageSize)
                .limit(pageSize)
            )

            # 3️⃣ 统计总行数（不受分页限制）
            count_stmt = select(func.count()).select_from(
                ContentAllEntity).where(*condition)
            with self.conn.Session() as s:
                total_count = s.execute(count_stmt).scalar_one()   # ← 总记录数
                records = s.execute(data_stmt).fetchall()
                view = ContentListView.toView([dict(r._mapping) for r in records])

            # 4️⃣ 组装响应
            resp = self._ok(view)
            resp["totalCount"] = total_count      # ← 修正
            resp["curPage"]    = curPage
            resp["pageSize"]   = pageSize
            return resp

        except Exception as e:
            return self._fail(e)

    def query_content_by_id(self, tenantId, contentId, actionType):
        try:
            condition = [
                ContentAllEntity.TenantId == tenantId,
                ContentAllEntity.ContentId == contentId,
            ]
            return self.conn.get_unique(ContentAllEntity, condition)
        except Exception as e:
            logger.error(e)
            raise

    def get_coupon_types(self) -> List[str]:
        resp = RespData()
        try:
            stmt = select(distinct(ContentAllEntity.Type)).where(ContentAllEntity.ContentType == "Coupon")
            with self.conn.Session() as s:
                ret = [row[0] for row in s.execute(stmt).all()]
                return resp.success(ret)
        except Exception as e:
            logger.error(e)
            raise

    def get_content_detail(self, tenantId, contentId):
        try:
            condition = [
                ContentAllEntity.ContentId == contentId,
                ContentAllEntity.TenantId == tenantId,
                ContentAllEntity.IsDelete == 0
            ]

            # if channelId is not None and channelId != '':
            #     condition.append(ContentAllEntity.ChannelId == channelId)
            detail = [self.conn.get_unique(ContentAllEntity, condition).__dict__]
            return self._ok(ContentDetailView.toView(detail)[0])
        except Exception as e:
            return self._fail(e)

    def create_content(
        self,
        tenantId,
        fileId,
        contentName,
        contentId=None,
        content=None,
        link=None,
        channelId=None,
        loginId=None,
        templateId=None,
        contentValue=None,
        miniAvatar=None,
        linkImage=None,
        jumpType=None
    ):
        try:
            generator = IDUtils(datacenter_id=9)
            content_id = generator.generate()
            media_id = ''
            oss_url  = ''
            LinkImgUrlId = ""
            linkImageUrl = ""
            miniAvatarId = ""
            miniAvatarUrl = ""
            template_status = 2
            content_type = {
                "1": "SMS",
                "2": "Email",
                "4": "Coupon",
                "5": "Wecom1v1",
                "6": "WechatTemplate",
                "7": "MediaDelivery",
                "8": "OfficialAccount",
            }.get(str(channelId))
            if channelId == "1":
                template_status = 0
            if channelId == "4":  # coupon
                media_id = contentId
            if channelId == "5":

                if fileId:
                    media_id = fileId
                    condition = [WeComMediaEntity.file_id == fileId]
            
                    media = self.conn.get_unique(WeComMediaEntity, condition)
                    oss_url = media.oss_url
                else:
                    oss_url = ""
                    media_id = ""
                if linkImage:
                    LinkImgUrlId = linkImage
                    condition = [WeComMediaEntity.file_id == linkImage]
            
                    media = self.conn.get_unique(WeComMediaEntity, condition)
                    linkImageUrl = media.oss_url
                else:
                    LinkImgUrlId = ""
                    linkImageUrl = ""
                if miniAvatar:
                    miniAvatarId = miniAvatar
                    condition = [WeComMediaEntity.file_id == miniAvatar]
            
                    media = self.conn.get_unique(WeComMediaEntity, condition)
                    miniAvatarUrl = media.oss_url
                else:
                    miniAvatarId = ""
                    miniAvatarUrl = ""



            elif channelId == "6":
                media_id = templateId
            elif channelId == "8":
                media_id = templateId
                
            content_value_str = json.dumps(contentValue or {}, ensure_ascii=False)
            entity = ContentAllEntity(
                TenantId=tenantId,
                ContentId=content_id,
                ContentName=contentName,
                Content=content,
                Link=link,
                MediaId=media_id,
                ImageUrl =oss_url,
                ChannelId=channelId,
                Status=1,
                CreatedUserId=loginId,
                CreatedAt=self._now(),
                UpdatedUserId=loginId,
                UpdatedAt=self._now(),
                IsDelete="0",
                ContentType=content_type,
                ContentValue=content_value_str,
                TemplateStatus = template_status,
                LinkImgUrl = linkImageUrl,
                MsgType = jumpType,
                MinHeadImg = miniAvatarUrl,
                LinkImgUrlId = LinkImgUrlId,
                MinHeadImgId = miniAvatarId

            )
            self.conn.insert(entity)
            return self._ok()
        except Exception as e:
            return self._fail(e)

    def update_content(self, 
        tenantId,
        fileId,
        contentName,
        contentId=None,
        content=None,
        link=None,
        channelId=None,
        loginId=None,
        templateId=None,
        contentValue=None,
        miniAvatar=None,
        linkImage=None,
        jumpType=None):
        try:
            miniAvatarId = ""
            miniAvatarUrl = ""
            LinkImgUrlId = ""
            linkImageUrl = ""
            media_id = ''
            oss_url  = ''
            content_type = {
                "1": "SMS",
                "2": "Email",
                "4": "Coupon",
                "5": "Wecom1v1",
                "6": "WechatTemplate",
                "7": "MediaDelivery",
                "8": "OfficialAccount",
            }.get(str(channelId))

            if channelId == "4":  # coupon
                media_id = contentId
            if channelId == "5":
                if fileId:
                    media_id = fileId
                    condition = [WeComMediaEntity.file_id == fileId]
            
                    media = self.conn.get_unique(WeComMediaEntity, condition)
                    oss_url = media.oss_url

                if linkImage:
                    LinkImgUrlId = linkImage
                    condition = [WeComMediaEntity.file_id == linkImage]
            
                    media = self.conn.get_unique(WeComMediaEntity, condition)
                    linkImageUrl = media.oss_url
                else:
                    LinkImgUrlId = ""
                    linkImageUrl = ""
                if miniAvatar:
                    miniAvatarId = miniAvatar
                    condition = [WeComMediaEntity.file_id == miniAvatar]
            
                    media = self.conn.get_unique(WeComMediaEntity, condition)
                    miniAvatarUrl = media.oss_url
                else:
                    miniAvatarId = ""
                    miniAvatarUrl = ""
            elif channelId == "6":
                media_id = templateId
            elif channelId == "8":
                media_id = templateId
            content_value_str = json.dumps(contentValue or {}, ensure_ascii=False)    
            condition = [ContentAllEntity.TenantId == tenantId, ContentAllEntity.ContentId == contentId]
            record = self.conn.get_unique(ContentAllEntity, condition)
            record.ContentName = contentName
            record.Content = content
            record.Link = link
            record.MediaId=media_id
            record.ImageUrl =oss_url
            record.UpdatedUserId = loginId
            record.ContentType=content_type,
            record.ContentValue=content_value_str
            record.UpdatedAt = self._now()
            record.MinHeadImg = miniAvatarUrl
            record.LinkImgUrl = linkImageUrl    
            record.MsgType = jumpType
            record.MinHeadImgId = miniAvatarId
            record.LinkImgUrlId = LinkImgUrlId
            self.conn.update(record)
            return self._ok()
        except Exception as e:
            return self._fail(e)

    def del_content(self, tenantId, contentId, loginId):
        try:
            condition = [ContentAllEntity.TenantId == tenantId, ContentAllEntity.ContentId == contentId]
            record = self.conn.get_unique(ContentAllEntity, condition)
            record.IsDelete = "1"
            record.UpdatedUserId = loginId
            record.UpdatedAt = self._now()
            self.conn.update(record)
            return self._ok()
        except Exception as e:
            return self._fail(e)

    def get_email_template_options(self, tenantId):
        try:
            condition = [
                (ContentTemplateEntity.TenantId == tenantId) | (ContentTemplateEntity.TenantId.is_(None))
            ]
            rows = self.conn.filter(ContentTemplateEntity, condition)
            view = ContentTemplateView.toView([r.__dict__ for r in rows])
            return self._ok(view)
        except Exception as e:
            return self._fail(e)

    def create_email_content(
        self,
        tenantId,
        contentName,
        subject,
        content,
        channelId,
        loginId,
        contentValue,
        templateId,
    ):
        try:
            content_id = IDUtils(datacenter_id=7).generate()
            entity = ContentAllEntity(
                TenantId=tenantId,
                ContentId=content_id,
                ContentName=contentName,
                Subject=subject,
                Content=content,
                ChannelId=channelId,
                Status=1,
                CreatedUserId=loginId,
                CreatedAt=self._now(),
                UpdatedUserId=loginId,
                UpdatedAt=self._now(),
                IsDelete="0",
                ContentValue=str(contentValue),
                TemplateId=templateId,
            )
            self.conn.insert(entity)
            return self._ok()
        except Exception as e:
            return self._fail(e)

    def update_email_content(
        self,
        tenantId,
        contentId,
        contentName,
        subject,
        content,
        channelId,
        loginId,
        contentValue,
        templateId,
    ):
        try:
            condition = [ContentAllEntity.TenantId == tenantId, ContentAllEntity.ContentId == contentId]
            record = self.conn.get_unique(ContentAllEntity, condition)
            record.ContentName = contentName
            record.Subject = subject
            record.Content = content
            record.ChannelId = channelId
            record.ContentValue = str(contentValue)
            record.TemplateId = templateId
            record.UpdatedUserId = loginId
            record.UpdatedAt = self._now()
            self.conn.update(record)
            return self._ok()
        except Exception as e:
            return self._fail(e)

    # 通过Token去获取公众号模板
    def get_official_account_template(self):
        try:
            appid = os.environ.get("APP_ID")
            condition = [WechatAccessTokenEntity.app_id == appid]
            rows = self.conn.filter(WechatAccessTokenEntity, condition)
            # 我只要token
            if rows and len(rows) > 0:
                token = rows[0].token
            else:
                return self._fail("未找到对应的公众号token")

            res = requests.get(PRIVATE_TEMPLATA,
                params={"access_token": token},
                timeout=5,)
            res.raise_for_status() 
            return self._ok(res.get("template_list", []))
        except Exception as e:
            return self._fail(e)

