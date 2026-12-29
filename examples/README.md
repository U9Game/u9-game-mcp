# UTen Game MCP · Python quickstart

[English guide](../README.md) · [中文接入指南](../README.zh-CN.md) · [Python source](uten_mcp.py)

For Codex, Cursor, or Claude Code, use the [hosted setup guide](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en). The Python example is for developers building an MCP client. Run these commands from the repository root with Python 3.11 or later.

在 AI 客户端中使用时，直接按[官网指引](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)连接即可。以下示例供开发者在自己的程序中调用 MCP，使用 Python 3.11 或更新版本，从仓库根目录运行。

## 1. Check discovery · 检查服务发现

```sh
python examples/uten_mcp.py --check
```

This checks the public OAuth metadata without a token or extra dependencies. `Discovery OK` confirms the resource URL, issuer, and PKCE support. Account access is checked separately.

此步骤无需账号或第三方依赖。`Discovery OK` 表示服务发现正常，尚未验证账号和工具权限。

## 2. List tools and search skills · 读取工具与技能

Activate a virtual environment, install the SDK, then run either query. Enter your **UTen personal access token** at the hidden prompt or supply it through `UTEN_MCP_TOKEN`. Find it under **账号中心 → 访问凭证** (Account center → Access credentials). Issuing a replacement invalidates the previous manual token.

激活虚拟环境后安装 SDK，再执行查询。按提示输入 UTen「账号中心 → 访问凭证」中的手动令牌，也可通过环境变量 `UTEN_MCP_TOKEN` 提供。换发令牌会使旧令牌失效。

```sh
python -m pip install "mcp==2.1.1" "httpx2[socks]>=2.5,<3"
python examples/uten_mcp.py --tools
python examples/uten_mcp.py --skills "game feel"
```

- `--tools` lists available tool names across all pages. 通过 `tools/list` 分页列出可用工具。
- `--skills` calls `list_skills` once for up to three results. 也支持 `--skills "游戏手感"` 等中文查询。
- Both commands are free of UTen credit charges. Keep your token out of source files, command arguments, and Git. 两条命令都不扣积分。请勿把令牌写入代码、命令行参数或版本库。

## 3. Tool examples · 常用工具与参数

Pass these `arguments` objects to the MCP SDK. Replace values in angle brackets with real IDs or names returned by a previous call. Use `tools/list` for the latest `inputSchema`.

以下参数可传给 MCP SDK。把尖括号中的示例值替换为上一步返回的标识或名称，完整参数以 `tools/list` 返回的 `inputSchema` 为准。

### Free lookups · 免费查询

| Tool | Arguments | Purpose · 用途 |
| --- | --- | --- |
| `list_skills` | `{"query":"game feel","limit":3}` | Find skills · 查询技能目录 |
| `get_skill` | `{"name":"<skills[].name>"}` | Read a guide · 读取技能说明 |
| `get_game_development_context` | `{"query":"Godot pathfinding"}` | Get engine guidance · 查引擎指南 |
| `search_animations` | `{"category":"shop","query":"打开","limit":3}` | Find shop opening animations · 查商城打开动效 |
| `get_animation` | `{"id":"<items[].id>"}` | Inspect a clip · 读取动效详情 |
| `list_assets` | `{"query":"footsteps","kind":"sound","limit":3}` | Find sounds · 查音效候选 |
| `get_asset` | `{"id":"<assets[].id>"}` | Check licensing and downloads · 查许可与下载信息 |

### Metered tools · 积分工具

These calls can consume credits. The sample script never runs them automatically. [View pricing](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp_en#features). 以下工具可能消耗积分，示例脚本不会自动调用。

| Tool | Arguments | Purpose · 用途 |
| --- | --- | --- |
| `search_archived_games` | `{"query":"三消","orientation":"portrait","limit":3}` | Find portrait match-three games · 找竖屏三消游戏 |
| `search_archived_screens` | `{"category":"settlement","orientation":"portrait","distinct_games":true,"sort":"reference","limit":3}` | Find distinct results screens · 每款游戏取一个结算页 |
| `get_screen_image` | `{"source_id":"<source_id>"}` | Fetch an image · 获取页面参考图 |
| `get_screen_spec` | `{"source_id":"<source_id>","engine":"unity","format":"json","prefer_positioned":true}` | Prefer a Unity spec with coordinates · 优先读取有坐标的 Unity 规格 |
| `get_game_style` | `{"game":"<full game name>"}` | Inspect visual style · 查看风格参数 |
| `get_game_flow` | `{"game":"<full game name>"}` | Trace screen transitions · 分析页面跳转 |
| `plan_ui_kit` | `{"goal":"Make Retry the main action on a portrait results screen.","format":"card"}` | Plan one screen · 规划单个界面 |
| `plan_game_design` | `{"goal":"Discuss a one-touch lighthouse repair puzzle in chat."}` | Plan a game · 讨论整款游戏 |

For a screen breakdown, choose a `search_archived_screens` result and pass its `source_id` unchanged to `get_screen_spec`. Call `get_screen_image` separately if you need the image. Preserve the game name and screen ID when citing references. Label converted specs and design suggestions separately from observed details.

拆解界面时，先从 `search_archived_screens` 选中一条结果，把 `source_id` 原样传给 `get_screen_spec`。需要原图时再调用 `get_screen_image`。引用时保留游戏名与页面编号，区分画面观察、工具转换的规格和自己的设计建议。

## 4. Pass UI references to a model · 将参考图交给绘制模型

Save one full `plan_game_design` or `plan_ui_kit` result with `content` and `structuredContent`. Run locally with Python 3.11+. No network or token is needed.

将上述任一工具的单次完整返回保存为 `plan.json`，保留图片块和结构化字段。在仓库根目录执行以下离线命令，输出目录必须是新目录。

```sh
python examples/export_ui.py plan.json ui-refs
```

Give the authorized vision model **`ui-refs/ui.json` and the actual image files** together. Each screen points to its own image by filename. Ask it to open the image, describe one visible detail, redraw original controls and compare a running frame. Keep the original response private. Exit 0 means every screen has a matching image, 2 means inspect missing screens, and 1 means export failed. Matching bytes alone cannot establish visual review.

将 **`ui.json` 与同目录图片** 一起交给获准使用的视觉模型，保留原始返回在本地。脚本按 `image_number` 从 1 开始只数图片块，校验 `preview_sha256` 后导出。退出码 0 表示每屏配图成功，2 表示部分或全部缺图，1 表示导出失败。请模型逐屏打开对应文件，记录一处可见细节、原创改法和实机对照。局部参考只借空间关系，未看图的页面标为未核验。
