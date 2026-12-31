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
                    "id": "meta/muse-glimmer-1.5",
                    "name": "Meta Muse Glimmer 1.5",
                    "context_length": 131072,
                    "pricing": {"prompt": "0.0000003", "completion": "0.000001"},
                },
                {
                    "id": "openai/gpt-oss-20b",
                    "name": "OpenAI GPT-OSS 20B",
                    "context_length": 131072,
                    "pricing": {"prompt": "0.00000005", "completion": "0.0000002"},
                },
                {
                    "id": "ibm-granite/granite-4.2-8b",
                    "name": "IBM Granite 4.2 8B",
                    "context_length": 131072,
                    "pricing": {"prompt": "0.0000001", "completion": "0.0000002"},
                },
                {
                    "id": "qwen/qwen4-35b-a3b:batch",
                    "name": "Qwen4 35B A3B (batch)",
                    "context_length": 262144,
                    "pricing": {"prompt": "0.00000003", "completion": "0.0000001"},
                },
                {
                    "id": "qwen/qwen4-35b-a3b",
                    "name": "Qwen4 35B A3B",
                    "context_length": 262144,
                    "pricing": {"prompt": "0.00000006", "completion": "0.00000028"},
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
        self.assertEqual(len(rows), 8)
        self.assertTrue(rows[0]["is_free"])
        by_id = {r["id"]: r for r in rows}
        self.assertEqual(by_id["deepseek/deepseek-chat"]["input_per_1m_usd"], 0.2)
        self.assertEqual(by_id["deepseek/deepseek-chat"]["output_per_1m_usd"], 0.6)
        self.assertTrue(by_id["meta/muse-glimmer-1.5"]["is_open_weight"])
        self.assertTrue(by_id["openai/gpt-oss-20b"]["is_open_weight"])
        self.assertTrue(by_id["ibm-granite/granite-4.2-8b"]["is_open_weight"])
        self.assertFalse(by_id["vendor/closed-max"]["is_open_weight"])
        self.assertEqual(len(filter_models(rows, free_only=True)), 1)
        self.assertEqual(len(filter_models(rows, open_weight_only=True)), 7)

    def test_mcp_rpc_endpoints(self) -> None:
        init = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "ai-model-price-radar")
        tools = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = [t["name"] for t in tools["result"]["tools"]]
        self.assertIn("get_free_models", names)
        self.assertIn("get_cheapest_models", names)
        self.assertIn("compare_selfhost_vs_api", names)
        cmp_res = handle_rpc(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "compare_selfhost_vs_api", "arguments": {"model_query": "qwen4-35b-a3b"}},
            }
        )
        self.assertFalse(cmp_res["result"]["isError"])
        self.assertNotIn(":batch", cmp_res["result"]["content"][0]["text"])
        self.assertNotIn(":tee", cmp_res["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
