import io
import json
import urllib.error
from types import SimpleNamespace
from unittest import mock

import pytest

from friday.agent import Agent
from friday.backends import BackendError, ClaudeBackend, OllamaBackend


class FakeBackend:
    def __init__(self, fail=False):
        self.fail = fail
        self.seen = []

    def complete(self, history):
        self.seen.append([m["content"] for m in history])
        if self.fail:
            raise RuntimeError("boom")
        return "hej"


def test_reply_and_history():
    b = FakeBackend()
    a = Agent(b)
    assert a.ask("hi") == "hej"
    a.ask("igen")
    assert b.seen[1] == ["hi", "hej", "igen"]


def test_error_does_not_poison_history():
    a = Agent(FakeBackend(fail=True))
    with pytest.raises(RuntimeError):
        a.ask("hi")
    assert a.history == []


def test_ollama_parses_reply_and_sends_system_prompt():
    resp = io.BytesIO(json.dumps({"message": {"content": "hej fra ollama"}}).encode())
    with mock.patch("urllib.request.urlopen", return_value=mock.MagicMock(__enter__=lambda s: resp)) as u:
        assert OllamaBackend().complete([{"role": "user", "content": "hi"}]) == "hej fra ollama"
    sent = json.loads(u.call_args[0][0].data)
    assert sent["messages"][0]["role"] == "system" and sent["stream"] is False
    assert sent["keep_alive"] == "30m" and sent["options"]["num_predict"] > 0


def test_ollama_down_gives_readable_error():
    with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("refused")):
        with pytest.raises(BackendError, match="Ollama"):
            OllamaBackend().complete([])


def test_claude_joins_text_blocks():
    client = SimpleNamespace(messages=SimpleNamespace(
        create=lambda **kw: SimpleNamespace(content=[SimpleNamespace(type="text", text="hej")])
    ))
    assert ClaudeBackend(client).complete([{"role": "user", "content": "hi"}]) == "hej"
