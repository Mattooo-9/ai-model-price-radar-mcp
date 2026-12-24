"""Refresh live AI model prices README table and data/live_models.json."""

from __future__ import annotations

import pathlib
from model_radar import build_runpod_url, filter_models, format_models_table, refresh_models

ROOT = pathlib.Path(__file__).parent
README = ROOT / "README.md"
START = "<!-- LIVE_MODELS_START -->"
END = "<!-- LIVE_MODELS_END -->"


def main() -> None:
    snap = refresh_models()
    if not snap.get("models"):
        print(f"Skipping update — errors: {snap.get('errors')}")
        return

    free_rows = sorted(
        filter_models(snap["models"], free_only=True, limit=50),
        key=lambda r: (-r["context_length"], r["id"]),
    )[:10]
    cheap_paid = [m for m in snap["models"] if not m["is_free"] and m["context_length"] >= 32000][:12]

    block = (
        f"{START}\n"
        f"_Last auto-updated: **{snap['updated_utc']}** ({snap['count']} live models, **{snap['free_count']} free** via OpenRouter API). "
        f"Raw JSON feed: [`data/live_models.json`](https://raw.githubusercontent.com/Mattooo-9/ai-model-price-radar-mcp/main/data/live_models.json)_\n\n"
        f"### Free Models (`$0 / 1M` tokens, top by context)\n\n"
        f"{format_models_table(free_rows)}\n\n"
        f"### Cheapest Paid Models (`>= 32k` context)\n\n"
        f"{format_models_table(cheap_paid)}\n\n"
        f"> **High token volume?** Self-host open-weight models (`Qwen`, `Llama`, `DeepSeek`, `Mistral`) on a dedicated GPU starting near `$0.16–$0.34/hr`: "
        f"[Deploy on Runpod]({build_runpod_url()}) *(referral link)* · "
        f"[Compare live GPU prices](https://github.com/Mattooo-9/gpu-price-radar-mcp).\n"
        f"{END}"
    )

    text = README.read_text(encoding="utf-8")
    if START in text and END in text:
        pre, rest = text.split(START, 1)
        _, post = rest.split(END, 1)
        updated = pre + block + post
    else:
        updated = text.rstrip() + "\n\n## Live AI Model Prices\n\n" + block + "\n"
    README.write_text(updated, encoding="utf-8")
    print(f"MODELS_README_UPDATED total={snap['count']} free={snap['free_count']} at={snap['updated_utc']}")


if __name__ == "__main__":
    main()
