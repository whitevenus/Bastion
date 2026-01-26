# ============================================
# refresh_access_token.py
# ============================================
# 独立脚本：定时刷新 WeChat access_token 并 UPSERT 至 PostgreSQL
# （保持原实现，仅略去注释；如无需查看可跳过到下一段）
"""省略：脚本内容保持不变，可在版本控制中查看完整实现在此前 commit。"""

# ============================================
# wechat_message_api_db.py
# ============================================
"""WeChatMessageAPI – **仅从数据库读取 access_token**
---------------------------------------------------
此版本不再存储 appSecret，也不会向微信接口刷新令牌。
依赖 refresh_access_token.py（或其他进程）提前写好表 public."WXAccessToken"。
"""

import time
import json
from loguru import logger  
from typing import Any, Dict, List, Optional

import requests
from sqlalchemy.orm import declarative_base
from sqlalchemy import BigInteger, Column, DateTime, String, func
from sqlalchemy.exc import NoResultFound
from models.response import RespData  # noqa: F401
from lib.utils.wxUtil import WeixinUtil  # noqa: F401
from lib.config import wechat_secrets
from sqlalchemy import Column, String, distinct
from models.entity.content.member_message_template_entity import MemberMessageTemplateEntity
from models.entity.tenant.tenant_entity import TenantEntity
from models.entity.wechat.wechat_message_templates_entity import WechatMessageTemplatesEntity
# ---------------------------------------------------------------------------
# DB plumbing – same ORM util
# ---------------------------------------------------------------------------
from lib.db.pg_orm import postgres_utils  # noqa: F401

Base = declarative_base()


class WXAccessToken(Base):
    __tablename__ = "WXAccessToken"

    id = Column(BigInteger, nullable=False)
    app_id = Column(String(255), primary_key=True)
    token = Column(String(255), nullable=False)
    expires_at = Column(BigInteger)
    updated_at = Column(DateTime(timezone=True), server_default=func.now())


class DBTokenProvider:
    """轻量封装：按需读取有效 token。"""

    def __init__(self, app_id: str):
        self.app_id = app_id
        self.orm = postgres_utils
       

    def get_token(self) -> str:
        with self.orm.Session() as session:
            rec = (
                session.query(WXAccessToken)
                .filter(WXAccessToken.app_id == self.app_id)
                .one_or_none()
            )
            if not rec or rec.expires_at <= time.time():
                raise RuntimeError("No valid access_token in DB – please run refresh job.")
            return rec.token


class WeChatMessageAPI:
    """简化版 API：每次调用前从 DB 读取最新 token。"""

    def __init__(
        self,
        appid: str,
        session: Optional[requests.Session] = None,
       
    ) -> None:
        self.appid = appid
        self.session = session or requests.Session()
    
        self._provider = DBTokenProvider(appid)
        self.conn = postgres_utils  # 添加数据库连接属性

    # ------------- Internal helpers -------------
    @property
    def access_token(self) -> str:  # always fresh
        return self._provider.get_token()
    
    def get_templates_ids(self):
        with postgres_utils.Session() as session:
            template_ids = (
                session.query(distinct(MemberMessageTemplateEntity.template_id))
                    .all()
            )
        template_ids = [t[0] for t in template_ids]
        return  template_ids   

    def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        logger.info("GET %s with params: %s", endpoint, params)
        p = params or {}
        # p["access_token"] = self.access_token
        # appid = 'wxbd4b1924bbc9595a'
        appid = wechat_secrets.get("app_id")
       
        access_token = WeixinUtil._call_api_v2(appid)
        p["access_token"] = access_token

        url = f"https://api.weixin.qq.com{endpoint}"
        resp = self.session.get(url, params=p, timeout=5)
        resp.raise_for_status()
       
        return resp.json()

    def _post(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"https://api.weixin.qq.com{endpoint}?access_token={self.access_token}"
        resp = self.session.post(url, json=payload, timeout=5)
        resp.raise_for_status()
        return resp.json()

    @staticmethod
    def _raise_if_error(res: Dict[str, Any]):
        if res.get("errcode", 0) != 0:
            raise RuntimeError(f"WeChat API error {res.get('errcode')}: {res.get('errmsg')}")

    # ------------- Public wrappers -------------
    def list_message_templates(self, offset=0, count=20, tenant_id=None):
        logger.info(f'list_message_templates in service offset={offset}, count={count}, tenant_id={tenant_id}')

        if not tenant_id:
            return RespData().fail(errorCode="500",errorMessage="tenantID不能为空")

        try:
            # First query tenant configuration
            tenant_config = self.get_tenant_config(tenant_id)
            if not tenant_config:
                return RespData().fail(errorCode="500",errorMessage="当前Tenant不存在")

            # Determine data source based on configuration
            if tenant_config.get("IsWechatAPISubscription", True):
                logger.info(f" {tenant_id} 启用企微API订阅，从企微接口获取模板")
                return self._get_templates_from_wechat_api(offset, count, tenant_id)
            else:
                try:
                    logger.info(f" {tenant_id} 禁用企微API订阅，从数据库获取模板")
                    templates = self.get_templates_from_db(tenant_id)
                    return RespData().success(templates)
                except Exception as e:
                    logger.info("Fetching message templates: offset=%d, count=%d", offset, count)
    
                    # ---------- 调微信接口 ----------
                    res = self._get(
                        "/wxaapi/newtmpl/gettemplate",
                        {"offset": offset, "count": count}
                    )
                    self._raise_if_error(res)                 # 如果 errcode != 0 会抛异常
                
                    # ---------- 过滤白名单 ----------
                    raw_data: list[dict] = res.get("data", [])
                    allowed_ids = set(self.get_templates_ids())      # 数据库中 template_id 列表
                    #   微信返回字段名通常是 priTmplId；如有差异请替换成实际字段
                    filtered = [tpl for tpl in raw_data
                                if tpl.get("priTmplId") in allowed_ids]
                
                    # ---------- content 字符串 → kv_list ----------
                    def _content_to_kv_list(content: str) -> list[dict]:
                        """
                        把形如
                            抵押物地址:{{thing14.DATA}}\n
                            集合时间:{{time15.DATA}}\n
                        转成：
                            [{"label": "抵押物地址", "key": "thing14.DATA"},
                            {"label": "集合时间",   "key": "time15.DATA"}]
                        """
                        kv_list: list[dict] = []
                        if not content:
                            return kv_list
                
                        for line in content.strip().splitlines():
                            line = line.strip()
                            if not line or ":" not in line:
                                continue
                            label, placeholder = line.split(":", 1)
                            placeholder = placeholder.strip()
                            # 去掉 {{ }} 包裹
                            if placeholder.startswith("{{") and placeholder.endswith("}}"):
                                placeholder = placeholder[2:-2]
                            kv_list.append({"label": label, "key": placeholder})
                        return kv_list
                
                    # 给每条模板加 kv_list
                    for tpl in filtered:
                        tpl["kv_list"] = _content_to_kv_list(tpl.get("content", ""))
                
                    # ---------- 包装统一响应 ----------
                    return RespData().success(filtered)

        except Exception as e:
            # Log the error and return failure response
            logger.error(f'list_message_templates in service {tenant_id} {str(e)}')
            return RespData().fail(errorCode="500", errorMessage=str(e))

    # def list_message_templates(self, offset: int = 0, count: int = 20,tenant_id: str = None):
    #     """
    #     从微信接口拉取小程序消息模板列表，并：
    #     1. 用数据库白名单 (MemberMessageTemplateEntity.template_id) 过滤
    #     2. 为每条模板追加 kv_list = [{"label": ..., "key": ...}, ...]
    #     返回值：RespData(success=True, data=[...])
    #     """
    #     logger.info("Fetching message templates: offset=%d, count=%d", offset, count)
    #
    #     # ---------- 调微信接口 ----------
    #     res = self._get(
    #         "/wxaapi/newtmpl/gettemplate",
    #         {"offset": offset, "count": count}
    #     )
    #     self._raise_if_error(res)                 # 如果 errcode != 0 会抛异常
    #
    #     # ---------- 过滤白名单 ----------
    #     raw_data: list[dict] = res.get("data", [])
    #     allowed_ids = set(self.get_templates_ids())      # 数据库中 template_id 列表
    #     #   微信返回字段名通常是 priTmplId；如有差异请替换成实际字段
    #     filtered = [tpl for tpl in raw_data
    #                 if tpl.get("priTmplId") in allowed_ids]
    #
    #     # ---------- content 字符串 → kv_list ----------
    #     def _content_to_kv_list(content: str) -> list[dict]:
    #         """
    #         把形如
    #             抵押物地址:{{thing14.DATA}}\n
    #             集合时间:{{time15.DATA}}\n
    #         转成：
    #             [{"label": "抵押物地址", "key": "thing14.DATA"},
    #             {"label": "集合时间",   "key": "time15.DATA"}]
    #         """
    #         kv_list: list[dict] = []
    #         if not content:
    #             return kv_list
    #
    #         for line in content.strip().splitlines():
    #             line = line.strip()
    #             if not line or ":" not in line:
    #                 continue
    #             label, placeholder = line.split(":", 1)
    #             placeholder = placeholder.strip()
    #             # 去掉 {{ }} 包裹
    #             if placeholder.startswith("{{") and placeholder.endswith("}}"):
    #                 placeholder = placeholder[2:-2]
    #             kv_list.append({"label": label, "key": placeholder})
    #         return kv_list
    #
    #     # 给每条模板加 kv_list
    #     for tpl in filtered:
    #         tpl["kv_list"] = _content_to_kv_list(tpl.get("content", ""))
    #
    #     # ---------- 包装统一响应 ----------
    #     return RespData().success(filtered)

    def get_tenant_config(self, tenant_id):
        logger.info(f'get_tenant_config in service {tenant_id}')
        condition = [TenantEntity.TenantId == tenant_id, TenantEntity.IsDelete == '0']
        try:
            # Retrieve the tenant entity based on the tenant_id
            tenant = self.conn.get_unique(TenantEntity, condition)

            if not tenant:
                return None

            return {
                "TenantId": tenant.TenantId,
                "IsWechatAPISubscription": tenant.IsWechatAPISubscription,
                "CompanyName": tenant.CompanyName
            }

        except Exception as e:
            # Log the error and return None
            logger.error(f'get_tenant_config in service {tenant_id} {str(e)}')
            return None

    def get_templates_from_db(self, tenant_id):
        logger.info(f'get_templates_from_db in service {tenant_id}')
        try:
            # Build condition to filter templates by tenant_id and not deleted
            condition = [
                WechatMessageTemplatesEntity.tenant_id == tenant_id,
                WechatMessageTemplatesEntity.is_deleted == False
            ]

            # Retrieve templates from database
            templates = self.conn.filter(WechatMessageTemplatesEntity, filters=condition)

            result = []
            for template in templates:
                result.append({
                    "priTmplId": template.pri_tmpl_id,
                    "title": template.title,
                    "content": template.content,
                    "example": template.example,
                    "type": template.type,
                    "keywordEnumValueList":  [],
                    "kv_list": template.kv_list or []
                })

            return result

        except Exception as e:
            # Log the error and return empty list
            logger.error(f'get_templates_from_db in service {tenant_id} {str(e)}')
            raise

    def _get_templates_from_wechat_api(self, offset, count, tenant_id):
        """
        Retrieve templates from WeChat API.

        This function fetches templates from WeChat API and processes them.

        Parameters:
        - offset (int): Pagination offset.
        - count (int): Number of items per page.
        - tenant_id (str): The unique identifier of the tenant.

        Returns:
        - RespData: A response object containing the processed template list.
        """
        try:
            # Call WeChat API
            res = self._get(
                "/wxaapi/newtmpl/gettemplate",
                {"offset": offset, "count": count}
            )
            self._raise_if_error(res)  # Will raise exception if errcode != 0

            # Filter whitelist
            raw_data = res.get("data", [])
            allowed_ids = set(self.get_templates_ids(tenant_id))
            filtered = [tpl for tpl in raw_data if tpl.get("priTmplId") in allowed_ids]

            # Add kv_list to each template
            for tpl in filtered:
                tpl["kv_list"] = self._content_to_kv_list(tpl.get("content", ""))

            return RespData().success(filtered)

        except Exception as e:
            logger.error(f'_get_templates_from_wechat_api in service {tenant_id} {str(e)}')
            return RespData().fail(errorCode="500", errorMessage=str(e))

    #内容解析
    def _content_to_kv_list(self, content):
        """
        Convert content string to key-value list.

        This function parses the content string and extracts key-value pairs.

        Parameters:
        - content (str): The content string to parse.

        Returns:
        - list: A list of dictionaries containing label and key.
        """
        kv_list = []
        if not content:
            return kv_list

        for line in content.strip().splitlines():
            line = line.strip()
            if not line or ":" not in line:
                continue
            label, placeholder = line.split(":", 1)
            placeholder = placeholder.strip()
            # Remove {{ }} wrapping
            if placeholder.startswith("{{") and placeholder.endswith("}}"):
                placeholder = placeholder[2:-2]
            kv_list.append({"label": label, "key": placeholder})
        return kv_list





    
     

  


# -------------------- quick demo --------------------
if __name__ == "__main__":
    

    APPID = "wxbd4b1924bbc9595a"
    api = WeChatMessageAPI(APPID)

    try:
        templates = api.list_message_templates()
        print(json.dumps(templates, ensure_ascii=False, indent=2))
    except Exception as exc:
        logger.error("Call failed: %s", exc)
