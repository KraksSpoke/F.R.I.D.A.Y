import json
import urllib.error
from types import SimpleNamespace
from unittest import mock

import pytest

from friday.agent import Agent, sentences
from friday.backends import BackendError, ClaudeBackend, OllamaBackend


class FakeBackend:
    def __init__(self, fail=False):
        self.fail = fail
        self.seen = []

    def stream(self, history):
        self.seen.append([m["content"] for m in history])
        yield "hej"
        if self.fail:
            raise RuntimeError("boom")
        yield ". Hvordan går det?"


def test_sentences_split_across_chunks():
    assert list(sentences(["Hej", " der. Hvor", "dan går det? Fint"])) == ["Hej der.", "Hvordan går det?", "Fint"]


def test_reply_and_history():
    b = FakeBackend()
    a = Agent(b)
    assert a.ask("hi") == "hej. Hvordan går det?"
    a.ask("igen")
    assert b.seen[1] == ["hi", "hej. Hvordan går det?", "igen"]


def test_error_does_not_poison_history():
    a = Agent(FakeBackend(fail=True))
    with pytest.raises(RuntimeError):
        a.ask("hi")
    assert a.history == []


def _ndjson(*chunks):
    return [json.dumps({"message": {"content": c}}).encode() + b"\n" for c in chunks]


def test_ollama_streams_chunks_and_sends_options():
    resp = mock.MagicMock()
    resp.__enter__.return_value = _ndjson("Hej ", "verden")
    with mock.patch("urllib.request.urlopen", return_value=resp) as u:
        assert list(OllamaBackend().stream([{"role": "user", "content": "hi"}])) == ["Hej ", "verden"]
    sent = json.loads(u.call_args[0][0].data)
    assert sent["messages"][0]["role"] == "system" and sent["stream"] is True
    assert sent["keep_alive"] == "30m" and sent["options"]["num_predict"] > 0


def test_ollama_down_gives_readable_error():
    with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("refused")):
        with pytest.raises(BackendError, match="Ollama"):
            list(OllamaBackend().stream([]))


def test_claude_streams_text():
    stream = mock.MagicMock()
    stream.__enter__.return_value = SimpleNamespace(text_stream=iter(["hej", " du"]))
    client = SimpleNamespace(messages=SimpleNamespace(stream=lambda **kw: stream))
    assert list(ClaudeBackend(client).stream([{"role": "user", "content": "hi"}])) == ["hej", " du"]
