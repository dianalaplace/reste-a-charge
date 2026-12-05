"""Claude implementation of `LLMClient`, on the official Anthropic SDK."""

from collections.abc import Sequence

import anthropic
from anthropic.types import (
    AssistantMessageParam,
    MessageParam,
    TextBlockParam,
    ToolParam,
    ToolResultBlockParam,
    ToolUseBlockParam,
    UserMessageParam,
)

from reste_a_charge.llm.base import (
    ContentBlock,
    LLMResponse,
    Message,
    TextBlock,
    ToolSpec,
    ToolUseBlock,
    Usage,
)

BlockParam = TextBlockParam | ToolUseBlockParam | ToolResultBlockParam


class ClaudeClient:
    """Translates our provider-agnostic types to the Anthropic Messages API and back."""

    def __init__(self, model: str, client: anthropic.Anthropic | None = None) -> None:
        self._model = model
        # Credentials come from the environment (ANTHROPIC_API_KEY); never hardcoded.
        self._client = client or anthropic.Anthropic()

    @property
    def model(self) -> str:
        return self._model

    def complete(
        self,
        *,
        system: str,
        messages: Sequence[Message],
        tools: Sequence[ToolSpec] = (),
        max_tokens: int = 16000,
    ) -> LLMResponse:
        # TODO(phase-3): preserve thinking blocks across tool-use turns.
        response = self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            system=system,
            messages=[_to_message_param(m) for m in messages],
            tools=[_to_tool_param(t) for t in tools],
        )
        content: list[ContentBlock] = []
        for block in response.content:
            if block.type == "text":
                content.append(TextBlock(text=block.text))
            elif block.type == "tool_use":
                content.append(ToolUseBlock(id=block.id, name=block.name, input=dict(block.input)))
        usage = response.usage
        return LLMResponse(
            model=response.model,
            content=content,
            stop_reason=response.stop_reason,
            usage=Usage(
                input_tokens=usage.input_tokens,
                output_tokens=usage.output_tokens,
                cache_read_input_tokens=usage.cache_read_input_tokens or 0,
                cache_creation_input_tokens=usage.cache_creation_input_tokens or 0,
            ),
        )


def _to_block_param(block: ContentBlock) -> BlockParam:
    if isinstance(block, TextBlock):
        return {"type": "text", "text": block.text}
    if isinstance(block, ToolUseBlock):
        return {"type": "tool_use", "id": block.id, "name": block.name, "input": block.input}
    return {
        "type": "tool_result",
        "tool_use_id": block.tool_use_id,
        "content": block.content,
        "is_error": block.is_error,
    }


def _to_message_param(message: Message) -> MessageParam:
    blocks = [_to_block_param(b) for b in message.content]
    if message.role == "user":
        return UserMessageParam(role="user", content=blocks)
    return AssistantMessageParam(role="assistant", content=blocks)


def _to_tool_param(tool: ToolSpec) -> ToolParam:
    return {
        "name": tool.name,
        "description": tool.description,
        "input_schema": tool.input_schema,
    }
