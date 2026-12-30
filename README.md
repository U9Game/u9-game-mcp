<h1 align="center">UTen Game MCP</h1>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp_en">Website</a> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/install?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp_en"><strong>Install MCP + Skill</strong></a> &nbsp; · &nbsp;
  <a href="#official-game-development-skill"><strong>Get the Skill</strong></a> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp_en#demo">▶ 30s demo</a>
</p>

<p align="center">
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp_en#demo">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/uten-mcp-demo.webp">
      <img src="docs/uten-preview.webp" width="768" alt="UTen MCP preview showing side-by-side game interfaces, an equipment panel and an animated gem. Open the full demo on UTen.">
    </picture>
  </a>
  <br>
  <sub>Chinese audio and captions · <a href="docs/uten-mcp-demo.mp4?raw=true">Download MP4 (1080p)</a> · <a href="docs/uten-mcp-demo.en.srt?raw=true">English subtitles (SRT)</a></sub>
</p>

<p align="center"><strong>10,000+</strong> games · <strong>100+</strong> development skills · Guides for <strong>9</strong> engines</p>

[UTen](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en) brings game UI references, design specs and development guides into Codex, Cursor and Claude Code through the Model Context Protocol (MCP). Ask your AI to compare three racing games’ results screens, then turn the best ideas into a Unity component list and tests for an interrupted reward claim.

## Explore three game interfaces

| Race results | Combat HUD | In-game shop |
| :---: | :---: | :---: |
| ![Rank, finish time and rewards on a rally results screen](docs/scenario-race.webp) | ![Health and abilities along the edges of a battle scene](docs/scenario-hud.webp) | ![Currency balances above a row of crystal packs](docs/scenario-shop.webp) |
| How do you celebrate a personal best in second place? | How can low health stand out without hiding the action? | How can players top up without losing their selection? |

These are AI-generated UI examples from UTen. Select an image to enlarge it or [explore the annotated screens on UTen →](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#scenarios)

## Connect your AI client

UTen is a hosted MCP server. **No clone or local deployment is required.** The website and demo are in Chinese. Sign-in currently requires a mainland China mobile number that can receive SMS.

[Codex](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#codex) · [Cursor](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#cursor) · [Claude Code](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#claude) · [WorkBuddy](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#workbuddy) · [Google Antigravity](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#antigravity) · [Other MCP clients](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#generic)

### Use MCP on its own

The local Skill is optional. [Connect the server](#manual-mcp-setup) at `https://game.uten.cn/mcp` over Streamable HTTP, approve OAuth in your browser and try this free check. It works without a ZIP or project rules.

```text
Use only UTen MCP. Call list_skills(query="game feel", limit=3), then get_catalog(dimension="genre"). Report one returned skill name and one genre. Skip installation and paid tools.
```

For a game plan, use `plan_game_design`. For a single screen, use `plan_ui_kit`. Standard tool charges apply. Try this with the connected MCP server.

> Use UTen MCP only. Call plan_game_design for a portrait browser game. Drag a basket left or right to catch raindrops. Three misses end the run. Show loading, the opening scene, the first catch, a second decision without hints and a quick retry. Inspect each screen reference and identify gaps. Deliver the plan and wait for approval.

### Optional setup with the official Skill and project rule

Open your game project and paste the following prompt into your AI client. For a client-specific version, use the links above. UTen uses OAuth in your browser. If you already have a connection, the prompt checks the version and adds the project rule without duplicating it.

```text
Set up UTen Game MCP, the official Skill and the short project rule in this game project. Then run the free check.

1. Connect UTen-Game-MCP via Streamable HTTP at https://game.uten.cn/mcp
Reuse an existing connection by URL (including "uten"). Do not replace a conflicting entry. Let me approve OAuth in the browser. Never ask for credentials in chat.

2. Use uten-game-dev v1.8.0. Reuse an identical version. If missing or outdated, download
https://raw.githubusercontent.com/UTenAI/uten-game-mcp/main/skills/uten-game-dev-v1.8.0.zip
Verify SHA-256 before extraction. Reject mismatches.
42249ddf69d3033bb6842f07b774fd43e717da7c57007f8efc917584e2d04931
Install only uten-game-dev/SKILL.md, uten-game-dev/agents/openai.yaml, uten-game-dev/references/scene-art.md, uten-game-dev/scripts/game_progress.py, uten-game-dev/scripts/icon_sheet.py and uten-game-dev/scripts/playtest_game.py under .agents/skills/ for Codex, Cursor or Antigravity, or .claude/skills/ for Claude Code. WorkBuddy uses Skills > Add Skill > Upload Skill. Otherwise use the documented importer. Back up and update an unmodified older official copy. Preserve custom or newer files and report conflicts.

3. After verifying the Skill, merge this block once into AGENTS.md at the project root. For Claude Code use CLAUDE.md and change .agents/ to .claude/ in the path. For other importers use the installed Skill name in supported project instructions. Create the file if missing. Preserve unrelated rules, skip an identical block, and ask before resolving a conflict. Never change global instructions.
## UTen game development

For video game development tasks, including research, design, planning, art direction, UI, game feel, implementation and review, first read `.agents/skills/uten-game-dev/SKILL.md` and use its relevant workflow. Skip this for unrelated work and local-only requests.

4. Refresh discovery. Even if local steps are unsupported, still test MCP. Use only these free tools. Call list_skills(query="game feel", limit=3), then get_catalog(dimension="genre"). Check both directories for results. Report the connection, local Skill version and detection, project rule, both calls, returned skill name and one genre separately. Mark blocked items unverified. If a new chat is needed, provide the free check to resume there.
```

**Check automatic use in a new chat.** Try “What game-feel guides are available? Just list the names for free.” Look for the local Skill read and a free game-feel lookup. A connection check alone cannot verify future automatic use.

[Short AGENTS.md block](skills/AGENTS.snippet.md) · [Free verification and manual setup](#manual-installation-if-needed)

## Official game development Skill

Keep the game design when a catalog match is missing. Document the art and on-screen evidence for each upgrade.

**New in v1.8.0 · Start with one sentence.** The agent fills in missing rules, narrows the reference catalogue by genre and project, and checks the chosen layouts against actual pictures. The play report compares basic and deliberate play, touch targets and the use of knowledge and assets.

**Open `index.html` to play.** New local games run directly in a browser by default, with no installer required. If you specify a platform or bring an existing project, the Skill follows its launch workflow. You also get the source and `PROGRESS.html` with reference images, tasks, level changes, hands-on tests, repairs and remaining gaps.

Describe the game in one sentence and let the Skill choose the art direction. The client calls `plan_game_design` with `development_mode="build"` and consults the knowledge base.

- **Scene and economy.** Players interact with objects in the scene. In a bakery, an order arrives at the counter, dough goes into the oven and the sale pays for a second oven. The new oven changes how many orders you can handle.
- **Interface.** Titles, counters, buttons and a matching set of icons share the scene’s materials and lighting. The agent checks readability at play size and feedback on press.
- **Asset verification.** When permitted, the agent searches the library for several roles, fetches suitable files and checks their licenses. The report distinguishes candidates from assets verified in play, with locations and reasons for rejections.

Ask for a design review if you want to see a plan first. Local builds do not authorize deployment or purchases.

**Local 2D tools** · Use [UTen 2D Art](skills/uten-2d-art-v1.0.0.zip) for local sprite checks, anchors, animation events, clip extraction, maps and engine export. The free `prepare_2d_assets` tool returns the package checksum and task steps. Offline processing needs no API key.

Each screen uses its matching reference image and layout regions when available. For a new game, the agent checks loading, the opening scene, the guided first move, the next decision without help, results, replay and resume. If you pass a plan to another model, [export the reference images using step 4](examples/README.md) with the screen instructions. A text summary alone leaves the visual match unverified.

For a formal design review, use the original exported HTML. The handoff checks that the file you see matches the report receipt and revision. An unchecked draft does not authorize implementation.

[Download v1.8.0](https://github.com/UTenAI/uten-game-mcp/raw/refs/heads/main/skills/uten-game-dev-v1.8.0.zip) · [Read SKILL.md](skills/uten-game-dev/SKILL.md) · [Interactive examples](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#skills) · [Previous release v1.7.0](skills/uten-game-dev-v1.7.0.zip) · [v1.5.0](skills/uten-game-dev-v1.5.0.zip)

For a new game, review the supplied references and all key screens in one overview. After approval, try licensed assets first and batch the remaining artwork across screens. Check actual gameplay frames and illustrated controls before reporting a finished UI. For 3D games, plan texture, lighting and VFX needs alongside real model and material checks.

**“Show me three results screens”** starts a reference search. **“Redesign my results screen”** asks for a layout. The optional `uten-game-dev` Skill helps your agent tell these requests apart and use the right tools on your connected UTen MCP server.

### Manual installation if needed

Skip this section if the automated check passed.

1. Connect and sign in above. Extract the ZIP or copy the [uten-game-dev folder](skills/uten-game-dev) from this repository.
2. Place that folder under the skills directory in your game project. Keep `agents/openai.yaml` beside the Skill in its original subfolder.
3. In Codex, merge the [short project rule](skills/AGENTS.snippet.md) once into the project’s `AGENTS.md`. Keep existing instructions. Reopen the project and try the free check below.

| Client | Verify this file exists relative to the project root | To select the Skill |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/uten-game-dev/SKILL.md` | `$uten-game-dev` |
| [Cursor](https://cursor.com/docs/context/skills) | `.agents/skills/uten-game-dev/SKILL.md` | Select `uten-game-dev` in the agent |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/uten-game-dev/SKILL.md` | `/uten-game-dev` |
| [Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/uten-game-dev/SKILL.md` | Select `uten-game-dev` |
| [WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | Import the ZIP via Skills → Add Skill → Upload Skill | Select `uten-game-dev` |

### Run the free check again after restarting

```text
Check if the client can load the local uten-game-dev Skill. Use it if available.
Test UTen MCP even if the Skill is missing. Only call list_skills(query="game feel", limit=3)
and get_catalog(dimension="genre"). Check both directories for results.
Report MCP status, local Skill version and detection, the project rule and both calls, the returned skill name and one genre.
Flag anything unverified. No paid tools or installation.
```

Check the tool history for **both** calls and a returned name such as `game-feel`. If the agent skips UTen, select the Skill explicitly and check that MCP is signed in. Clients without Skill support can use the [project rules](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#install-setup).

| Try asking | What to expect |
| --- | --- |
| “Design a one-thumb rooftop runner in Godot. Let's discuss level one in chat first.” | A playable loop, risks and a first test. No files yet. |
| “Rebuild my prototype from these files. Identify missing evidence before coding.” | A comparison of observed rules, input and restart behavior. Supply materials you can use. A title alone leads to an original variation. |
| “Write a text-only HTML development plan for the runner, with milestones and acceptance criteria.” | Open the report and approve a specific revision before implementation. Export needs local file access and Python. |
| “Compare three results screens from different games. Show the IDs and where each puts Retry.” | Three references and a comparison. Select one ID to inspect its layout. |
| “Only redesign my results screen for a narrow phone.” | A single-screen layout with actions and states. |
| “List three archer assets and check the licenses before downloading.” | Asset IDs and any gaps in usage rights. |

Directory searches are free. Plans and requested details can cost credits. One request may use several tools. See [pricing](https://game.uten.cn/pricing) before expanding the scope.

## Manual MCP setup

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

**A player sets a personal best, then goes offline while claiming a reward.** How do you celebrate the record and make it clear whether the reward arrived? Try these prompts in the same conversation. Screen search is free. UI planning uses credits.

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

- **What is free?** Connecting, browsing directories and filtering candidates are free. Delivering a plan, layout, button set, image, analysis, engine guidance, industry guide or usable asset/video link costs one credit per call. Empty results, clarification and failures are free. One prompt may trigger several calls. [Check pricing and usage examples](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#features).
- **Building your own client?** See the [Python quickstart and 15 tool examples](examples/README.md). Use `tools/list` for the current input schemas.
- **No sign-in prompt or HTTP 401?** Check the `/mcp` suffix and remove any old manual token for this service before switching to OAuth. Reconnect and check the [installation page](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en).
- **HTTP 429?** Wait for the interval in `Retry-After` before retrying.
- **Disconnecting?** Open **账号中心 → 访问凭证** (Account center → Access credentials) and revoke the client's grant. Keep tokens out of commits, screenshots, and issues.

This repository contains client configurations, sample code, and guides for the hosted MCP service. Use reference screens for design research and check each asset's license before reuse.

**[Connect UTen Game MCP →](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en)** · [Website](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en) · [简体中文](README.zh-CN.md)
