import anthropic

from . import config


class Agent:
    def __init__(self, client=None):
        # Client() reads ANTHROPIC_API_KEY from the environment and raises if missing.
        self.client = client or anthropic.Anthropic()
        self.history = []

    def ask(self, text):
        self.history.append({"role": "user", "content": text})
        try:
            msg = self.client.messages.create(
                model=config.MODEL,
                max_tokens=config.MAX_TOKENS,
                system=config.SYSTEM_PROMPT,
                messages=self.history,
            )
        except Exception:
            self.history.pop()  # keep history valid so the next turn can retry
            raise
        reply = "".join(b.text for b in msg.content if b.type == "text")
        self.history.append({"role": "assistant", "content": reply})
        return reply
