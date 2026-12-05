"""Gemini implementation of `LLMClient`, on the official google-genai SDK (ADR 0002)."""

import base64
import re
import time
import uuid
from collections.abc import Sequence

from google import genai
from google.genai import errors, types

from reste_a_charge.llm.base import (
    ContentBlock,
    LLMResponse,
    Message,
    TextBlock,
    ToolSpec,
    ToolUseBlock,
    Usage,
)


class GeminiClient:
    """Translates our provider-agnostic types to Gemini `generate_content` and back.

    We run our own tool loop (ADR 0001), so the SDK's automatic function calling is disabled.
    """

    def __init__(self, model: str, client: genai.Client | None = None) -> None:
        self._model = model
        # Credentials come from the environment (GEMINI_API_KEY); never hardcoded.
        self._client = client or genai.Client()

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
        tool_names = {
            b.id: b.name for m in messages for b in m.content if isinstance(b, ToolUseBlock)
        }
        config = types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=max_tokens,
            tools=[types.Tool(function_declarations=[_declaration(t) for t in tools])]
            if tools
            else None,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        contents = [_to_content(m, tool_names) for m in messages]
        response = self._generate_with_retry(contents, config)
        candidate = response.candidates[0] if response.candidates else None
        parts = candidate.content.parts if candidate and candidate.content else None
        content: list[ContentBlock] = []
        for part in parts or []:
            if part.function_call is not None:
                call = part.function_call
                name = call.name or "unknown_tool"
                content.append(
                    ToolUseBlock(
                        id=call.id or f"{name}-{uuid.uuid4().hex[:8]}",
                        name=name,
                        input=dict(call.args or {}),
                        signature=base64.b64encode(part.thought_signature).decode()
                        if part.thought_signature
                        else None,
                    )
                )
            elif part.text and not part.thought:
                content.append(TextBlock(text=part.text))
        usage = response.usage_metadata
        finish = candidate.finish_reason if candidate else None
        return LLMResponse(
            model=self._model,
            content=content,
            stop_reason=str(finish.value) if finish is not None else None,
            usage=Usage(
                input_tokens=(usage.prompt_token_count or 0) if usage else 0,
                output_tokens=(
                    (usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0)
                )
                if usage
                else 0,
                cache_read_input_tokens=(usage.cached_content_token_count or 0) if usage else 0,
            ),
        )

    def _generate_with_retry(
        self, contents: list[types.Content], config: types.GenerateContentConfig
    ) -> types.GenerateContentResponse:
        """Free-tier quotas are per minute: on 429, wait the delay the API asks for, then retry."""
        for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
            try:
                return self._client.models.generate_content(
                    model=self._model, contents=contents, config=config
                )
            except errors.ClientError as exc:
                daily = "per day" in str(exc)  # waiting a minute will not help
                if exc.code != 429 or daily or attempt == MAX_RATE_LIMIT_RETRIES:
                    raise
                time.sleep(_retry_delay(str(exc)))
        raise AssertionError("unreachable")


MAX_RATE_LIMIT_RETRIES = 6


def _retry_delay(message: str) -> float:
    """Seconds to wait, from 'Please retry in 10.14s' in the error; 20 s if absent."""
    match = re.search(r"retry in ([0-9.]+)s", message)
    return float(match.group(1)) + 1.0 if match else 20.0


def _declaration(tool: ToolSpec) -> types.FunctionDeclaration:
    return types.FunctionDeclaration(
        name=tool.name, description=tool.description, parameters_json_schema=tool.input_schema
    )


def _to_part(block: ContentBlock, tool_names: dict[str, str]) -> types.Part:
    if isinstance(block, TextBlock):
        return types.Part.from_text(text=block.text)
    if isinstance(block, ToolUseBlock):
        return types.Part(
            function_call=types.FunctionCall(name=block.name, args=block.input),
            thought_signature=base64.b64decode(block.signature) if block.signature else None,
        )
    key = "error" if block.is_error else "result"
    return types.Part.from_function_response(
        name=tool_names.get(block.tool_use_id, "unknown_tool"), response={key: block.content}
    )


def _to_content(message: Message, tool_names: dict[str, str]) -> types.Content:
    role = "user" if message.role == "user" else "model"
    return types.Content(role=role, parts=[_to_part(b, tool_names) for b in message.content])
