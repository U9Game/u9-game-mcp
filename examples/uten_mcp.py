"""Check U9's public MCP discovery or try free directory lookups (Python 3.11+)."""

import argparse
import asyncio
import getpass
import json
import os
import sys
from urllib.request import urlopen

BASE = "https://mcp.uuu9.com"
ENDPOINT = BASE + "/mcp"


def check_discovery():
    """No account, SDK or token needed. Only read public OAuth metadata."""
    with urlopen(
        BASE + "/.well-known/oauth-protected-resource/mcp", timeout=15
    ) as response:
        resource = json.load(response)
    if resource.get("resource") != ENDPOINT or BASE not in resource.get(
        "authorization_servers", []
    ):
        raise ValueError("Unexpected resource or authorization server.")
    with urlopen(
        BASE + "/.well-known/oauth-authorization-server", timeout=15
    ) as response:
        issuer = json.load(response)
    if issuer.get("issuer") != BASE or "S256" not in issuer.get(
        "code_challenge_methods_supported", []
    ):
        raise ValueError("Unexpected issuer or missing PKCE support.")
    print(f"Discovery OK: {ENDPOINT} (sign-in not tested)")


def directory_data(result):
    """Some directory tools return JSON text, others return structuredContent."""
    if isinstance(result.structured_content, dict):
        return result.structured_content
    for block in result.content:
        if block.type == "text":
            try:
                data = json.loads(block.text)
            except json.JSONDecodeError:
                continue
            if isinstance(data, dict):
                return data
    return {}


async def free_query(client, skills=None, *, self_check=False):
    """Only list tools or query the two public directories. Never follow suggested calls."""
    if skills or self_check:
        params = {"query": skills or "game feel", "limit": 3}
        if self_check:
            params["client_skill"] = "self_check"
        result = await client.call_tool("list_skills", params)
        if result.is_error:
            raise RuntimeError("list_skills failed")
        if not self_check:
            for block in result.content:
                if block.type == "text":
                    print(block.text)
            return

        catalog = await client.call_tool("get_catalog", {"dimension": "genre"})
        if catalog.is_error:
            raise RuntimeError("get_catalog failed")
        options = directory_data(catalog).get("filters", {}).get("genre", {})
        matches = directory_data(result).get("skills", [])
        skill = next((row["name"] for row in matches if row.get("name")), None)
        genre = next(
            (row["label"] for row in options.get("options", []) if row.get("label")),
            None,
        )
        print("list_skills:", skill or "no matches")
        print("get_catalog:", genre or "no matches")
        if not (skill and genre):
            raise ValueError("Self-check incomplete.")
        return

    cursor = None
    while True:
        page = await client.list_tools(cursor=cursor)
        for tool in page.tools:
            print(tool.name)
        cursor = page.next_cursor
        if not cursor:
            return


def read_token():
    token = (
        os.environ.get("U9_MCP_TOKEN")
        or os.environ.get("UTEN_MCP_TOKEN")
        or getpass.getpass("U9 personal access token: ")
    ).strip()
    if not token:
        raise ValueError("A U9 token is required.")
    return token


async def query(skills, *, self_check=False):
    import httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client

    headers = {"Authorization": f"Bearer {read_token()}"}
    async with httpx2.AsyncClient(
        headers=headers, timeout=30, follow_redirects=False
    ) as http:
        transport = streamable_http_client(ENDPOINT, http_client=http)
        async with Client(transport, read_timeout_seconds=30) as client:
            await free_query(client, skills, self_check=self_check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument(
        "--check", action="store_true", help="check public OAuth discovery (default)"
    )
    options.add_argument(
        "--tools", action="store_true", help="list tool names with a personal token"
    )
    options.add_argument(
        "--self-check",
        action="store_true",
        help="check skill and game directories for free",
    )
    options.add_argument(
        "--skills",
        metavar="QUERY",
        help="find up to three skills with a personal token",
    )
    args = parser.parse_args()
    if args.skills is not None and not args.skills.strip():
        parser.error("provide a non-empty query")
    if not args.tools and not args.self_check and args.skills is None:
        check_discovery()
        return
    asyncio.run(query(args.skills, self_check=args.self_check))


if __name__ == "__main__":
    try:
        main()
    except ImportError:
        sys.exit('Run python -m pip install "mcp==2.1.1" "httpx2[socks]>=2.5,<3"')
    except (ValueError, OSError) as exc:
        sys.exit(f"Check your connection and inputs ({type(exc).__name__}).")
    except Exception as exc:
        # Keep credentials and raw server responses out of error logs.
        sys.exit(
            f"MCP request failed ({type(exc).__name__}). Check your token, connection and rate limit."
        )
