import json
import urllib.error
import urllib.request

import anthropic

from . import config


class BackendError(Exception):
    """Readable error from any model backend."""


class OllamaBackend:
    def warm_up(self):
        """Load the model into memory now so the first real question is fast."""
        with self._open({"model": config.OLLAMA_MODEL, "keep_alive": config.OLLAMA_KEEP_ALIVE}):
            pass

    def stream(self, history):
        """Yield the reply as text chunks."""
        payload = {
            "model": config.OLLAMA_MODEL,
            "stream": True,
            "keep_alive": config.OLLAMA_KEEP_ALIVE,
            "options": {"num_predict": config.MAX_TOKENS},
            "messages": [{"role": "system", "content": config.SYSTEM_PROMPT}, *history],
        }
        with self._open(payload) as r:
            for line in r:
                if line.strip():
                    yield json.loads(line).get("message", {}).get("content", "")

    def _open(self, payload):
        req = urllib.request.Request(
            config.OLLAMA_URL + "/api/chat",
            json.dumps(payload).encode(),
            {"Content-Type": "application/json"},
        )
        try:
            return urllib.request.urlopen(req, timeout=120)
        except urllib.error.HTTPError as e:
            raise BackendError(
                f"Ollama svarede {e.code}. Er modellen hentet? Kør: ollama pull {config.OLLAMA_MODEL}"
            ) from e
        except (urllib.error.URLError, TimeoutError) as e:
            raise BackendError(
                f"Kan ikke nå Ollama på {config.OLLAMA_URL}. Er Ollama installeret og startet?"
            ) from e


class ClaudeBackend:
    def __init__(self, client=None):
        # Client() reads ANTHROPIC_API_KEY from the environment and raises if missing.
        self.client = client or anthropic.Anthropic()

    def stream(self, history):
        try:
            with self.client.messages.stream(
                model=config.CLAUDE_MODEL,
                max_tokens=config.MAX_TOKENS,
                system=config.SYSTEM_PROMPT,
                messages=history,
            ) as s:
                yield from s.text_stream
        except anthropic.APIError as e:
            raise BackendError(str(e)) from e


def make_backend():
    if config.BACKEND == "claude":
        return ClaudeBackend()
    if config.BACKEND == "ollama":
        return OllamaBackend()
    raise BackendError(f"Ukendt FRIDAY_BACKEND: {config.BACKEND!r} (brug 'ollama' eller 'claude')")
