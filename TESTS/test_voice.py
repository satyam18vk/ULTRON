import logging
import unittest
from unittest.mock import MagicMock

from INTEGRATION.system_manager import SystemManager
from SECURITY.pin_manager import PINManager
from SECURITY.security_manager import SecurityManager
from SECURITY.security_settings import SecuritySettings
from VOICE.voice_language import normalize_language
from VOICE.voice_manager import VoiceManager
from VOICE.wake_word import WakeWord
from VOICE.speech_queue import SpeechQueue


def _make_security():
    owner_pin = "482910"
    secret_pin = "937154"
    p1, p2 = PINManager(), PINManager()
    p1.set_pin(owner_pin)
    p2.set_pin(secret_pin)
    sec = SecurityManager(
        settings=SecuritySettings({"secret_mode_enabled": True}),
        pin_manager=p1,
        secret_pin_manager=p2,
    )
    return sec, owner_pin, secret_pin


class VoiceTests(unittest.TestCase):
    def test_language(self):
        self.assertEqual(normalize_language("hi-IN"), "hi")

    def test_wake_word_is_only_detection(self):
        self.assertTrue(WakeWord().detect("Hello ULTRON"))

    def test_queue(self):
        q = SpeechQueue()
        q.put("one")
        self.assertEqual(q.get(), "one")

    def test_spoken_owner_pin_never_reaches_engine_history_memory_or_logs(self):
        sec, owner_pin, _ = _make_security()
        sys_mgr = SystemManager(security=sec)
        engine = MagicMock()
        vm = VoiceManager(security=sec)

        with self.assertLogs("ULTRON.security", level=logging.INFO) as cm:
            res = vm.listen_and_respond(
                engine,
                spoken_text="Hello ULTRON",
                pin_provider=lambda: owner_pin,
            )

        self.assertTrue(res["authenticated"])
        self.assertEqual(sec.mode, "owner")
        engine.send_message.assert_not_called()
        self.assertNotIn(owner_pin, "\n".join(cm.output))
        self.assertIsNone(sys_mgr.memory.recall(owner_pin))

    def test_failed_owner_voice_auth_returns_to_normal_and_respects_lockout(self):
        sec, owner_pin, _ = _make_security()
        sec.authentication.max_failed_attempts = 2
        vm = VoiceManager(security=sec)

        self.assertFalse(vm.authenticate_owner_voice("Hello ULTRON", "0000"))
        self.assertEqual(sec.mode, "normal")
        self.assertFalse(vm.authenticate_owner_voice("Hello ULTRON", "0000"))
        self.assertTrue(sec.authentication.is_locked_out)
        # Even correct PIN is blocked during lockout
        self.assertFalse(vm.authenticate_owner_voice("Hello ULTRON", owner_pin))
        self.assertEqual(sec.mode, "normal")

    def test_guest_cannot_activate_owner_mode_without_pin(self):
        sec, _, _ = _make_security()
        vm = VoiceManager(security=sec)
        self.assertFalse(vm.authenticate_owner_voice("Hello ULTRON", None))
        self.assertEqual(sec.mode, "normal")

    def test_secret_mode_voice_uses_separate_verifier_and_rejects_owner_pin(self):
        sec, owner_pin, secret_pin = _make_security()
        vm = VoiceManager(security=sec)

        self.assertFalse(vm.authenticate_secret_voice(True, owner_pin))
        self.assertEqual(sec.mode, "normal")

        self.assertTrue(vm.authenticate_secret_voice(True, secret_pin))
        self.assertEqual(sec.mode, "secret")

    def test_normal_voice_conversation_continues_working(self):
        sec, _, _ = _make_security()
        engine = MagicMock()
        engine.send_message.return_value = MagicMock(text="Hello from ULTRON")
        vm = VoiceManager(security=sec)

        res = vm.listen_and_respond(engine, spoken_text="What is the time?")
        engine.send_message.assert_called_once()
        self.assertEqual(res["response_text"], "Hello from ULTRON")

    def test_windows_stt_timeout_returns_empty_string_safely(self):
        import subprocess
        from unittest.mock import patch
        from VOICE.windows_voice_backend import WindowsSpeechToTextBackend

        stt = WindowsSpeechToTextBackend(timeout_seconds=10)
        fake_proc = subprocess.CompletedProcess(args=[], returncode=0, stdout="", stderr="")
        with (
            patch("VOICE.windows_voice_backend.list_installed_recognizers", return_value=["en-US"]),
            patch("VOICE.windows_voice_backend._run_powershell", return_value=fake_proc) as run_ps,
        ):
            result = stt.transcribe(language="en")
        self.assertEqual(result, "")
        script_arg = run_ps.call_args[0][0]
        self.assertIn("RecognizeAsync", script_arg)
        self.assertIn("SpeechRecognizer", script_arg)
