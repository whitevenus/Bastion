import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
print(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import unittest
from lib.utils.aes_util import aesUtil

class TestAesUtil(unittest.TestCase):
    def setUp(self):
        # Initialize the aesUtil with test keys
        self.vue_key = "frontend16_bytes"
        self.key = "backend_16_bytes"
        self.aes_util = aesUtil(self.vue_key, self.key)

    def test_encrypt_backend(self):
        plain_text = "Hello, Backend!"
        encrypted_text = self.aes_util.encrypt_backend(plain_text)
        self.assertIsNotNone(encrypted_text)
        self.assertNotEqual(encrypted_text, plain_text)

    def test_decrypt_backend(self):
        plain_text = "Hello, Backend!"
        encrypted_text = self.aes_util.encrypt_backend(plain_text)
        decrypted_text = self.aes_util.decrypt_backend(encrypted_text)
        self.assertEqual(decrypted_text, plain_text)

    def test_encrypt_frontend(self):
        plain_text = "Hello, Frontend!"
        encrypted_text = self.aes_util.encrypt_frontend(plain_text)
        self.assertIsNotNone(encrypted_text)
        self.assertNotEqual(encrypted_text, plain_text)

    def test_decrypt_frontend(self):
        plain_text = "Hello, Frontend!"
        encrypted_text = self.aes_util.encrypt_frontend(plain_text)
        decrypted_text = self.aes_util.decrypt_frontend(encrypted_text)
        self.assertEqual(decrypted_text, plain_text)

if __name__ == '__main__':
    unittest.main()