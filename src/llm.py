# Shared Claude client for every LLM step in the pipeline.
# Each step calls call_tool(), which forces Claude to answer through a tool with a
# JSON schema. The reply comes back as a parsed dict that matches the schema, so
# there is no stripping of code fences and no json.loads on free text.

import os
from typing import Any, Dict, Optional

import anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("SOCIALSIGNALS_MODEL", "claude-sonnet-5-5")

_client = None


class LLMError(RuntimeError):
    """Claude did not return the structured output we asked for."""


def get_client():
    global _client
    if _client is None:
        # max_retries covers rate limits and transient 5xx errors with backoff
        _client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"), max_retries=3)
    return _client


def call_tool(
    prompt: str,
    tool_name: str,
    description: str,
    schema: Dict[str, Any],
    max_tokens: int = 1024,
    client: Optional[Any] = None,
) -> Dict[str, Any]:
    client = client or get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        tools=[{"name": tool_name, "description": description, "input_schema": schema}],
        tool_choice={"type": "tool", "name": tool_name},
        messages=[{"role": "user", "content": prompt}],
    )

    if getattr(response, "stop_reason", None) == "max_tokens":
        raise LLMError(f"{tool_name}: response hit max_tokens ({max_tokens}) and was cut off")

    for block in response.content:
        if getattr(block, "type", None) == "tool_use" and block.name == tool_name:
            return block.input

    raise LLMError(f"{tool_name}: no tool_use block in response")
