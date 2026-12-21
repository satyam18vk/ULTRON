"""Optional voice pipeline coordinator; spoken credentials must be discarded by callers."""
from __future__ import annotations

from typing import Any, Optional


class VoiceManager:
    def __init__(
        self,
        stt=None,
        tts=None,
        wake_word=None,
        command_processor=None,
        microphone=None,
        security=None,
    ):
        self.stt = stt
        self.tts = tts
        self.wake_word = wake_word
        self.commands = command_processor
        self.microphone = microphone
        self.security = security

    def process_audio(self, audio):
        if not self.stt:
            raise RuntimeError("Speech-to-text backend is not configured.")
        text = self.stt.transcribe(audio)
        if self.wake_word and not self.wake_word.detect(text):
            return None
        return self.commands.process(text) if self.commands else text

    def speak(self, text):
        if not self.tts:
            return False
        return self.tts.synthesize(text)

    def authenticate_owner_voice(self, spoken_wake: str, spoken_pin: Optional[str]) -> bool:
        """Authenticate Owner Mode via wake phrase + PIN without touching ConversationEngine."""
        if not self.security:
            raise RuntimeError("SecurityManager is not configured.")
        from VOICE.wake_word import WakeWord
        matcher = self.wake_word or WakeWord()
        wake_ok = matcher.detect(spoken_wake)
        pin_buf = spoken_pin
        try:
            self.security.enter_owner(wake_phrase_detected=wake_ok, pin=pin_buf)
            self.security.audit.record("owner_auth", actor="voice", outcome="success")
            return True
        except PermissionError:
            self.security.audit.record(
                "owner_auth",
                actor="voice",
                outcome="locked" if self.security.authentication.is_locked_out else "failed",
            )
            return False
        finally:
            pin_buf = None
            spoken_pin = None

    def authenticate_secret_voice(self, secret_wake_detected: bool, spoken_pin: Optional[str]) -> bool:
        """Authenticate Secret Mode via separate verifier without exposing mode or PIN."""
        if not self.security:
            raise RuntimeError("SecurityManager is not configured.")
        pin_buf = spoken_pin
        try:
            self.security._modes.enter_secret(
                secret_wake_phrase_detected=bool(secret_wake_detected),
                verification_pin=pin_buf,
            )
            self.security.audit.record("auth_transition", actor="voice", outcome="success")
            return True
        except PermissionError:
            self.security.audit.record(
                "auth_transition",
                actor="voice",
                outcome="locked" if self.security.authentication.is_locked_out else "failed",
            )
            return False
        finally:
            pin_buf = None
            spoken_pin = None

    def listen_and_respond(
        self,
        engine: Any,
        session_id: Optional[str] = None,
        language: str = "en",
        spoken_text: Optional[str] = None,
        pin_provider: Optional[Any] = None,
    ) -> dict:
        """Run one voice turn through ConversationEngine (AIRouter + Gemini/offline)."""
        if spoken_text is None:
            audio = self.microphone.listen() if self.microphone else None
            text = self.process_audio(audio)
        else:
            text = str(spoken_text).strip()

        if not text:
            return {"input_text": "", "response_text": "", "spoken": False}

        # Intercept credential-bearing owner auth turns before ConversationEngine.
        if self.security is not None and callable(pin_provider):
            pin_buf = pin_provider()
            try:
                ok = self.authenticate_owner_voice(text, pin_buf)
            finally:
                pin_buf = None
            return {
                "input_text": "[AUTH_INTERCEPTED]",
                "response_text": "Owner mode activated." if ok else "Authentication failed.",
                "spoken": False,
                "authenticated": ok,
            }

        result = engine.send_message(text, session_id=session_id, language=language)
        reply_text = getattr(result, "text", str(result))
        spoken = bool(self.speak(reply_text)) if reply_text else False
        return {"input_text": text, "response_text": reply_text, "spoken": spoken}


def create_windows_voice_manager(language: str = "en") -> VoiceManager:
    """Create a VoiceManager wired to Windows-native SAPI backends."""
    from VOICE.microphone_manager import MicrophoneManager
    from VOICE.speech_to_text import SpeechToText
    from VOICE.text_to_speech import TextToSpeech
    from VOICE.windows_voice_backend import (
        WindowsMicrophoneBackend,
        WindowsSpeechToTextBackend,
        WindowsTextToSpeechBackend,
    )

    return VoiceManager(
        stt=SpeechToText(backend=WindowsSpeechToTextBackend(), language=language),
        tts=TextToSpeech(backend=WindowsTextToSpeechBackend(), language=language),
        microphone=MicrophoneManager(backend=WindowsMicrophoneBackend()),
    )
