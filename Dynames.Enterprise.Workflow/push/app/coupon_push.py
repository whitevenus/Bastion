import requests
import json
import uuid
import time
from typing import Dict, Any
from lib.utils.sign_util import SignatureGenerator  # 假设该类已正确实现签名逻辑


class CouponSender:
    """
    优惠券发放接口客户端
    遵循以下开发规范：
    1. 单一职责原则，专注于优惠券发放功能
    2. 严格的类型注解
    3. 完善的异常处理体系
    """

    def __init__(self, config: Dict[str, Any]):
        """
        初始化客户端

        Args:
            config: 配置字典，包含以下必填字段：
                - app_instance_id: 应用实例ID
                - partner_id: 商户号
                - api_version: API版本号
                - merchant_private_key: 商户私钥
                - api_url: API接口地址（可选，默认沙箱环境）
        """
        self._validate_config(config)  # 配置校验
        self.app_instance_id = config["app_instance_id"]
        self.partner_id = config["partner_id"]
        self.api_version = config["api_version"]
        self.merchant_private_key = config["merchant_private_key"]
        self.api_url = config.get("api_url")
        self.signer = SignatureGenerator(self.merchant_private_key)  # 初始化签名器

    @staticmethod
    def _validate_config(config: Dict[str, Any]) -> None:
        """配置参数校验"""
        required_fields = ["app_instance_id", "partner_id", "api_version", "merchant_private_key"]
        for field in required_fields:
            if not config.get(field):
                raise ValueError(f"配置缺失必要字段: {field}")

    def generate_request_body(self, coupon_no: str, member_id: str, num: int = 1) -> Dict[str, Any]:
        """
        生成请求体数据

        Args:
            coupon_no: 优惠券编号
            member_id: 用户会员ID
            num: 发放数量（默认1）

        Returns:
            符合接口规范的请求体字典
        """
        return {
            "partnerId": self.partner_id,
            "couponNo": coupon_no,
            "memberId": member_id,
            "num": num,
            "appId": self.app_instance_id,
            "transId": f"T{int(time.time() * 1000)}"  # 生成唯一交易ID
        }

    def generate_headers(self, request_body: Dict[str, Any]) -> Dict[str, str]:
        """
        生成带签名的请求头

        Args:
            request_body: 请求体字典

        Returns:
            包含签名的请求头字典
        """
        timestamp = str(int(time.time()))  # 秒级时间戳
        nonce = uuid.uuid4().hex[:16]  # 16位随机字符串

        # 生成规范请求体（JSON格式，无空格）
        canonical_body = json.dumps(request_body, separators=(',', ':'), sort_keys=True)

        # 生成签名
        sign = self.signer.generate_signature(timestamp, nonce, canonical_body)

        return {
            "appInstanceId": self.app_instance_id,
            "apiVersion": self.api_version,
            "nonce": nonce,
            "timestamp": timestamp,
            "Content-Type": "application/json",
            "sign": sign
        }


    def send_coupon(self, coupon_no: str, member_id: str, num: int = 1) -> Dict[str, Any]:
        """
        发送优惠券接口

        Args:
            coupon_no: 优惠券编号
            member_id: 用户会员ID
            num: 发放数量（默认1）

        Returns:
            接口响应结果（解析后的JSON）

        Raises:
            RequestException: 网络请求异常
            ValueError: 业务逻辑异常
        """
        try:
            # 生成请求要素
            request_body = self.generate_request_body(coupon_no, member_id, num)
            headers = self.generate_headers(request_body)

            # 记录请求日志（之后替换为正式日志系统）
            self._log_request(request_body, headers)

            # 发起请求
            response = requests.post(
                self.api_url,
                data=json.dumps(request_body, separators=(',', ':'), sort_keys=True),
                headers=headers,
                timeout=10  # 生产环境建议根据网络情况调整超时时间
            )

            # 处理响应
            return self._process_response(response)

        except requests.RequestException as e:
            # 网络异常处理
            raise RuntimeError(f"接口请求失败: {str(e)}") from e
        except Exception as e:
            # 其他异常处理
            raise RuntimeError(f"发券操作失败: {str(e)}") from e

    @staticmethod
    def _log_request(request_body: Dict[str, Any], headers: Dict[str, str]) -> None:
        """请求日志记录（之后集成正式日志系统）"""
        print("===== 发券请求 =====")
        print("请求头:", headers)
        print("请求体:", request_body)

    @staticmethod
    def _process_response(response: requests.Response) -> Dict[str, Any]:
        """响应结果处理"""
        try:
            response.raise_for_status()  # 抛出HTTP错误
            result = response.json()

            # 业务逻辑校验
            if not result.get("status"):
               return result

            return {'code':200,'status':result.get("status"), 'response_body': result}

        except requests.HTTPError as e:
            # HTTP状态码异常处理
            raise RuntimeError(f"HTTP错误: {response.status_code}, 内容: {response.text}") from e
        except json.JSONDecodeError as e:
            # 响应解析失败处理
            raise RuntimeError(f"响应解析失败: {response.text}") from e


