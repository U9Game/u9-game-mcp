# 先做出能看懂、能操作的一帧

## One scene at two scales

先拿实机中的一个动作打样。画面里同时出现主体、它接触的物体、承托面和动作后果。记录在 `recipe.json` 的 `art_direction`。把成品缩到手机宽度看第一眼，再按原尺寸看接缝。挑一个最破坏可信感的问题重做。用同机位、同动作的两帧核对。

- **造型和材质。** 先定大轮廓和负形，再做中型结构，最后点缀缝线、缺口、雕花或反光。为焦点物件挑两种受光不同的材料，展示结构如何连接，例如紧固件、关节和受力边。借世界中的形状设计操作标记。避免每一层使用同等粗细的描边、同等亮度的光晕或均匀铺噪点。简约画风保留留白与克制。
- **把角色放进现场。** 先固定视平线、透视、主光和环境色。在主体和一件相邻道具的同侧安排受光边，在背光侧给一点场景反色。接触处阴影最紧，悬空时放松并偏移。脚、支点或容器底贴合承托面，穿过前景时遵守遮挡顺序。换方向时保留光源的世界方向，别连高光一起镜像。移动镜头核对近、中、远层关系。
- **让动作可读。** 先用三幅剪影区分准备、受力和结果。接触帧让受力点吻合，动作驱动衣物、器物、碎屑或液面延迟响应。确认和失误给不同的形变与恢复轨迹。无角色时用棋子朝向、机关开合、连线、格位或资源流动承接表演。胜负应改变世界、角色姿势或已获得的实物。
- **按预算保持同源。** 可以生成图像时，优先解决最难画的主体和场景如何同框。只允许一次时，可在同一张原图分区安排完整独立主体、干净环境和道具，留出切片缓冲。按实际分区核对透明边缘、尺度与锚点。背景不能残留第二个主角。另做资产时复用原样张的局部、镜头和材料描述。代码绘图复用曲线、纹样、色阶、阴影和关节系统，主体与场景都做到同一细节层级。像素画统一像素单位和阴影阶数，3D 在真实相机、共享布光与曝光下检查。
- **面向小屏重新构图。** 本机截图分别看主角脸部或关键结构是否被切断、目标和反馈是否有空隙、按钮文字有没有挤压安全区。UI 只保留本轮决定所需的信息。动效最亮的一帧也要能看到下一步，结束后回到干净的可操作状态。

用 [同屏复核](art-review.md) 保存可核查画面。材质差异可能是主动选择，例如玻璃指针与磨砂木盘。解释这种对比带来的辨认收益。检查工具不会因为两块区域颜色接近就判定画风一致。

## 原创制作流程

整游或单页实际制作时读。正式评审只取构图和清单，按评审预算执行。用户的画风、素材、引擎和禁用要求优先。下文的画幅、角度、颜色和格数都是可替换示例。

1. 看绑定图片，指出一处只有看图才能发现的物件关系。仅布局参考只借空间。参考图不算生产资产，即使有图也要多用本作美术和游戏资产。先核对自有、授权库存和 material_set，按实际缺口把下方句子填成自己的出图提示，交给可用的原生绘图能力。缺失就明确列出，不自动付费。
2. 先画空间。镜头从哪里看，玩家在碰什么，接触线在画面多高，光从哪里来，哪些地方要空出来。近景操作面延伸至构图边缘，别另盖纯色板。以实图量落点，让脚踩地、手搭台、工具压住物件，画接触影与局部反光。另排窄屏镜头，不能整张缩小留一片空天。三维按真实模型、材质、镜头与灯光落地。
3. 将玩法动词拆成可以画出的前后状态。同一实物的轮廓和配色从需求、可点对象一直保留到操作结果。变化画在物件上。需要的角色、工具、道具和反馈分层，重要选择各有专属图。游戏资产要在操作时仍看得见。
4. 另画标题字或世界内招牌、读数符号、操作件、面板骨架和状态图。让造型来自本作器物，读数、按钮和锁定提示一眼不同。准确核字，错字用授权字形重排。动态数字与短标签分层。代码负责状态、热区、排字、动画与特效。禁止用重复网页卡片、圆角文字条、表情或整图热点交差。
5. 合入真实引擎后截首个可操作帧、操作结果、关键弹层与窄屏。遮掉字，能否从图看出谁要什么、哪里能动、发生了什么？检查穿帮、切边、主次、材质和小尺寸识别。失败就重画或重新装配再截图。报告将参考依据、采用或补画的文件、绑定位置与实机画面分开列。

## 第一眼先看哪里

先给本作写一句画面目标，点出核心动作、辨识度最高的轮廓和下一处落点。把这些写进具体图层的出图词。让主光、材质细节和明暗反差服务这个动作。背景可以丰富，别让背景的细小反差盖过主体。保留能看清轮廓的静区。沿用用户画风，极简或低饱和同样可以有强焦点。

经营看需求和生产的联系，动作看姿态、危险和腾挪空间，解谜看棋面、落点和状态差，探索看地标和路径。只用本作有的玩法。首帧缩到四分之一，先问最先看到的东西是否值得玩家看。若按钮比主角更抢眼、都在重复同一姿态或看不出动线，换一种大小关系、取景与光色再比较。进游戏后复核角色是否站稳、状态变化是否仍在原物件上、窄屏是否读得懂。

图集检查默认保留透明边。目视确认极淡噪点时才试 `scripts/icon_sheet.py --alpha-floor 8`，仅改变测量，原始边缘记录在 raw_bbox 和 raw_edge_touch。anchor_px 是单格内最低有效行的支撑中点，带投影或悬空的对象须手工校准。真实切边要重画或重新切分。

## 可直接改写的原文

来自 [Agent Sprite Forge v1.2.1](https://github.com/0x0funky/agent-sprite-forge/tree/b04eff2879d7197150dc0cc62ced638d3f0ddeb8/.agents/skills/generate2dmap)。以下原文按末尾 MIT 许可复用。按任务选用，替换尖括号与花括号，删掉冲突项。优先原生透明；仅在工具不支持且能正确去底时才用画面中没有的纯色。按输出实测切分，不按预设网格盲切。

### 环境 · references/hd2d-plates.md

~~~text
Use case: <battle backdrop | story scene>. One finished <style> painting, <W>x<H>, fixed camera seen from about
<20> degrees above the ground, no characters. Scene: <place, time of day, light, palette, landmarks>.
<paste prompt-block.txt here>
The attached layout guide is geometry only. Exact art style from the attached accepted master, if any.
No text, UI, labels, borders or watermark.
~~~

### 道具与状态 · references/prop-pack-contract.md

~~~text
Create one <ROWS>x<COLS> prop sheet for a <top-down RPG | side-view 2D> game, row-major:
1. <prop>  2. <prop>  ...
Same biome, palette, light, camera and scale for every prop; complete silhouettes.
Each prop sits fully inside the central 50-60% of its own cell, with empty background on all four sides.
No branch, roof, glow, smoke, shadow or fragment touches or crosses a cell edge.
Background: <real transparency | 100% flat #FF00FF magenta, no gradient, texture, shadow or floor>.
No text, labels, UI, watermark, grid lines, borders or guide marks.
~~~

### 角色 · scripts/scene_words.py

~~~text
One single figure for a game, the whole body in the picture: {shows}
It is seen from the side and a little from the front and faces {facing}. All feet stand on one ground line near the lower edge, with empty space on every side; nothing is cut off. No ground, no shadow, no other figure. Behind it is {ground}.
~~~

### 界面部件 · scripts/scene_words.py

~~~text
Parts of a game's interface, each alone, with wide empty space all round; none touches another or the edge of the picture: {shows}
The inner field of every board is calm and of one tone, so that letters can be read on it. Behind them is {ground}.
~~~

## 一次实测的写法

以下摘自同题盲测 Forge 侧模型实际写出的提示词，并非上游固定指令。学习镜头、接触、工艺和留白的描述精度；别把夜市、固定数量或同一美术风格带到下一款游戏。图标和题字可分图制作，单独核查可读性。

- market.txt — View from inside a street food kiosk looking out, straight-on eye level symmetrical perspective.
- market.txt — The middle of the street, center 70% width from 36 to 59% height should be medium-dark atmospheric soft hazy blue purple with warm highlights, a clear space for guests to be added later.
- market.txt — From exactly 59% down to the bottom edge is a broad empty flat horizontal wooden counter in foreground going all the way across full width. View down onto its tabletop gently sloping towards the viewer. Rich warm reddish honey chestnut planks, horizontal seams, chunky handpainted wood grain, golden edge light and amber reflected glow.
- guests.txt — Each is a half-body portrait of a plump round little animal spirit excited to eat at a BBQ stall with two small paws held in front below its chin as if resting on a counter, bottom of the body rounded off, no legs.
- food.txt — TOP HALF: ONE extremely wide rectangular traditional tabletop Japanese charcoal BBQ grill, centered spanning almost the entire width, aspect ratio 3.6 to 1. Viewed from front and above at 45 degrees
- ui.txt — TOP HALF of image: a single large beautiful custom hand-lettered Chinese LOGO reading exactly "妖怪夜市" in ONE horizontal line of just FOUR big characters.
- ui.txt — Each icon in highly polished anime game illustration style with bold smooth thick dark plum outlines, cel shaded rich colors, soft gradients and bright highlights. No words or numbers in lower half.

## 上游许可

MIT License

Copyright (c) 2026 0x0funky

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
