"""Settings read from the environment (.env in local dev). No secrets in code."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    agent_model: str
    simulator_model: str
    judge_model: str
    traces_dir: Path


def load_settings() -> Settings:
    """Load settings from environment variables, reading .env if present."""
    load_dotenv()
    return Settings(
        llm_provider=os.getenv("LLM_PROVIDER", "gemini"),
        agent_model=os.getenv("AGENT_MODEL", "gemini-3.5-flash-lite"),
        simulator_model=os.getenv("SIMULATOR_MODEL", "claude-haiku-5-5"),
        judge_model=os.getenv("JUDGE_MODEL", "claude-opus-5-5"),
        traces_dir=Path(os.getenv("TRACES_DIR", "traces")),
    )
