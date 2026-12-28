# UTen MCP 接口示例 · Python quickstart

[中文接入指南](../README.md) · [English setup](../README.en.md) · [示例源码](uten_mcp.py)

在 Codex、Cursor、Claude Code 里使用时，按[官网指引](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)完成 OAuth 即可。下面的可选示例适合想在自己的 Python 程序中访问 MCP 的开发者。请从仓库根目录执行，使用 Python 3.11 或更新版本。

## 1. 检查服务发现 · Check discovery

```sh
python examples/uten_mcp.py --check
```

无需账号或第三方依赖。脚本读取公开的 OAuth 元数据，核对资源地址、授权服务和 PKCE 支持。看到 `Discovery OK` 说明发现步骤正常，尚未验证账号或工具权限。

## 2. 读取工具和技能 · List tools and search skills

使用独立 Python 虚拟环境，激活后运行以下命令。每条查询命令都会提示输入 **UTen 手动访问令牌**，可在官网「账号中心 → 访问凭证」获取。脚本也支持从已设置的 `UTEN_MCP_TOKEN` 环境变量读取。

```sh
python -m pip install "mcp==2.1.1" "httpx2[socks]>=2.5,<3"
python examples/uten_mcp.py --tools
python examples/uten_mcp.py --skills "游戏手感"
```

- `--tools` 通过 `tools/list` 分页列出可用工具名。
- `--skills` 调用一次 `list_skills`，最多返回 3 条匹配结果。两条命令均不调用积分工具。
- 令牌仅供本人使用。请勿写进源文件、命令行参数或版本库。已有手动令牌时直接使用，换发将使旧令牌失效。

**English** · Run the commands above from the repository root with Python 3.11+. The discovery check needs no dependencies or sign-in. For authenticated requests, install the SDK in a virtual environment and enter your UTen personal token at the hidden prompt or provide it through `UTEN_MCP_TOKEN`. Get a token under **账号中心 → 访问凭证**. The example only lists tools or searches up to three skills.

## 3. 常用工具与参数 · Tool examples

下面是传给 MCP SDK 的工具名和 `arguments` 示例。将带尖括号的值替换为上一步实际返回的标识。完整参数和约束以当前 `tools/list` 返回的 `inputSchema` 为准。

### 免费查询 · Free lookups

| 工具 | arguments | 用途 |
| --- | --- | --- |
| `list_skills` | `{"query":"游戏手感","limit":3}` | 查询技能目录 |
| `get_skill` | `{"name":"<skills[].name>"}` | 读取选中的技能说明 |
| `get_game_development_context` | `{"query":"Godot 寻路"}` | 查引擎开发指南 |
| `search_animations` | `{"category":"shop","query":"打开","limit":3}` | 查商城打开动效 |
| `get_animation` | `{"id":"<items[].id>"}` | 读取动效详情 |
| `list_assets` | `{"query":"脚步声","kind":"sound","limit":3}` | 查音效候选 |
| `get_asset` | `{"id":"<assets[].id>"}` | 查许可、来源和下载信息 |

### 积分工具 · Metered tools

以下调用可能消耗积分，示例脚本不会自动运行它们。使用前请查看[计费规则](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#features)。

| 工具 | arguments | 用途 |
| --- | --- | --- |
| `search_archived_games` | `{"query":"三消","orientation":"portrait","limit":3}` | 找竖屏三消游戏 |
| `search_archived_screens` | `{"category":"settlement","orientation":"portrait","distinct_games":true,"sort":"reference","limit":3}` | 每款游戏取一个结算页 |
| `get_screen_image` | `{"source_id":"<source_id>"}` | 获取指定页面参考图 |
| `get_screen_spec` | `{"source_id":"<source_id>","engine":"unity","format":"json"}` | 读取 Unity 界面规格 |
| `get_game_style` | `{"game":"<游戏全名>"}` | 查看风格参数 |
| `get_game_flow` | `{"game":"<游戏全名>"}` | 分析页面间的跳转线索 |
| `plan_ui_kit` | `{"goal":"竖屏结算页突出再来一局按钮","format":"card"}` | 规划单个界面 |
| `plan_game_design` | `{"goal":"讨论一款修理灯塔的单指解谜游戏，只要文字草案"}` | 讨论整款游戏 |

例如，先用 `search_archived_screens` 取得候选页，再选中一个结果，把它的 `source_id` 原样传给 `get_screen_spec`。如果需要查看原图，再单独请求 `get_screen_image`。不要把图片链接、游戏名或示例占位符当成页面编号。

返回内容可能包含文本、结构化数据或图片。引用时保留游戏名与页面编号，区分观察到的布局、由工具转换的规格和自己的设计建议。
