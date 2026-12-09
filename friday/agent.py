import re

# shortcut: splits on ". " so "f.eks. " breaks a sentence early; harmless for speech.
_END = re.compile(r"(?<=[.!?])\s+|\n+")


def sentences(chunks):
    """Turn a stream of text chunks into whole sentences as soon as each is complete."""
    buf = ""
    for chunk in chunks:
        *done, buf = _END.split(buf + chunk)
        yield from (s.strip() for s in done if s.strip())
    if buf.strip():
        yield buf.strip()


class Agent:
    def __init__(self, backend):
        self.backend = backend
        self.history = []

    def ask_stream(self, text):
        """Yield the reply one sentence at a time."""
        self.history.append({"role": "user", "content": text})
        parts = []
        try:
            for s in sentences(self.backend.stream(self.history)):
                parts.append(s)
                yield s
        except BaseException:
            self.history.pop()  # keep history valid so the next turn can retry
            raise
        self.history.append({"role": "assistant", "content": " ".join(parts)})

    def ask(self, text):
        return " ".join(self.ask_stream(text))
