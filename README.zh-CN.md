<h1 align="center">UTen Game MCP · 幼狮游戏开发助手</h1>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp">官网</a> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/install?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp"><strong>安装 MCP + Skill</strong></a> &nbsp; · &nbsp;
  <a href="#官方游戏开发-skill"><strong>下载官方 Skill</strong></a> &nbsp; · &nbsp;
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp#demo">▶ 观看 30 秒演示</a>
</p>

<p align="center">
  <a href="https://game.uten.cn/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=uten_game_mcp#demo">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/uten-mcp-demo.webp">
      <img src="docs/uten-preview.webp" width="768" alt="UTen MCP 功能预览，展示跨游戏界面对比、装备面板拆解与动效。点击前往官网观看完整演示。">
    </picture>
  </a>
  <br>
  <sub>中文配音及画面字幕 · <a href="docs/uten-mcp-demo.mp4?raw=true">下载原片 (MP4, 1080p)</a> · <a href="docs/uten-mcp-demo.en.srt?raw=true">英文字幕 (SRT)</a></sub>
</p>

<p align="center"><strong>10,000+</strong> 款游戏 · <strong>100+</strong> 项行业技能 · <strong>9</strong> 大引擎开发指南</p>

[UTen 幼狮](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp) 通过模型上下文协议（MCP）把游戏界面参考、设计规格和开发指南带进 Codex、Cursor 和 Claude Code。你可以先让 AI 比较三款赛车游戏的结算页，再让它为你的游戏列出 Unity 组件和断网领奖的测试用例。

## 用三张图试试界面拆解

| 赛车结算 | 战斗 HUD | 游戏商城 |
| :---: | :---: | :---: |
| ![赛车结算页右侧依次列出名次、用时和奖励](docs/scenario-race.webp) | ![战场中央留空，生命值在左下角，技能在底部](docs/scenario-hud.webp) | ![上方显示余额，下方按档位展示水晶商品卡](docs/scenario-shop.webp) |
| 玩家拿了第二名，却刷新了个人纪录。新纪录放在哪最醒目？ | 不遮挡战场中央，怎样提醒玩家血量过低？ | 余额不足时，怎样让玩家充值后回到刚才选中的商品？ |

以上是 UTen 的 AI 界面示例。点击图片可放大，或[到官网逐项查看布局标注 →](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#scenarios)

## 快速接入

**无需克隆仓库或部署服务。** 选择你的客户端，打开对应的官网安装说明。

[Codex](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#codex) · [Cursor](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#cursor) · [Claude Code](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#claude) · [WorkBuddy](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#workbuddy) · [Google Antigravity](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#antigravity) · [其他 MCP 客户端](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#generic)

### 一条提示词，连接 MCP、安装官方 Skill 并自动免费自检

打开游戏项目，把下方提示词复制给 AI，或点击上方客户端名称获取专用版本。需要登录时，在浏览器用中国大陆手机号和短信验证码登录 UTen，核对账号后点击「允许连接」。已连接的用户也可以直接发送，补装或检查 Skill。

```text
请在当前项目中连接 UTen Game MCP，安装官方 uten-game-dev Skill，完成后自动执行第 3 步免费自检。

1. 通过 Streamable HTTP 连接 UTen-Game-MCP，地址为 https://game.uten.cn/mcp
已有相同地址的服务（包括旧名 uten）就复用，不覆盖同名不同地址的配置。
由我在浏览器里确认 OAuth 授权，不要在聊天中索要密码或令牌。已连接就直接继续第 2 步。

2. 已安装 uten-game-dev 就复用，不覆盖已有文件。缺少时下载官方安装包
https://game.uten.cn/assets/uten-game-dev-v1.0.0.zip
安装前核对 SHA-256，不一致就停止安装并报告。
5fc5c5eca034e978e670735fbf1a597e036e60c2960fad65e5eea47ebc20020d
仅安装包内的 uten-game-dev/SKILL.md 和 uten-game-dev/agents/openai.yaml。
Codex、Cursor、Antigravity 把文件夹放入项目的 .agents/skills/ 下。
Claude Code 放入 .claude/skills/ 下。WorkBuddy 通过技能页导入 ZIP。
其他客户端使用其支持的技能导入方式，不猜测路径。支持刷新时，刷新 Skill 和 MCP 工具列表。

3. 检查客户端能否识别并加载本地 uten-game-dev，能用就启用它。
即使不支持 Skill，也要单独测试 UTen MCP。只用以下两个免费工具，不调用付费工具。
先调用 list_skills(query="game feel", limit=3)，再把最匹配的真实返回名称传给 get_skill(name=...)。
确认读到了非空的技能正文。分别报告 MCP 连接、本地 Skill 识别和两次工具调用的结果，
给出实际技能名和正文中的一条建议。未验证的项目要明确标出。
如果必须重启或新开对话，请给我第 3 步的续测指令，无需重新安装。
```

**怎样算成功？** 除了 MCP 已连接，还要看到本地 `uten-game-dev` 已识别，两次工具调用都成功，并返回实际读取的技能名，例如 `game-feel`。这次自检不消耗 UTen 积分。

## 官方游戏开发 Skill

[下载 v1.0.0](https://github.com/UTenAI/uten-game-mcp/raw/refs/heads/main/skills/uten-game-dev-v1.0.0.zip) · [阅读 SKILL.md](skills/uten-game-dev/SKILL.md) · [官网交互示例](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#skills)

**“找三张结算页参考”** 会先查询归档，**“帮我改结算页”** 则需要一份布局方案。安装 `uten-game-dev` 后，AI 可以根据你的需求选择已连接的 UTen MCP 工具。

### 需要手动安装时

自动安装并自检成功后，跳过此节即可。

1. 按上方说明连接并登录 MCP。解压下载包，或直接复制仓库里的 [uten-game-dev 文件夹](skills/uten-game-dev)。
2. 把整个文件夹放进游戏项目对应的技能目录，保留其中的 `agents/openai.yaml`。
3. 重新打开项目，新建对话，选中 Skill，发送下面的免费自检指令。

| 客户端 | 相对项目根目录，确认文件在这里 | 手动选中 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/uten-game-dev/SKILL.md` | `$uten-game-dev` |
| [Cursor](https://cursor.com/docs/context/skills) | `.agents/skills/uten-game-dev/SKILL.md` | 在 Agent 中选择 `uten-game-dev` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/uten-game-dev/SKILL.md` | `/uten-game-dev` |
| [Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/uten-game-dev/SKILL.md` | 选择 `uten-game-dev` |
| [WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | 在「技能 → 添加技能 → 上传技能」导入 ZIP | 选择 `uten-game-dev` |

### 重启后单独免费自检

```text
检查客户端能否加载本地 uten-game-dev，能用就启用它。即使未识别，也请单独测试 UTen MCP。
只调用 list_skills(query="game feel", limit=3)，再用实际命中的技能名调用 get_skill(name=...)。
确认正文非空，分别报告 MCP 连接、Skill 识别、两次调用的结果，给出技能名和一条建议。
没有验证的项目要明确标出。不要重新安装或调用付费工具。
```

检查工具记录里有没有**查找和读取两次调用**，以及实际返回的技能名，例如 `game-feel`。如果 AI 跳过了工具，先手动选中 Skill，再检查 MCP 登录状态。客户端暂不支持 Skill 时，可用[项目规则](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#install-setup)。

| 你可以这样问 | 应该得到什么 |
| --- | --- |
| 用 Godot 做个单指屋顶跑酷，先聊第一关，先不要文件。 | 操作、失败和重试流程，首关风险与验收点。 |
| 根据我提供的自有游戏资料复刻原型，先列出缺失证据。 | 区分已核实规则和推测，核对开局、操作、胜负与重试。只有名称时会按玩法设计原创变体。 |
| 给跑酷项目出一份纯文字 HTML 开发计划，列里程碑和验收条件。 | 打开报告核对范围，确认本版后再开发。导出需要本地文件权限和 Python。 |
| 找三款不同游戏的结算页，对比再来一次的位置，保留编号。 | 参考对比和页面编号，可选一页继续查规格。 |
| 只改结算页，让窄屏手机上的主按钮更好点。 | 单页布局、按钮主次、交互状态和窄屏适配建议。 |
| 找三个弓手素材，先看授权，暂不下载。 | 素材编号、用途和待核实的许可。 |

策划和参考检索等可能消耗积分，一条需求可能调用多个工具。详见[计费说明](https://game.uten.cn/pricing)。

## 手动添加服务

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

![红色赛车驶向雪山赛道的终点旗](docs/finish-line.webp)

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

## 积分、接口与常见问题

- **哪些操作免费？** 连接、列出工具、查询行业 Skills、动效视频和素材包不扣 UTen 积分。游戏与界面检索、读取规格、设计规划等按工具调用计费，一次对话可能调用多次。[查看计费与估算](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#features)
- **怎样接入自己的程序？** 查看 [Python 示例与 15 组工具参数](examples/README.md)。完整工具和输入格式以连接后 `tools/list` 的返回为准。
- **授权失败或出现 401？** 检查地址末尾的 `/mcp`，移除这项服务旧的手动令牌设置，重新登录。可在[安装页](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)查看连接状态。
- **出现 429？** 按 `Retry-After` 指示的时间等待后重试。
- **怎样断开连接？** 在 UTen「账号中心 → 访问凭证」撤销指定客户端的授权。令牌请勿放进仓库、截图或 Issue。

本仓库提供远程 MCP 的接入配置、示例代码和使用说明。游戏画面用于设计研究，使用素材前请核对各自的授权范围及署名要求。

**[立即接入 UTen Game MCP →](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)** · [官网](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp) · [English](README.md)
