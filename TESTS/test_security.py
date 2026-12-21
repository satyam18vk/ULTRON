import json
import os
import secrets
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from SECURITY.pin_manager import PINManager
from SECURITY.security_manager import SecurityManager
from SECURITY.security_settings import SecuritySettings


def _test_pin():
    return str(secrets.randbelow(90_000_000) + 10_000_000)


def _security(secret_enabled=True):
    owner_pin = _test_pin()
    secret_pin = _test_pin()
    while secret_pin == owner_pin:
        secret_pin = _test_pin()
    owner_verifier = PINManager()
    owner_verifier.set_pin(owner_pin)
    secret_verifier = PINManager()
    secret_verifier.set_pin(secret_pin)
    security = SecurityManager(
        settings=SecuritySettings({"secret_mode_enabled": secret_enabled}),
        pin_manager=owner_verifier,
        secret_pin_manager=secret_verifier,
    )
    return security, owner_pin, secret_pin


class SecurityTests(unittest.TestCase):
    def test_pin_hash_roundtrip(self):
        pin = _test_pin()
        manager = PINManager()
        verifier = manager.set_pin(pin)
        self.assertTrue(PINManager.from_verifier(verifier).verify(pin))
        self.assertFalse(manager.verify(_test_pin()))

    def test_owner_wake_phrase_alone_does_not_authenticate(self):
        security, _, _ = _security()
        with self.assertRaises(PermissionError):
            security.enter_owner(wake_phrase_detected=True)
        self.assertEqual(security.mode, "normal")

    def test_secret_mode_is_disabled_without_explicit_configuration(self):
        security = SecurityManager(settings=SecuritySettings())
        with self.assertRaises(PermissionError):
            security.enter_secret(secret_wake_phrase_detected=True)
        self.assertEqual(security.mode, "normal")

    def test_secret_verifier_can_be_loaded_from_environment(self):
        pin = _test_pin()
        verifier = PINManager()
        verifier.set_pin(pin)
        encoded = json.dumps(verifier.export_verifier())
        with patch.dict(os.environ, {
            "ULTRON_SECRET_MODE_ENABLED": "true",
            "ULTRON_SECRET_MODE_PIN_VERIFIER": encoded,
        }):
            security = SecurityManager()
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=pin,
        ):
            self.assertTrue(
                security.enter_secret(secret_wake_phrase_detected=True)
            )
        self.assertEqual(security.mode, "secret")

    def test_secret_requires_its_distinct_wake_signal(self):
        security, _, _ = _security()
        with patch("SECURITY.security_manager.getpass.getpass") as prompt:
            with self.assertRaises(PermissionError):
                security.enter_secret(secret_wake_phrase_detected=False)
        prompt.assert_not_called()
        self.assertEqual(security.mode, "normal")

    def test_owner_pin_does_not_authenticate_secret_mode(self):
        security, owner_pin, _ = _security()
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=owner_pin,
        ):
            with self.assertRaises(PermissionError):
                security.enter_secret(secret_wake_phrase_detected=True)
        self.assertEqual(security.mode, "normal")

    def test_secret_verifier_rejects_reuse_of_owner_pin(self):
        pin = _test_pin()
        owner_verifier, secret_verifier = PINManager(), PINManager()
        owner_verifier.set_pin(pin)
        secret_verifier.set_pin(pin)
        security = SecurityManager(
            settings=SecuritySettings({"secret_mode_enabled": True}),
            pin_manager=owner_verifier,
            secret_pin_manager=secret_verifier,
        )
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=pin,
        ):
            with self.assertRaises(PermissionError):
                security.enter_secret(secret_wake_phrase_detected=True)
        self.assertEqual(security.mode, "normal")

    def test_failed_secret_verification_drops_elevated_mode(self):
        security, owner_pin, _ = _security()
        security.enter_owner(wake_phrase_detected=True, pin=owner_pin)
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=_test_pin(),
        ):
            with self.assertRaises(PermissionError):
                security.enter_secret(secret_wake_phrase_detected=True)
        self.assertEqual(security.mode, "normal")

    def test_failed_owner_switch_drops_secret_mode(self):
        security, _, secret_pin = _security()
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=secret_pin,
        ):
            security.enter_secret(secret_wake_phrase_detected=True)
        with self.assertRaises(PermissionError):
            security.enter_owner(wake_phrase_detected=True)
        self.assertEqual(security.mode, "normal")

    def test_secret_authentication_uses_silent_separate_verifier(self):
        security, _, secret_pin = _security()
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=secret_pin,
        ) as prompt:
            self.assertTrue(
                security.enter_secret_silently(
                    secret_wake_phrase_detected=True
                )
            )
        prompt.assert_called_once_with("")
        self.assertEqual(security.mode, "secret")
        self.assertEqual(security.enter_normal(), "normal")

    def test_silent_verification_is_not_printed_or_audited(self):
        security, _, secret_pin = _security()
        output = StringIO()
        with patch(
            "SECURITY.security_manager.getpass.getpass",
            return_value=secret_pin,
        ), patch.object(security.audit, "record") as audit_record:
            with redirect_stdout(output):
                security.enter_secret(secret_wake_phrase_detected=True)
        self.assertNotIn(secret_pin, output.getvalue())
        audit_record.assert_not_called()

    def test_mode_cannot_be_changed_by_assigning_a_public_mode_field(self):
        security, _, _ = _security()
        with self.assertRaises(AttributeError):
            security._modes.mode = "secret"
        self.assertEqual(security.mode, "normal")

    def test_owner_pin_verifier_can_be_loaded_from_environment(self):
        pin = _test_pin()
        verifier = PINManager()
        verifier.set_pin(pin)
        encoded = json.dumps(verifier.export_verifier())
        with patch.dict(os.environ, {"ULTRON_OWNER_PIN_VERIFIER": encoded}):
            security = SecurityManager()
        self.assertEqual(security.enter_owner(wake_phrase_detected=True, pin=pin), "owner")
        self.assertEqual(security.mode, "owner")

    def test_missing_owner_pin_verifier_rejects_owner_auth(self):
        with patch.dict(os.environ, {}, clear=True):
            security = SecurityManager()
        with self.assertRaises(PermissionError):
            security.enter_owner(wake_phrase_detected=True, pin=_test_pin())
        self.assertEqual(security.mode, "normal")

    def test_lockout_blocks_during_cooldown_and_recovers_after_cooldown(self):
        security, owner_pin, _ = _security()
        security.authentication.max_failed_attempts = 3
        security.authentication.lockout_seconds = 60

        now = [1000.0]
        with patch("SECURITY.authentication.time.monotonic", side_effect=lambda: now[0]):
            for _ in range(3):
                with self.assertRaises(PermissionError):
                    security.enter_owner(wake_phrase_detected=True, pin="0000")
            self.assertTrue(security.authentication.is_locked_out)
            self.assertEqual(security.mode, "normal")

            # Correct PIN is still blocked during cooldown
            with self.assertRaises(PermissionError):
                security.enter_owner(wake_phrase_detected=True, pin=owner_pin)
            self.assertEqual(security.mode, "normal")

            # Advance past cooldown -> authentication works again
            now[0] += 61.0
            self.assertFalse(security.authentication.is_locked_out)
            self.assertEqual(security.enter_owner(wake_phrase_detected=True, pin=owner_pin), "owner")

    def test_lockout_cannot_be_bypassed_by_switching_to_secret_mode(self):
        security, _, secret_pin = _security(secret_enabled=True)
        security.authentication.max_failed_attempts = 2
        security.authentication.lockout_seconds = 60

        with patch("SECURITY.authentication.time.monotonic", return_value=1000.0):
            for _ in range(2):
                with self.assertRaises(PermissionError):
                    security.enter_owner(wake_phrase_detected=True, pin="0000")
            self.assertTrue(security.authentication.is_locked_out)

            with patch("SECURITY.security_manager.getpass.getpass", return_value=secret_pin):
                with self.assertRaises(PermissionError):
                    security.enter_secret(secret_wake_phrase_detected=True)
            self.assertEqual(security.mode, "normal")

    def test_session_expiry_returns_none_after_timeout(self):
        security, _, _ = _security()
        sid = security.sessions.create(mode="owner")
        self.assertIsNotNone(security.sessions.get(sid))
        with patch("SECURITY.session_manager.time.time", return_value=9999999999.0):
            self.assertIsNone(security.sessions.get(sid))

    def test_audit_logger_recursively_sanitizes_nested_sensitive_keys(self):
        import logging
        security, _, _ = _security()
        with self.assertLogs("ULTRON.security", level=logging.INFO) as cm:
            security.audit.record(
                "nested_test",
                actor="voice",
                outcome="info",
                details={
                    "meta": {"pin": "123456", "ok": "yes"},
                    "items": [{"secret_token": "xyz", "count": 1}],
                },
            )
        joined = "\n".join(cm.output)
        self.assertNotIn("123456", joined)
        self.assertNotIn("xyz", joined)
        self.assertIn("ok", joined)
