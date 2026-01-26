import time
import hashlib
import requests
import urllib.parse
from typing import Optional, Dict, Any, List
import logging
import json
class MengWangSmsClient:
    """
    梦网平台短信发送客户端（V5.7.2 标准接口）
    
    支持：
      - 明文/密文（MD5）账号鉴权
      - apikey 鉴权
      - 单条发送 send_single
    
    文档：
      单条发送接口 send_single :contentReference[oaicite:0]{index=0}
      鉴权规则 3.1 MD5 模式 :contentReference[oaicite:1]{index=1}
    """
    def __init__(
        self,
        base_url: str,
        userid: Optional[str] = None,
        password: Optional[str] = None,
        apikey: Optional[str] = None
    ):
        """
        :param base_url: API 根地址，例如 "https://api.yourdomain.com"
        :param userid: 账号（大写字母+数字，最长 6 位），与 password 配对使用
        :param password: 明文密码
        :param apikey: 32 位 apikey（申请后使用此鉴权时，userid/password 无效）
        """
        self.base_url = base_url.rstrip("/")
        self.userid = userid
        self.password = password
        self.apikey = apikey
    @staticmethod
    def _url_decode_all(obj: Any) -> Any:
        """
        遍历 dict / list，把所有 str 做 urllib.parse.unquote_plus
        其他类型保持不变
        """
        if isinstance(obj, dict):
            return {k: MengWangSmsClient._url_decode_all(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [MengWangSmsClient._url_decode_all(i) for i in obj]
        if isinstance(obj, str):
            try:
                # 只要包含 % 就尝试 decode，否则原样返回
                return urllib.parse.unquote_plus(obj) if "%" in obj else obj
            except Exception:
                return obj
        return obj
    def _gen_timestamp(self) -> str:
        # MMDDHHMMSS（10 位，月日时分秒，不足两位左补 0）
        return time.strftime("%m%d%H%M%S", time.localtime())

    def _get_auth_params(self) -> Dict[str, str]:
        ts = self._gen_timestamp()
        if self.apikey:
            # apikey 鉴权
            return {"apikey": self.apikey}
        # MD5 密文鉴权: md5(UPPER(userid)+00000000+password+timestamp).lower()
        raw = self.userid.upper() + "00000000" + self.password + ts
        pwd = hashlib.md5(raw.encode("utf-8")).hexdigest()
        return {
            "userid":    self.userid,
            "pwd":       pwd,
            "timestamp": ts
        }

    def send_single(
        self,
        mobile: str,
        content: str,
        svrtype: Optional[str] = None,
        exno:    Optional[str] = None,
        custid:  Optional[str] = None,
        exdata:  Optional[str] = None
    ) -> Dict[str, Any]:
        """
        单条发送接口 send_single
 
        :param mobile: 接收手机号（只能填一个）&#8203;:contentReference[oaicite:2]{index=2}
        :param content: 短信内容，内部会自动进行 URL-encode
        :param svrtype: 业务类型，可选
        :param exno:    扩展号，可选
        :param custid:  业务侧自定义流水号，可选
        :param exdata:  自定义扩展数据，可选
        :return:        接口返回 JSON 解析后的字典
        """
        # 1) 鉴权参数
        auth = self._get_auth_params()

        # 2) 内容先 URL-encode
        encoded = urllib.parse.quote_plus(content, encoding="utf-8")

        # 3) 构造请求体（JSON）
        payload = {
            **auth,
            "mobile":  mobile,
            "content": encoded
        }
        if svrtype: payload["svrtype"] = svrtype
        if exno:    payload["exno"]    = exno
        if custid:  payload["custid"]  = custid
        if exdata:  payload["exdata"]  = exdata

        # 4) 发送请求
        url = f"{self.base_url}/sms/v2/std/send_single"
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        return resp.json()
    def send_batch(
        self,
        mobiles: List[str],
        content: str,
        svrtype: Optional[str] = None,
        exno:    Optional[str] = None,
        custid:  Optional[str] = None,
        exdata:  Optional[str] = None
    ) -> Dict[str, Any]:

        auth    = self._get_auth_params()
        encoded = urllib.parse.quote_plus(content, encoding="utf-8")
        payload = {
            **auth,
            "mobile": ",".join(mobiles),
            "content": encoded
        }
        if svrtype: payload["svrtype"] = svrtype
        if exno:    payload["exno"]    = exno
        if custid:  payload["custid"]  = custid
        if exdata:  payload["exdata"]  = exdata

        url = f"{self.base_url}/sms/v2/std/send_batch"
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        res_json_raw = resp.json()                     # 原始
        res_json_dec = self._url_decode_all(res_json_raw)  # 解码后

        # -------- 可读日志 --------
        logging.info("send_batch RESP: %s",
                     json.dumps(res_json_dec, ensure_ascii=False))

        return res_json_dec     
