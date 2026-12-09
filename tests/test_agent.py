from types import SimpleNamespace

import pytest

from friday.agent import Agent


class FakeClient:
    def __init__(self, fail=False):
        self.fail = fail
        self.messages = self
        self.seen = []

    def create(self, **kw):
        self.seen.append([m["content"] for m in kw["messages"]])
        if self.fail:
            raise RuntimeError("boom")
        return SimpleNamespace(content=[SimpleNamespace(type="text", text="hej")])


def test_reply_and_history():
    c = FakeClient()
    a = Agent(c)
    assert a.ask("hi") == "hej"
    a.ask("igen")
    assert c.seen[1] == ["hi", "hej", "igen"]


def test_error_does_not_poison_history():
    a = Agent(FakeClient(fail=True))
    with pytest.raises(RuntimeError):
        a.ask("hi")
    assert a.history == []
