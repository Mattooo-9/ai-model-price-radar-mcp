# AI Model Price Radar MCP (`ai-model-price-radar`)

[![tests](https://github.com/Mattooo-9/ai-model-price-radar-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/Mattooo-9/ai-model-price-radar-mcp/actions/workflows/ci.yml)
[![ai-model-price-radar-mcp MCP server](https://glama.ai/mcp/servers/Mattooo-9/ai-model-price-radar-mcp/badges/score.svg)](https://glama.ai/mcp/servers/Mattooo-9/ai-model-price-radar-mcp)
[![Official MCP Registry](https://img.shields.io/badge/MCP_Registry-v1.0.1-blue)](https://registry.modelcontextprotocol.io/v0/servers?search=Mattooo-9)

Live LLM API pricing & free-tier tracker (`OpenRouter` public API, zero keys required) exposed automatically:
1. **Zero-click live web radar & break-even calculator:** [mattooo-9.github.io/ai-model-price-radar-mcp](https://mattooo-9.github.io/ai-model-price-radar-mcp/) · [GPU Prices](https://mattooo-9.github.io/gpu-price-radar-mcp/)
2. **Official MCP Registry server** (`io.github.Mattooo-9/ai-model-price-radar-mcp`) — zero-clone Docker image (`get_free_models`, `get_cheapest_models`, `compare_selfhost_vs_api`)
3. **Self-updating public JSON feed** refreshed every 6 hours via GitHub Actions (`raw.githubusercontent.com`)

## Live AI Model Prices

<!-- LIVE_MODELS_START -->
_Last auto-updated: **2026-12-31 12:35 UTC** (482 live models, **18 free** via OpenRouter API). Raw JSON feed: [`data/live_models.json`](https://raw.githubusercontent.com/Mattooo-9/ai-model-price-radar-mcp/main/data/live_models.json)_

### Free Models (`$0 / 1M` tokens, top by context)

| Model ID | Context | Input $/1M | Output $/1M | Open-Weight |
|---|---:|---:|---:|:---:|
| `google/lyria-3-clip-preview` | 1,048,576 | $0.0000 | $0.0000 | No |
| `google/lyria-3-pro-preview` | 1,048,576 | $0.0000 | $0.0000 | No |
| `google/lyria-4` | 1,048,576 | $0.0000 | $0.0000 | No |
| `particle-ai/particle-1:free` | 1,048,576 | $0.0000 | $0.0000 | No |
| `prime-intellect/intellect-4:free` | 1,048,576 | $0.0000 | $0.0000 | No |
| `z-ai/glm-5.3:free` | 1,048,576 | $0.0000 | $0.0000 | Yes |
| `~z-ai/glm-latest:free` | 1,048,576 | $0.0000 | $0.0000 | Yes |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | 1,000,000 | $0.0000 | $0.0000 | Yes |
| `nvidia/nemotron-3.5-lightning:free` | 1,000,000 | $0.0000 | $0.0000 | Yes |
| `nvidia/nemotron-3.5-super-vl:free` | 1,000,000 | $0.0000 | $0.0000 | Yes |

### Cheapest Paid Models (`>= 32k` context)

| Model ID | Context | Input $/1M | Output $/1M | Open-Weight |
|---|---:|---:|---:|:---:|
| `meta-llama/llama-3.1-8b-instruct` | 131,072 | $0.0200 | $0.0400 | Yes |
| `mistralai/mistral-nemo` | 131,072 | $0.0290 | $0.0300 | Yes |
| `scaledown/extract` | 1,000,000 | $0.0400 | $0.0000 | No |
| `scaledown/summarize` | 1,000,000 | $0.0400 | $0.0000 | No |
| `mistralai/mistral-nemo:tee` | 131,072 | $0.0300 | $0.0300 | Yes |
| `scaledown/toolcall-fast` | 100,000 | $0.0400 | $0.0000 | No |
| `z-ai/glm-5.3-flash:batch` | 1,048,576 | $0.0230 | $0.0680 | Yes |
| `google/gemma-3-4b-it` | 131,072 | $0.0400 | $0.0500 | Yes |
| `thinkingmachines/inkling-2-mini` | 1,048,576 | $0.0248 | $0.0990 | No |
| `openai/gpt-oss-20b:batch` | 131,072 | $0.0240 | $0.1120 | Yes |
| `qwen/qwen4-35b-a3b` | 1,048,576 | $0.0200 | $0.1500 | Yes |
| `upstage/solar-mini-4-5` | 524,288 | $0.0300 | $0.1200 | No |

> **High token volume?** Self-host open-weight models (`Qwen`, `Llama`, `DeepSeek`, `Mistral`) on a dedicated GPU starting near `$0.16–$0.34/hr`: [Deploy on Runpod](https://runpod.io?ref=qyhj6rft) *(referral link)* · [Compare live GPU prices](https://github.com/Mattooo-9/gpu-price-radar-mcp).
<!-- LIVE_MODELS_END -->

## Zero-Clone Setup (Recommended — Official MCP Registry / GHCR)
```json
{
  "mcpServers": {
    "ai-model-price-radar": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "ghcr.io/mattooo-9/ai-model-price-radar-mcp:1.0.1"]
    }
  }
}
```

Or run from local Python without Docker:
```json
{
  "mcpServers": {
    "ai-model-price-radar": {
      "command": "python",
      "args": ["/path/to/ai-model-price-radar-mcp/mcp_server.py"]
    }
  }
}
```

## Local Test
```bash
python model_radar.py --live --free --limit 10
python -m unittest discover -s tests -v
```

> **Affiliate disclosure:** Self-hosting deployment links to Runpod include the maintainer's referral parameter (`ref=qyhj6rft`) at zero extra cost to users. Override or disable via `RUNPOD_REF_CODE`.
