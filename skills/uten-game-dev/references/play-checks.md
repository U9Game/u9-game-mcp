# 逐项验证玩家动作

先运行 `python scripts/play_checks.py --examples` 可看四类检查各一组正反例，包含输入和检出的具体问题。这批合成数据只演示判定，不写入验收记录，不能替代实机。

处理按住释放、格挡、节奏等玩法时，按目标设备和关卡难度先给出希望保留的操作余量。可为每组 timing 设 `min_span_ms`，单位毫秒。脚本报告相邻成功样本的最大跨度，遇到失败样本就分段。过窄时先加密采样，再判断是否需扩大窗口。未采样处仍未知。无时间限制的选择操作无需此项。点选目标单独用 targets 验证。

先看本作的 `recipe.json`。将玩家真正反复做的动作分别列成任务。先用短关卡或最小场景测一次，修正后再扩内容。沿用同一输入序列重测，旧失败记录单独保留。

在 Skill 目录运行下面两步。如果 `game_progress.py --init` 已经生成了 `play-checks.json`，直接复用它，跳过第一步。用真实输入试玩，将测得的数据和截图路径写进项目里的 `play-checks.json`。截图核验使用 Pillow。全程离线。

~~~sh
python scripts/play_checks.py --project GAME --init
python scripts/play_checks.py --project GAME
~~~

有 `recipe.json` 时，脚本使用其中的 `actions[].id`、`states` 和 `checks`。自定义配方用项目内相对路径 `--recipe qa/recipe.json`。无配方时可用 `--actions reveal choose` 声明动作，`--checks targets strategy` 添加共同检查。两步都传相同参数。每项只选适用的检查，已有配方声明的项目无法靠删掉证据行跳过。无时限叙事只检查核心动作和画面，经营可测点击和收益，实时格挡可测碰撞和时机。

## 最短记录

~~~json
{
  "version": 1,
  "actions": [{
    "id": "reveal",
    "checks": [],
    "input": "点左页封蜡",
    "frames": {"before":"qa/封口.png", "after":"qa/展开.png"},
    "observed": "封蜡破开，地图露出渡口位置"
  }],
  "review": {
    "reviewer": "制作模型目检",
    "style": "墨线粗细和纸张光源在地图与按钮上相同",
    "readability": "遮掉文字仍能看出封蜡碎片与露出的渡口",
    "accepted": true
  }
}
~~~

每项需要同视口的动作前后截图。配方里另有 `impact`、`preview` 等中间状态时，在 `frames` 中补同名实机截图。循环动作取发生变化的一刻，不能把同一张截图当不同动作的结果。截图必须在项目内，使用 PNG、JPEG 或 WebP。相同像素即便文件名不同也会被识别。按实际操作者填写复核来源，模型目检、真人盲测分别标明。未观察留空，发现瑕疵就记 `accepted: false` 并写明位置。脚本只能核对记录与可计算事实，无法证明截图来源或代替审美判断。

## 动作行中的专项记录

- `geometry` 检查轮廓、支撑点或碰撞。所有量使用同一坐标系，向右向下为正。矩形按左上右下边界写，右边和下边不计入内部。用 `state` 绑定同一时刻的实机画面。示例 `"geometry":[{"state":"impact","bounds":[21,40,70,93],"floor":93,"foot":92,"ceiling":36,"tolerance":2}]`。只在脚应着地时填 `foot`。俯视物体碰撞可去掉地面与顶线，改填 `"collider":[22,43,68,92],"obstacle":[65,51,90,99],"hit":true`。这里按轴对齐包围盒检查，适用于规则矩形。复杂形状取实际接触部位，另用引擎复核。只检测一个有效接触瞬间，避开无敌期或非阻挡装饰。
- 可用透明角色层 `"mask":"qa/body.png"` 自动量轮廓，覆盖手填的 `bounds`。图集另给 `"crop":[320,0,160,170]`，依次为起点 x、y 和宽、高。地面等数值改用切片内像素。透明度至少 128 的区域算主体。剔除影子和粒子，容差按轮廓描边和采样误差设置。检查到穿地先看姿势和锚点，再看引擎缩放。检查到判定不符先核对碰撞发生的物理步。
- `targets` 检查点击区域。示例 `"targets":[{"rect":[10,20,90,60],"edge":2,"taps":[[89,42,true],[91,42,false]]}]`。每项分别是预期矩形、探测距离、实际点按的 x、y 和是否命中。用同一个视口的坐标，至少实测紧贴边缘的内外两点。错位时检查缩放、安全区、遮挡和事件层。
- `timing` 对多个速度或场景独立测量。每个样本填写类型、相对共同参考时刻的有符号毫秒、预期成功、实际成功。若记录为提前量，用负值转换。按照实测时钟写，不要把预设延迟当成实际按下时间。每轮恢复同一起点，预先规定什么算成功。连按测试的布尔值可表示第二次是否触发。逐步向两侧扩展直到测出成功与失败交界，再缩小步长。只存在一个测试场景时，删去第二组，在动作行上说明 `single_scene_reason`。没有时限的动作无需声明 timing。

~~~json
{
  "timing": [
    {"scene":"重击","samples":[["early",-130,false,false],["early",-40,true,true],["nominal",0,true,true],["late",35,false,false],["repeat",8,false,false],["wrong",0,false,false],["jitter",13,true,true]]},
    {"scene":"连击","samples":[["early",-90,false,false],["nominal",0,true,true],["late",20,false,false],["repeat",12,false,false],["wrong",0,false,false],["jitter",6,true,true]]}
  ]
}
~~~

`timing_windows` 按动作和场景给出成功样本 `accepted_ms` 及相邻结果改变的区间 `transitions_ms`。未测的范围保持未知。若慢速场景反而更苛刻，检查预警起点、移动距离、障碍宽度和动作生效时间。若边界随帧率漂移，检查输入队列及更新顺序。

已有 JavaScript 试玩驱动时，可在驱动里将原始日志转为检测样本。输入时间和参考时刻取同一游戏时钟，预期值由关卡设计事先给出。保留原始布尔值，字符串或空值不会通过。

~~~js
const toSamples = trials => trials.map(t => [
  t.kind, t.inputTimeMs - t.referenceTimeMs, t.expected, t.actual
])
~~~

## 整局策略对照

选择 `strategy` 时，顶层只需一组。两种尝试都达到本作目标，保留不同操作与同一起点的可比指标。用时、资源、可选收集或代价都可作为指标。被动失败不能充当第二种成功玩法。若规则允许多种等价解，在同一对象的 `equivalent_reason` 里写明设计意图以及不同路径的可见差异。否则检查额外选择是否有实际收益。

~~~json
{
  "strategy": {
    "start":"相同的首日库存和订单",
    "metric":"收摊剩余金币",
    "routes":[
      {"inputs":"按来客顺序出售","success":true,"value":12},
      {"inputs":"预留原料完成组合订单","success":true,"value":18}
    ]
  }
}
~~~

可让已有测试驱动从浏览器或引擎导出上述 JSON。无需改变游戏规则或引入运行时依赖。先保存原始按键时间与截图，复测另存。退出 0 表示申报范围内记录通过，1 表示材料不全或有错误，2 表示参数、路径或初始化出错。报告区分 `incomplete` 和 `fail`，同时列出缺口。
