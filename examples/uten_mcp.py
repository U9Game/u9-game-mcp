"""Check UTen's public MCP discovery or try a read-only MCP request (Python 3.11+)."""

import argparse
import asyncio
import getpass
import json
import os
import sys
from urllib.request import urlopen

BASE = "https://game.uten.cn"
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


async def query(skills):
    import httpx2
    from mcp import Client
    from mcp.client.streamable_http import streamable_http_client

    token = os.environ.get("UTEN_MCP_TOKEN") or getpass.getpass(
        "UTen personal access token: "
    )
    if not token.strip():
        raise ValueError("A UTen token is required.")
    headers = {"Authorization": f"Bearer {token.strip()}"}
    async with httpx2.AsyncClient(
        headers=headers, timeout=30, follow_redirects=False
    ) as http:
        transport = streamable_http_client(ENDPOINT, http_client=http)
        async with Client(transport, read_timeout_seconds=30) as client:
            if skills:
                result = await client.call_tool(
                    "list_skills", {"query": skills, "limit": 3}
                )
                if result.is_error:
                    raise RuntimeError("list_skills failed")
                for block in result.content:
                    if block.type == "text":
                        print(block.text)
                return

            cursor = None
            while True:
                page = await client.list_tools(cursor=cursor)
                for tool in page.tools:
                    print(tool.name)
                cursor = page.next_cursor
                if not cursor:
                    return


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
        "--skills",
        metavar="QUERY",
        help="find up to three skills with a personal token",
    )
    args = parser.parse_args()
    if args.skills is not None and not args.skills.strip():
        parser.error("provide a non-empty query")
    if not args.tools and args.skills is None:
        check_discovery()
        return
    asyncio.run(query(args.skills))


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
