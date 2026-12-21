import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

from AI.conversation_engine import ConversationEngine
from AI.prompt_builder import PromptBuilder
from AI.response_handler import AIResponse


class ConversationContinuityTests(unittest.TestCase):
    def test_prompt_builder_preserves_history_with_separate_context_budget(self):
        pb = PromptBuilder()
        history = [
            {"role": "user", "content": "I am building a smart city project."},
            {"role": "assistant", "content": "That sounds great! What features?"},
        ]
        msgs = pb.build(
            user_message="Suggest three features for it.",
            history=history,
            max_tokens=512,
            context_budget=4096,
        )
        roles = [m["role"] for m in msgs]
        self.assertEqual(roles, ["system", "user", "assistant", "user"])
        self.assertIn("smart city", msgs[1]["content"])

    def test_conversation_engine_passes_chronological_history_to_router(self):
        router = MagicMock()
        router.last_provider = "gemini"
        router.generate.side_effect = ["Smart city reply", "Feature 1, 2, 3"]
        engine = ConversationEngine(router=router)
        sid = engine.create_session_id()

        engine.send_message("I am building a smart city project.", session_id=sid)
        engine.send_message("Suggest three features.", session_id=sid)

        second_call_msgs = router.generate.call_args_list[1].kwargs["messages"]
        roles = [m["role"] for m in second_call_msgs]
        self.assertEqual(roles, ["system", "user", "assistant", "user"])
        self.assertEqual(router.generate.call_args_list[1].kwargs["max_tokens"], 512)

    def test_main_displays_error_instead_of_blank_output(self):
        import main as ultron_main

        fake_engine = MagicMock()
        fake_engine.create_session_id.return_value = "sid-1"
        fake_engine.router.get_status.return_value = {"mode": "ONLINE"}
        fake_engine.send_message.return_value = AIResponse(
            text="",
            provider="none",
            error="Gemini API returned an empty response.",
        )

        buf = io.StringIO()
        with (
            patch("main.SystemManager"),
            patch("main.ConversationEngine", return_value=fake_engine),
            patch("builtins.input", side_effect=["Explain AI", "exit"]),
            redirect_stdout(buf),
        ):
            ultron_main.main()

        out = buf.getvalue()
        self.assertIn("ULTRON Error: Gemini API returned an empty response.", out)
