# UTen Game MCP · 游戏设计与开发助手

[English](README.en.md) · **[选择客户端，接入 UTen](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)** · [观看演示](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#demo) · [功能与积分](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#features)

> “竖屏跑酷的结算页要放成绩、新纪录、奖励和再来一局。玩家只看一眼，最先应该看到什么？”

把 [UTen](https://game.uten.cn/?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp) 接到 Codex、Cursor 或 Claude Code 后，你可以在开发对话里查游戏界面、比较布局、拆解组件，再把设计整理成可实现的交互和验收清单。

| 你想做什么 | 可以让 AI 交付什么 |
| --- | --- |
| 研究同类游戏 | 对照不同游戏的 HUD、商城或结算页，列出参考来源和布局差异 |
| 设计一个界面 | 按钮层级、尺寸建议、交互状态和异常恢复步骤 |
| 策划一款游戏 | 首局目标、操作循环、关卡节奏、素材需求和开发顺序 |
| 查开发资料 | 对应引擎的开发指南、行业 Skills、动效参考与素材许可 |

## 快速接入

UTen 通过远程 MCP 提供服务。**只需添加服务地址，无需克隆仓库或部署后端。** 首次登录需要可接收短信的中国大陆手机号。

1. 打开 **[官网安装页](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)**，选择客户端，复制安装提示词发给 AI。也可以按下方说明手动添加。
2. 在浏览器核对 UTen 账号和客户端，点击「允许连接」。使用 OAuth 时，认证栏留空。
3. 回到客户端，在新对话中发送下面这句话。能看到工具返回的技能目录或匹配结果，就说明调用已连通。

```text
只调用 UTen 的 list_skills，搜索“游戏手感”，最多列出 3 个技能名称和用途。不要调用其他工具。
```

**这一步不扣 UTen 积分。** 如果已经有同地址的服务（例如 `uten`），直接登录即可，避免重复添加。

### 手动配置

| 设置项 | 填写内容 |
| --- | --- |
| 名称 | `UTen-Game-MCP` |
| 传输方式 | `Streamable HTTP` |
| 服务地址 | `https://game.uten.cn/mcp` |
| 认证 | OAuth 浏览器登录 |

**Codex**

在设置的 MCP 服务器列表添加上面的远程服务，或运行以下命令。也可将 [TOML 配置](clients/codex.toml) 合并到 `~/.codex/config.toml`。

```sh
codex mcp add UTen-Game-MCP --url https://game.uten.cn/mcp
```

如果浏览器没有打开，运行 `codex mcp login UTen-Game-MCP`。

**Cursor**

将 [Cursor 配置](clients/cursor.json) 合并到项目的 `.cursor/mcp.json`。如果已有 `mcpServers`，只添加其中的 `UTen-Game-MCP` 条目。保存后在 MCP 设置中启用并连接。

```json
{
  "mcpServers": {
    "UTen-Game-MCP": {
      "url": "https://game.uten.cn/mcp"
    }
  }
}
```

**Claude Code**

在项目目录运行下方命令，然后在 Claude Code 中输入 `/mcp`，选择该服务并登录。团队共享配置可参考 [项目级 .mcp.json](clients/claude-code.json) 和 [Claude Code 文档](https://code.claude.com/docs/en/mcp)。

```sh
claude mcp add --transport http UTen-Game-MCP https://game.uten.cn/mcp
```

**其他客户端**　[WorkBuddy](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#workbuddy) · [Google Antigravity](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#antigravity) · [通用 MCP 指南](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#generic)

## 试试这些问题

连接、查看工具列表、查询 Skills、动效和素材包不扣 UTen 积分。界面检索、读取规格和设计规划等工具可能消耗积分，**一次对话可能调用多个工具**。详见[功能与计费](https://game.uten.cn/pricing?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp#features)。

### 找到可用的音效素材 · 免费查询

```text
用 UTen 查找“脚步声”音效，最多给我 3 个候选。列出来源、许可和署名要求。
如果许可不明就标记待核实，先不要下载。
```

### 比较三种结算页 · 需积分

```text
用 UTen 查 3 款不同游戏的竖屏结算页，按成绩、奖励、继续按钮做一张对照表。
每一行标出游戏名和页面编号。查不到的信息留空，把设计建议单独列出。
```

### 设计单页 · 需积分

```text
用 UTen 的 plan_ui_kit 设计竖屏跑酷结算页。玩家单手操作，最常用的是“再来一局”。
分别说明普通成绩、打破纪录、奖励领取失败时画面怎么变，最后给出 3 条验收用例。
```

### 讨论首关 · 需积分

```text
用 UTen 的 plan_game_design 讨论一款修理灯塔的单指解谜游戏。
首关限时 60 秒。写清第一次点击、成功反馈和失败后的恢复方式。只聊文字草案，先不生成文件或代码。
```

## 接口与排查

- **接入自己的程序**　[Python 示例与工具参数](examples/README.md) 支持检查公开连接信息、列出工具和查询技能。实际可用工具和参数以连接后返回的 `tools/list` 为准。
- **无法登录或出现 401**　确认地址以 `/mcp` 结尾。切换到网页登录前，先移除该服务旧的手动令牌设置，再重新连接。可在[安装页](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)查看连接状态。
- **提示 429**　按响应里的 `Retry-After` 等待后再试。积分不足时仍可先查 Skills。
- **断开连接**　在 UTen「账号中心 → 访问凭证」中撤销指定客户端的授权。请勿在配置文件、Issue 或截图中公开令牌。

本仓库仅提供远程 MCP 接入配置、示例代码与使用说明。参考画面用于设计研究，素材的可用范围与署名要求以各自许可为准。

**[接入 UTen Game MCP →](https://game.uten.cn/install?utm_source=github&utm_medium=referral&utm_campaign=uten_game_mcp)**
