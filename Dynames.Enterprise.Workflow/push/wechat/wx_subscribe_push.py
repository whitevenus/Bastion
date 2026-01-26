# wx_subscribe_message.py

import logging
from typing import Dict, Any

import requests
from sqlalchemy.exc import NoResultFound
import re
from datetime import date, timedelta
from typing import Dict, Tuple, List, Optional

from models.entity.models_entity import WechatAccessTokenEntity
from lib.config import wechat_secrets,CKConfig,ck_db
from lib.db.pg_orm import PostgresORM
from lib.config import subway_token_config
from lib.db.clickhouse_orm import ClickHouseORM
PLACEHOLDER_RE = re.compile(r"^\$(?P<label>[A-Za-z0-9_]+)\$$")
TIME_KEY_RE = re.compile(r"^time\d+$")   # 仅匹配 time2 / time4 等
# 全局 sessionmaker（来自 PostgresORM）
pg_conn = PostgresORM()


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

ck_conn = ClickHouseORM()
ck_tag_table = CKConfig.ck_tag_tbl.value
ck_segment_tbl = CKConfig.ck_segment_tbl.value
class WXSubscribeMessageSender:
    """
    微信小程序订阅消息推送（内部自行创建 Session）
    """

    _API = "https://api.weixin.qq.com/cgi-bin/message/subscribe/send"

    def __init__(self, timeout: float | tuple = 5):
        self.app_id = wechat_secrets.get("app_id")
        self.timeout = timeout

    # ---------- 内部方法 ----------

    # ---------- 对外方法 ----------
    def send(
        self,
        touser: str,
        template_id: str,
        data: Dict[str, Dict[str, str]],
        page: str | None = None,
        miniprogram_state: str = "formal",
        lang: str = "zh_CN",
    ) -> Dict[str, Any]:
        """发送订阅消息；返回微信 JSON 结果"""
        payload: Dict[str, Any] = {
            "touser": touser,
            "template_id": template_id,
            "data": data,
            "miniprogram_state": miniprogram_state,
            "lang": lang,
        }
        if page:
            payload["page"] = page

        # access_token[0] = TokenUtil.get_wechat_token(appid="wxbd4b1924bbc9595a")

        with pg_conn.Session() as session:
            # 查询现有记录
            entity = (
                session.query(WechatAccessTokenEntity)
                .filter(WechatAccessTokenEntity.app_id == self.appid)
                .first()
            )

        if not entity:
            raise NoResultFound(f"未找到 app_id={self.app_id} 的 access_token 记录")
        access_token = entity.token
        url = f"{self._API}?access_token={access_token}"

        logging.debug("POST %s → %s", url, payload)
        resp = requests.post(url, json=payload, timeout=self.timeout)
        resp.raise_for_status()

        result = resp.json()
        if result.get("errcode") in (40001, 42001):
            logging.warning("access_token 失效（%s），需刷新后重试", result["errcode"])
        return result
    
    def select_members(self,where: str, cols: str = "mid") -> List[Tuple]:
        sql = f"SELECT {cols} FROM {ck_db}.{ck_tag_table} WHERE {where}"
        rows = ck_conn.execute(sql)
        logging.info(f"[{ck_tag_table}] 查询 {len(rows)} 行 → {where}")
        return rows
    
    def _get_member_label_value(self,member_id: str, label_field: str) -> Optional[str]:
        """
        读取某会员在“标签字段”上的值。
        等价于：rows = select_members(f"member_id={member_id}", "标签字段")
        这里我们自动把 member_id 加上单引号并转义，实际调用为：
        select_members(where=f"member_id='{member_id}'", cols=label_field)
        """
        where = f"member_id = '{member_id}'"
        try:
            rows = self.select_members(where=where, cols=label_field)
        except Exception:
            logging.exception(f"查询标签失败 member_id={member_id} label={label_field}")
            return None

        if not rows:
            return None

        first = rows[0]
        val = first[0] if isinstance(first, (list, tuple)) and first else first
        return None if val is None else str(val)
    
    def build_data_block_for_time_keys(self,member_id: str, raw_fields: Dict[str, str]) -> Dict[str, Dict[str, str]]:
        """
        仅对 timeN.DATA 做占位符解析；其余字段原样 value。
        - timeN.DATA 的值形如 $label$ → 取标签值；
        - 若标签值是整数 N → today+N 天 → YYYY-MM-DD
        - 否则直接用标签原值
        - 非占位符 → 直接用原值
        """
        data_block: Dict[str, Dict[str, str]] = {}
        today = date.today()

        for full_key, raw_val in raw_fields.items():
            base_key = full_key.replace(".DATA", "")

            value_to_send = raw_val  # 默认用原值
            if TIME_KEY_RE.match(base_key) and isinstance(raw_val, str):
                m = PLACEHOLDER_RE.match(raw_val.strip())
                if m:
                    label = m.group("label")
                    tag_val = self._get_member_label_value(member_id, label)
                    if tag_val is None:
                        logging.warning(f"time字段占位但标签无值：member_id={member_id} label={label}")
                    else:
                        try:
                            # 若为整数，视为“天数偏移”
                            offset_days = int(tag_val)
                            value_to_send = (today + timedelta(days=offset_days)).strftime("%Y-%m-%d")
                        except ValueError:
                            # 不是整数就直接用标签原值（如果本身就是 YYYY-MM-DD 更好）
                            value_to_send = tag_val

            data_block[base_key] = {"value": str(value_to_send)}

        return data_block

    def send_subscribe_message(
    self,
    member_id: str,
    template_id: str,
    touser: str,
    raw_fields: Dict[str, str],
    link:str
    ):
        """
        发送微信订阅消息（带详细日志）
        "pages/index/index"
        :param member_id: 系统内部会员 ID
        :param template_id: 微信订阅消息模板 ID
        :param touser: open_id
        :param raw_fields: {'thing1.DATA': 'xxx', ...}
        :return: 微信接口 JSON 响应
        """
        # ---------- 0. 预处理字段 ----------
        # data_block = {k.replace(".DATA", ""): {"value": v} for k, v in raw_fields.items()}
        data_block= self.build_data_block_for_time_keys(member_id=member_id,raw_fields=raw_fields)

        payload = {
            "touser": touser,
            "template_id": template_id,
            "page": link,
            "miniprogram_state": "formal",
            "lang": "zh_CN",
            "data": data_block,
        }
        logging.info(f'推送小程序订阅号内容：{data_block}')
        # ---------- 1. 获取 Access-Token ----------
        appid = subway_token_config.get("app_instance_id")
        with pg_conn.Session() as sess:
            entity = (
                sess.query(WechatAccessTokenEntity)
                .filter(WechatAccessTokenEntity.app_id == appid)
                .first()
            )

        if not entity:
            logging.error("❌ 未找到 app_id={} 的 access_token", appid)
            raise NoResultFound(f"No access_token for app_id={appid}")

        access_token = entity.token
        url = (
            "https://api.weixin.qq.com/cgi-bin/message/subscribe/send"
            f"?access_token={access_token}"
        )

        # ---------- 2. 打印入口日志 ----------
        logging.info(f"send_subscribe_message | member_id={member_id} | open_id={touser} | template_id={template_id}| page={link}")
      

        # ---------- 3. 调用微信接口 ----------
        try:
            resp = requests.post(url, json=payload, timeout=5)
            http_code = resp.status_code
        except requests.Timeout:
            logging.error("⏰ 请求超时 open_id={}", touser)
            raise
        except Exception:
            logging.exception("🚨 请求异常 open_id={}", touser)
            raise

        # ---------- 4. 处理响应 ----------
        try:
            resp_json = resp.json()
        except ValueError:
            logging.error("⚠️ 非 JSON 响应: {}", resp.text)
            raise

        if http_code != 200:
            logging.info(f"HTTP {http_code}: {resp_json}")
        elif resp_json.get("errcode") != 0:
            errcode = resp_json.get("errcode")
            errmsg = resp_json.get("errmsg")
            logging.info(f"❗ 微信 errcode={errcode} errmsg={errmsg}" )
        else:
            logging.info(f"✅ 推送成功 open_id={touser}")

        return resp_json
