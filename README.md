<h1 align="center">UTen Game MCP</h1>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp_en">Website</a> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/install?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp_en"><strong>Connect your AI client</strong></a> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp_en#demo">▶ Watch the 30-second demo</a>
</p>

<p align="center">
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp_en#demo">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/uten-mcp-demo.webp">
      <img src="docs/uten-preview.webp" width="768" alt="UTen MCP preview showing side-by-side game interfaces, an equipment panel and an animated gem. Open the full demo on UTen.">
    </picture>
  </a>
  <br>
  <sub>Chinese audio and on-screen captions · <a href="docs/uten-mcp-demo.mp4?raw=true">Download the video (MP4, 1080p)</a> · <a href="docs/uten-mcp-demo.en.srt?raw=true">English subtitles (SRT)</a></sub>
</p>

<p align="center"><strong>10,000+</strong> games in the catalog · <strong>100+</strong> game development skills · Guides for <strong>9</strong> engines</p>

[UTen](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en) brings game UI references, design specs and development guides into Codex, Cursor and Claude Code through the Model Context Protocol (MCP). Ask your AI to compare three racing games’ results screens, then turn the best ideas into a Unity component list and tests for an interrupted reward claim.

## Explore three game interfaces

| Race results | Combat HUD | In-game shop |
| :---: | :---: | :---: |
| ![Rank, finish time and rewards on a rally results screen](docs/scenario-race.webp) | ![Health and abilities along the edges of a battle scene](docs/scenario-hud.webp) | ![Currency balances above a row of crystal packs](docs/scenario-shop.webp) |
| The player finished second but set a personal best. Where should the new record go? | How can a low-health warning stand out without covering the action? | How can a player top up and return to the same item? |

These are AI-generated UI examples from UTen. Select an image to enlarge it or [explore the annotated screens on UTen →](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#scenarios)

## Connect your AI client

UTen is a hosted MCP server. **No clone or local deployment is required.** The website and demo are in Chinese. Sign-in currently requires a mainland China mobile number that can receive SMS.

[Codex](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#codex) · [Cursor](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#cursor) · [Claude Code](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#claude) · [WorkBuddy](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#workbuddy) · [Google Antigravity](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#antigravity) · [Other MCP clients](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#generic)

1. Select your client above and copy the English setup prompt from the [installation page](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en) into your AI chat. If the endpoint is already configured, use the existing entry.
2. Sign in to UTen in your browser. Verify the account and client, then select **允许连接** (Allow connection).
3. Start a new chat and try the free request below. A response from `list_skills` confirms the connection.

```text
Use only UTen's list_skills to find up to three skills about game feel.
For each one, tell me what problem it helps solve in a single sentence.
```

### Manual setup

Name the server `UTen-Game-MCP`. Choose **Streamable HTTP** with browser-based **OAuth** and leave custom headers empty. Use this endpoint.

```text
https://game.uten.cn/mcp
```

<details>
<summary><strong>Codex</strong> · CLI command and TOML configuration</summary>

Add a remote server in Codex MCP settings or run the following command.

```sh
codex mcp add UTen-Game-MCP --url https://game.uten.cn/mcp
```

If the browser does not open, run `codex mcp login UTen-Game-MCP`. To configure it by hand, merge [this TOML snippet](clients/codex.toml) into `~/.codex/config.toml`.

</details>

<details>
<summary><strong>Cursor</strong> · Project configuration</summary>

Merge the [Cursor example](clients/cursor.json) into `.cursor/mcp.json` in your project. If `mcpServers` already exists, add only the `UTen-Game-MCP` entry. Enable the server in MCP settings and connect.

```json
{
  "mcpServers": {
    "UTen-Game-MCP": {
      "url": "https://game.uten.cn/mcp"
    }
  }
}
```

</details>

<details>
<summary><strong>Claude Code</strong> · CLI command and shared project settings</summary>

Run this command in your project directory.

```sh
claude mcp add --transport http UTen-Game-MCP https://game.uten.cn/mcp
```

Open `/mcp` in Claude Code and select the server to authenticate. For team settings, see the [sample .mcp.json](clients/claude-code.json) and [Claude Code documentation](https://code.claude.com/docs/en/mcp).

</details>

## Walkthrough · Design a race results screen

![A red rally car approaching the checkered flag on a mountain road](docs/finish-line.webp)

**A player sets a personal best, then goes offline while claiming a reward.** How do you celebrate the record and make it clear whether the reward arrived? Try these prompts in the same conversation. Screen search and UI planning use credits.

**1. Compare existing games**

```text
Use UTen to find landscape results screens from three different racing games.
Compare how they present rank, finish time, personal bests, and rewards.
Include each game and screen ID. Flag any behavior a screenshot cannot confirm.
```

**2. Plan your own screen**

```text
Use plan_ui_kit to design a landscape results screen for my racing game.
Make a personal best easy to spot and Race Again the primary action.
Suggest a Unity hierarchy and button labels for pending, claimed, and offline states.
```

**3. Turn the design into playtests**

```text
Use UTen's playtesting skills to cover rapid taps, reconnecting, and reopening the results screen.
For each test, give the starting state, player action, and expected result.
Check whether the same reward could be granted twice.
```

**Example acceptance test**

| Starting state | Player action | Expected result |
| --- | --- | --- |
| The player set a record and sent a claim. The response is still pending. | Go offline, reconnect, then tap Claim again. | The record stays visible. The game checks the original claim, shows Claimed if it succeeded, and grants the reward exactly once. |

[Explore the results screen, combat HUD, and shop examples on UTen →](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#scenarios)

## Two more prompts to try

**Find a sound effect · Free lookup**

```text
Find three footstep sounds for a small robot walking on metal.
List the source, license, and attribution requirements. Flag unclear terms and skip downloads.
```

**Plan an original game · Uses credits**

```text
Use UTen's plan_game_design to sketch a one-touch puzzle game about repairing a lighthouse.
In the first 60 seconds, the player must aim the beam at a rescue boat during a storm.
Describe the first tap, success feedback, and how to recover from a mistake.
Keep the draft in chat and wait for my approval before building anything.
```

## What you can build with UTen

| Capability | What you can ask for | Example tools |
| --- | --- | --- |
| **Game and UI reference library** | Find games by genre, platform, or orientation. Compare combat HUDs, shops, inventories, and results screens with source IDs. | `search_archived_games` · `search_archived_screens` |
| **Screenshots and design specs** | Inspect component trees, colors, typography, spacing, and nine-slice margins. Request available specs for Web, Cocos, or Unity. | `get_screen_image` · `get_screen_spec` |
| **Style and interaction analysis** | Identify shared components, trace likely transitions between screens, and compare layout patterns across games. | `get_game_style` · `get_game_flow` · `get_pattern_summary` |
| **UI planning** | Turn a requirement like “keep the selected item after a failed purchase” into dialog states, button feedback, retry behavior, and acceptance tests. | `plan_ui_kit` |
| **Game design and production** | Develop a concept into a first playable loop, level goals, screen references, an asset list, and an implementation plan for review. | `plan_game_design` |
| **Motion and assets** | Study how rewards appear or menus open. Find icons, sprites, effects, and sounds with source and license details. | `search_animations` · `list_assets` · `get_asset` |
| **Skills and engine guides** | Get practical guidance on game feel, level design, optimization, and playtesting, with engine documentation and examples. | `list_skills` · `get_skill` · `get_game_development_context` |

Engine guides cover **Unity, Unreal Engine, Cocos Creator, Godot, LayaAir, GameMaker, Defold, Phaser, and Construct 3**. Screenshot, motion, and spec availability varies by title. Use `get_catalog` to see which screen categories are currently available and how many results each contains.

## Usage and troubleshooting

- **What is free?** Connecting, listing tools, and browsing skills, motion references, and asset packs cost no UTen credits. Game and screen search, specs, and design planning are metered per tool call. One prompt may trigger several calls. [Check pricing and usage examples](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#features).
- **Building your own client?** See the [Python quickstart and 15 tool examples](examples/README.md). Use `tools/list` for the current input schemas.
- **No sign-in prompt or HTTP 401?** Check the `/mcp` suffix and remove any old manual token for this service before switching to OAuth. Reconnect and check the [installation page](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en).
- **HTTP 429?** Wait for the interval in `Retry-After` before retrying.
- **Disconnecting?** Open **账号中心 → 访问凭证** (Account center → Access credentials) and revoke the client's grant. Keep tokens out of commits, screenshots, and issues.

This repository contains client configurations, sample code, and guides for the hosted MCP service. Use reference screens for design research and check each asset's license before reuse.

**[Connect UTen Game MCP →](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en)** · [Website](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en) · [简体中文](README.zh-CN.md)
