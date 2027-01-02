# 先把玩家会反复做的动作做对

对实际制作任务，先划出一个能在目标设备上操作的最小片段。画面主体可以是人物、载具、棋盘、订单、材料或选择对象。用同一段真实输入检查规则和画面。保留用户指定的风格、设备、素材边界与预算。

## 只选择一种生成草案的方式

在 Skill 目录执行。下列首条命令适合整游，GAME 是已存在的本地项目目录。它同时保留常规查询标记。下两条是独立使用脚本的例子，不需要重复执行。脚本只在本机生成文字草案。未给 **--out** 时输出到终端，指定的文件必须尚不存在。不要把凭证或账号信息放入输入。

~~~sh
python scripts/game_progress.py --project GAME --preflight --goal "竖屏触控，经营农场，播种、浇水、收获，再定价出售"
python scripts/build_recipe.py --plan REV/plan.json --out GAME/recipe.json
python scripts/build_recipe.py --goal "给玩具调色" --subject "玩具" --action "混色" --action "涂刷" --art code
~~~

- **核实核心动作。** 草案按短语匹配。逐项对照原需求和已确认玩法，纠正否定、近义、隐含操作和多义词。不能把触控说明、测试接口或交付动作当玩法。未匹配返回 **needs_actions**。模型自行补充实际动作，不虚构操作。多个 **--action** 替换推断的清单，保留每个独立动作。**--plan** 只读明确的目标或玩法循环，**--goal** 优先。已有 recipe.json 时先看差异，在当前需求内编辑。
- **核实场景。** 横屏与侧视分开记录。**--subject**、**--camera**、**--device** 可覆盖推测。多设备在 devices 数组内逐项补齐。3D 优先真实几何、动作和镜头。2D 工具仅在合用时选用。
- **核实来源。** **--art** 可取 auto、original、code、existing、no-generation。已有素材限定下只使用获准文件。禁止生成时不生成。原创限定下不挪用现成美术。用户的明确限制优先于任何推断。if_permitted 只表示有条件的可选路线，不代表已授权。沿用原有查询、参考绑定、供应商与付费规则。
- **先修正再初始化。** actions 每行一个可观察状态变化，保留唯一 id、label、物件 object 和 states（至少 before、after，按需加入关键时刻）。checks 按实情选择 geometry、timing、targets、strategy。纯选择玩法不强求碰撞或速度。无指针的操作不测点按热区。相同行为不重复登记。跳过路障只需一次跳跃，独立闪避键另列。自定义动作可按下方格式加入数组。不要在测后删除未通过的检查。

~~~json
{"id":"pour","label":"倾倒","object":"量杯","states":["before","stream","after"],"checks":["targets"],"implement":"先校验接收容器剩余空间，再转移水量。","example":"两杯总量守恒。","counterexample":"拖到杯外仍扣水。","test":"分别拖至杯沿内外，核对总量。","repair":"按目标热区提交一次有效转移。"}
~~~

## 从空白到第一轮实机

1. **先做主体。** 写清目标视角、真实显示尺寸、轮廓、接触点、光源和状态差异。在同一画幅先排主体、下一个目标和移动空间。用真实尺寸试一次。只有一次可用生图时，把它优先给最常出现、最难准确表现的主体或物件状态。没有生成权限就用允许的制作路线。动作角色先锁定同一造型与尺度，画出方向明确的着力、经过、接触与恢复，空中动作区分上升与落地。棋子或货物则表现选中、预览、成功和拒绝等真实状态。不要照搬固定帧数。
2. **将图接入游戏。** 从已核对的本地 uten-2d-art 目录查看 GUIDE.md。recipe.tools 中每一项是一个组名和工具名，可用下方命令查参数。以实际来源决定是否切片。按实测矩形取图，统一枢轴，检查透明边与裁断，将帧、时序和事件写入实际播放的动画。程序绘制时用相同标准核对部件位置与动作状态。单纯把完成品截图回切不能代替这一步。
3. **做一次有效操作和一次反例。** 每个动作的 implement、example、counterexample、test 和 repair 给出起点。按项目重写成可观察的预期。碰撞类在最窄位置比较主体轮廓、判定范围和接触面。时序类按每段速度测最早、最晚可成功时刻，另测连按、晚按、错按和扰动。目标类测试边缘内外与取消。策略类用相同初始状态比较两种可行决策的成本和收益。角色或场景遮住动作就先改姿势和构图，轨迹已错开仍受击则查更新顺序与碰撞。修后重放相同输入。
4. **再做完整场景。** 从主体提取色板、材质与轮廓规律，同一方向扩展场景、道具和界面。重新测试首轮、变化最大的一段及窄屏。暗示操作的颜色或图形在实物、按钮和反馈中保持一致。去掉文案检查能否读懂状态，恢复文字后再测触控和遮挡。

~~~sh
python studio.py forge sprite painted_motion --help
python studio.py forge sprite assemble_frames --help
python studio.py forge sprite build_animation_clips --help
python studio.py forge map extract_prop_pack --help
python studio.py forge map conform_background --help
python studio.py forge map validate_layout --help
~~~

地图连通性、素材切片、输入效果分别核对。保留运行中可见的正确画面、失败画面、复测和未解决缺口。按主流程初始化后填写 [实机检查](play-checks.md)。完成度只能来自本作真实记录。
