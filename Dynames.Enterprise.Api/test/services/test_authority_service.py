import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
print(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone, timedelta
from services.authority_service import authorityService
from models.entity.user_entity import UserEntity
from models.view.login import loginView
from lib.utils.aes_util import aesUtil
from lib.utils.token_util import tokenUtil

class TestAuthorityService(unittest.TestCase):
    def setUp(self):
        self.service = authorityService()
        self.service.db = MagicMock()
        self.service.aes_util = MagicMock()
        self.service.token_util = MagicMock()

    def test_login_success(self):
        # Mock user data
        mock_user = UserEntity(
            TenantId="1",
            UserId=1,
            UserName="testuser",
            Password="encrypted_password",
            RoleId=1,
            Style="style1",
            CreatedUserId=1,
            UpdatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            TryCount="0",
            LastLoginAt=datetime.now().isoformat(),
            Avatar="avatar_url",
            Status="1",
            IsDelete="0"
        )
        
        # Mock db.filter to return the user
        self.service.db.filter.return_value = [mock_user]
        
        # Mock aes_util.decrypt_frontend and aes_util.decrypt_backend
        self.service.aes_util.decrypt_frontend.return_value = "plain_password"
        self.service.aes_util.decrypt_backend.return_value = "plain_password"
        
        # Mock token_util.generate_token
        mock_token_payload = {
            'UserId': '1',
            'UserName': 'testuser',
            'RoleId': '1',
            'Style': 'style1',
            'TenantId': '1',
            'iat': datetime.now(timezone.utc),
            'exp': datetime.now(timezone.utc) + timedelta(days=7),
            'token': 'mock_token'
        }
        self.service.token_util.generate_token.return_value = mock_token_payload
        
        # Call the login method
        result = self.service.login(tenant_id="1", user_name="testuser", password="encrypted_password")
        
        # Verify the result
        expected_result = loginView(
            tenant_id="1",
            user_id="1",
            user_name="testuser",
            role_id="1",
            style="style1",
            iat=str(mock_token_payload['iat']),
            exp=str(mock_token_payload['exp']),
            token="mock_token"
        )
        self.assertEqual(result, expected_result)

    def test_login_user_not_found(self):
        # Mock db.filter to return an empty list
        self.service.db.filter.return_value = []
        
        # Call the login method
        result = self.service.login(tenant_id="1", user_name="nonexistentuser", password="encrypted_password")
        
        # Verify the result
        self.assertIsNone(result)

    def test_login_password_mismatch(self):
        # Mock user data
        mock_user = UserEntity(
            TenantId="1",
            UserId=1,
            UserName="testuser",
            Password="encrypted_password",
            RoleId=1,
            Style="style1",
            CreatedUserId=1,
            UpdatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            TryCount="0",
            LastLoginAt=datetime.now().isoformat(),
            Avatar="avatar_url",
            Status="1",
            IsDelete="0"
        )
        
        # Mock db.filter to return the user
        self.service.db.filter.return_value = [mock_user]
        
        # Mock aes_util.decrypt_frontend and aes_util.decrypt_backend
        self.service.aes_util.decrypt_frontend.return_value = "plain_password"
        self.service.aes_util.decrypt_backend.return_value = "different_password"
        
        # Call the login method
        result = self.service.login(tenant_id="1", user_name="testuser", password="encrypted_password")
        
        # Verify the result
        self.assertIsNone(result)

    def test_login_aes_util_decrypt_frontend_error(self):
        # Mock user data
        mock_user = UserEntity(
            TenantId="1",
            UserId=1,
            UserName="testuser",
            Password="encrypted_password",
            RoleId=1,
            Style="style1",
            CreatedUserId=1,
            UpdatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            TryCount="0",
            LastLoginAt=datetime.now().isoformat(),
            Avatar="avatar_url",
            Status="1",
            IsDelete="0"
        )
        
        # Mock db.filter to return the user
        self.service.db.filter.return_value = [mock_user]
        
        # Mock aes_util.decrypt_frontend to raise an exception
        self.service.aes_util.decrypt_frontend.side_effect = Exception("Decryption error")
        
        # Call the login method
        with self.assertRaises(Exception) as context:
            self.service.login(tenant_id="1", user_name="testuser", password="encrypted_password")
        
        # Verify the exception
        self.assertEqual(str(context.exception), "Decryption error")

    def test_login_aes_util_decrypt_backend_error(self):
        # Mock user data
        mock_user = UserEntity(
            TenantId="1",
            UserId=1,
            UserName="testuser",
            Password="encrypted_password",
            RoleId=1,
            Style="style1",
            CreatedUserId=1,
            UpdatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            TryCount="0",
            LastLoginAt=datetime.now().isoformat(),
            Avatar="avatar_url",
            Status="1",
            IsDelete="0"
        )
        
        # Mock db.filter to return the user
        self.service.db.filter.return_value = [mock_user]
        
        # Mock aes_util.decrypt_frontend
        self.service.aes_util.decrypt_frontend.return_value = "plain_password"
        
        # Mock aes_util.decrypt_backend to raise an exception
        self.service.aes_util.decrypt_backend.side_effect = Exception("Decryption error")
        
        # Call the login method
        with self.assertRaises(Exception) as context:
            self.service.login(tenant_id="1", user_name="testuser", password="encrypted_password")
        
        # Verify the exception
        self.assertEqual(str(context.exception), "Decryption error")

    def test_login_token_util_generate_token_error(self):
        # Mock user data
        mock_user = UserEntity(
            TenantId="1",
            UserId=1,
            UserName="testuser",
            Password="encrypted_password",
            RoleId=1,
            Style="style1",
            CreatedUserId=1,
            UpdatedUserId=1,
            CreatedAt=datetime.now(),
            UpdatedAt=datetime.now(),
            TryCount="0",
            LastLoginAt=datetime.now().isoformat(),
            Avatar="avatar_url",
            Status="1",
            IsDelete="0"
        )
        
        # Mock db.filter to return the user
        self.service.db.filter.return_value = [mock_user]
        
        # Mock aes_util.decrypt_frontend and aes_util.decrypt_backend
        self.service.aes_util.decrypt_frontend.return_value = "plain_password"
        self.service.aes_util.decrypt_backend.return_value = "plain_password"
        
        # Mock token_util.generate_token to raise an exception
        self.service.token_util.generate_token.side_effect = Exception("Token generation error")
        
        # Call the login method
        with self.assertRaises(Exception) as context:
            self.service.login(tenant_id="1", user_name="testuser", password="encrypted_password")
        
        # Verify the exception
        self.assertEqual(str(context.exception), "Token generation error")

if __name__ == '__main__':
    unittest.main()