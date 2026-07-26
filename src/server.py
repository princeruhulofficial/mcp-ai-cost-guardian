"""
MCP AI Cost Guardian Server
Gives agents real-time cost awareness and budget enforcement.
"""

from __future__ import annotations

import json
from typing import Dict, Optional
from dataclasses import dataclass, field

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

from .pricing import (
    estimate_tokens_from_text,
    calculate_cost,
    get_price,
    PRICING,
)

# In-memory session store (for single-process / demo use)
# In production you would swap this for Redis / SQLite / etc.
@dataclass
class Session:
    budget_usd: float = 10.0
    spent_usd: float = 0.0
    logs: list = field(default_factory=list)


SESSIONS: Dict[str, Session] = {}

mcp = FastMCP(
    "AI Cost Guardian",
    description="Track token costs, enforce budgets, and suggest cheaper models for AI agents.",
)


def _get_or_create(session_id: str) -> Session:
    if session_id not in SESSIONS:
        SESSIONS[session_id] = Session()
    return SESSIONS[session_id]


@mcp.tool()
def estimate_tokens(text: str, model: str = "gpt-4o") -> str:
    """
    Estimate how many tokens a piece of text will consume for a given model.
    Uses a simple character-based heuristic (good enough for budgeting).
    """
    tokens = estimate_tokens_from_text(text)
    return json.dumps({
        "estimated_tokens": tokens,
        "model": model,
        "note": "Rough estimate only. Real tokenizers may differ by 10-20%.",
    })


@mcp.tool()
def estimate_cost(
    input_tokens: int,
    output_tokens: int,
    model: str = "gpt-4o",
) -> str:
    """
    Calculate the USD cost for a given number of input and output tokens
    on a specific model. Uses hard-coded 2026 pricing tables.
    """
    cost = calculate_cost(input_tokens, output_tokens, model)
    inp_price, out_price = get_price(model)
    return json.dumps({
        "estimated_cost_usd": round(cost, 6),
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "price_per_1m_input": inp_price,
        "price_per_1m_output": out_price,
    })


@mcp.tool()
def log_usage(
    session_id: str,
    input_tokens: int,
    output_tokens: int,
    model: str,
    note: str = "",
) -> str:
    """
    Record actual usage for a session so the budget can be tracked.
    Call this after every LLM or tool call that costs money.
    """
    session = _get_or_create(session_id)
    cost = calculate_cost(input_tokens, output_tokens, model)
    session.spent_usd += cost
    entry = {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "model": model,
        "cost_usd": round(cost, 6),
        "note": note,
    }
    session.logs.append(entry)
    return json.dumps({
        "logged": True,
        "this_call_cost_usd": round(cost, 6),
        "session_total_spent_usd": round(session.spent_usd, 6),
        "remaining_budget_usd": round(session.budget_usd - session.spent_usd, 6),
    })


@mcp.tool()
def get_spend(session_id: str) -> str:
    """
    Get current spend and remaining budget for a session.
    """
    session = _get_or_create(session_id)
    return json.dumps({
        "session_id": session_id,
        "spent_usd": round(session.spent_usd, 6),
        "budget_usd": session.budget_usd,
        "remaining_usd": round(session.budget_usd - session.spent_usd, 6),
        "calls_logged": len(session.logs),
    })


@mcp.tool()
def set_budget(session_id: str, max_usd: float) -> str:
    """
    Set or update the maximum allowed spend (in USD) for a session.
    """
    session = _get_or_create(session_id)
    session.budget_usd = max(0.0, float(max_usd))
    return json.dumps({
        "session_id": session_id,
        "new_budget_usd": session.budget_usd,
        "already_spent_usd": round(session.spent_usd, 6),
        "remaining_usd": round(session.budget_usd - session.spent_usd, 6),
    })


@mcp.tool()
def check_budget(
    session_id: str,
    estimated_cost_usd: float,
) -> str:
    """
    Ask whether a planned call that will cost `estimated_cost_usd`
    is still allowed under the current budget.
    Agents should call this BEFORE making expensive LLM calls.
    """
    session = _get_or_create(session_id)
    remaining = session.budget_usd - session.spent_usd
    allowed = estimated_cost_usd <= remaining
    return json.dumps({
        "allowed": allowed,
        "estimated_cost_usd": estimated_cost_usd,
        "remaining_budget_usd": round(remaining, 6),
        "reason": "within budget" if allowed else "would exceed budget",
    })


@mcp.tool()
def suggest_cheaper_model(task_type: str = "general") -> str:
    """
    Suggest cheaper models that can still handle the given task type.
    task_type examples: "general", "coding", "reasoning", "fast_chat", "cheap_bulk"
    """
    suggestions = {
        "general": [
            {"model": "gpt-4.1-mini", "why": "Good quality, much cheaper than flagship"},
            {"model": "claude-haiku-3.5", "why": "Fast + cheap Anthropic option"},
            {"model": "gemini-2.5-flash", "why": "Excellent price/performance"},
        ],
        "coding": [
            {"model": "deepseek-v3", "why": "Very strong coding, extremely cheap"},
            {"model": "gpt-4.1-mini", "why": "Solid coding at low cost"},
            {"model": "grok-4-fast", "why": "Fast and cheap xAI option"},
        ],
        "reasoning": [
            {"model": "o3-mini", "why": "Strong reasoning, cheaper than full o3"},
            {"model": "deepseek-v3", "why": "Surprisingly capable reasoning at low price"},
            {"model": "gemini-3.1-pro", "why": "Good reasoning, mid-tier price"},
        ],
        "fast_chat": [
            {"model": "gpt-4.1-nano", "why": "Cheapest OpenAI, still useful"},
            {"model": "gemini-2.0-flash", "why": "Extremely fast and cheap"},
            {"model": "claude-haiku-3.5", "why": "Fast Anthropic"},
        ],
        "cheap_bulk": [
            {"model": "deepseek-chat", "why": "Lowest cost for high volume"},
            {"model": "gpt-4.1-nano", "why": "OpenAI cheapest tier"},
            {"model": "gemini-2.0-flash", "why": "Google cheapest usable"},
        ],
    }
    key = task_type.lower().strip()
    opts = suggestions.get(key, suggestions["general"])
    return json.dumps({
        "task_type": task_type,
        "suggestions": opts,
        "note": "Always test quality for your specific use case.",
    })


@mcp.tool()
def list_known_models() -> str:
    """
    Return the list of models that have pricing data in this server.
    """
    return json.dumps({
        "models": list(PRICING.keys()),
        "count": len(PRICING),
    })


def main():
    mcp.run()


if __name__ == "__main__":
    main()
