"""Zero-dependency MCP stdio server for live AI model API pricing & self-host break-even."""

from __future__ import annotations

import json
import sys
from typing import Any

from model_radar import (
    build_runpod_url,
    filter_models,
    format_models_table,
    load_cached_or_refresh,
)

SERVER_INFO = {"name": "ai-model-price-radar", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"

TOOLS = [
    {
        "name": "get_free_models",
        "description": "Return currently free ($0/1M tokens) models from OpenRouter sorted by context length.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "Max models to return (default 15)."}
            },
        },
    },
    {
        "name": "get_cheapest_models",
        "description": "Search live AI model pricing ($/1M input/output tokens) across OpenRouter sorted cheapest-first.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Optional filter (e.g., 'qwen', 'llama', 'deepseek', 'claude', 'gpt')."},
                "min_context": {"type": "integer", "description": "Minimum context length in tokens."},
                "open_weight_only": {"type": "boolean", "description": "Only return self-hostable open-weight models."},
                "limit": {"type": "integer", "description": "Max rows (default 15)."},
            },
        },
    },
    {
        "name": "compare_selfhost_vs_api",
        "description": "Estimate monthly API spend vs renting a dedicated GPU on Runpod for a given monthly token volume.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "model_query": {"type": "string", "description": "Model name filter (e.g., 'qwen', 'llama')."},
                "monthly_million_tokens": {"type": "number", "description": "Estimated monthly total tokens in millions (default 50)."},
                "gpu_hourly_usd": {"type": "number", "description": "Hourly GPU rate in USD (default 0.34 for RTX 4090 / 24GB)."},
            },
            "required": ["model_query"],
        },
    },
]


def handle_tool_call(name: str, arguments: dict[str, Any] | None) -> dict[str, Any]:
    args = arguments or {}
    snap = load_cached_or_refresh()
    if name == "get_free_models":
        rows = filter_models(snap["models"], free_only=True, limit=int(args.get("limit") or 15))
        rows.sort(key=lambda r: -r["context_length"])
        text = f"Free models ({snap['free_count']} total, updated {snap['updated_utc']}):\n\n" + format_models_table(rows)
        return {"content": [{"type": "text", "text": text}], "isError": False}

    if name == "get_cheapest_models":
        rows = filter_models(
            snap["models"],
            query=str(args.get("query", "")),
            open_weight_only=bool(args.get("open_weight_only", False)),
            min_context=int(args.get("min_context") or 0),
            limit=int(args.get("limit") or 15),
        )
        text = f"Live OpenRouter pricing (updated {snap['updated_utc']}):\n\n" + format_models_table(rows)
        return {"content": [{"type": "text", "text": text}], "isError": False}

    if name == "compare_selfhost_vs_api":
        q = str(args.get("model_query", "")).strip()
        m_tokens = max(0.1, float(args.get("monthly_million_tokens") or 50))
        gpu_hr = max(0.05, float(args.get("gpu_hourly_usd") or 0.34))
        paid = [
            m for m in filter_models(snap["models"], query=q, open_weight_only=True, limit=25)
            if not m["is_free"] and not m["id"].endswith((":batch", ":tee"))
        ] or [m for m in filter_models(snap["models"], query=q, limit=25) if not m["is_free"]]
        if not paid:
            return {"content": [{"type": "text", "text": f"No paid model matched '{q}'."}], "isError": True}
        m = paid[0]
        api_cost = m["blended_per_1m_usd"] * m_tokens
        gpu_24x7 = gpu_hr * 730
        verdict = "Self-hosting can be cheaper" if gpu_24x7 < api_cost else "API is cheaper at this volume"
        text = (
            f"### Break-even: `{m['id']}` at {m_tokens:g}M tokens/mo\n"
            f"- **Cheapest matching API:** ~${m['blended_per_1m_usd']:.4f}/1M blended → **~${api_cost:,.2f}/mo**\n"
            f"- **24/7 GPU rental estimate:** ${gpu_hr:.2f}/hr × 730h → **~${gpu_24x7:,.2f}/mo**\n"
            f"- **Verdict:** {verdict}\n"
            f"- **Deploy self-hosted GPU (Runpod):** {build_runpod_url()}\n\n"
            "_(Affiliate disclosure: Runpod link may include a referral parameter.)_"
        )
        return {"content": [{"type": "text", "text": text}], "isError": False}

    return {"content": [{"type": "text", "text": f"Unknown tool: {name}"}], "isError": True}


def handle_rpc(msg: dict[str, Any]) -> dict[str, Any] | None:
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {"protocolVersion": PROTOCOL_VERSION, "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO},
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        return {"jsonrpc": "2.0", "id": msg_id, "result": handle_tool_call(str(params.get("name", "")), params.get("arguments"))}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if msg_id is None:
        return None
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_rpc(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
