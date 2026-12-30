"""Offline checks for the Python quickstart. No credentials or SDK required."""

import io
import json
import os
import re
import sys
import tomllib
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, call, patch

import uten_mcp


def skill_page(*names):
    data = {
        "skills": [{"name": name} for name in names],
        "next_calls": [{"name": "get_skill", "metered": True}],
    }
    block = SimpleNamespace(type="text", text=json.dumps(data))
    return SimpleNamespace(is_error=False, content=[block], structured_content=None)


def genre_page():
    data = {"filters": {"genre": {"options": [{"label": "Racing"}]}}}
    return SimpleNamespace(is_error=False, content=[], structured_content=data)


class QuickstartTests(unittest.TestCase):
    def test_client_configs_share_the_u9_endpoint(self):
        clients = Path(__file__).resolve().parents[1] / "clients"
        name = "U9-Game-MCP"
        self.assertEqual(uten_mcp.ENDPOINT, "https://mcp.uuu9.com/mcp")
        with (clients / "codex.toml").open("rb") as source:
            self.assertEqual(
                tomllib.load(source)["mcp_servers"][name]["url"], uten_mcp.ENDPOINT
            )
        for filename in ("cursor.json", "claude-code.json"):
            config = json.loads((clients / filename).read_text(encoding="utf-8"))
            self.assertEqual(config["mcpServers"][name]["url"], uten_mcp.ENDPOINT)

    def test_u9_token_takes_priority_over_legacy_setting(self):
        with (
            patch.dict(os.environ, {"UTEN_MCP_TOKEN": "legacy"}, clear=True),
            patch.object(uten_mcp.getpass, "getpass") as prompt,
        ):
            self.assertEqual(uten_mcp.read_token(), "legacy")
            os.environ["U9_MCP_TOKEN"] = " current "
            self.assertEqual(uten_mcp.read_token(), "current")
            prompt.assert_not_called()

    def test_no_arguments_or_check_only_reads_discovery(self):
        for args in [[], ["--check"]]:
            with (
                patch.object(sys, "argv", ["uten_mcp.py", *args]),
                patch.object(uten_mcp, "check_discovery") as discover,
                patch.object(uten_mcp, "query") as query,
            ):
                uten_mcp.main()
                discover.assert_called_once_with()
                query.assert_not_called()

    def test_free_examples_match_directory_operations(self):
        text = Path(__file__).with_name("README.md").read_text(encoding="utf-8")
        free = text.split("### Free lookups")[1].split("### Metered tools")[0]
        rows = re.findall(r"^\| .(\w+). \| .({.*?}). \|", free, re.M)
        self.assertGreater(len(rows), 5)
        for tool, args in rows:
            if tool == "get_game_development_context":
                self.assertEqual(json.loads(args), {"query": "引擎知识库"})
            else:
                self.assertTrue(
                    tool.startswith(("list_", "search_"))
                    or tool in {"get_catalog", "get_archived_game", "find_patterns"},
                    tool,
                )


class FreeQueryTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.client = AsyncMock()
        self.output = io.StringIO()
        self.enterContext(redirect_stdout(self.output))

    async def test_self_check_uses_only_two_directory_calls(self):
        self.client.call_tool.side_effect = [skill_page("game-feel"), genre_page()]
        await uten_mcp.free_query(self.client, self_check=True)
        self.assertEqual(
            self.client.call_tool.await_args_list,
            [
                call(
                    "list_skills",
                    {"query": "game feel", "limit": 3, "client_skill": "self_check"},
                ),
                call("get_catalog", {"dimension": "genre"}),
            ],
        )
        self.assertEqual(
            self.output.getvalue(), "list_skills: game-feel\nget_catalog: Racing\n"
        )

    async def test_empty_skill_directory_does_not_trigger_a_paid_fallback(self):
        self.client.call_tool.side_effect = [skill_page(), genre_page()]
        with self.assertRaisesRegex(ValueError, "incomplete"):
            await uten_mcp.free_query(self.client, self_check=True)
        self.assertIn("list_skills: no matches", self.output.getvalue())
        self.assertEqual(self.client.call_tool.await_count, 2)

    async def test_skill_query_never_follows_a_suggested_call(self):
        self.client.call_tool.return_value = skill_page("game-feel")
        await uten_mcp.free_query(self.client, "游戏手感")
        self.client.call_tool.assert_awaited_once_with(
            "list_skills", {"query": "游戏手感", "limit": 3}
        )
        self.assertIn("game-feel", self.output.getvalue())

    async def test_tool_discovery_never_executes_listed_tools(self):
        self.client.list_tools.side_effect = [
            SimpleNamespace(
                tools=[SimpleNamespace(name="get_asset")], next_cursor="page2"
            ),
            SimpleNamespace(
                tools=[SimpleNamespace(name="get_skill")], next_cursor=None
            ),
        ]
        await uten_mcp.free_query(self.client)
        self.client.call_tool.assert_not_awaited()
        self.assertEqual(self.output.getvalue(), "get_asset\nget_skill\n")
