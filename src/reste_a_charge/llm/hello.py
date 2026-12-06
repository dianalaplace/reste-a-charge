"""One real call to the configured model, traced. Run: uv run python -m reste_a_charge.llm.hello"""

import os
import sys
from datetime import UTC, datetime

from reste_a_charge.config import load_settings
from reste_a_charge.llm.base import Message
from reste_a_charge.llm.factory import make_llm
from reste_a_charge.llm.tracing import TracedLLM


def main() -> None:
    settings = load_settings()
    key = "GEMINI_API_KEY" if settings.llm_provider == "gemini" else "ANTHROPIC_API_KEY"
    if not os.getenv(key):
        sys.exit(f"{key} is not set: copy .env.example to .env and add your key.")
    trace_file = settings.traces_dir / f"hello-{datetime.now(UTC):%Y%m%dT%H%M%S}.jsonl"
    llm = TracedLLM(
        make_llm(settings.llm_provider, settings.agent_model), trace_file, conversation_id="hello"
    )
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
