"""Unit tests for ai-model-price-radar-mcp."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from mcp_server import handle_rpc  # noqa: E402
from model_radar import filter_models, parse_openrouter_models  # noqa: E402


class TestAIModelRadar(unittest.TestCase):
    def test_parse_and_filter_models(self) -> None:
        fixture = {
            "data": [
                {
                    "id": "qwen/qwen3-coder:free",
                    "name": "Qwen3 Coder (free)",
                    "context_length": 131072,
                    "pricing": {"prompt": "0", "completion": "0"},
                },
                {
                    "id": "deepseek/deepseek-chat",
                    "name": "DeepSeek Chat",
                    "context_length": 64000,
                    "pricing": {"prompt": "0.0000002", "completion": "0.0000006"},
                },
                {
                    "id": "vendor/closed-max",
                    "name": "Closed Max",
                    "context_length": 200000,
                    "pricing": {"prompt": "0.00001", "completion": "0.00003"},
                },
            ]
        }
        rows = parse_openrouter_models(fixture)
        self.assertEqual(len(rows), 3)
        self.assertTrue(rows[0]["is_free"])
        self.assertEqual(rows[1]["input_per_1m_usd"], 0.2)
        self.assertEqual(rows[1]["output_per_1m_usd"], 0.6)
        self.assertEqual(len(filter_models(rows, free_only=True)), 1)
        self.assertEqual(len(filter_models(rows, open_weight_only=True)), 2)

    def test_mcp_rpc_endpoints(self) -> None:
        init = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "ai-model-price-radar")
        tools = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools["result"]["tools"]]
        self.assertIn("get_free_models", names)
        self.assertIn("get_cheapest_models", names)
        self.assertIn("compare_selfhost_vs_api", names)


if __name__ == "__main__":
    unittest.main(verbosity=2)
