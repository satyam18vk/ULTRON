"""Thin chat interface over a conversation engine."""
class ChatController:
    def __init__(self,engine): self.engine=engine
    def send(self,text,session_id=None): return self.engine.send_message(str(text),session_id=session_id)
