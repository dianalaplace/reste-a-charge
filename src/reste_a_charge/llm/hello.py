"""One real call to the configured model, traced. Run: uv run python -m reste_a_charge.llm.hello"""

import os
import sys
from datetime import UTC, datetime

from reste_a_charge.config import load_settings
from reste_a_charge.llm.base import Message
from reste_a_charge.llm.claude import ClaudeClient
from reste_a_charge.llm.tracing import TracedLLM


def main() -> None:
    settings = load_settings()
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set: copy .env.example to .env and add your key.")
    trace_file = settings.traces_dir / f"hello-{datetime.now(UTC):%Y%m%dT%H%M%S}.jsonl"
    llm = TracedLLM(ClaudeClient(settings.agent_model), trace_file, conversation_id="hello")
    response = llm.complete(
        system="You are a concise assistant.",
        messages=[Message.user("Say hello in French, in one short sentence.")],
        max_tokens=1024,
    )
    print(response.text)
    print(
        f"model={response.model} tokens={response.usage.input_tokens}+"
        f"{response.usage.output_tokens} trace={trace_file}"
    )


if __name__ == "__main__":
    main()
