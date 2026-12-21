"""Maps explicit text commands to registered callbacks; never executes arbitrary code."""
class VoiceCommandProcessor:
    def __init__(self): self._commands={}
    def register(self,phrase,callback):
        if not callable(callback): raise TypeError("callback must be callable")
        self._commands[str(phrase).strip().lower()]=callback
    def process(self,text):
        key=str(text).strip().lower()
        callback=self._commands.get(key)
        return callback() if callback else None
