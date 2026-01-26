
import requests
import time
import logging
import os
from typing import Optional, Dict, Any
from lib.config import wechat_secrets


def _get( endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
      
        p = params or {}
        # p["access_token"] = self.access_token
        # appid = 'wxbd4b1924bbc9595a'
        appid = wechat_secrets.get("app_id")
       
        access_token = "94_2HkT3LYjJtml2wC4dXzMZYMSMtsmj9vgSJt3DsdyzmgomQ4pRKBsgF5LlttLD2QqnljbZYaLA_DpmrehfOUpz9mYE3PkN0SQigkICAQ25NQKX3zJy4GQkI73O57abKxZ1Q2idnPaCUnpLCa-JDKaAGDFZG"
        p["access_token"] = access_token

        url = f"https://api.weixin.qq.com{endpoint}"
        session = requests.Session()
        resp = session.get(url, params=p, timeout=5)
        resp.raise_for_status()
        print(f"GET {url} with params: {p}")
        #https://api.weixin.qq.com/wxaapi/newtmpl/gettemplate?access_token=94_k534lyMWvr7ApZiqpwNogQyVegkVlA38OuZEl86q-zs9cX4KdTjkdjwgYAEWOQPDU5vWGPegglh_6fiy3SkDt5S82rcjbid7LGSqkDT1xE9YLfVQP7UesJg8PWsGWGkXYEzcmbJId921nRclUQKdAGDCYS&offset=0&count=20
        logging.info("GET %s with params: %s", endpoint, p)
        return resp.json()


if __name__ == "__main__":
    # Example usage
    endpoint = "/some/api/endpoint"
    params = {"param1": "value1", "param2": "value2"}

    # Assuming 'self' is an instance of a class that has 'session' attribute
    response = _get("/wxaapi/newtmpl/gettemplate", {"offset": 0, "count": 20})
    print(response)


