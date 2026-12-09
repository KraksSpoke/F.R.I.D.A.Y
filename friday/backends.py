import json
import urllib.error
import urllib.request

import anthropic

from . import config


class BackendError(Exception):
    """Readable error from any model backend."""


class OllamaBackend:
    def complete(self, history):
        body = json.dumps({
            "model": config.OLLAMA_MODEL,
            "stream": False,
            "messages": [{"role": "system", "content": config.SYSTEM_PROMPT}, *history],
        }).encode()
        req = urllib.request.Request(
            config.OLLAMA_URL + "/api/chat", body, {"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)["message"]["content"]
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

    def complete(self, history):
        try:
            msg = self.client.messages.create(
                model=config.CLAUDE_MODEL,
                max_tokens=config.MAX_TOKENS,
                system=config.SYSTEM_PROMPT,
                messages=history,
            )
        except anthropic.APIError as e:
            raise BackendError(str(e)) from e
        return "".join(b.text for b in msg.content if b.type == "text")


def make_backend():
    if config.BACKEND == "claude":
        return ClaudeBackend()
    if config.BACKEND == "ollama":
        return OllamaBackend()
    raise BackendError(f"Ukendt FRIDAY_BACKEND: {config.BACKEND!r} (brug 'ollama' eller 'claude')")
