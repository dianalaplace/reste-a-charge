"""Build the configured `LLMClient`. The only place that knows which providers exist."""

from reste_a_charge.llm.base import LLMClient


def make_llm(provider: str, model: str) -> LLMClient:
    """`provider` is LLM_PROVIDER from the environment: 'gemini' or 'anthropic'."""
    if provider == "gemini":
        from reste_a_charge.llm.gemini import GeminiClient

        return GeminiClient(model)
    if provider == "anthropic":
        from reste_a_charge.llm.claude import ClaudeClient

        return ClaudeClient(model)
    raise ValueError(f"Unknown LLM_PROVIDER: {provider!r} (expected 'gemini' or 'anthropic')")
