"""Live AI model API pricing & free-tier radar (OpenRouter public API, zero deps)."""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).parent
CACHE_FILE = BASE_DIR / "data" / "live_models.json"
OPENROUTER_MODELS_URL = "https://openrouter.ai/api/v1/models"
DEFAULT_RUNPOD_REF_CODE = "qyhj6rft"


def build_runpod_url(ref_code: str = "") -> str:
    code = (ref_code or os.environ.get("RUNPOD_REF_CODE", "") or DEFAULT_RUNPOD_REF_CODE).strip()
    if code:
        return "https://runpod.io?" + urllib.parse.urlencode({"ref": code})
    return "https://console.runpod.io/gpu-cloud"


def _to_float(val: Any) -> float | None:
    try:
        f = float(val)
        return f if f >= 0 else None
    except (TypeError, ValueError):
        return None


def parse_openrouter_models(payload: dict[str, Any]) -> list[dict[str, Any]]:
    raw_models = payload.get("data") or []
    rows: list[dict[str, Any]] = []
    for m in raw_models:
        mid = str(m.get("id") or "").strip()
        if not mid:
            continue
        pricing = m.get("pricing") or {}
        p_in = _to_float(pricing.get("prompt"))
        p_out = _to_float(pricing.get("completion"))
        if p_in is None or p_out is None:
            continue
        in_per_m = round(p_in * 1_000_000, 4)
        out_per_m = round(p_out * 1_000_000, 4)
        blended = round((in_per_m * 3 + out_per_m) / 4, 4)
        ctx = int(m.get("context_length") or 0)
        rows.append(
            {
                "id": mid,
                "name": str(m.get("name") or mid),
                "context_length": ctx,
                "input_per_1m_usd": in_per_m,
                "output_per_1m_usd": out_per_m,
                "blended_per_1m_usd": blended,
                "is_free": in_per_m == 0.0 and out_per_m == 0.0,
                "is_open_weight": any(
                    tag in mid.lower()
                    for tag in (
                        "llama", "qwen", "deepseek", "mistral", "gemma", "phi", "glm",
                        "yi-", "command-r", "muse-glimmer", "muse-spark-open", "ergo",
                        "minimax", "kimi", "nemotron", "olmo",
                        "gpt-oss", "granite", "minicpm", "devstral", "codestral",
                    )
                ),
            }
        )
    rows.sort(key=lambda r: (r["blended_per_1m_usd"], -r["context_length"], r["id"]))
    return rows


def fetch_openrouter_live(timeout: int = 15) -> list[dict[str, Any]]:
    req = urllib.request.Request(
        OPENROUTER_MODELS_URL,
        headers={"User-Agent": "AIModelPriceRadar/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return parse_openrouter_models(data)


def refresh_models(cache_path: Path = CACHE_FILE) -> dict[str, Any]:
    errors: list[str] = []
    models: list[dict[str, Any]] = []
    try:
        models = fetch_openrouter_live()
    except Exception as exc:
        errors.append(f"OpenRouter: {exc}")

    snapshot = {
        "updated_at": int(time.time()),
        "updated_utc": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
        "count": len(models),
        "free_count": sum(1 for m in models if m["is_free"]),
        "errors": errors,
        "models": models,
    }
    if models:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    return snapshot


def load_cached_or_refresh(max_age_sec: int = 900, cache_path: Path = CACHE_FILE) -> dict[str, Any]:
    if cache_path.exists():
        try:
            data = json.loads(cache_path.read_text(encoding="utf-8"))
            if int(time.time()) - int(data.get("updated_at", 0)) <= max_age_sec and data.get("models"):
                return data
        except Exception:
            pass
    return refresh_models(cache_path=cache_path)


def filter_models(
    models: list[dict[str, Any]],
    query: str = "",
    free_only: bool = False,
    open_weight_only: bool = False,
    min_context: int = 0,
    limit: int = 15,
) -> list[dict[str, Any]]:
    q = (query or "").strip().lower()
    out: list[dict[str, Any]] = []
    for m in models:
        if free_only and not m["is_free"]:
            continue
        if open_weight_only and not m["is_open_weight"]:
            continue
        if q and q not in m["id"].lower() and q not in m["name"].lower():
            continue
        if int(m["context_length"]) < int(min_context or 0):
            continue
        out.append(m)
        if len(out) >= max(1, min(int(limit), 50)):
            break
    return out


def format_models_table(models: list[dict[str, Any]]) -> str:
    if not models:
        return "No matching models found."
    lines = [
        "| Model ID | Context | Input $/1M | Output $/1M | Open-Weight |",
        "|---|---:|---:|---:|:---:|",
    ]
    for m in models:
        ow = "Yes" if m["is_open_weight"] else "No"
        ctx = f"{m['context_length']:,}" if m["context_length"] else "-"
        lines.append(
            f"| `{m['id']}` | {ctx} | ${m['input_per_1m_usd']:.4f} | ${m['output_per_1m_usd']:.4f} | {ow} |"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Live OpenRouter AI model pricing radar")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--free", action="store_true")
    parser.add_argument("--query", default="")
    parser.add_argument("--limit", type=int, default=15)
    args = parser.parse_args()

    snap = refresh_models() if args.live else load_cached_or_refresh()
    rows = filter_models(snap["models"], query=args.query, free_only=args.free, limit=args.limit)
    print(f"Updated: {snap['updated_utc']} | Total: {snap['count']} | Free: {snap['free_count']} | Errors: {snap['errors']}")
    print()
    print(format_models_table(rows))


if __name__ == "__main__":
    main()
