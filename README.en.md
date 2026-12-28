# UTen Game MCP

[简体中文](README.md) · **[Connect your AI client](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en)** · [Watch the demo](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#demo) · [Credits](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#features)

> “On a portrait runner’s results screen, what should players see first — their score, a new record, the reward, or the retry button?”

Ask questions like this in Codex, Cursor, or Claude Code. UTen connects your AI client to game UI references, screen specifications, interaction examples, and development guides through the Model Context Protocol (MCP). You can compare layouts, plan an original game, or turn a UI brief into a list of components and test cases.

## Connect

**No local server or clone required.** The UTen website is in Chinese. Sign-in currently requires a mainland China mobile number that can receive an SMS verification code.

1. Open the **[installation guide](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en)**, select your client and paste the setup prompt into it. Alternatively, use one of the manual options below.
2. Sign in to UTen in the browser, check the account and client, then click **允许连接** (Allow connection). For OAuth, leave custom headers empty.
3. Start a new conversation and try this free check.

```text
Use only UTen's list_skills tool. Search for "game feel" and list up to three skill names and what they do.
```

A response from the tool confirms that the connection works. If your client already has this URL configured under a name such as `uten`, sign in to the existing entry.

### Manual setup

Add `UTen-Game-MCP` as a **Streamable HTTP** server with browser-based OAuth.

```text
https://game.uten.cn/mcp
```

**Codex** · Add the server in MCP settings, merge [this snippet](clients/codex.toml) into `~/.codex/config.toml`, or run the following command.

```sh
codex mcp add UTen-Game-MCP --url https://game.uten.cn/mcp
```

If the browser does not open, run `codex mcp login UTen-Game-MCP`.

**Cursor** · Merge the [Cursor example](clients/cursor.json) into your project's `.cursor/mcp.json`. Keep existing servers and add only the new entry under `mcpServers`. Enable the server and connect in MCP settings.

**Claude Code** · Run this command in your project, then open `/mcp` and select the server to authenticate. For shared project settings, see the [sample .mcp.json](clients/claude-code.json) and [Claude Code documentation](https://code.claude.com/docs/en/mcp).

```sh
claude mcp add --transport http UTen-Game-MCP https://game.uten.cn/mcp
```

[WorkBuddy](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#workbuddy) · [Google Antigravity](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#antigravity) · [Other MCP clients](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#generic)

## Try it

Connecting, listing tools, and browsing skills, motion references and asset packs are free of UTen credit charges. Screen search, specifications and design planning can consume credits. A single prompt can trigger multiple calls. [Check credit usage](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#features).

**Find an asset · free lookup**

```text
Use UTen to find up to three footstep sounds. List the source, license and attribution requirements for each. Flag missing terms and skip downloads.
```

**Research a screen · metered**

```text
Find portrait results screens from three different games. Compare score placement, rewards and the continue button. Include the game and screen ID for each result. Separate observations from recommendations.
```

**Design an interface · metered**

```text
Use plan_ui_kit to design a one-handed results screen for a portrait runner. Make Retry the primary action. Cover a normal score, a new record and a failed reward claim. Give me three acceptance tests.
```

**Outline a first level · metered**

```text
Use plan_game_design to outline a one-touch lighthouse repair puzzle. The first level lasts 60 seconds. Describe the first tap, success feedback and how to recover from mistakes. Keep it in chat, without files or code.
```

## Developer resources and troubleshooting

- **Python** · [Check discovery, list tools and search skills](examples/README.md). Use `tools/list` to inspect the current schemas.
- **401 or no sign-in prompt** · Check the `/mcp` suffix. Remove any old manual authorization header for this service before switching to OAuth. Reconnect and check the [installation page](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en).
- **429** · Wait for the interval in `Retry-After` before retrying.
- **Disconnect** · In the UTen account center, open **访问凭证** (Access credentials) and revoke the client's grant. Keep tokens out of configuration files, screenshots and issues.

This repository contains client configurations, interface examples and usage guides for the hosted service. Use reference screens for research and check each asset's license before reuse.
