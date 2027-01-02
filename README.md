<h1 align="center">U9 Game Development MCP</h1>

<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> &nbsp; · &nbsp;
  <a href="https://mcp.uuu9.com/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=u9_game_mcp_en">Website</a> &nbsp; · &nbsp;
  <a href="https://mcp.uuu9.com/install?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=u9_game_mcp_en"><strong>Install MCP + Skill</strong></a> &nbsp; · &nbsp;
  <a href="#official-game-development-skill"><strong>Get the Skill</strong></a> &nbsp; · &nbsp;
  <a href="https://mcp.uuu9.com/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=u9_game_mcp_en#demo">▶ Meet U9 in 44 seconds</a>
</p>

[![U9 Game Development MCP connects your AI assistant to a game development knowledge base.](docs/u9-game-mcp.png)](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en)

```text
https://mcp.uuu9.com/mcp
```

**[U9 MCP](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en) connects your AI assistant to a game development knowledge base.** In Codex, Cursor or Claude Code, you can compare interfaces across games, inspect animation keyframes and find art and sound effects. Plan mechanics and levels, look up engine guides and turn a design into development tasks and playtest cases.

## What can U9 do?

0:00 Meet U9 · 0:10 UI and motion · 0:20 Assets and game design · 0:30 Development and playtesting

<p align="center">
  <a href="https://mcp.uuu9.com/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=u9_game_mcp_en#demo">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/uten-mcp-demo.webp">
      <img src="docs/uten-preview.webp" width="768" alt="Watch the 44-second U9 overview covering game references, UI and motion, assets, design, development and playtesting.">
    </picture>
  </a>
  <br>
  <sub>Mandarin narration · Chinese on-screen text · Original electronic soundtrack · <a href="docs/uten-mcp-demo.mp4?raw=true">Download MP4 (1080p)</a> · <a href="docs/uten-mcp-demo.en.srt?raw=true">English subtitles (SRT)</a></sub>
</p>

## Four interface design questions

| Race results | Character equipment |
| :---: | :---: |
| ![Rank, time and rewards after the finish](docs/scenario-race.webp) | ![Character preview, equipment slots and stats](docs/scenario-equipment.webp) |
| How can a personal best stand out alongside the final rank? | How can players preview a stat change before equipping an item? |
| **Match-three level** | **In-game shop** |
| ![Moves and level goals beside the puzzle board](docs/scenario-puzzle.webp) | ![Items, prices and currency balances](docs/scenario-shop.webp) |
| With three moves left, how can players see which targets matter? | How can players top up without losing their selection? |

These illustrations show design examples. [See the annotated layouts on U9 →](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#scenarios)

## Connect your AI client

U9 connects your AI client to game references and engine guides through the Model Context Protocol (MCP). **No clone or local deployment is required.** Add `U9-Game-MCP` using Streamable HTTP, paste the endpoint above and approve OAuth in your browser. The website and demo are in Chinese. Sign-in currently requires a mainland China mobile number that can receive SMS.

**Updating an existing connection?** Keep the current name and project references. Update the endpoint to `https://mcp.uuu9.com/mcp`, authorize the new domain and run the free check. One connection is enough.

[Codex](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#codex) · [Cursor](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#cursor) · [Claude Code](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#claude) · [WorkBuddy](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#workbuddy) · [Google Antigravity](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#antigravity) · [Other MCP clients](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#generic)

### Use MCP on its own

The local Skill is optional. [Connect the server](#manual-mcp-setup) at `https://mcp.uuu9.com/mcp` over Streamable HTTP, approve OAuth in your browser and try this free check. It works without a ZIP or project rules.

```text
Use only U9 MCP. Call list_skills(query="game feel", limit=3), then get_catalog(dimension="genre"). Report one returned skill name and one genre. Skip installation and paid tools.
```

For a game plan, use `plan_game_design`. For a single screen, use `plan_ui_kit`. Standard tool charges apply. Try this with the connected MCP server.

> Use U9 MCP only. Call plan_game_design for a portrait browser game. Drag a basket left or right to catch raindrops. Three misses end the run. Show loading, the opening scene, the first catch, a second decision without hints and a quick retry. Inspect each screen reference and identify gaps. Deliver the plan and wait for approval.

### Optional setup with the official Skill and project rule

Open your game project and paste the following prompt into your AI client. For a client-specific version, use the links above. U9 uses OAuth in your browser. If you already have a connection, the prompt checks the version and adds the project rule without duplicating it.

```text
Set up U9 Game Development MCP, the official Skill and the short project rule in this game project. Then run the free check.

1. Connect U9-Game-MCP via Streamable HTTP at https://mcp.uuu9.com/mcp
Reuse the connection by URL. If an existing U9 connection points elsewhere, ask before updating the endpoint and keep its name. Never overwrite a conflicting entry. Let me approve OAuth in the browser. Never ask for credentials in chat.

2. Use u9-game-dev v1.14.0. Reuse an identical version. If missing or outdated, download
https://raw.githubusercontent.com/U9Game/u9-game-mcp/main/skills/u9-game-dev-v1.14.0.zip
Verify SHA-256 before extraction. Reject mismatches.
3748dc526c28e658835a8428c471a64c71f249478d68c1b94882d688abde2643
Install only the following 18 files.
u9-game-dev/SKILL.md
u9-game-dev/agents/openai.yaml
u9-game-dev/references/art-review.md
u9-game-dev/references/build-recipe.md
u9-game-dev/references/knowledge-effect.md
u9-game-dev/references/play-checks.md
u9-game-dev/references/playable-challenges.md
u9-game-dev/references/scene-art.md
u9-game-dev/references/visual-trace.md
u9-game-dev/scripts/art_review.py
u9-game-dev/scripts/build_recipe.py
u9-game-dev/scripts/check_routes.py
u9-game-dev/scripts/game_progress.py
u9-game-dev/scripts/icon_sheet.py
u9-game-dev/scripts/knowledge_effect.py
u9-game-dev/scripts/play_checks.py
u9-game-dev/scripts/playtest_game.py
u9-game-dev/scripts/visual_trace.py

Install under .agents/skills/ for Codex, Cursor or Antigravity, or .claude/skills/ for Claude Code. WorkBuddy uses Skills > Add Skill > Upload Skill. Otherwise use the documented importer. Back up and update an unmodified older official copy. Preserve custom or newer files and report conflicts.

3. After verifying the Skill, merge this block once into AGENTS.md at the project root. If the official rule is already there, update only its Skill path to avoid duplicate triggers. For Claude Code use CLAUDE.md and change .agents/ to .claude/ in the path. For other importers use the installed Skill name in supported project instructions. Create the file if missing. Preserve unrelated rules, skip an identical rule even under a different heading, and ask before resolving a conflict. Never change global instructions.
## U9 game development

For video game development tasks, including research, design, planning, art direction, UI, game feel, implementation and review, first read `.agents/skills/u9-game-dev/SKILL.md` and use its relevant workflow. Skip this for unrelated work and local-only requests.

4. Refresh discovery. Even if local steps are unsupported, still test MCP. Use only these free tools. Call list_skills(query="game feel", limit=3), then get_catalog(dimension="genre"). Check both directories for results. Report the connection, local Skill version and detection, project rule, both calls, returned skill name and one genre separately. Mark blocked items unverified. If a new chat is needed, provide the free check to resume there.
```

**Check automatic use in a new chat.** Try “What game-feel guides are available? Just list the names for free.” Look for the local Skill read and a free game-feel lookup. A connection check alone cannot verify future automatic use.

[Short AGENTS.md block](skills/AGENTS.snippet.md) · [Free verification and manual setup](#manual-installation-if-needed)

## Official game development Skill

**New in v1.14.0.** Start with [one playable interaction](skills/u9-game-dev/references/build-recipe.md). Replay the same input to [review framing, lighting and occlusion](skills/u9-game-dev/references/art-review.md), [check timing](skills/u9-game-dev/references/play-checks.md) and [measure the effect of a design change](skills/u9-game-dev/references/knowledge-effect.md).

**v1.11.1.** Use the free `find_best_references` tool to search by action, camera, orientation and screen purpose. The Skill checks the returned pictures and source IDs. It tracks candidates, delivered images and adopted references separately. Before calling `get_screen_image`, it checks both spending authorization and the shared image quota. If the quota runs out or the server returns HTTP 429, it stops, reports missing pictures and respects the retry time. See [how to choose and verify references](skills/u9-game-dev/references/visual-trace.md#select-references).

**In v1.10.0.** Find a shortest input sequence that strands the player in a level graph. The [playable challenges guide](skills/u9-game-dev/references/playable-challenges.md) covers pursuit, dodge timing, attacks through walls and effects that obscure danger. Run the checker offline and replay its findings in the game.

**In v1.9.1.** Check the project’s free U9 directory replies before artwork. Local delivery and credit authorization are separate. Keep the build marker private. A free-only or offline build still checks original guide images and on-screen results.

**In v1.9.0.** Layer jobs follow the final screen selection. Send revised studies and style samples with image calls, recover the same delivery, and check each rendered layer against the same frame with that layer hidden.

**Start with one sentence.** The agent fills in missing rules, narrows the reference catalogue by genre and project, and checks the chosen layouts against actual pictures. The play report compares basic and deliberate play, touch targets and the use of knowledge and assets.

**Open `index.html` to play.** New local games run directly in a browser by default, with no installer required. If you specify a platform or bring an existing project, the Skill follows its launch workflow. You also get the source and `PROGRESS.html` with reference images, tasks, level changes, hands-on tests, repairs and remaining gaps.

Describe the game in one sentence and let the Skill choose the art direction. The client calls `plan_game_design` with `development_mode="build"` and consults the knowledge base.

- **Scene and economy.** Players interact with objects in the scene. In a bakery, an order arrives at the counter, dough goes into the oven and the sale pays for a second oven. The new oven changes how many orders you can handle.
- **Interface.** Titles, counters, buttons and a matching set of icons share the scene’s materials and lighting. The agent checks readability at play size and feedback on press.
- **Asset verification.** When permitted, the agent searches the library for several roles, fetches suitable files and checks their licenses. The report distinguishes candidates from assets verified in play, with locations and reasons for rejections.

Ask for a design review if you want to see a plan first. Local builds do not authorize deployment or purchases.

**Local 2D tools** · [Download the 2D art toolkit](https://mcp.uuu9.com/api/public/game-art/uten-2d-art-v1.0.0.zip) and call the free `prepare_2d_assets(task="atlas")` tool for its SHA-256 and instructions. Verify the archive before extraction. Follow the included guide to check sprites, extract frames or export to your engine. Offline processing needs no API key.

Each screen uses its matching reference image and layout regions when available. For a new game, the agent checks loading, the opening scene, the guided first move, the next decision without help, results, replay and resume. If you pass a plan to another model, [export the reference images using step 4](examples/README.md) with the screen instructions. A text summary alone leaves the visual match unverified.

For a formal design review, use the original exported HTML. The handoff checks that the file you see matches the report receipt and revision. An unchecked draft does not authorize implementation.

[Download v1.14.0](https://github.com/U9Game/u9-game-mcp/raw/refs/heads/main/skills/u9-game-dev-v1.14.0.zip) · [Read SKILL.md](skills/u9-game-dev/SKILL.md) · [Interactive examples](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#skills) · [Previous release v1.11.1](skills/u9-game-dev-v1.11.1.zip) · [v1.11.0](skills/u9-game-dev-v1.11.0.zip) · [v1.10.0](skills/u9-game-dev-v1.10.0.zip) · [v1.9.1](skills/u9-game-dev-v1.9.1.zip)

Projects that already use uten-game-dev can keep their existing references with the [UTen compatibility package v1.14.0](skills/uten-game-dev-v1.14.0.zip). Install only one package. The UTen SHA-256 is `5acd43b40f0a79ce53f87fafee305715634b528109aa0f4fe61e70ed585efc99`.

For a new game, review the supplied references and all key screens in one overview. After approval, try licensed assets first and batch the remaining artwork across screens. Check actual gameplay frames and illustrated controls before reporting a finished UI. For 3D games, plan texture, lighting and VFX needs alongside real model and material checks.

**“Show me three results screens”** starts a reference search. **“Redesign my results screen”** asks for a layout. The optional `u9-game-dev` Skill helps your agent tell these requests apart and use the right tools on your connected U9 MCP server.

### Manual installation if needed

Skip this section if the automated check passed.

1. Connect and sign in above. Extract the ZIP or copy the [u9-game-dev folder](skills/u9-game-dev) from this repository.
2. Place that folder under the skills directory in your game project. Keep `agents/openai.yaml` beside the Skill in its original subfolder.
3. In Codex, merge the [short project rule](skills/AGENTS.snippet.md) once into the project’s `AGENTS.md`. Keep existing instructions. Reopen the project and try the free check below.

| Client | Verify this file exists relative to the project root | To select the Skill |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/u9-game-dev/SKILL.md` | `$u9-game-dev` |
| [Cursor](https://cursor.com/docs/context/skills) | `.agents/skills/u9-game-dev/SKILL.md` | Select `u9-game-dev` in the agent |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/u9-game-dev/SKILL.md` | `/u9-game-dev` |
| [Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/u9-game-dev/SKILL.md` | Select `u9-game-dev` |
| [WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | Import the ZIP via Skills → Add Skill → Upload Skill | Select `u9-game-dev` |

### Run the free check again after restarting

```text
Check if the client can load the local u9-game-dev Skill. Use it if available.
Test U9 MCP even if the Skill is missing. Only call list_skills(query="game feel", limit=3)
and get_catalog(dimension="genre"). Check both directories for results.
Report MCP status, local Skill version and detection, the project rule and both calls, the returned skill name and one genre.
Flag anything unverified. No paid tools or installation.
```

Check the tool history for **both** calls and a returned name such as `game-feel`. If the agent skips U9, select the Skill explicitly and check that MCP is signed in. Clients without Skill support can use the [project rules](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#install-setup).

| Try asking | What to expect |
| --- | --- |
| “Design a one-thumb rooftop runner in Godot. Let's discuss level one in chat first.” | A playable loop, risks and a first test. No files yet. |
| “Rebuild my prototype from these files. Identify missing evidence before coding.” | A comparison of observed rules, input and restart behavior. Supply materials you can use. A title alone leads to an original variation. |
| “Write a text-only HTML development plan for the runner, with milestones and acceptance criteria.” | Open the report and approve a specific revision before implementation. Export needs local file access and Python. |
| “Compare three results screens from different games. Show the IDs and where each puts Retry.” | Three references and a comparison. Select one ID to inspect its layout. |
| “Only redesign my results screen for a narrow phone.” | A single-screen layout with actions and states. |
| “List three archer assets and check the licenses before downloading.” | Asset IDs and any gaps in usage rights. |

Directory searches are free. Plans and requested details can cost credits. One request may use several tools. See [pricing](https://mcp.uuu9.com/pricing) before expanding the scope.

## Manual MCP setup

Name the server `U9-Game-MCP`. Choose **Streamable HTTP** with browser-based **OAuth** and leave custom headers empty. Use this endpoint.

```text
https://mcp.uuu9.com/mcp
```

<details>
<summary><strong>Codex</strong> · CLI command and TOML configuration</summary>

Add a remote server in Codex MCP settings or run the following command.

```sh
codex mcp add U9-Game-MCP --url https://mcp.uuu9.com/mcp
```

If the browser does not open, run `codex mcp login U9-Game-MCP`. To configure it by hand, merge [this TOML snippet](clients/codex.toml) into `~/.codex/config.toml`.

</details>

<details>
<summary><strong>Cursor</strong> · Project configuration</summary>

Merge the [Cursor example](clients/cursor.json) into `.cursor/mcp.json` in your project. If `mcpServers` already exists, add only the `U9-Game-MCP` entry. Enable the server in MCP settings and connect.

```json
{
  "mcpServers": {
    "U9-Game-MCP": {
      "url": "https://mcp.uuu9.com/mcp"
    }
  }
}
```

</details>

<details>
<summary><strong>Claude Code</strong> · CLI command and shared project settings</summary>

Run this command in your project directory.

```sh
claude mcp add --transport http U9-Game-MCP https://mcp.uuu9.com/mcp
```

Open `/mcp` in Claude Code and select the server to authenticate. For team settings, see the [sample .mcp.json](clients/claude-code.json) and [Claude Code documentation](https://code.claude.com/docs/en/mcp).

</details>

## Walkthrough · Design a race results screen

**A player sets a personal best, then goes offline while claiming a reward.** How do you celebrate the record and make it clear whether the reward arrived? Try these prompts in the same conversation. Screen search is free. UI planning uses credits.

**1. Compare existing games**

```text
Use U9 to find landscape results screens from three different racing games.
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
Use U9's playtesting skills to cover rapid taps, reconnecting, and reopening the results screen.
For each test, give the starting state, player action, and expected result.
Check whether the same reward could be granted twice.
```

**Example acceptance test**

| Starting state | Player action | Expected result |
| --- | --- | --- |
| The player set a record and sent a claim. The response is still pending. | Go offline, reconnect, then tap Claim again. | The record stays visible. The game checks the original claim, shows Claimed if it succeeded, and grants the reward exactly once. |

[Explore race results, equipment, match-three and shop layouts on U9 →](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#scenarios)

## Two more prompts to try

**Find a sound effect · Free lookup**

```text
Find three footstep sounds for a small robot walking on metal.
List the source, license, and attribution requirements. Flag unclear terms and skip downloads.
```

**Plan an original game · Uses credits**

```text
Use U9's plan_game_design to sketch a one-touch puzzle game about repairing a lighthouse.
In the first 60 seconds, the player must aim the beam at a rescue boat during a storm.
Describe the first tap, success feedback, and how to recover from a mistake.
Keep the draft in chat and wait for my approval before building anything.
```

## What you can build with U9

| Capability | What you can ask for | Example tools |
| --- | --- | --- |
| **Game and UI reference library** | Find games by genre, platform, or orientation. Compare combat HUDs, shops, inventories, and results screens with source IDs. | `find_best_references` · `search_archived_games` · `search_archived_screens` |
| **Screenshots and design specs** | Inspect component trees, colors, typography, spacing, and nine-slice margins. Request available specs for Web, Cocos, or Unity. | `get_screen_image` · `get_screen_spec` |
| **Style and interaction analysis** | Identify shared components, trace likely transitions between screens, and compare layout patterns across games. | `get_game_style` · `get_game_flow` · `get_pattern_summary` |
| **UI planning** | Turn a requirement like “keep the selected item after a failed purchase” into dialog states, button feedback, retry behavior, and acceptance tests. | `plan_ui_kit` |
| **Game design and production** | Develop a concept into a first playable loop, level goals, screen references, an asset list, and an implementation plan for review. | `plan_game_design` |
| **Motion and assets** | Study how rewards appear or menus open. Find icons, sprites, effects, and sounds with source and license details. | `search_animations` · `list_assets` · `get_asset` |
| **Skills and engine guides** | Get practical guidance on game feel, level design, optimization, and playtesting, with engine documentation and examples. | `list_skills` · `get_skill` · `get_game_development_context` |

Engine guides cover **Unity, Unreal Engine, Cocos Creator, Godot, LayaAir, GameMaker, Defold, Phaser, and Construct 3**. Screenshot, motion, and spec availability varies by title. Use `get_catalog` to see which screen categories are currently available and how many results each contains.

## Usage and troubleshooting

- **What is free?** Connecting, browsing directories and filtering candidates are free. Delivering a plan, layout, button set, image, analysis, engine guidance, industry guide or usable asset/video link costs one credit per call. Empty results, clarification and failures are free. One prompt may trigger several calls. [Check pricing and usage examples](https://mcp.uuu9.com/pricing?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en#features).
- **Building your own client?** See the [Python quickstart and 15 tool examples](examples/README.md). This release includes 32 tools. Call `tools/list` to confirm availability and input schemas on your server.
- **No sign-in prompt or HTTP 401?** Check the `/mcp` suffix and remove any old manual token for this service before switching to OAuth. Reconnect and check the [installation page](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en).
- **HTTP 429?** Wait for the interval in `Retry-After` before retrying.
- **Disconnecting?** Open **账号中心 → 访问凭证** (Account center → Access credentials) and revoke the client's grant. Keep tokens out of commits, screenshots, and issues.

This repository contains client configurations, sample code, and guides for the hosted MCP service. Use reference screens for design research and check each asset's license before reuse.

**[Connect U9 Game Development MCP →](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en)** · [Website](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp_en) · [简体中文](README.zh-CN.md)
