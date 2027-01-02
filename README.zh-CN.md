<h1 align="center">游久网 · U9 游戏开发 MCP</h1>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> &nbsp; · &nbsp;
  <a href="https://mcp.uuu9.com/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=u9_game_mcp">官网</a> &nbsp; · &nbsp;
  <a href="https://mcp.uuu9.com/install?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=u9_game_mcp"><strong>安装 MCP + Skill</strong></a> &nbsp; · &nbsp;
  <a href="#官方游戏开发-skill"><strong>下载官方 Skill</strong></a> &nbsp; · &nbsp;
  <a href="https://mcp.uuu9.com/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=u9_game_mcp#demo">▶ 44 秒认识 U9</a>
</p>

[![游久网 · U9 游戏开发 MCP，把游戏开发知识库接入你的 AI 助手。](docs/u9-game-mcp.png)](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp)

```text
https://mcp.uuu9.com/mcp
```

**[U9 MCP](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp) 把游戏开发知识库接入你的 AI 助手。** 在 Codex、Cursor 或 Claude Code 里，你可以对比多款游戏的界面布局、查看动效关键帧，查找美术素材和音效。还可以设计玩法和关卡、查阅引擎指南，把方案拆成开发任务和试玩验收用例。

## U9 能做什么？

0:00 认识 U9 · 0:10 界面与动效 · 0:20 素材与策划 · 0:30 开发与试玩

<p align="center">
  <a href="https://mcp.uuu9.com/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=u9_game_mcp#demo">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/uten-mcp-demo.webp">
      <img src="docs/uten-preview.webp" width="768" alt="点击观看 44 秒 U9 短片，了解跨游戏检索、界面与动效分析、素材查找、游戏策划、开发与试玩。">
    </picture>
  </a>
  <br>
  <sub>普通话旁白 · 中文画面文字 · 原创电子配乐 · <a href="docs/uten-mcp-demo.mp4?raw=true">下载视频 (MP4, 1080p)</a> · <a href="docs/uten-mcp-demo.en.srt?raw=true">英文字幕 (SRT)</a></sub>
</p>

## 四个游戏界面，四个设计问题

| 赛车结算 | 角色装备 |
| :---: | :---: |
| ![冲线后展示名次、用时和奖励](docs/scenario-race.webp) | ![角色预览、装备槽位与属性列表](docs/scenario-equipment.webp) |
| 怎样同时突出名次和个人纪录？ | 换装备前，怎样看清属性的增减？ |
| **消除关卡** | **游戏商城** |
| ![棋盘左侧显示剩余步数和关卡目标](docs/scenario-puzzle.webp) | ![商品、价格和货币余额](docs/scenario-shop.webp) |
| 只剩三步时，怎样提醒玩家优先消除目标？ | 余额不足时，怎样让玩家充值后回到选中的商品？ |

以上是为讲解布局制作的示意图。[到官网逐项查看标注 →](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#scenarios)

## 快速接入

U9 通过模型上下文协议（MCP）把游戏参考图和引擎指南接入 AI 客户端，**无需克隆仓库或部署服务。** 新增服务时填 `U9-Game-MCP`，传输方式选 Streamable HTTP，复制上方地址并在浏览器中确认 OAuth。登录需要能接收短信的中国大陆手机号。

**升级已有连接。** 保留原连接名称和项目引用。将地址更新为 `https://mcp.uuu9.com/mcp`，重新授权并运行免费自检。无需再建一个连接。

[Codex](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#codex) · [Cursor](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#cursor) · [Claude Code](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#claude) · [WorkBuddy](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#workbuddy) · [Google Antigravity](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#antigravity) · [其他 MCP 客户端](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#generic)

### 单独使用 MCP

本地 Skill 可选。按[手动添加服务](#手动添加服务)通过 Streamable HTTP 连接 `https://mcp.uuu9.com/mcp`，在浏览器中确认 OAuth 后，直接发送下面的免费自检指令，无需下载 ZIP 或修改项目指引。

```text
只用 U9 MCP。调用 list_skills(query="game feel", limit=3)，再调用 get_catalog(dimension="genre")。给我返回的一个技能名和一种游戏类型。不要安装文件或调用付费工具。
```

要做游戏时，直接把需求交给已连接的 MCP。整游用 `plan_game_design`，单页用 `plan_ui_kit`，按官网规则计费。例如可以这样发起整游策划。

> 只用 U9 MCP 调用 plan_game_design，设计一款竖屏网页游戏。左右拖动篮子接雨滴，漏接三次结束。说明加载、开场、首次接取、撤掉提示后的挑战和重玩如何衔接。逐屏查看参考图，缺图请标明。先交方案，暂不开发。

### 可选安装官方 Skill 和项目指引并自动自检

打开游戏项目，把下方提示词发给 AI。点击上方客户端名称可获取专用版本。如需登录，在浏览器里用中国大陆手机号和短信验证码登录 U9，核对账号后点击「允许连接」。老用户可以用同一条提示词升级。

```text
请在这个游戏项目中连接 U9 游戏开发 MCP、安装官方 Skill 并加入简短项目指引，完成后自动免费自检。

1. 通过 Streamable HTTP 连接 U9-Game-MCP，地址为 https://mcp.uuu9.com/mcp
按地址复用已有连接。旧连接指向其他地址时，先向我确认再更新地址，并保留原名称。同名冲突不要覆盖。由我在浏览器中确认 OAuth，不要在聊天中索要密码或令牌。

2. 使用 u9-game-dev v1.14.0。相同版本直接复用。缺少或过旧时下载官方包
https://raw.githubusercontent.com/U9Game/u9-game-mcp/main/skills/u9-game-dev-v1.14.0.zip
解压前核对 SHA-256，不一致就停止安装并报告。
3748dc526c28e658835a8428c471a64c71f249478d68c1b94882d688abde2643
只安装下面 18 个文件。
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

Codex、Cursor、Antigravity 放在项目的 .agents/skills/ 下，Claude Code 放在 .claude/skills/ 下。WorkBuddy 通过「技能 → 添加技能 → 上传技能包」导入。其他客户端使用其支持的导入方式。旧版官方文件未经修改时，先备份再升级。保留自定义版本和更新版本，遇到冲突先说明。

3. 确认 Skill 可用后，把下方规则合并到项目根目录的 AGENTS.md，仅添加一次。若已有官方旧规则，只更新其中的 Skill 路径，避免重复触发。文件缺失就新建，保留其他规则。若已有指向同一 Skill 的相同规则，只是标题不同，不要重复添加。有冲突先问我。Claude Code 使用 CLAUDE.md，同时将下方路径的 .agents/ 换成 .claude/。通过客户端导入时，在支持的项目指令中按已安装的技能名引用。不要修改全局设置。
## U9 game development

For video game development tasks, including research, design, planning, art direction, UI, game feel, implementation and review, first read `.agents/skills/u9-game-dev/SKILL.md` and use its relevant workflow. Skip this for unrelated work and local-only requests.

4. 刷新发现结果。即使不支持本地安装，也要测试 MCP。只用免费工具，先调用 list_skills(query="game feel", limit=3)，再调用 get_catalog(dimension="genre")，确认两个目录有返回结果。分别报告连接状态、本地 Skill 版本和识别情况、项目指引、两次调用、实际技能名及一种游戏类型。受阻项标为未验证。必须新开对话时给出继续自检的指令。
```

**再开一个新对话检查自动调用。** 直接说「有哪些游戏手感指南？只免费列出名称」。查看是否读了本地 Skill，并查到免费的手感指南目录。连接自检通过后，仍需单独验证自然触发。

[查看简短的 AGENTS.md 指引](skills/AGENTS.snippet.md)

## 官方游戏开发 Skill

**v1.14.0 更新。** 先做一段能操作的核心玩法，再用同一段输入核对画面和操作反馈。用[实机美术检查](skills/u9-game-dev/references/art-review.md)检查主体占幅、光影和遮挡，用[动作检查](skills/u9-game-dev/references/play-checks.md)复测判定时机。另见[制作步骤](skills/u9-game-dev/references/build-recipe.md)和[改动前后对照](skills/u9-game-dev/references/knowledge-effect.md)。

**v1.11.1 更新。** 免费工具 `find_best_references`，可按操作、视角、横竖屏和页面用途筛选候选。Skill 会核对实际返回的图片和来源编号，分别记录候选、已收到的图片与最终采用的参考。补图前分别核对积分授权和图片额度。额度耗尽或收到 HTTP 429 时，停止调用 `get_screen_image`，说明缺少的图片和服务端给出的重试时间。详见[选图与验图步骤](skills/u9-game-dev/references/visual-trace.md#select-references)。

**v1.10.0 更新。** 从关卡状态图找出无法继续通关的分支，输出最短复现步骤。新增 [关卡与战斗指南](skills/u9-game-dev/references/playable-challenges.md)，覆盖敌人追踪、Boss 闪避时机、隔墙命中和特效遮挡。检查器可离线使用，仍需在游戏中复测。

**新建项目在生图前核对免费检索回执。本地交付与积分授权分别判断。离线或仅可免费查询时仍核对原创构图稿和实机采用情况。**

**v1.9.1 更新。** 逐屏选图后按玩法重组分层任务，生图传入改绘稿与项目样张。支持同次交付恢复，并对照同一帧隐藏图层前后的实机差异。

**一句话开始做游戏。** 模型根据题意补齐玩法，先按类型和候选项目逐层筛选参考图，再核对实际画面。试玩报告对比简单操作和主动策略，检查触控范围、知识与素材的实际用途。

**打开 `index.html` 就能玩。** 新做的本地游戏默认用浏览器直接打开，无需安装包。指定平台或已有项目沿用对应启动方式。交付还包括源码和 `PROGRESS.html`，报告列出原档参考图、任务、逐关变化、实测、返修与缺口。

用一句话描述想玩的游戏，素材可交给 Skill 自主选择。客户端用 `development_mode="build"` 调用 `plan_game_design`，并查阅知识库。

- **场景与经营。** 玩家直接操作场景里的物件。以面包店为例，在柜台接单、把面团送进烤箱、用收入添置第二台烤箱，添置后就能同时多烤一炉。
- **字体与图标。** 标题字、数字、按钮和成套图标沿用场景的材质与光向，在实际游玩尺寸检查可读性和按下反馈。
- **素材取用。** 允许查库时，按物件、角色和操作反馈分别检索，逐项取用合适的文件、核对许可。报告区分候选与实测采用的素材，写明使用位置或弃用原因。

需要先看方案时可以指定先评审再开发。制作本地游戏不会自动授权发布或购买。

**本地 2D 工具。** [下载 2D 美术工具包](https://mcp.uuu9.com/api/public/game-art/uten-2d-art-v1.0.0.zip)，通过免费工具 `prepare_2d_assets(task="atlas")` 获取 SHA-256 和使用步骤。核验压缩包后再解压，按包内指南检查切图、提取视频帧或导出引擎素材。离线处理无需 API Key。

有匹配参考时，按每屏对应的实图和分区设计界面。新游戏逐步检查加载、开场、首次引导、撤掉提示后的独立操作、结算、再玩与恢复。换模型绘制时，请[按第 4 节导出参考图](examples/README.md)，将图片和对应的逐屏说明一起交给模型。只传文字摘要时，视觉匹配仍需核验。

交付正式评审稿时，AI 应核对最终 HTML、版本及同目录的凭据，分享核验过的原件。未经核验的草案只供阅读，正式开发仍需用户明确确认。

[下载 v1.14.0](https://github.com/U9Game/u9-game-mcp/raw/refs/heads/main/skills/u9-game-dev-v1.14.0.zip) · [阅读 SKILL.md](skills/u9-game-dev/SKILL.md) · [官网交互示例](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#skills) · [历史版 v1.11.1](skills/u9-game-dev-v1.11.1.zip) · [历史版 v1.11.0](skills/u9-game-dev-v1.11.0.zip) · [历史版 v1.10.0](skills/u9-game-dev-v1.10.0.zip) · [历史版 v1.9.1](skills/u9-game-dev-v1.9.1.zip)

已使用 uten-game-dev 的项目可以[下载同名兼容包 v1.14.0](skills/uten-game-dev-v1.14.0.zip)，保留项目现有引用。两个包选装一个即可。兼容包 SHA-256 为 `5acd43b40f0a79ce53f87fafee305715634b528109aa0f4fe61e70ed585efc99`。

开发报告用一张低清总览展示关键界面，与素材库参考逐屏对照。确认后先试装授权素材，再一次汇总缺件，跨屏合图。实机出现网页式卡片、默认按钮或整图热点时只能交付原型。3D 项目还会按需规划建模设定、材质贴图、环境、特效和界面分件，并核对实际模型和材质槽。

**“找三张结算页参考”** 会先查询归档，**“帮我改结算页”** 则需要一份布局方案。安装 `u9-game-dev` 后，AI 可以根据你的需求选择已连接的 U9 MCP 工具。

### 需要手动安装时

自动安装并自检成功后，跳过此节即可。

1. 按上方说明连接并登录 MCP。解压下载包，或直接复制仓库里的 [u9-game-dev 文件夹](skills/u9-game-dev)。
2. 把整个文件夹放进游戏项目对应的技能目录，保留其中的 `agents/openai.yaml`。
3. 以 Codex 为例，把[简短指引](skills/AGENTS.snippet.md)合并到项目根目录的 `AGENTS.md`，保留已有规则，仅添加一次。重新打开项目，新建对话，发送下方免费自检指令。

| 客户端 | 相对项目根目录，确认文件在这里 | 手动选中 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/u9-game-dev/SKILL.md` | `$u9-game-dev` |
| [Cursor](https://cursor.com/docs/context/skills) | `.agents/skills/u9-game-dev/SKILL.md` | 在 Agent 中选择 `u9-game-dev` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/u9-game-dev/SKILL.md` | `/u9-game-dev` |
| [Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/u9-game-dev/SKILL.md` | 选择 `u9-game-dev` |
| [WorkBuddy](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) | 在「技能 → 添加技能 → 上传技能」导入 ZIP | 选择 `u9-game-dev` |

### 重启后单独免费自检

```text
检查客户端能否加载本地 u9-game-dev，能用就启用它。即使未识别，也请单独测试 U9 MCP。
只调用 list_skills(query="game feel", limit=3)，再调用 get_catalog(dimension="genre")。
确认两个目录有结果，分别报告 MCP 连接、Skill 识别、两次调用的结果，给出技能名和一种游戏类型。
没有验证的项目要明确标出。不要重新安装或调用付费工具。
```

检查工具记录里有没有 **`list_skills` 和 `get_catalog` 两次目录查询**，以及实际返回的技能名，例如 `game-feel`。如果 AI 跳过了工具，先手动选中 Skill，再检查 MCP 登录状态。客户端暂不支持 Skill 时，可用[项目规则](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#install-setup)。

| 你可以这样问 | 应该得到什么 |
| --- | --- |
| 用 Godot 做个单指屋顶跑酷，先聊第一关，先不要文件。 | 操作、失败和重试流程，首关风险与验收点。 |
| 根据我提供的自有游戏资料复刻原型，先列出缺失证据。 | 区分已核实规则和推测，核对开局、操作、胜负与重试。只有名称时会按玩法设计原创变体。 |
| 给跑酷项目出一份纯文字 HTML 开发计划，列里程碑和验收条件。 | 打开报告核对范围，确认本版后再开发。导出需要本地文件权限和 Python。 |
| 找三款不同游戏的结算页，对比再来一次的位置，保留编号。 | 参考对比和页面编号，可选一页继续查规格。 |
| 只改结算页，让窄屏手机上的主按钮更好点。 | 单页布局、按钮主次、交互状态和窄屏适配建议。 |
| 找三个弓手素材，先看授权，暂不下载。 | 素材编号、用途和待核实的许可。 |

目录检索免费，取得策划和目标详情等可能消耗积分，一条需求可能调用多个工具。详见[计费说明](https://mcp.uuu9.com/pricing)。

## 手动添加服务

名称填 `U9-Game-MCP`，传输方式选 **Streamable HTTP**，认证选 **OAuth** 并留空自定义请求头。复制以下服务地址。

```text
https://mcp.uuu9.com/mcp
```

<details>
<summary><strong>Codex</strong> · CLI 命令与 TOML 配置</summary>

在 Codex 设置中添加远程 MCP 服务器，或运行以下命令。

```sh
codex mcp add U9-Game-MCP --url https://mcp.uuu9.com/mcp
```

如果浏览器没有打开，运行 `codex mcp login U9-Game-MCP`。手动编辑时，将 [TOML 示例](clients/codex.toml) 合并到 `~/.codex/config.toml`。

</details>

<details>
<summary><strong>Cursor</strong> · 项目配置</summary>

将 [Cursor 配置](clients/cursor.json) 合并到项目的 `.cursor/mcp.json`。已有 `mcpServers` 时只添加其中的 `U9-Game-MCP` 条目，保存后在 MCP 设置中启用并连接。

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
<summary><strong>Claude Code</strong> · CLI 命令与项目配置</summary>

在项目目录运行以下命令。

```sh
claude mcp add --transport http U9-Game-MCP https://mcp.uuu9.com/mcp
```

在 Claude Code 中输入 `/mcp`，选择该服务并登录。团队共享配置见 [项目级 .mcp.json 示例](clients/claude-code.json) 和 [Claude Code 文档](https://code.claude.com/docs/en/mcp)。

</details>

## 用一个赛车结算页试试

**玩家刚打破个人纪录，领奖时却断网了。** 怎样让他既看清新成绩，又知道奖励有没有到账？下面三条提示词可以在同一段对话里依次使用。筛选候选免费，取得设计方案会用到积分。

**第一步 · 找同类游戏的做法**

```text
用 U9 找 3 款不同赛车游戏的横屏结算页，比较名次、用时、新纪录和奖励的呈现顺序。
给出游戏名和页面编号。截图看不出的交互标为待验证。
```

**第二步 · 给自己的游戏做方案**

```text
用 plan_ui_kit 为我的横屏赛车游戏设计结算页。新纪录要一眼可见，“再来一局”是主操作。
分别写出领奖中、到账、断网三种状态的按钮文案和反馈，附 Unity 组件层级建议。
```

**第三步 · 把方案变成可检查的行为**

```text
用 U9 的试玩验收 Skills 把上面的方案整理成测试用例，覆盖连续点击、断网重连和重新进入结算页。
每条都写出初始状态、玩家操作和预期结果，重点检查奖励是否重复发放。
```

**验收用例示例**

| 初始状态 | 玩家操作 | 预期结果 |
| --- | --- | --- |
| 本局刷新纪录，领奖请求已发出，尚未收到回执 | 断网后重连，再点一次领取 | 新纪录仍可见。先核对本局领奖状态，已到账就显示「已领取」，奖励只计入一次。 |

[查看官网的赛车结算、角色装备、消除关卡和游戏商城拆解 →](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#scenarios)

## 更多可以直接复制的需求

**找音效 · 免费查询**

```text
用 U9 找 3 个适合小机器人走在金属地板上的脚步音效。
列出来源、许可与署名要求，许可不明的标为待核实，先不要下载。
```

**做整游策划 · 需积分**

```text
用 U9 的 plan_game_design 讨论一款单指解谜游戏。玩家在暴风雨中修理灯塔，
第一关 60 秒内要把光束对准救援船。讲清第一次触碰、成功反馈和失败后怎样重试。
先给文字草案和开发顺序，等我确认后再制作。
```

## U9 里有什么

| 产品能力 | 你可以用它做什么 | 常用工具 |
| --- | --- | --- |
| **游戏与界面参考库** | 按品类、平台和横竖屏找游戏，比较战斗 HUD、商城、背包、关卡结算等页面，保留出处和页面编号 | `find_best_references` · `search_archived_games` · `search_archived_screens` |
| **截图与设计规格** | 对照参考图查看组件层级、颜色、字号、间距和九宫格参数，按需读取 Web、Cocos 或 Unity 规格 | `get_screen_image` · `get_screen_spec` |
| **风格与交互分析** | 找出多页共用的控件，梳理按钮状态和页面跳转，比较同类游戏的布局规律 | `get_game_style` · `get_game_flow` · `get_pattern_summary` |
| **单页 UI 设计** | 把“购买失败后保留已选商品”写成具体的弹窗层级、按钮反馈、重试流程和验收条件 | `plan_ui_kit` |
| **整款游戏策划** | 从一句创意开始，梳理核心操作、首局节奏、逐屏参考、关卡目标和资产清单，确认方案后再推进开发 | `plan_game_design` |
| **动效与素材库** | 回看奖励到账、菜单展开等动效，查找图标、精灵、特效和音效，核对来源与许可 | `search_animations` · `list_assets` · `get_asset` |
| **行业 Skills 与引擎指南** | 查找游戏手感、关卡设计、性能优化和试玩验收方法，结合引擎文档与示例确定实现步骤 | `list_skills` · `get_skill` · `get_game_development_context` |

引擎指南涵盖 **Unity、Unreal Engine、Cocos Creator、Godot、LayaAir、GameMaker、Defold、Phaser、Construct 3**。游戏数量指目录规模，各款游戏可用的截图、动效和设计规格不同。可用 `get_catalog` 查看当前可查的界面分类和数量。

## 积分、接口与常见问题

- **哪些操作免费？** 连接、查目录、逐层筛选候选均免费。取得具体策划、布局、按钮、原图、统计分析、引擎指导、行业技能正文或可用的素材和动效链接，每次工具调用扣 1 分。无匹配、失败、仅澄清免费，一次对话可能调用多次。[查看计费与估算](https://mcp.uuu9.com/pricing?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp#features)
- **怎样接入自己的程序？** 查看 [Python 示例与 15 组工具参数](examples/README.md)。本版提供 32 个工具。连接后用 `tools/list` 核对可用工具和参数。
- **授权失败或出现 401？** 检查地址末尾的 `/mcp`，移除这项服务旧的手动令牌设置，重新登录。可在[安装页](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp)查看连接状态。
- **出现 429？** 按 `Retry-After` 指示的时间等待后重试。
- **怎样断开连接？** 在 U9「账号中心 → 访问凭证」撤销指定客户端的授权。令牌请勿放进仓库、截图或 Issue。

本仓库提供远程 MCP 的接入配置、示例代码和使用说明。游戏画面用于设计研究，使用素材前请核对各自的授权范围及署名要求。

**[立即接入 U9 游戏开发 MCP →](https://mcp.uuu9.com/install?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp)** · [官网](https://mcp.uuu9.com/?utm_source=github&utm_medium=referral&utm_campaign=u9_game_mcp) · [English](README.md)
