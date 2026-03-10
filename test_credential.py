import unittest
from models.credential import WebCredential, AppCredential

class TestCredentialModel(unittest.TestCase):
    def test_web_credential_display(self):
        cred = WebCredential('Gmail', 'user', 'pass', 'https://mail.google.com')
        self.assertIn('WEB', cred.display_info())
        self.assertIn('Gmail', cred.display_info())
        self.assertIn('https://mail.google.com', cred.display_info())

    def test_app_credential_display(self):
        cred = AppCredential('WhatsApp', 'user', 'pass', 'com.whatsapp')
        self.assertIn('APP', cred.display_info())
        self.assertIn('WhatsApp', cred.display_info())
        self.assertIn('com.whatsapp', cred.display_info())

    def test_password_property(self):
        cred = WebCredential('Gmail', 'user', 'mypassword', 'https://mail.google.com')
        self.assertEqual(cred.password, 'mypassword')

if __name__ == '__main__':
    unittest.main()
