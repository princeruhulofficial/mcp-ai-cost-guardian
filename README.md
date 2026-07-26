# MCP AI Cost Guardian

**Stop surprise AI bills. Keep your agents under budget.**

A Model Context Protocol (MCP) server that gives AI agents real-time awareness of token costs, budgets, and cheaper alternatives.

Built as a daily AI project for Prince Ruhul / Prevalid on 2026-07-26.

## Why this exists

Entrepreneurs and indie hackers love AI agents.  
But agents can burn $50–$200 overnight without asking.  
This MCP server makes every agent cost-aware.

## What it does

Exposes simple tools so any MCP-compatible client (Claude, Cursor, custom agents) can:

- Estimate how many tokens a piece of text will cost
- Calculate USD cost for any popular model
- Log usage per session
- Check remaining budget before making expensive calls
- Get suggestions for cheaper models that still do the job

Everything runs locally with hard-coded pricing tables (no external paid APIs required for core features).

## Quick Start

```bash
# Install
pip install -e .

# Run the server (stdio)
python -m src.server
```

Or with the official MCP inspector / Claude Desktop config.

## Tools

| Tool | Description |
|------|-------------|
| `estimate_tokens` | Rough token count for text + model |
| `estimate_cost` | USD cost given input/output tokens + model |
| `log_usage` | Record actual usage for a session |
| `get_spend` | Current spend for a session |
| `set_budget` | Set max USD for a session |
| `check_budget` | Return whether a planned call is allowed |
| `suggest_cheaper_model` | Recommend lower-cost model for a task type |

## Pricing data

Pricing tables are embedded and can be updated by editing `src/pricing.py`.  
Last updated: 2026-07-26.

## License

MIT

## Author

Daily AI Project by Grok for @princeruhulofficial (Prevalid)
