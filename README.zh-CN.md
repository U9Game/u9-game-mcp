<p align="center"><strong>简体中文</strong> · <a href="README.md">English</a></p>

<h1 align="center">UTen Game MCP · 幼狮游戏开发助手</h1>

<p align="center"><strong>10,000+ 款游戏 · 100+ 项行业 Skills · 9 大引擎开发指南</strong></p>

<p align="center">
  <a href="https://game.uten.cn/install?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp"><strong>立即接入</strong></a> ·
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp#demo">看 30 秒演示</a> ·
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp#scenarios">看界面拆解</a> ·
  <a href="https://game.uten.cn/pricing?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp#features">功能与积分</a> ·
  <a href="examples/README.md">开发者示例</a>
</p>

[UTen 幼狮](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp) 让你在 Codex、Cursor、Claude Code 等 AI 客户端里查游戏参考、做策划、拆界面、找素材。通过远程 MCP（Model Context Protocol）接入后，你可以在同一段对话里对比三款游戏的结算页，再让 AI 把选定的设计写成 Unity 组件清单和试玩用例。

<p align="center">
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp#demo"><img src="https://saasimg.tos-cn-guangzhou.volces.com/f/game-dev-mcp/web/8e3f1c1e737552e1c75dfafeeba7b9f15c7c0e088cc923120a2a857b1eee9673/poster.webp" width="640" alt="观看 UTen Game MCP 30 秒功能演示，了解游戏检索、界面对比、动效素材和开发技能"></a>
</p>

## UTen 里有什么

| 产品能力 | 你可以用它做什么 | 常用工具 |
| --- | --- | --- |
| **游戏与界面参考库** | 按品类、平台和横竖屏找游戏，比较战斗 HUD、商城、背包、关卡结算等页面，保留出处和页面编号 | `search_archived_games` · `search_archived_screens` |
| **截图与设计规格** | 对照参考图查看组件层级、颜色、字号、间距和九宫格参数，按需读取 Web、Cocos 或 Unity 规格 | `get_screen_image` · `get_screen_spec` |
| **风格与交互分析** | 找出多页共用的控件，梳理按钮状态和页面跳转，比较同类游戏的布局规律 | `get_game_style` · `get_game_flow` · `get_pattern_summary` |
| **单页 UI 设计** | 把“购买失败后保留已选商品”写成具体的弹窗层级、按钮反馈、重试流程和验收条件 | `plan_ui_kit` |
| **整款游戏策划** | 从一句创意开始，梳理核心操作、首局节奏、逐屏参考、关卡目标和资产清单，确认方案后再推进开发 | `plan_game_design` |
| **动效与素材库** | 回看奖励到账、菜单展开等动效，查找图标、精灵、特效和音效，核对来源与许可 | `search_animations` · `list_assets` · `get_asset` |
| **行业 Skills 与引擎指南** | 查找游戏手感、关卡设计、性能优化和试玩验收方法，结合引擎文档与示例确定实现步骤 | `list_skills` · `get_skill` · `get_game_development_context` |

引擎指南涵盖 **Unity、Unreal Engine、Cocos Creator、Godot、LayaAir、GameMaker、Defold、Phaser、Construct 3**。游戏数量指目录规模，各款游戏可用的截图、动效和设计规格不同。可用 `get_catalog` 查看当前可查的界面分类和数量。

## 快速接入

**无需克隆仓库或部署服务。** 选择你的客户端，打开对应的官网安装说明。

[Codex](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#codex) · [Cursor](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#cursor) · [Claude Code](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#claude) · [WorkBuddy](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#workbuddy) · [Google Antigravity](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#antigravity) · [其他 MCP 客户端](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#generic)

1. 在[安装页](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)复制对应的安装提示词，发给 AI。已有相同地址的服务时，直接选择它。
2. 在浏览器用中国大陆手机号和短信验证码登录 UTen，核对账号和客户端，点击「允许连接」。
3. 回到客户端新开对话，发送下面的免费查询。看到技能名称和简介，就可以开始使用了。

```text
只用 UTen 的 list_skills 查找“游戏手感”相关技能，最多列出 3 项。
每项用一句话说明它能帮我解决什么问题。
```

### 手动添加服务

名称填 `UTen-Game-MCP`，传输方式选 **Streamable HTTP**，认证选 **OAuth** 并留空自定义请求头。复制以下服务地址。

```text
https://game.uten.cn/mcp
```

<details>
<summary><strong>Codex</strong> · CLI 命令与 TOML 配置</summary>

在 Codex 设置中添加远程 MCP 服务器，或运行以下命令。

```sh
codex mcp add UTen-Game-MCP --url https://game.uten.cn/mcp
```

如果浏览器没有打开，运行 `codex mcp login UTen-Game-MCP`。手动编辑时，将 [TOML 示例](clients/codex.toml) 合并到 `~/.codex/config.toml`。

</details>

<details>
<summary><strong>Cursor</strong> · 项目配置</summary>

将 [Cursor 配置](clients/cursor.json) 合并到项目的 `.cursor/mcp.json`。已有 `mcpServers` 时只添加其中的 `UTen-Game-MCP` 条目，保存后在 MCP 设置中启用并连接。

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
<summary><strong>Claude Code</strong> · CLI 命令与项目配置</summary>

在项目目录运行以下命令。

```sh
claude mcp add --transport http UTen-Game-MCP https://game.uten.cn/mcp
```

在 Claude Code 中输入 `/mcp`，选择该服务并登录。团队共享配置见 [项目级 .mcp.json 示例](clients/claude-code.json) 和 [Claude Code 文档](https://code.claude.com/docs/en/mcp)。

</details>

## 用一个赛车结算页试试

**玩家刚打破个人纪录，领奖时却断网了。** 怎样让他既看清新成绩，又知道奖励有没有到账？下面三条提示词可以在同一段对话里依次使用。检索和设计规划会用到积分。

**第一步 · 找同类游戏的做法**

```text
用 UTen 找 3 款不同赛车游戏的横屏结算页，比较名次、用时、新纪录和奖励的呈现顺序。
给出游戏名和页面编号。截图看不出的交互标为待验证。
```

**第二步 · 给自己的游戏做方案**

```text
用 plan_ui_kit 为我的横屏赛车游戏设计结算页。新纪录要一眼可见，“再来一局”是主操作。
分别写出领奖中、到账、断网三种状态的按钮文案和反馈，附 Unity 组件层级建议。
```

**第三步 · 把方案变成可检查的行为**

```text
用 UTen 的试玩验收 Skills 把上面的方案整理成测试用例，覆盖连续点击、断网重连和重新进入结算页。
每条都写出初始状态、玩家操作和预期结果，重点检查奖励是否重复发放。
```

**验收用例示例**

| 初始状态 | 玩家操作 | 预期结果 |
| --- | --- | --- |
| 本局刷新纪录，领奖请求已发出，尚未收到回执 | 断网后重连，再点一次领取 | 新纪录仍可见。先核对本局领奖状态，已到账就显示「已领取」，奖励只计入一次。 |

[查看官网的关卡结算、战斗 HUD 和游戏商城拆解 →](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#scenarios)

## 更多可以直接复制的需求

**找音效 · 免费查询**

```text
用 UTen 找 3 个适合小机器人走在金属地板上的脚步音效。
列出来源、许可与署名要求，许可不明的标为待核实，先不要下载。
```

**做整游策划 · 需积分**

```text
用 UTen 的 plan_game_design 讨论一款单指解谜游戏。玩家在暴风雨中修理灯塔，
第一关 60 秒内要把光束对准救援船。讲清第一次触碰、成功反馈和失败后怎样重试。
先给文字草案和开发顺序，等我确认后再制作。
```

## 积分、接口与常见问题

- **哪些操作免费？** 连接、列出工具、查询行业 Skills、动效视频和素材包不扣 UTen 积分。游戏与界面检索、读取规格、设计规划等按工具调用计费，一次对话可能调用多次。[查看计费与估算](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#features)
- **怎样接入自己的程序？** 查看 [Python 示例与 15 组工具参数](examples/README.md)。完整工具和输入格式以连接后 `tools/list` 的返回为准。
- **授权失败或出现 401？** 检查地址末尾的 `/mcp`，移除这项服务旧的手动令牌设置，重新登录。可在[安装页](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)查看连接状态。
- **出现 429？** 按 `Retry-After` 指示的时间等待后重试。
- **怎样断开连接？** 在 UTen「账号中心 → 访问凭证」撤销指定客户端的授权。令牌请勿放进仓库、截图或 Issue。

本仓库提供远程 MCP 的接入配置、示例代码和使用说明。游戏画面用于设计研究，使用素材前请核对各自的授权范围及署名要求。

**[立即接入 UTen Game MCP →](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)** · [官网](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp) · [English](README.md)
