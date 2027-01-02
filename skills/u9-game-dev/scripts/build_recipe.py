"""Draft an editable production recipe. Python 3.9+, no network or game execution.
Explicit actions replace guesses. These suggestions are not test evidence.
"""
import argparse
from collections import namedtuple
import json
from pathlib import Path
import re
import sys
import unicodedata


# Each rule is one interaction, not an entire genre. Keep mixed mechanics.
Rule = namedtuple("Rule", "label pattern subject checks middle implement good bad test repair")
RULES = {
    "move": Rule("移动", r"奔跑|跑步|跑酷|向[左右前后]跑|走路|行走|移动(?!端|设备|版|平台|网络)|游动|飞行|\b(?:run(?:ner|ning)?|walk(?:ing)?|move(?:ment)?|swim(?:ming)?|fly(?:ing)?)\b",
                 "移动主体", "", "stride", "按位移推进循环，区分着力和换向。", "停下时落点稳定。", "整体平移，四肢僵直。",
                 "两种速度各走一圈，标出支撑点和接触面。", "重排支撑姿势，统一枢轴和步距。"),
    "jump": Rule("跳跃", r"跳跃|起跳|跳过(?!教程|剧情|动画|片头|广告)|腾跃|二段跳|弹跳|\bjump(?:s|ing)?\b",
                 "跳跃主体与落点", "geometry timing", "apex", "按实际高度切换蹬地、上升、下落与着地姿势。", "擦边落地可见支撑。", "脚已过沿仍被撞。",
                 "按速度扫最早和最晚安全起跳，比较两侧一帧。", "核对接触时刻、障碍尺寸和落地范围。"),
    "slide": Rule("滑行", r"滑行|坐滑|下滑过|滑过|下蹲|蹲伏|铲滑|\b(?:slid(?:e|ing)|crouch(?:ing)?)\b",
                  "身体与通道", "geometry timing", "under", "按上下界绘制压低、通过、起身三态。", "肩和手留在通道内。", "判定通过但肢体穿地。",
                  "对照及时、晚按和未按，量最窄处上下净空。", "收臂压肩，校准恢复时机和碰撞体。"),
    "dodge": Rule("闪避", r"闪避|格挡|招架|翻滚|躲避|躲开|避开|弹反|\b(?:dodg(?:e|ing)|evade|parry|avoid(?:ing)?)\b",
                  "受威胁主体与预警", "geometry timing", "evade", "分开预警、有效期和恢复，锁住危险方向。", "末帧避开后仍看得见下一击。", "预警结束后继续追踪。",
                  "在预警内外各试一次，记录首个伤害时刻。", "按最后安全输入反推预警和位移。"),
    "attack": Rule("攻击", r"攻击|反击|斩击|打击|挥剑|近战|首领战|格斗|\b(?:attack(?:s|ing)?|melee|counterattack|boss fight|strike)\b",
                   "攻击者与目标", "timing", "impact", "预备、接触、收招与实际命中事件同步。", "命中一次只扣一次。", "落空也命中或连扣。",
                   "相同位置试命中、挥空、中断与快速连按。", "按动作实例去重，取消失效的打击事件。"),
    "shoot": Rule("射击", r"瞄准|射击|发射|开火|弹幕|(?<!\d )\bfps\b|\b(?:aim(?:ing)?|shoot(?:er|ing)?|fire projectiles?|bullet hell)\b",
                  "发射点与目标", "geometry", "flight", "以实际发射点和轨迹绘制弹道。", "快速弹体击中薄目标。", "隔墙命中或穿透。",
                  "对比中心、擦边、墙后和高速穿越。", "检测上一帧至当前帧的首个交点。"),
    "drive": Rule("驾驶", r"驾驶|开车|竞速|赛车|漂移|换道|转弯|\b(?:rac(?:e|ing)|driv(?:e|ing)|steer|drift)\b",
                  "载具与路径", "geometry timing", "turn", "将速度、转向和前方视距一起校准。", "弯前能看见出口。", "高速时预警刚出现就撞。",
                  "用低速与高速测试进弯时机和两侧边界。", "按制动距离调视距，核对车身扫过的范围。"),
    "collect": Rule("收集", r"收集|拾取|捡起|捡到|采集|\b(?:collect(?:ing)?|pick up|gather(?:ing)?)\b",
                    "拾取物与接收者", "strategy", "", "区分基本收益与可放弃的额外收益。", "主动路线有可解释的回报。", "任意安全操作都自然拿满。",
                    "同一起点对照保守与主动玩法，记录遗漏、成本和总收益。", "调整可选目标位置、机会成本或连续奖励。"),
    "place": Rule("放置", r"塔防|建塔|放置(?!类|游戏|玩法|挂机)|摆放|布置|建造|搭建|拖拽|拖放|拖动|拖到|\b(?:place|drag(?:ging)?|build towers?|tower defen[cs]e)\b",
                  "物件与落点", "targets", "preview", "落位预览和提交共用合法性检查。", "无效落点可撤回。", "放到边界外也扣费。",
                  "在有效区内外、重叠处和取消时核对位置与消耗。", "统一坐标转换，仅成功落位后提交。"),
    "upgrade": Rule("升级", r"升级(?!版本|系统|工具|引擎)|强化|改造|\b(?:upgrad(?:e|ing)|level up)\b",
                    "升级对象与资源", "strategy", "", "预览代价和效果，升级后在原物件显示变化。", "扩产与提质各有用途。", "所有局面都只需点同一项。",
                    "同等资源比较两种投入，测试余额恰好和少一份。", "调整瓶颈与边际收益，保留低成本恢复办法。"),
    "trade": Rule("经营交易", r"经营|进货|出售|买卖|定价|开店|售卖|补货|\b(?:management|tycoon|sell(?:ing)?|restock|pricing|trade)\b",
                  "货品、库存与账款", "strategy", "", "把需求、库存、成本与到账绑定到一次交易。", "缺货可追踪并补救。", "售罄仍收钱。",
                  "同一订单序列比较两种经营决策，核对库存与净收益。", "统一交易提交，明确短缺提示和恢复路径。"),
    "serve": Rule("交付订单", r"接单|交单|交付订单|服务顾客|上菜|送餐|递给|交给顾客|交给客人|\b(?:serve customers?|serve food|fulfi[l]+ orders?)\b",
                  "成品与订单", "targets", "", "让目标订单、实物和交付结果同屏可辨。", "正确对象只结算一次。", "错单也发奖。",
                  "对照正确、错误、过期订单和重复提交。", "按订单与物件身份校验，失败保留可恢复状态。"),
    "make": Rule("制作加工", r"烹饪|做饭|合成(?!器|音效|声音|音乐)|制作食物|加工|调制|锻造|\b(?:cook(?:ing)?|craft(?:ing)?)\b",
                 "材料与产物", "targets", "process", "分清原料、中间态和成品，展示必要条件。", "输入改变同一物件。", "只改数字或重复消耗。",
                 "测试材料齐全、缺一份和重复操作，核对产量。", "用状态转换统一扣料、产出和外观。"),
    "plant": Rule("种植", r"种植|农场|播种|\b(?:plant(?:ing)?|farm(?:ing)?)\b",
                  "地块与种子", "targets", "", "地块状态决定能否播种。", "播种后幼苗占据原地块。", "叠种时白白消耗种子。",
                  "对空地和已占地块各播种一次。", "校验空闲后才消耗种子并登记作物。"),
    "water": Rule("浇水", r"浇水|灌溉|\bwater(?:ing)? (?:plants?|crops?)\b",
                  "水源与作物", "targets", "", "以湿度变化驱动作物成长。", "土色和状态同步变化。", "水已用完仍能浇水。",
                  "对比干湿地块，再用空壶重试。", "让可用水量和生长阶段共同决定变化。"),
    "harvest": Rule("收获", r"收获|采摘|收割|\bharvest(?:ing)?\b",
                    "成熟作物与仓库", "targets", "", "将收成、入库和释放地块一次提交。", "满仓时作物保留。", "收获后产物消失。",
                    "在未成熟、成熟和满仓时分别采收。", "先校验容量和成熟状态，再清地块。"),
    "puzzle": Rule("解谜操作", r"三消|消除|配对|推箱|拼图|解谜|益智|合并(?!代码)|解锁机关|连线|棋盘|\b(?:match[- ]?(?:3|three)|puzzle|sokoban|merge|pair matching)\b",
                   "棋子或机关与目标", "targets", "", "先显示合法选择，再提交变化并保留恢复路径。", "无效操作不损失有效步数。", "最后一步达标仍失败。",
                   "验证无效选择、最后一步达标和死局恢复。", "调整结算顺序，对有限状态用 check_routes.py 复查。"),
    "card": Rule("出牌", r"出牌|卡牌|牌组|抽牌|\b(?:play cards?|card game|deck[- ]?build(?:er|ing))\b",
                 "手牌与目标", "targets strategy", "preview", "预览费用和目标，再扣费并按序结算。", "弃牌区与手牌同步。", "无效目标仍耗牌。",
                 "比较同一手牌的两种牌序，并在费用不足时撤销。", "分开选择、承诺和结算，锁定重复提交。"),
    "hold": Rule("按住与释放", r"(?:按住|长按|蓄力|蓄量|\bhold(?: down)?\b).{0,34}?(?:松开|放开|松手|释放|\brelease\b)|蓄力条|charge meter",
                 "操作对象与进度指示", "timing", "charging", "按下开始计量，松开按当时读数判定一次。中断时清除输入。",
                 "同一刻度对应同一反馈。", "松开后继续计量，或失焦导致下次自动提交。",
                 "测两端内外、取消、连按和重试，比较界面读数与实际判定。", "让显示和判定读取同一时钟，统一处理松开和中断。"),
    "select": Rule("点选目标", r"点选|点击选择|点按选择|轻触选择|拖到|拖入|拖至|拖放|拖拽(?!合并)|\b(?:drag onto|tap to select|click to select)\b",
                   "候选物与选中态", "targets", "", "让目标和命中区域对应，确认选中态后再执行操作。",
                   "换选后只处理当前物件。", "点到邻近物件却提交上一次选择。",
                   "在目标内外、相邻边界和缩放后测试选择与取消。", "将输入坐标换算到实际绘制区域，复核层级与遮挡。"),
    "beat": Rule("节奏输入", r"音游|节奏游戏|打拍|音符|踩点|\b(?:rhythm game|beat matching|tap the beat)\b",
                 "提示与判定线", "timing", "contact", "以同一时钟记录提示、输入与结果。", "相同时差得到相同评价。", "帧率改变分数。",
                 "对比提前、正点、迟到、漏按和暂停恢复。", "统一时间基准并校准设备偏移。"),
    "choice": Rule("分支选择", r"剧情分支|对话|叙事|选择分支|多个结局|文字冒险|视觉小说|\b(?:dialogue|branching|visual novel|narrative|choices?)\b",
                   "选项与后果", "targets", "", "将选择写回场景关系与可用路径。", "回访能看见选择影响。", "选项只换一行字。",
                   "从同一节点分别选两条路，重载后核对状态。", "为后果建立状态条件，检查终点和回退。"),
    "explore": Rule("探索", r"探索|寻路|调查|搜寻|\b(?:explor(?:e|ation|ing)|investigate|navigate)\b",
                    "线索与可达位置", "", "", "让已访问位置和未解决线索留下变化。", "返回旧地点仍能识别进度。", "先走支路后主路被锁死。",
                    "对调访问顺序，检查线索、回程和出口。", "增加可恢复转移，复验陷入死局的输入。"),
}

NEGATIVE = re.compile(
    r"(?:不要|不做|不想|不需要|不许|不用|无需|不允许|禁用|禁止|不得|不能|不可|取消|去掉|别加|排除|"
    r"(?:不|无|非)(?=跳跃|跑酷|滑行|战斗|射击|格斗|卡牌|攻击|塔防|经营|收集|移动|解谜)|"
    r"\b(?:without|no|not|avoid using|exclude|never|don't|do not)\s+)"
    r"(?:(?!改成|换成|改为|只要|而是|也要|保留|但是?|instead\b|but\b)[^，。；,;.!?\n])*", re.I)
NOISE = re.compile(
    r"\x60{3}[\s\S]*?\x60{3}|https?://\S+|(?:window\.\w+\s*\(|测试接口|验收接口|返回字段|"
    r"test (?:hook|api)|\bprobe\(\))[^。；;\n]*", re.I)
SENSITIVE = re.compile(r"(?i)https?://|file:|[a-z]:[\\/]|[\\/](?:home|Users|private)[\\/]|"
                       r"authorization|bearer\s|api[_ -]?key|password|secret|密钥|(?:sk-|uten_)[\w-]{10,}")
ART_MODES = ("auto", "original", "code", "existing", "no-generation")
CHECKS = {"geometry", "timing", "targets", "strategy"}
SLUG = r"[a-z][a-z0-9_-]{0,47}"


def _text(value):
    return unicodedata.normalize("NFKC", value).strip().lower() if isinstance(value, str) else ""


def _label(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 80 or SENSITIVE.search(value):
        raise ValueError("Use a short, non-sensitive action or subject label")
    return " ".join(value.split())


def _matches(text):
    matches = []
    for key, rule in RULES.items():
        hit = re.search(rule.pattern, text)
        if hit:
            matches.append((hit.start(), key))
    return [key for _, key in sorted(matches)]


def _actions(text, explicit):
    turn = re.search(r"回合制|战棋|turn[- ]based", text)
    known = {rule.label: key for key, rule in RULES.items()}
    actions = explicit if explicit is not None else _matches(text)
    if not isinstance(actions, (list, tuple)):
        raise ValueError("actions must be a list")
    # A goal such as “jump to avoid a barrier” names only one input.
    if (explicit is None and "dodge" in actions and {"jump", "slide", "drive"}.intersection(actions)
            and not re.search(r"闪避|招架|格挡|翻滚|弹反|\b(?:dodg(?:e|ing)|evade|parry)\b", text)):
        actions.remove("dodge")
    result, ids = [], set()
    for i, item in enumerate(actions):
        row = item if isinstance(item, dict) else {"label": item}
        label = _label(row.get("label") or row.get("id"))
        hint = _text(label)
        found = _matches(hint)
        key = next((v for v in (row.get("id"), hint, known.get(hint)) if isinstance(v, str) and v in RULES),
                   found[0] if len(found) == 1 else None)
        ident = row.get("id", key or (hint if re.fullmatch(SLUG, hint) else f"custom-{i+1}"))
        if "id" not in row and ident in ids and hint != key:
            ident = f"custom-{i+1}"
        if not isinstance(ident, str) or not re.fullmatch(SLUG, ident) or SENSITIVE.search(ident) or ident in ids:
            raise ValueError("Use unique action ids like move, serve or turn-left")
        ids.add(ident)
        rule = RULES.get(key)
        if not rule:
            rule = Rule(label, "", "待指定交互对象", "", "", "标出输入、对象状态和可见后果。", "结果可直接辨认。",
                        "只有文字变化。", "分别执行有效与无效输入，记录前后差异。", "将反馈绑定到真正的规则事件。")
        if turn and key in {"attack", "dodge", "shoot"}:
            rule = rule._replace(checks="targets", middle="preview", implement="预览本回合目标、消耗和效果。",
                                 good="结算一次后移交回合。", bad="重复选择导致双重结算。",
                                 test="对照取消、非法选择和资源不足。", repair="先校验再提交，结算时锁定输入。")
        checks = row.get("checks", rule.checks.split())
        if not isinstance(checks, list) or any(not isinstance(k, str) or k not in CHECKS for k in checks):
            raise ValueError("Unknown action checks")
        states = ["before"] + ([rule.middle] if rule.middle else []) + ["after"]
        result.append(dict(id=ident, label=rule.label if hint == key else label,
                           checks=list(dict.fromkeys(checks)), states=states,
                           object=_label(row.get("object") or rule.subject), implement=rule.implement,
                           example=rule.good, counterexample=rule.bad, test=rule.test, repair=rule.repair))
    return result


def _art(raw, preference):
    if preference not in ART_MODES:
        raise ValueError("Unknown art mode")
    # Original work may also prohibit image generation or third-party assets.
    original = preference == "original" or bool(re.search(
        r"原创|自绘|(?:不|禁|仅)[^，。；,;]{0,12}(?:现成|素材库|外部素材)|"
        r"\boriginal (?:art|assets)|\b(?:no|without) (?:stock|existing|pre[- ]?made|third[- ]party|external) (?:art|assets)", raw))
    code = preference == "code" or bool(re.search(
        r"纯代码|只用(?:程序|代码|矢量|svg)|程序绘制|代码绘图|code[- ]only|procedural art", raw))
    existing = preference == "existing" or bool(re.search(
        r"(?:只|仅)(?:能|可|允许)?(?:使用|用)(?:已有|现有|提供|自带|给定|上传)|"
        r"(?:only (?:use )?(?:existing|provided|supplied)|(?:existing|provided|supplied) assets only)", raw))
    no_gen = preference == "no-generation" or bool(re.search(
        r"(?:不|别|禁|无需|禁止|不能|不要|不得|不许)(?:用|调用|使用|允许)?(?:任何|ai|内置)?"
        r"(?:生图|出图|生成图片|生成图像|绘图模型)|生图(?:额度)?(?:为|上限)?\s*0|"
        r"\b(?:no|without|never|do not|don't|disable)\s+(?:use\s+)?(?:ai\s+)?(?:image[_ ]?gen\w*|generate images|generated (?:art|images))", raw))
    mode = "existing" if existing else "code" if code else "no-generation" if no_gen else "original" if original else "auto"
    return dict(mode=mode, original_only=original, generation="off" if existing or code or no_gen else "if_permitted")


def build_recipe(goal, actions=None, *, camera="", device="", art="auto", subject=""):
    """Return an editable draft. Do not copy a raw plan or entire brief."""
    raw = _text(goal)
    clean = NEGATIVE.sub(" ", NOISE.sub(" ", raw))
    steps = _actions(clean, actions)
    view = next((name for name, pattern in (
        ("first_person", r"第一人称|first[- ]person"), ("third_person", r"第三人称|third[- ]person"),
        ("isometric", r"等距|等角|isometric"), ("top_down", r"俯视|俯瞰|顶视|top[- ]down|overhead"),
        ("side", r"侧视|侧面|横向卷轴|横版(?:跑酷|动作|卷轴|闯关)|side[- ](?:view|scroll\w*)")
    ) if re.search(pattern, clean)), "unspecified")
    devices = [name for name, pattern in (
        ("touch", r"手机|触控|触屏|移动端|平板|手游|mobile|touch|android|\bios\b"),
        ("desktop", r"键盘|鼠标|桌面|电脑|\bpc\b|keyboard|desktop|mouse"),
        ("gamepad", r"手柄|gamepad|controller"),
    ) if re.search(pattern, clean)]
    orientation = [name for name, pattern in (("landscape", r"横屏|landscape"), ("portrait", r"竖屏|portrait"))
                   if re.search(pattern, clean)]
    art_plan = _art(raw, art)
    medium = "3d" if re.search(r"三维|3d", clean) else "2d" if re.search(r"二维|2d|像素画", clean) else "unspecified"
    if not subject:
        hit = re.search(r"(?:控制|操控|扮演|一名|一只)([\u4e00-\u9fff]{1,10}?)(?=在|从|向|去|进行|奔跑|跳跃|经营|躲避|[，。；、 ,.;]|$)"
                        r"|\b(?:control|play as) (?:an? |the )?([a-z][a-z-]{1,30})\b", clean)
        subject = (hit[1] or hit[2]) if hit else (steps[0]["object"] if steps else "")
    motion = any("geometry" in a["checks"] or a["id"] == "move" or "impact" in a["states"] for a in steps)
    if medium == "3d":
        source = "按目标镜头先做可操作模型、材质与动画，使用实际场景投影核对轮廓、接触和遮挡。"
        tools = []
    elif art_plan["mode"] == "existing":
        source = "只盘点许可内的已有素材，确认动作、锚点和缺失状态，缺项明确标记。"
        tools = ["sprite sheet_qc", "sprite build_animation_clips"] if motion else ["sprite sheet_qc"]
    elif art_plan["generation"] == "off":
        source = "先画主体轮廓和状态变化，按支撑点分离活动部件，运行时演示输入和结果。"
        tools = ["code rig_animate"] if motion else ["code render_pixelspec"]
    else:
        source = ("先做同一主体的关键姿势，固定视角、比例与支点，用真实尺寸对齐相邻姿势。"
                  if motion else "先做玩法物件和可辨的前后状态，观察同一对象在操作中的变化。")
        tools = (["sprite painted_motion", "sprite assemble_frames", "sprite build_animation_clips", "map extract_prop_pack"] if motion
                 else ["map extract_prop_pack", "sprite sheet_qc"])
        tools += ["map conform_background"]
    if medium != "3d" and motion:
        tools.append("map validate_layout")
    # Keep this editable. A visual match is judged in context, including
    # games where the focal subject is a board, hand of cards or a machine.
    if medium == "3d":
        proof = "在游戏相机下摆出主物件、承托面和投影。转动镜头确认反光跟随材质，角色与环境共享光照和曝光。"
    elif art_plan["generation"] == "off" or art_plan["mode"] == "existing":
        proof = "用允许的部件同屏打样，复用边缘、材质、投影与光照规则。检查主体与地面或容器的接缝。"
    else:
        proof = "先做主体、相邻道具和环境同框的实机比例样张。保留同一光源、线宽和材质的局部作为后续参考。"
    look = dict(version=1, proof=proof, focal_object=steps[0]["object"] if steps else "",
                medium="", edge_and_detail="", key_light="", surface_materials="",
                contact_or_overlap="", action_cue="", preserve="", revise="")
    return dict(version=1, status="draft" if steps else "needs_actions", art_direction=look,
                subject=_label(subject) if subject else "", camera=_label(camera) if camera else view,
                devices=[_label(device)] if device else devices, orientation=orientation,
                medium=medium, art=art_plan, actions=steps,
                production=[source, proof, "先在目标设备试一轮核心操作，核对输入、可见变化和下一次操作。",
                            "通过后再扩展环境与道具，统一轮廓、光源和材质，按实机尺寸复查遮挡。"],
                tools=tools)


def plan_goal(raw):
    """Read only known brief fields from a structured MCP result."""
    if not isinstance(raw, dict):
        raise ValueError("Expected a local plan object")
    for key in ("response", "result", "structuredContent", "structured_content"):
        if isinstance(raw.get(key), dict):
            raw = raw[key]
    plan = raw.get("design_plan", raw)
    if not isinstance(plan, dict):
        raise ValueError("Invalid design_plan")
    play = plan.get("gameplay")
    for candidate in (plan.get("goal"), raw.get("goal"), play.get("loop") if isinstance(play, dict) else ""):
        if isinstance(candidate, str) and candidate.strip():
            return candidate
    raise ValueError("No goal or gameplay.loop in plan. Supply --goal")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--goal")
    p.add_argument("--plan", type=Path)
    p.add_argument("--action", action="append", dest="actions", help="Repeat once per action to replace guesses")
    p.add_argument("--subject", default="")
    p.add_argument("--camera", default="")
    p.add_argument("--device", default="")
    p.add_argument("--art", choices=ART_MODES, default="auto")
    p.add_argument("--out", type=Path, help="New file only, otherwise print to stdout")
    args = p.parse_args(argv)
    try:
        goal = args.goal or (plan_goal(json.loads(args.plan.read_text("utf-8-sig"))) if args.plan else "")
        if not goal.strip() and not args.actions:
            p.error("Supply --goal, --plan or at least one --action")
        result = build_recipe(goal, args.actions, subject=args.subject, camera=args.camera,
                              device=args.device, art=args.art)
        data = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with args.out.open("x", encoding="utf8") as f:
                f.write(data)
        else:
            sys.stdout.write(data)
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
