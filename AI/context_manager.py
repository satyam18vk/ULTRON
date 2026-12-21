"""Conversation context window management for ULTRON."""

from collections import deque
from threading import RLock

from COMMON.data_models import Message
from AI.token_manager import TokenManager


class ContextManager:
    """Maintains bounded conversation history for individual sessions."""

    def __init__(self, max_messages=20, token_manager=None):
        if max_messages <= 0:
            raise ValueError("max_messages must be positive.")

        self.max_messages = int(max_messages)
        self.token_manager = token_manager or TokenManager()
        self._sessions = {}
        self._lock = RLock()

    def _get_session(self, session_id):
        if not isinstance(session_id, str) or not session_id.strip():
            raise ValueError("A valid session_id is required.")

        if session_id not in self._sessions:
            self._sessions[session_id] = deque(
                maxlen=self.max_messages
            )
        return self._sessions[session_id]

    def add_message(self, session_id, role, content, metadata=None):
        if role not in ("system", "user", "assistant", "tool"):
            raise ValueError("Unsupported message role.")
        if not isinstance(content, str):
            raise TypeError("Message content must be a string.")

        message = Message(
            role=role,
            content=content,
            metadata=dict(metadata or {}),
        )

        with self._lock:
            self._get_session(session_id).append(message)

        return message

    def get_messages(self, session_id):
        with self._lock:
            return list(self._get_session(session_id))

    def get_prompt_messages(self, session_id, token_budget=None):
        messages = self.get_messages(session_id)

        if token_budget is None:
            return messages

        if token_budget <= 0:
            return []

        selected = []
        used = 0

        for message in reversed(messages):
            cost = self.token_manager.estimate_messages([message])
            if used + cost > token_budget:
                if not selected:
                    content = self.token_manager.truncate_to_budget(
                        message.content,
                        token_budget,
                    )
                    if content:
                        selected.append(
                            Message(
                                role=message.role,
                                content=content,
                                timestamp=message.timestamp,
                                metadata=message.metadata,
                            )
                        )
                break

            selected.append(message)
            used += cost

        selected.reverse()
        return selected

    def clear_session(self, session_id):
        with self._lock:
            existed = session_id in self._sessions
            self._sessions.pop(session_id, None)
            return existed

    def delete_all_sessions(self):
        with self._lock:
            count = len(self._sessions)
            self._sessions.clear()
            return count

    def get_session_count(self):
        with self._lock:
            return len(self._sessions)
