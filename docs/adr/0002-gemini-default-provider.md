# ADR 0002 — Gemini as the default LLM provider during development

- Status: Accepted
- Date: 2026-12-05
- Deciders: Diana

## Context

The project needs real LLM calls from Phase 3 (agent), Phase 4 (extraction) and Phase 5
(simulator, judge). Anthropic's API is pay-as-you-go only; the owner is a student on a tight
budget. The Gemini Developer API has a free tier (rate-limited; prompts may be used to improve
Google's products). Non-negotiable 7 already requires a provider-agnostic `llm/` layer.

## Options

### A — Claude only
Pros: one provider, the stack described in CLAUDE.md. Cons: paid from the first call.

### B — Gemini by default, Claude kept behind the same interface
Pros: free development and demos; proves the provider-agnostic design with two real adapters.
Cons: free-tier rate limits slow down large eval runs; data may be used by Google (acceptable:
all data is synthetic, non-negotiable 4); a second SDK dependency (`google-genai`).

## Decision

B. `LLM_PROVIDER=gemini` by default; `LLM_PROVIDER=anthropic` switches back with no code change.

## Consequences

- `llm/gemini.py` + `llm/factory.py`; tool-call ids are generated when Gemini gives none;
  Gemini thought signatures are kept in `ToolUseBlock.signature` and sent back unchanged.
- Costs in traces are `null` for Gemini until its prices are added to `pricing.py`.
- Revisit for the full eval bench (Phase 5) if rate limits make pass^4 runs impractical.

## Update 2026-12-06 — model choice from the first real runs

- `gemini-2.5-flash` returns 404 for new users. Models listed for the key include
  gemini-3.5-flash, gemini-3.5-flash-lite and gemini-3.8-flash.
- Free tier on gemini-3.8-flash: 5 requests/minute and **20 requests/day** — exhausted by one
  scenario run. Default switched to **gemini-3.5-flash-lite** (separate quota; 10/10 scenarios).
- The client waits and retries on per-minute 429s, and fails fast on per-day quotas.
- Consequence for Phase 5: pass^4 on 100 tasks (~1,500 calls) does not fit the free tier in one
  day. Options: a paid tier, spreading runs over days, or a smaller bench. To decide then.
