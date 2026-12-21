"""Publishes avatar state for a future hologram/display renderer."""
class AvatarController:
    def __init__(self): self.state={"expression":"neutral","status":"idle"}
    def update(self,**changes): self.state.update(changes); return dict(self.state)
