"""HTTP API: start a conversation on a quote, send messages, read the trace.

    POST /conversations                  {"quote": {...}} or {"golden_case": "D08"}
    POST /conversations/<id>/messages    {"text": "..."}
    GET  /traces/<id>
Conversations live in memory (enough for the demo; PostgreSQL later).
"""

import json
import uuid
from collections.abc import Callable
from pathlib import Path

from flask import Flask, Response, jsonify, request
from pydantic import ValidationError

from reste_a_charge.agent.loop import Conversation, run_turn
from reste_a_charge.agent.session import golden_quote, new_conversation
from reste_a_charge.config import load_settings
from reste_a_charge.domain import Quote
from reste_a_charge.llm import LLMClient
from reste_a_charge.llm.factory import make_llm
from reste_a_charge.llm.tracing import TracedLLM

LLMFactory = Callable[[], LLMClient]


def create_app(llm_factory: LLMFactory | None = None, traces_dir: Path | None = None) -> Flask:
    settings = load_settings()
    traces = traces_dir or settings.traces_dir
    factory = llm_factory or (lambda: make_llm(settings.llm_provider, settings.agent_model))
    app = Flask(__name__)
    conversations: dict[str, tuple[Conversation, TracedLLM]] = {}

    @app.post("/conversations")
    def start() -> tuple[Response, int]:
        body = request.get_json(silent=True) or {}
        try:
            quote = (
                golden_quote(str(body["golden_case"]))
                if "golden_case" in body
                else Quote.model_validate(body.get("quote"))
            )
        except (KeyError, ValidationError) as exc:
            return jsonify({"error": "invalid_quote", "message": str(exc)}), 400
        conversation_id = uuid.uuid4().hex[:12]
        llm = TracedLLM(factory(), traces / f"{conversation_id}.jsonl", conversation_id)
        conversations[conversation_id] = (new_conversation(quote), llm)
        return jsonify({"conversation_id": conversation_id, "quote_id": quote.id}), 201

    @app.post("/conversations/<conversation_id>/messages")
    def message(conversation_id: str) -> tuple[Response, int]:
        if conversation_id not in conversations:
            return jsonify({"error": "not_found"}), 404
        text = str((request.get_json(silent=True) or {}).get("text", "")).strip()
        if not text:
            return jsonify({"error": "empty_message"}), 400
        conversation, llm = conversations[conversation_id]
        turn = run_turn(llm, conversation, text)
        return jsonify(
            {
                "answer": turn.answer,
                "handed_off": turn.handed_off,
                "handoff_reason": turn.handoff_reason,
                "tool_calls": [c.name for c in turn.tool_calls],
            }
        ), 200

    @app.get("/traces/<conversation_id>")
    def trace(conversation_id: str) -> tuple[Response, int]:
        if conversation_id not in conversations:
            return jsonify({"error": "not_found"}), 404
        path = conversations[conversation_id][1].trace_file
        records = (
            [json.loads(line) for line in path.read_text("utf-8").splitlines()]
            if path.exists()
            else []
        )
        return jsonify({"conversation_id": conversation_id, "calls": records}), 200

    return app


def main() -> None:
    create_app().run(port=5000)


if __name__ == "__main__":
    main()
