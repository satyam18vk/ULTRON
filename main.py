"""ULTRON command-line entry point.

The foundation starts without external services. Actual conversation requires an
online provider key or a compatible local model configured separately.
"""
from __future__ import annotations
import sys
from INTEGRATION.system_manager import SystemManager
from AI.conversation_engine import ConversationEngine

def main() -> int:
    system = SystemManager()
    engine = ConversationEngine()
    session_id = engine.create_session_id()
    print("ULTRON foundation started. Type 'exit' to close.")
    print("AI provider status:", engine.router.get_status())
    try:
        while True:
            try: user_text = input("You: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\\nULTRON: Shutting down."); break
            if not user_text: continue
            if user_text.lower() in {"exit","quit","बंद"}: break
            try:
                result = engine.send_message(user_text, session_id=session_id)
                text = (getattr(result, "text", None) or "").strip()
                err = getattr(result, "error", None)
                if text:
                    print("ULTRON:", text)
                elif err:
                    print("ULTRON Error:", err)
                else:
                    print("ULTRON: No response was generated.")
            except Exception as exc:
                print("ULTRON: The project foundation is running, but no usable AI provider is configured.")
                print("Details:", type(exc).__name__)
    finally:
        system.shutdown()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
