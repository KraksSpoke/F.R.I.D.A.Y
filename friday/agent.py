class Agent:
    def __init__(self, backend):
        self.backend = backend
        self.history = []

    def ask(self, text):
        self.history.append({"role": "user", "content": text})
        try:
            reply = self.backend.complete(self.history)
        except Exception:
            self.history.pop()  # keep history valid so the next turn can retry
            raise
        self.history.append({"role": "assistant", "content": reply})
        return reply
