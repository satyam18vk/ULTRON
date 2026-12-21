import unittest
import secrets
from unittest.mock import patch

from INTEGRATION.system_manager import SystemManager
from SECURITY.pin_manager import PINManager
from SECURITY.security_manager import SecurityManager
from SECURITY.security_settings import SecuritySettings


def _test_pin():
 return str(secrets.randbelow(90_000_000) + 10_000_000)
class IntegrationTests(unittest.TestCase):
 def test_system_initializes(self):
  s=SystemManager(); self.assertEqual(s.security.mode,"normal"); s.shutdown()
 def test_guest_cannot_save_permanent_memory(self):
  s=SystemManager()
  with self.assertRaises(PermissionError): s.memory.remember("temporary guest note")
 def test_secret_mode_is_not_displayed_by_system_status(self):
  verifier=PINManager(); pin=_test_pin(); verifier.set_pin(pin)
  security=SecurityManager(settings=SecuritySettings({"secret_mode_enabled":True}),secret_pin_manager=verifier)
  with patch("SECURITY.security_manager.getpass.getpass",return_value=pin):
   security.enter_secret(secret_wake_phrase_detected=True)
  system=SystemManager(security=security)
  self.assertNotEqual(system.status()["mode"],"secret")
  system.shutdown()
