import pytest

from conftest import FakeClaude, text_reply, tool_reply
from llm import LLMError, call_tool

SCHEMA = {"type": "object", "properties": {"x": {"type": "integer"}}, "required": ["x"]}


def test_returns_tool_input_and_forces_the_tool():
    fake = FakeClaude(tool_reply("t", {"x": 1}))
    assert call_tool("p", "t", "d", SCHEMA, client=fake) == {"x": 1}
    assert fake.requests[0]["tool_choice"] == {"type": "tool", "name": "t"}


def test_raises_when_no_tool_call():
    with pytest.raises(LLMError):
        call_tool("p", "t", "d", SCHEMA, client=FakeClaude(text_reply("{}")))


def test_raises_when_truncated():
    with pytest.raises(LLMError, match="max_tokens"):
        call_tool("p", "t", "d", SCHEMA, client=FakeClaude(tool_reply("t", {}, stop_reason="max_tokens")))
