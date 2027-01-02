# 核对知识采用后的实际效果

只选一条与本轮核心问题相关、能隔离验证的做法。先约定输入、成功判据、指标方向和不能退步的行为。记录旧实现与基准，再应用规则，最后用相同设备、种子、操作轨迹和采样方式重测。保留失败样本。禁止事后补造旧数据。首次成品没有对照时，可以在两份本地构建中只开关这一项改动。

在 Skill 目录执行。进度脚本已创建模板时跳过初始化。

~~~sh
python scripts/knowledge_effect.py --project GAME --init
python scripts/knowledge_effect.py --project GAME
~~~

## 一条记录

编辑 `GAME/knowledge-effects.json`。所有文件路径相对于 GAME。将 `id` 与 `progress.json` 的知识条目对应。下面仅演示字段，换成实际响应、改动和测试文件。

~~~json
{
  "version": 1,
  "items": [{
    "id": "choose-target",
    "decision": "adopted",
    "source": "work/skills.json",
    "card": "用返回的实际卡片ID替换",
    "change": "让可见轮廓和点击热区使用同一缩放比例",
    "implementation": "game/input.js",
    "binding": "targetSize = paintedWidth * scale",
    "before": "work/before.json",
    "after": "work/after.json",
    "metric": "correct",
    "direction": "higher",
    "guards": [{"metric":"false_hits","direction":"lower"}]
  }]
}
~~~

- `source` 保存获准使用的免费 `list_skills` 结构化响应。只保留结果数据，勿含请求头、令牌和凭据。用 `application_cards[].id` 作为 `card`，方向与卡片一致。若采用 `practice_checks` 或本地指南，去掉 `card`，改填 `quote`，逐字摘录来源中至少 6 个字符的具体做法。本地规则在项目内保留获准的 Markdown 或文本副本。
- `binding` 用本次新增且能定位改动的真实代码或配置片段，至少 4 个字符。修改跨多个文件时可以用同样规则构建的文本合并快照，保持新旧文件顺序一致。
- `candidate` 和 `rejected` 保留来源及 `reason`，不算已采用。若没有采用任何条目，填写顶层 `no_adoption_reason`，删除空白模板行。无候选时用空数组。仅有实现时用 `adopted`，缺前后数据会显示待实测。

## 让测试驱动直接记录

若实践卡含有 `guard`，请将该副作用转换为可测量的守护指标，写入 `guards`。缺少该指标或前后数值时，不能认作实测改善。

先把旧实现原样保存为 `work/original.js` 并从该版本取得真实测量。用测试驱动在每次测量时写一个新文件。下例中的 `run_cases` 由实际游戏的测试驱动实现，返回按用例名称索引的数值，例如每个触点的正确选择次数和误选次数。将本 Skill 的 `scripts` 加入测试进程的模块路径即可调用。

~~~python
from pathlib import Path
import json
from knowledge_effect import measurement

def capture(project, implementation, output, run_cases):
    rows = run_cases()
    data = measurement(project, implementation, "390x844, seed 4, tap sequence v1", rows)
    with (Path(project) / output).open("x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False)

# 旧版运行时
# capture(project, "work/original.js", "work/before.json", run_cases)
# 新版运行时
# capture(project, "game/input.js", "work/after.json", run_cases)
~~~

两个文件都含 `implementation`、`sha256`、非空 `conditions` 文本、`cases`。例如 `"cases":{"left":{"correct":8,"false_hits":1},"right":{"correct":9,"false_hits":0}}`。各次测试应有相同用例和尝试次数。保留原始轨迹或盲评表，勿把示例数字用于项目。

## 解读结果

每个用例等权，主指标以均值比较，`delta` 始终为后测减前测，`higher` 越大越好，`lower` 越小越好。可在指标上设非负绝对容差 `epsilon`，默认 0。任一守护用例超出容差并变差，整体记变差。检查 `worse` 列出的个别退步。美术可用同一批匿名画面的可读性评分，并守护遮挡率、误触等。像素变化本身不能证明画面更美。

退出码 0 表示记录完整且无已检出的退步，含有理由的未采用和实测持平。只有 `improved` 计作实测改善。1 表示证据不足或退步，2 表示初始化或参数错误。脚本核对文件、摘要和配对数据，不运行游戏，也无法独立证明采集真实性或因果关系。
