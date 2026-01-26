import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from lib.utils.aes_util import aesUtil
from lib.utils.token_util import tokenUtil

import unittest
from datetime import datetime, timezone, timedelta
import jwt
from unittest.mock import patch

class TestTokenUtil(unittest.TestCase):

    def setUp(self):
        """在每个测试方法之前运行，用于初始化测试环境"""
        self.secret_key = "test_secret_key"
        self.days = 7
        self.token_util = tokenUtil(self.secret_key, self.days)

    def test_generate_token(self):
        """测试 generate_token 方法"""
        payload = {"user_id": 123, "username": "test_user"}
        
        # 调用生成 token 的方法
        result = self.token_util.generate_token(payload)
        
        # 验证返回的 payload 是否包含 token
        self.assertIn("token", result)
        
        # 验证 token 是否有效
        decoded_payload = jwt.decode(result["token"], self.secret_key, algorithms=['HS256'])
        self.assertEqual(decoded_payload["user_id"], 123)
        self.assertEqual(decoded_payload["username"], "test_user")
        
        # 验证 iat 和 exp 是否存在
        self.assertIn("iat", decoded_payload)
        self.assertIn("exp", decoded_payload)

    def test_validate_token_valid(self):
        """测试 validate_token 方法（有效 token）"""
        payload = {"user_id": 123, "username": "test_user"
                   ,"iat": datetime.now(timezone.utc), "exp": datetime.now(timezone.utc) + timedelta(days=self.days)}
        token = jwt.encode(payload,  self.secret_key,   algorithm='HS256'  )
        
        # 调用验证 token 的方法
        result = self.token_util.validate_token(token)
        
        # 验证返回的 payload 是否正确
        self.assertEqual(result["user_id"], 123)
        self.assertEqual(result["username"], "test_user")

    def test_validate_token_invalid(self):
        """测试 validate_token 方法（无效 token）"""
        invalid_token = "invalid_token"
        
        # 调用验证 token 的方法
        result = self.token_util.validate_token(invalid_token)
        
        # 验证返回结果是否为 None
        self.assertIsNone(result)

    def test_validate_token_expired(self):
        """测试 validate_token 方法（过期 token）"""
        expired_payload = {
            "user_id": 123,
            "username": "test_user",
            "iat": datetime.now(timezone.utc) - timedelta(days=self.days + 1),  # 过期时间
            "exp": datetime.now(timezone.utc) - timedelta(days=1)  # 过期时间
        }
        expired_token = jwt.encode(expired_payload, self.secret_key, algorithm='HS256')
        
        # 调用验证 token 的方法
        result = self.token_util.validate_token(expired_token)
        
        # 验证返回结果是否为 None
        self.assertIsNone(result)

    @patch("lib.utils.logger.logger.info")
    def test_generate_token_logging(self, mock_logger):
        """测试 generate_token 方法的日志输出"""
        payload = {"user_id": 123, "username": "test_user"}
        
        # 调用生成 token 的方法
        self.token_util.generate_token(payload)
        
        # 验证日志是否被调用
        self.assertTrue(mock_logger.called)
        self.assertEqual(mock_logger.call_count, 2)  # 两次日志调用

if __name__ == "__main__":
    unittest.main()