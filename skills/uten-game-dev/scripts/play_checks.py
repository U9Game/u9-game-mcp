"""Check the game's measured actions offline. See references/play-checks.md.
Python 3.10+, Pillow for screenshot checks. No network or game code execution.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

KINDS = ("geometry", "targets", "timing", "strategy")
PROBES = ("early", "nominal", "late", "repeat", "wrong", "jitter")
RECORD = "play-checks.json"


def text(value):
    return value.strip() if isinstance(value, str) else ""


def observation(value):
    return text(value).casefold() not in {
        "", "ok", "pass", "passed", "true", "none", "n/a", "na", "todo", "tbd",
        "通过", "已通过", "待定", "未测", "正常", "无", "待核验", "待复核",
    }


def number(value):
    return type(value) in (float, int) and abs(value) <= 1e14 and math.isfinite(value)


def vector(value, n):
    return isinstance(value, list) and len(value) == n and all(number(x) for x in value)


def box(value):
    return vector(value, 4) and value[0] < value[2] and value[1] < value[3]


def path_in(root, name):
    key = text(name).replace("\\", "/")
    if not key or key.startswith("/") or ":" in key or ".." in key.split("/"):
        raise ValueError("Use a project-relative file")
    path = (root / key).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file() or path.name.lower().startswith(".env"):
        raise ValueError("Invalid project file")
    if not 0 < path.stat().st_size <= 16 * 1024 * 1024:
        raise ValueError("Empty or oversized file")
    return path


def read(root, name):
    path = path_in(root, name)
    if path.suffix.lower() != ".json":
        raise ValueError("Use a JSON file")
    return json.loads(path.read_text("utf-8-sig"))


def definitions(actions, checks=()):
    if not isinstance(actions, (list, tuple)) or not isinstance(checks, (list, tuple)):
        raise ValueError("Expected action and check arrays")
    result = {}
    for item in actions:
        row = item if isinstance(item, dict) else {"id": item}
        key = text(row.get("id"))
        extra, states = row.get("checks", []), row.get("states", [])
        if not key or len(key) > 100 or key in result:
            raise ValueError("Missing or duplicate action ID")
        if not isinstance(extra, list) or any(x not in KINDS for x in (*checks, *extra)):
            raise ValueError("Unknown check")
        if not isinstance(states, list) or not all(text(x) for x in states):
            raise ValueError("Expected state names")
        result[key] = (sorted(set(checks) | set(extra)), list(dict.fromkeys(["before", *states, "after"])))
    return result


def template(actions, checks=()):
    """Accept action IDs or recipe rows with optional checks and state names."""
    specs = definitions(actions, checks)
    if not specs:
        raise ValueError("Declare the core actions")
    doc = dict(version=1, actions=[], review=dict(reviewer="", style="", readability="", accepted=None))
    for key, (kinds, states) in specs.items():
        row = dict(id=key, checks=kinds, input="", observed="", frames=dict.fromkeys(states, ""))
        doc["actions"].append(row)
        if "geometry" in kinds:
            row["geometry"] = [dict(state=next((s for s in states if s not in ("before", "after")), "after"),
                                    bounds=[], floor=None, tolerance=0)]
        if "targets" in kinds:
            row["targets"] = [dict(rect=[], edge=2, taps=[[None, None, None], [None, None, None]])]
        if "timing" in kinds:
            row["timing"] = [dict(scene="", samples=[[tag, None, None, None] for tag in PROBES]) for _ in range(2)]
        if "strategy" in kinds:
            doc["strategy"] = dict(start="", metric="", routes=[dict(inputs="", success=None, value=None)
                                                              for _ in range(2)], equivalent_reason="")
    return doc


def pixels(path, mask=False):
    from PIL import Image
    if path.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
        raise ValueError("Unsupported screenshot")
    try:
        with Image.open(path, formats=("PNG", "JPEG", "WEBP")) as image:
            if image.width * image.height > 16_000_000 or min(image.size) < 2:
                raise ValueError("Screenshot size")
            if mask:
                return image.convert("RGBA").getchannel("A")
            if "A" in image.getbands() and image.getchannel("A").getextrema()[1] == 0:
                raise ValueError("Empty frame")
            return image.convert("RGB")
    except Image.DecompressionBombError as exc:
        raise ValueError("Screenshot size") from exc


def snapshot(path):
    image = pixels(path)
    if all(lo == hi for lo, hi in image.getextrema()):
        raise ValueError("Solid frame")
    return image.size, hashlib.sha256(image.tobytes()).digest()


def silhouette(root, row):
    """Visible box in local frame coordinates, with the same alpha cutoff as studio.py."""
    alpha = pixels(path_in(root, row["mask"]), mask=True)
    if "crop" in row:
        crop = row["crop"]
        if not vector(crop, 4) or not all(type(x) is int for x in crop):
            raise ValueError("Expected integer xywh")
        x, y, w, h = crop
        if min(x, y) < 0 or min(w, h) <= 0 or x + w > alpha.width or y + h > alpha.height:
            raise ValueError("Crop outside source")
        alpha = alpha.crop((x, y, x + w, y + h))
    bounds = alpha.point([0] * 128 + [255] * 128).getbbox()
    if not bounds or alpha.getextrema()[0] >= 128:
        raise ValueError("Need a separated silhouette")
    return list(bounds)


def geometry(root, r, frames, missing, fail):
    bounds, margin = r.get("bounds"), r.get("tolerance", 0)
    state = text(r.get("state"))
    if "mask" in r:
        try:
            bounds = silhouette(root, r)
        except (OSError, ImportError, ValueError, RuntimeError, SyntaxError):
            return missing("geometry · 检查透明角色层 mask 和裁剪范围 crop")
    floor, ceiling, foot = r.get("floor"), r.get("ceiling"), r.get("foot")
    if state not in frames or not box(bounds) or not number(margin) or margin < 0:
        return missing("geometry · 请绑定实机状态、可见轮廓 bounds 和非负容差")
    if not any(r.get(k) is not None for k in ("floor", "ceiling", "obstacle")):
        return missing("geometry · 需要地面、净空上沿或碰撞对象")
    if any(x is not None and not number(x) for x in (floor, ceiling, foot)):
        return missing("geometry · 地面、净空和脚点须为数值")
    if floor is not None and ceiling is not None and floor <= ceiling:
        return missing("geometry · 地面须位于净空上沿下方")
    if floor is not None and bounds[3] > floor + margin:
        fail(f"{state} 穿地 {bounds[3] - floor:g}")
    if ceiling is not None and bounds[1] < ceiling - margin:
        fail(f"{state} 净空不足 {ceiling - bounds[1]:g}")
    if foot is not None:
        if floor is None:
            missing("geometry · 检查支撑脚需要地面")
        elif not bounds[1] - margin <= foot <= bounds[3] + margin or abs(floor - foot) > margin:
            fail(f"{state} 支撑脚与地面或轮廓不符")
    if any(k in r for k in ("obstacle", "collider", "hit")):
        other, hitbox = r.get("obstacle"), r.get("collider")
        if not box(other) or not box(hitbox) or type(r.get("hit")) is not bool:
            return missing("geometry · 需要 obstacle、collider 和实测 hit")

        def overlaps(rect, pad):
            return all(min(rect[i+2], other[i+2]) - max(rect[i], other[i]) > pad for i in (0, 1))

        if overlaps(hitbox, 0) != r["hit"]:
            fail(f"{state} 碰撞框和实测命中不符")
        if overlaps(bounds, margin if not r["hit"] else -margin) != r["hit"]:
            fail(f"{state} 可见轮廓与命中不符，复核外形和碰撞框")


def targets(r, missing, fail):
    rect, edge, taps = r.get("rect"), r.get("edge"), r.get("taps")
    if not box(rect) or not number(edge) or edge <= 0 or not isinstance(taps, list):
        return missing("targets · 需要矩形、边界探测距离和点击记录")
    left, top, right, bottom = rect
    covered = set()
    for tap in taps:
        if not isinstance(tap, list) or len(tap) != 3 or not vector(tap[:2], 2) or type(tap[2]) is not bool:
            return missing("targets · 每次点按填写 [x,y,实际命中布尔值]")
        x, y, actual = tap
        inside = left <= x < right and top <= y < bottom
        if abs(min(x-left, right-x, y-top, bottom-y)) <= edge:
            covered.add(inside)
        if actual != inside:
            fail(f"点击 ({x:g},{y:g}) 与热区不符")
    if len(covered) < 2:
        missing("targets · 需紧邻边缘的内侧和外侧实测点")


def timing(rows, one_reason, windows, missing, fail):
    scenes = set()
    for r in rows:
        scene, samples = text(r.get("scene")), r.get("samples")
        if not scene or scene in scenes or not isinstance(samples, list):
            missing("timing · 每组需不同的速度或场景及实测记录")
            continue
        scenes.add(scene)
        seen = set()
        trials = {tag: [] for tag in PROBES[:3]}
        for item in samples:
            if (not isinstance(item, list) or len(item) != 4 or item[0] not in PROBES
                    or not number(item[1]) or not all(type(x) is bool for x in item[2:])):
                missing("timing · 填写 [探测类型,实际毫秒,预期成功,实际成功]")
                continue
            tag, ms, expected, actual = item
            seen.add(tag)
            if tag in trials:
                trials[tag].append((ms, actual))
            if expected != actual:
                fail(f"{scene} {tag} {ms:g}ms 与预期不符")
            elif tag == "nominal" and not actual:
                fail(f"{scene} 常规输入没有成功")
        if set(PROBES) != seen:
            missing(f"{scene} · 需至少三个不同时机及连按、错按、扰动")
            continue
        if (max(trials["early"])[0] >= min(trials["nominal"])[0]
                or min(trials["late"])[0] <= max(trials["nominal"])[0]):
            missing(f"{scene} · 以相同参考时刻记录 early < nominal < late")
            continue
        sweep = sorted(t for group in trials.values() for t in group)
        accepted = [ms for ms, hit in sweep if hit]
        edges = [[a[0], b[0]] for a, b in zip(sweep, sweep[1:]) if a[1] != b[1]]
        if not edges:
            missing(f"{scene} · 还没测到成功与失败的分界，扩展采样或核对机制是否有时限")
        elif any(a == b for a, b in edges):
            fail(f"{scene} · 同一时机有不同结果，检查起点或分开统计随机条件")
        # Do not bridge two distinct windows separated by a failed input.
        # This is the span of observed hits, not proof about unsampled points.
        longest = 0
        start = None
        for ms, hit in sweep:
            start = None if not hit else ms if start is None else start
            if hit:
                longest = max(longest, ms - start)
        minimum = r.get("min_span_ms")
        if minimum is not None:
            if not number(minimum) or minimum <= 0:
                missing(f"{scene} · min_span_ms 应为正数")
            elif longest < minimum:
                fail(f"{scene} 实测连续成功样本跨度 {longest:g}ms，未验证要求的 {minimum:g}ms")
        windows[scene] = dict(accepted_ms=accepted, transitions_ms=edges, longest_sample_span_ms=longest)
    if len(scenes) < 2 and not observation(one_reason):
        missing("timing · 至少对比两种速度或场景，单一场景须注明 single_scene_reason")


def strategy(r, missing, fail):
    routes = r.get("routes")
    if not text(r.get("start")) or not text(r.get("metric")) or not isinstance(routes, list) or len(routes) < 2:
        return missing("strategy · 同一起点和指标至少两条路线")
    inputs, values = set(), set()
    for route in routes:
        if (not isinstance(route, dict) or not text(route.get("inputs"))
                or not number(route.get("value")) or type(route.get("success")) is not bool):
            return missing("strategy · 填写操作、实际成功与数值")
        if not route["success"]:
            fail("strategy · 需比较两种均能达成目标的操作")
        inputs.add(text(route["inputs"]))
        values.add(route["value"])
    if len(inputs) < 2:
        missing("strategy · 两条路线操作必须不同")
    if len(values) < 2 and not observation(r.get("equivalent_reason")):
        fail("strategy · 操作不同却收益相同，请复核或说明等价设计")


def verify(root, data=None, required=(), checks=()):
    """Return structured findings. Evidence attests to recorded observations, not player preference."""
    gaps, failures, frames, windows = [], [], {}, {}
    report = dict(status="incomplete", gaps=gaps, actions=[], checks=[], frames=0, timing_windows=windows)
    try:
        root = Path(root).resolve(strict=True)
        if data is None:
            data = read(root, RECORD)
        if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
            raise ValueError("Unsupported record")
        actions = data.get("actions")
        if not isinstance(actions, list) or not actions or not all(isinstance(a, dict) for a in actions):
            raise ValueError("Missing actions")
        needed = definitions(required, checks)
        actual = definitions(actions, checks)
    except (OSError, ValueError, RuntimeError, RecursionError):
        gaps.append("检查项目内 play-checks.json 版本、动作与检查项")
        return report
    for key in needed.keys() - actual.keys():
        gaps.append("缺少动作 · " + key)
    used, all_checks = {}, set()
    for row in actions:
        key = text(row["id"])
        report["actions"].append(key)
        kinds, states = actual[key]
        needed_kinds, needed_states = needed.get(key, ([], []))
        kinds = set(kinds) | set(needed_kinds) | {k for k in KINDS if k in row}
        all_checks.update(kinds)

        def missing(msg):
            gaps.append(key + " · " + msg)

        def fail(msg):
            failures.append(key + " · " + msg)

        if not text(row.get("input")) or not observation(row.get("observed")):
            missing("请填写实际输入和可见结果")
        paths = row.get("frames")
        paths = paths if isinstance(paths, dict) else {}
        present = {}
        for state in dict.fromkeys([*states, *needed_states, *paths]):
            try:
                path = path_in(root, paths.get(state))
                if path not in frames:
                    frames[path] = snapshot(path)
                size, digest = frames[path]
            except ImportError:
                missing("缺少 Pillow，截图未验证")
                break
            except (OSError, ValueError, RuntimeError, SyntaxError):
                missing(f"{state} · 截图不可用")
                continue
            if present and size != next(iter(present.values()))[0]:
                missing(f"{state} · 同一动作需同视口截图")
            present[state] = frames[path]
            if state == "before":
                continue
            if present[state] == present.get("before"):
                fail(f"{state} · 操作前后没有画面变化")
            if digest in used:
                fail(f"{state} · 与 {used[digest]} 复用画面")
            used[digest] = f"{key}/{state}"
        for kind in sorted(kinds - {"strategy"}):
            samples = row.get(kind)
            if not isinstance(samples, list) or not samples or not all(isinstance(s, dict) for s in samples):
                missing("请提供实测记录 · " + kind)
            elif kind == "timing":
                windows[key] = {}
                timing(samples, row.get("single_scene_reason"), windows[key], missing, fail)
            else:
                for sample in samples:
                    if kind == "geometry":
                        geometry(root, sample, present, missing, fail)
                    else:
                        targets(sample, missing, fail)
    if "strategy" in all_checks or "strategy" in data:
        all_checks.add("strategy")
        comparison = data.get("strategy")
        strategy(comparison if isinstance(comparison, dict) else {}, gaps.append, failures.append)
    review = data.get("review")
    if not isinstance(review, dict) or not all(observation(review.get(k)) for k in ("reviewer", "style", "readability")):
        gaps.append("需要复核者、画风统一性和动作可读性的具体观察")
    elif review.get("accepted") is False:
        failures.append("画面复核未通过")
    elif review.get("accepted") is not True:
        gaps.append("画面复核待确认")
    gaps.extend(failures)
    report.update(status="fail" if failures else "incomplete" if gaps else "pass",
                  frames=len(frames), checks=sorted(all_checks))
    return report


def examples():
    """Run isolated, synthetic positive and negative examples. Never emit a project record."""
    cases = []
    for problem in (False, True):
        for kind in KINDS:
            gaps, problems = [], []
            if kind == "geometry":
                row = dict(state="contact", bounds=[5, 8, 25, 39 if problem else 32], floor=32, ceiling=6)
                geometry(None, row, {"contact": True}, gaps.append, problems.append)
            elif kind == "timing":
                row = dict(scene="charge", min_span_ms=100, samples=[
                    ["early", 50, False, False], ["nominal", 150, True, True],
                    ["late", 180 if problem else 270, True, True], ["late", 350, False, False],
                    ["repeat", 155, False, False], ["wrong", 150, False, False], ["jitter", 160, True, True]])
                timing([row], "Fixed speed", {}, gaps.append, problems.append)
            elif kind == "targets":
                row = dict(rect=[0, 0, 20, 20], edge=2, taps=[[19, 10, True], [21, 10, problem]])
                targets(row, gaps.append, problems.append)
            else:
                row = dict(start="same stock", metric="value", routes=[
                    dict(inputs="sell now", success=True, value=10),
                    dict(inputs="craft first", success=True, value=10 if problem else 15)])
                strategy(row, gaps.append, problems.append)
            cases.append(dict(kind=kind, expected_failure=problem, input=row, gaps=gaps,
                              findings=problems, expected_result=not gaps and bool(problems) == problem))
    return cases


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--project", type=Path)
    mode.add_argument("--examples", action="store_true", help="Run synthetic checks without reading any game")
    parser.add_argument("--recipe", help="Project-relative recipe (default recipe.json if present)")
    parser.add_argument("--init", action="store_true", help="Write an editable play-checks.json once")
    parser.add_argument("--actions", nargs="+")
    parser.add_argument("--checks", nargs="+", choices=KINDS, default=[])
    args = parser.parse_args(argv)
    if args.examples:
        cases = examples()
        print(json.dumps({"synthetic": True, "examples": cases}, ensure_ascii=False, indent=2))
        return int(not all(row["expected_result"] for row in cases))
    try:
        root = args.project.resolve(strict=True)
        required = []
        if args.recipe or (root / "recipe.json").exists():
            recipe = read(root, args.recipe or "recipe.json")
            if not isinstance(recipe, dict) or not isinstance(recipe.get("actions"), list) or not recipe["actions"]:
                raise ValueError("Missing recipe actions")
            required = recipe["actions"]
        existing = definitions(required)
        required = required + [k for k in args.actions or () if k not in existing]
        if args.init:
            doc = template(required, args.checks)
            with (root / RECORD).open("x", encoding="utf8") as f:
                json.dump(doc, f, ensure_ascii=False, indent=2)
            return 0
        report = verify(root, read(root, RECORD), required, args.checks)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return int(report["status"] != "pass")
    except (ValueError, OSError, RuntimeError, RecursionError) as exc:
        parser.error(f"{type(exc).__name__}: check project, recipe and action IDs. Existing records are preserved.")


if __name__ == "__main__":
    raise SystemExit(main())
