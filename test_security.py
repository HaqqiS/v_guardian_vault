import unittest
from core.security import VaultSecurity

class TestVaultSecurity(unittest.TestCase):
    def setUp(self):
        self.master_password = 'test1234'
        self.security = VaultSecurity(self.master_password)

    def test_encrypt_decrypt(self):
        data = 'mypassword'
        encrypted = self.security.encrypt_data(data)
        decrypted = self.security.decrypt_data(encrypted)
        self.assertEqual(decrypted, data)

    def test_decrypt_wrong_key(self):
        data = 'mypassword'
        encrypted = self.security.encrypt_data(data)
        wrong_security = VaultSecurity('wrongpass')
        with self.assertRaises(Exception):
            wrong_security.decrypt_data(encrypted)

if __name__ == '__main__':
    unittest.main()
