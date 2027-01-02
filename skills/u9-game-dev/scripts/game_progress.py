"""Build a private, self-contained development log. Python 3.9+, no network.

python game_progress.py --project GAME --preflight --goal "player actions and constraints"
python game_progress.py --project GAME --plan REV/plan.json --init
python game_progress.py --project GAME --plan REV/plan.json --check

Edit GAME/progress.json between runs. Keep plan ids. Use pending, doing, done,
passed, failed, untested, or na with a reason. For a repaired failure keep its
record, add fix and point retest at the id of a separate regression run.
Optional runs: ["qa/first/run.json", "qa/phone/run.json"] imports playtest
captures as observations. Fill tests separately. Use references_reason,
assets_reason or knowledge_reason to explain why a source was not used.
Plans with world_craft also seed role-based assets and illustrated tests.
For library assets use query, source (ID), file and sha256 from the manifest.
For edited assets add original_file for the source hash. For original assets
use origin "original" and file (art or drawing code). Explain rejected
matches in reason. An unused role accepts status "na" with a reason.
New local plans with quality.play_depth v1 seed depth-* tests. Use different
captures for minimal and active input. Keep scenario and metric identical,
set value to the observed result and outcome to win/loss/partial/endless/free.
Use before and after for distinct decisions in two situations. For touch use
viewport "390x844" and hit / miss "x,y" in viewport coordinates. Note any
intentional assist. Explain a genuinely inapplicable variation, replay or
touch check using status "na" and reason. Repeat comparisons after repairs.
Record real knowledge query, source (returned name), usage and evidence
(a passed test ID with a screenshot). For library assets also give binding.
When a search fails, record its query, status "na" and reason. Never make
up queries or results. Keep missing checks visible and deliver the game.
Project files are never executed. A check validates records, not gameplay.
"""

import argparse
import base64
import hashlib
import html
import json
import os
import re
import sys
import tempfile
import unicodedata
from decimal import Decimal, InvalidOperation
from datetime import datetime
from pathlib import Path


ROLES = {"home": "入口", "play": "游玩", "result": "结算", "save": "存档与恢复", "retry": "重试"}
ROLE_ALIAS = {"hud": "play", "settlement": "result", "replay": "retry", "resume": "save", "opening": "home"}
STATUS = {"pending": "待开发", "doing": "开发中", "done": "已实现", "passed": "记录通过",
          "failed": "失败", "untested": "未测", "na": "不适用"}
SECTIONS = {"tasks": "开发任务", "pages": "页面与流程", "levels": "关卡与目标",
            "references": "参考图与取舍", "assets": "素材使用", "knowledge": "知识调用",
            "tests": "验收与回归"}
CRAFT = {
    "craft-scene": ("场景中的操作", "记录点选哪个场景物件、反馈落在哪里、操作前后哪些可见状态发生变化。"),
    "craft-icons": ("图标与资源", "对照实际尺寸下的资源、物件和动作图标，核对形状能区分、数值能读清、变化与操作一致。"),
    "craft-panel": ("面板与按钮", "实点主操作并检查锁定或不可用状态。对照图标、标题和说明层级，小屏文字与热区不可重叠。"),
    "craft-economy": ("经营取舍", "实际比较两种经营选择，记录成本、机会损失、收益与场景变化，检查资源不足时的恢复办法。"),
}
MARK = '<!doctype html>\n<!-- U9 game_progress v1 -->\n'
LEGACY_MARK = '<!doctype html>\n<!-- UTen game_progress v1 -->\n'
FRAME_TESTS = {
    "craft-change": ("首个动作的结果", "在首帧同一视口操作真实物件，记录同一对象轮廓、位置或状态的可见变化，勿只看数字。"),
    "craft-narrow": ("窄屏操作", "独立用触屏点可见物件。记录视口、实际落点与遮挡，核对角色、读数和下一步仍可见。"),
}
DEPTH_PAIR = ("depth-minimal", "depth-active")
DEPTH_FIELDS = {
    **{key: ("scenario", "metric", "outcome", "value") for key in DEPTH_PAIR},
    "depth-variation": ("before", "after"),
    "depth-replay": (),
    "depth-touch": ("viewport", "hit", "miss"),
}
IMAGE_LIMIT = 20 * 1024 * 1024
SECRET = re.compile(r"(?i)ticket|authorization|bearer\s|api[_ -]?key|password|secret|(?:access|refresh)[_ -]?token|\btoken\b|cookie|密钥|sk-[\w-]{12,}|eyJ[\w-]+\.[\w-]+\.")


def mapping(value):
    return value if isinstance(value, dict) else {}


def items(value):
    return value if isinstance(value, list) else []


def rows(value):
    return [v for v in items(value) if isinstance(v, dict)]


def clean(value):
    """Only display selected, plain scalar fields, never serialized objects."""
    if type(value) in (int, float):
        return str(value)
    if not isinstance(value, str):
        return ""
    text = re.sub(r"(https?://[^\s?#]+)[?#]\S+", r"\1", value.strip(), flags=re.I)
    if SECRET.search(text) or re.search(r"(?i)https?://[^/\s]+@|file:|\b[a-z]:[\\/]|\\\\|/(?:home|Users|private)/", text):
        return ""
    return text[:2000]


def join(values):
    return " · ".join(filter(None, map(clean, values)))


def esc(value):
    return html.escape(clean(value))


def read_json(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    return data


def redact(*inputs):
    # A ticket can also be pasted into a free-text field in the other file.
    # Never forward tool text, credentials or arbitrary JSON in the report.
    secrets = set()

    def visit(value, strip=False):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "data" and value.get("type") == "image":
                    continue
                if not strip and SECRET.search(key) and isinstance(child, str) and child:
                    secrets.add(child)
                    if child.lower().startswith("bearer "):
                        secrets.add(child[7:])
                value[key] = visit(child, strip)
        elif isinstance(value, list):
            for i, child in enumerate(value):
                value[i] = visit(child, strip)
        elif strip and isinstance(value, str) and any(v and (v == value or (len(v) > 3 and v in value)) for v in secrets):
            return ""
        return value

    for data in inputs:
        visit(data)
    if secrets:
        for data in inputs:
            visit(data, True)


def read_plan(raw):
    result = raw.get("response", raw)
    result = result.get("result", result)
    data = result.get("structuredContent", result.get("structured_content", result))
    plan = mapping(data.get("design_plan", data))
    if result.get("isError") or result.get("is_error") or not any(k in plan for k in
            ("tasks", "screens", "planning", "gameplay", "visual_review", "first_play", "levels", "world_craft")):
        raise ValueError("Invalid plan")
    images = [r.get("data") for r in rows(result.get("content")) if r.get("type") == "image"]
    return data, plan, images


def plan_references(data, plan):
    # Related search results alone are not evidence. Keep only bound rows and
    # plan references. Count image blocks independently from text blocks.
    planning = mapping(plan.get("planning"))
    catalog = {clean(r.get("source_id")): r for r in rows(data.get("references"))}
    refs = {}
    for key, r in catalog.items():
        if key and (r.get("image_number") or r.get("preview_sha256")):
            refs[key] = dict(r, _catalog_only=False)
    for r in rows(planning.get("references")):
        key = clean(r.get("source_id") or r.get("id"))
        if key:
            refs[key] = {**catalog.get(key, {}), **r}
            # Only an explicit catalogue entry can lack an image. An incomplete
            # or damaged binding remains a verification failure.
            original = catalog.get(key, {})
            refs[key]["_catalog_only"] = r.get("scope") == "目录记录" and not any(
                row.get("image_attached") or row.get("image_number") is not None
                or row.get("preview_sha256") or row.get("sha256") for row in (r, original)
            )
    for screen in rows(mapping(plan.get("visual_review")).get("screens")):
        drawing = mapping(screen.get("reference_drawing"))
        if not drawing:
            continue
        key = clean(drawing.get("source_id") or screen.get("screen") or screen.get("id"))
        row = refs.setdefault(key, dict(catalog.get(key, {})))
        row.update(drawing)
        row["_catalog_only"] = False
        row["screens"] = join([row.get("screens"), screen.get("label") or screen.get("screen")])
    for key, r in refs.items():
        catalog_only = r.get("_catalog_only") is True
        yield {
            "id": clean(r.get("id")) or key, "source": key,
            "name": join([r.get("game"), r.get("title") or r.get("display_title")]),
            "_catalog_only": catalog_only,
            "screens": clean(r.get("screens")), "image": "", "observed": "", "adoption": "",
            "basis": "" if catalog_only else clean(r.get("observation")),
            "fit": "" if catalog_only else clean(mapping(r.get("fit")).get("advice")),
            "limit": "目录记录，未附图，不作视觉依据。" if catalog_only else join([
                "仅可参考布局" if r.get("layout_only") is not False else "", r.get("limit"), r.get("redraw")]),
            "image_number": r.get("image_number") if type(r.get("image_number")) is int else None,
            "preview_sha256": clean(r.get("preview_sha256") or r.get("sha256")),
        }


def baseline(data, plan):
    planning = mapping(plan.get("planning"))
    game = mapping(plan.get("gameplay"))
    board = mapping(data.get("ui_storyboard"))
    count = board.get("requested_levels")
    count = count if type(count) is int and count > 0 else 0
    levels = rows(planning.get("levels")) or rows(game.get("levels")) or rows(plan.get("levels"))
    basis = clean(planning.get("level_basis"))
    phases = not count and ("阶段" in basis or "非新增关卡" in basis)
    single = count == 1 or (not count and (phases or "单局" in basis or "无尽" in basis or
                                          (len(levels) == 1 and levels[0].get("id") == "round")))
    tasks, pages, stages, tests = [], [], [], []
    for r in rows(plan.get("tasks")):
        tasks.append(dict(id=clean(r.get("id")), name=clean(r.get("name") or r.get("output") or r.get("deliver")),
                          owner=clean(r.get("owner")), depends=join(items(r.get("depends_on") or r.get("needs"))),
                          accept=clean(r.get("accept"))))
    for r in rows(plan.get("screens")) or rows(mapping(plan.get("visual_review")).get("screens")):
        role = clean(r.get("role"))
        pages.append(dict(id=clean(r.get("screen") or r.get("id")), role=ROLE_ALIAS.get(role, role),
                          name=clean(r.get("label")), action=clean(r.get("primary") or r.get("action")),
                          target=clean(r.get("return_to") or r.get("feedback"))))
    if not phases:
        for n, r in enumerate(levels, 1):
            stages.append(dict(id=clean(r.get("id")) or str(n), name=clean(r.get("phase") or r.get("name")),
                               objective=clean(r.get("objective")), change=clean(r.get("challenge") or r.get("change")),
                               failure=clean(r.get("failure")), hint=clean(r.get("hint")), verify=clean(r.get("verify")),
                               reward=clean(r.get("reward")), target=clean(r.get("target")), moves=clean(r.get("moves"))))
    for r in rows(mapping(plan.get("first_play")).get("steps")):
        tests.append(dict(id="first-" + clean(r.get("id")), name=clean(r.get("label")), kind="acceptance",
                          steps=clean(r.get("action")), expected=clean(r.get("check") or r.get("feedback"))))
    required = rows(mapping(plan.get("quality")).get("required"))
    if required:
        for r in required:
            key = clean(r.get("id"))
            kind = "regression" if key == "retest" else "acceptance"
            tests.append(dict(id="quality-" + key, name="回归检查" if kind == "regression" else "交付验收",
                              kind=kind, steps="", expected=clean(r.get("test"))))
    else:
        for n, criterion in enumerate(items(plan.get("acceptance") or data.get("acceptance")), 1):
            if clean(criterion):
                tests.append(dict(id=f"accept-{n}", name=f"计划验收 {n}", kind="acceptance", steps="", expected=clean(criterion)))
    depth = mapping(mapping(plan.get("quality")).get("play_depth"))
    if depth.get("version") != 1:
        depth = {}
    checks = {}
    for item in rows(depth.get("checks")):
        key = clean(item.get("id"))
        if key in DEPTH_FIELDS and key not in checks:
            checks[key] = dict(id=key, name=clean(item.get("label")) or key, kind="acceptance",
                               steps="", expected=clean(item.get("test")))
    tests.extend(checks.values())
    craft = plan.get("world_craft")
    evidence = mapping(mapping(plan.get("scene_art")).get("evidence"))
    frames = [k for k in ("craft-scene", *FRAME_TESTS) if k in items(evidence.get("frames"))]
    materials = mapping(plan.get("material_set"))
    roles, candidates = {}, {}
    if isinstance(craft, dict):
        for item in rows(materials.get("candidates")):
            key = clean(item.get("id"))
            sha = clean(item.get("sha256")).lower()
            if key and re.fullmatch(r"[a-f0-9]{64}", sha):
                candidates[key] = dict(sha256=sha, license=clean(item.get("license")))
        for item in items(craft.get("roles")):
            key = clean(mapping(item).get("id") or item)
            if key:
                roles[key] = clean(mapping(item).get("label")) or key
        for key, (name, expected) in CRAFT.items():
            if key != "craft-economy" or craft.get("management") is True:
                tests.append(dict(id=key, name=name, kind="acceptance", steps="", expected=expected))
        for key in frames:
            if key in FRAME_TESTS:
                name, expected = FRAME_TESTS[key]
                tests.append(dict(id=key, name=name, kind="acceptance", steps="", expected=expected))
    return {
        "title": clean(plan.get("title") or mapping(plan.get("content")).get("title")),
        "goal": clean(plan.get("goal") or data.get("goal")),
        "mode": ("single" if single else "levels" if count or stages else ""),
        "requested": count, "basis": basis, "phases": join([r.get("phase") for r in levels]) if phases else "",
        "gameplay": {k: clean(game.get(k)) for k in ("loop", "success", "failure", "replay")},
        "tasks": tasks, "pages": pages, "levels": stages, "tests": tests,
        "depth": depth, "depth_ids": tuple(checks),
        "drawing": mapping(mapping(plan.get("scene_art")).get("drawing")),
        "craft": isinstance(craft, dict), "asset_roles": roles,
        "frames": frames, "visible_roles": [k for k in roles if k in items(evidence.get("roles"))],
        "item_icons": (mapping(craft).get("item_icons") is True and craft.get("management") is True
                       and craft.get("icons") is not False),
        "candidates": candidates, "library_disabled": materials.get("status") == "disabled",
        "references": list(plan_references(data, plan)),
        "quota": mapping(mapping(data.get("reference_receipt")).get("image_quota")),
        "advice": clean(mapping(plan.get("first_look")).get("application_line")),
        "suggestions": join(mapping(mapping(plan.get("knowledge")).get("skills")).keys()),
    }


def local_file(root, name):
    # Reject absolute paths, UNC names, streams and traversal before doing I/O.
    name = clean(name).replace("\\", "/")
    if not name or ":" in name or name.startswith("/") or ".." in name.split("/"):
        return
    try:
        path = (root / name).resolve(strict=True)
        if path.is_relative_to(root) and path.is_file() and path.stat().st_size:
            return path
    except (OSError, RuntimeError, ValueError):
        return


def find_entry(root):
    return next((name for name in ("index.html", "dist/index.html", "project.godot", "main.py", "game.py",
                                   "Assets/Scenes/Main.unity", "main.lua") if local_file(root, name)), "")


def asset_hash(root, name):
    path = local_file(root, name)
    if not path or path.name.lower().startswith(".env"):
        return ""
    digest = hashlib.sha256()
    try:
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError:
        return ""
    return digest.hexdigest()


def starter(base, root):
    data = dict(title=base["title"], build="", entry=find_entry(root), mode=base["mode"],
                gameplay=base["gameplay"], runs=[], todo=[], untested=[])
    for key in ("tasks", "pages", "levels"):
        data[key] = [dict(row, status="pending", evidence="", screenshot="", reason="") for row in base[key]]
    for role, name in ROLES.items():
        if not any(p["role"] == role for p in data["pages"]):
            data["pages"].append(dict(id=role, role=role, name=name, status="pending", evidence="", screenshot="", reason=""))
    if not data["tasks"]:
        data["tasks"].append(dict(id="game", name="", status="pending", evidence="", accept=""))
    if not data["levels"] and data["mode"] != "single":
        data["levels"].append(dict(id="1", name="", objective="", change="", failure="", status="pending", evidence="", screenshot=""))
    data["references"] = [
        dict(id=row["id"], source=row["source"], name=row["name"], status="na", reason="本次计划仅提供目录信息")
        if row["_catalog_only"] else {k: row[k] for k in ("id", "source", "name", "image", "observed", "adoption")}
        for row in base["references"]]
    if base["craft"]:
        data["assets"] = [dict(id=key, role=key, name=name, origin="", query="", reason="",
                               source="", license="", file="", sha256="", usage="", evidence="")
                          for key, name in base["asset_roles"].items()]
    if base["item_icons"]:
        data.update(panel_items=[], panel_items_reason="")
    if base["drawing"].get("version")==1:
        data["drawing"] = [dict(id=j["id"],state=j["state"],level=j.get("level"),mode="",batch="",file="",code="",
                                binding="",test="",hidden="",frame="",assessment="",reason="",adoption="")
                           for j in base["drawing"]["jobs"]]
        if base["drawing"].get("production"):
            for entry in data["drawing"]:
                if entry["id"] == "action":
                    entry["motion"] = dict(before="",after="",input="",xywh=[])
    if base["frames"]:
        for row in data.get("assets", []):
            if row["role"] in base["visible_roles"]:
                row["binding"] = ""
    for key, fields in (("references", dict(image="", observed="", adoption="")),
                        ("assets", dict(license="", file="", usage="", evidence="")), ("knowledge", dict(usage=""))):
        data[key + "_reason"] = ""
        if not data.get(key):
            data[key] = [dict(id="", source="", **fields)]
    tests = list(base["tests"])
    for kind, name in (("acceptance", "玩法验收"), ("regression", "回归检查")):
        if not any(t["kind"] == kind for t in tests):
            tests.append(dict(id=kind, name=name, kind=kind, steps="", expected=""))
    data["tests"] = [dict(t, status="untested", actual="", screenshot="", run="", fix="", retest="") for t in tests]
    if base["depth"]:
        for row in data["tests"]:
            if row["id"] in base["depth_ids"]:
                row.update({k: "" for k in DEPTH_FIELDS[row["id"]]})
        for row in data["knowledge"]:
            row.update(query="", evidence="", reason="")
        for row in data["assets"]:
            row.setdefault("binding", "")
    return data


def image_uri(raw):
    if raw.startswith(b"\x89PNG\r\n\x1a\n") and raw[12:16] == b"IHDR" and raw[-8:-4] == b"IEND":
        mime = "png"
    elif raw.startswith(b"\xff\xd8\xff") and raw.endswith(b"\xff\xd9"):
        mime = "jpeg"
    elif raw.startswith(b"RIFF") and raw[8:12] == b"WEBP" and int.from_bytes(raw[4:8], "little") + 8 == len(raw):
        mime = "webp"
    else:
        raise ValueError("Unsupported image")
    return "data:image/" + mime + ";base64," + base64.b64encode(raw).decode("ascii")


def normalize_goal(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"第?\s*[一二三四五六七八九十百\d]+\s*[关章]|(?:level|stage)\s*\d+", "", text)
    return re.sub(r"[\W_]", "", text)


def record_name(row):
    name = join([row.get("id"), row.get("name")])
    return name or "未命名"


def trace(steps):
    """Keep control inputs. Avoid forwarding arbitrary text from keys and logs."""
    actions = []
    for step in rows(steps):
        if len(step) != 1:
            continue
        key, value = next(iter(step.items()))
        if key in ("move", "click") and len(items(value)) == 2 and all(type(v) in (float, int) for v in value):
            actions.append(f"{key}({value[0]}, {value[1]})")
        elif key in ("key", "down", "up") and re.fullmatch(r"[A-Za-z0-9+_-]{1,16}", clean(value)):
            actions.append(key + " " + clean(value))
        elif key == "wait" and type(value) is int:
            actions.append(f"wait {value} ms")
        elif key in ("shot", "press", "release", "reload"):
            actions.append(key)
    return " → ".join(actions)


class Report:
    def __init__(self, root, base, progress, images, has_plan, *, preview=False):
        self.root = root
        self.base = base
        self.progress = progress
        self.images = images
        self.has_plan = has_plan
        self.gaps = []
        self.visual_audit = []
        self.pairs = {}
        self.media = {}
        self.references = set()
        self.runtime = set()
        self.runs = []
        self.asset_summary = ""
        self.craft_tests = {t["id"] for t in base["tests"] if base["craft"] and t["id"] in CRAFT} | set(base["frames"])
        self.mode = clean(progress.get("mode")) or base["mode"]
        self.game = {k: clean(mapping(progress.get("gameplay")).get(k)) or v for k, v in base["gameplay"].items()}
        self.entry = clean(progress.get("entry")) if progress.get("entry") else find_entry(root)
        if preview:
            self.records = {"references": [r for r in self.merge("references") if r.get("_bound")]}
            for r in self.records["references"]:
                self.picture(r, True)
            return
        self.records = {section: self.merge(section) for section in SECTIONS}
        self.verify()

    def merge(self, section):
        supplied = self.progress.get(section, [])
        if not isinstance(supplied, list) or len(rows(supplied)) != len(supplied):
            self.gaps.append(SECTIONS[section] + "需要对象数组")
        existing = {}
        for raw in rows(supplied):
            # Only plain fields can be rendered. Internal flags are computed here.
            r = {k: clean(v) for k, v in raw.items() if not k.startswith("_")}
            if not any(r.values()) and section in ("assets", "knowledge", "references"):
                continue
            key = r.get("id")
            if not key or key in existing:
                self.gaps.append(f"{SECTIONS[section]}缺少唯一 ID · {record_name(r)}")
                key = f"#{len(existing) + 1}"
            existing[key] = r
        merged = []
        for expected in self.base.get(section, []):
            actual = existing.pop(expected["id"], {})
            if section == "references":
                row = {**actual, **expected}
                if expected["_catalog_only"]:
                    # A local image or note cannot retroactively bind an archive preview.
                    merged.append(dict(expected, status="na", reason=actual.get("reason", "")))
                    continue
                for k in ("image", "observed", "adoption", "reason", "status"):
                    row[k] = actual.get(k, "")
                row["_bound"] = True
            else:
                row = {**expected, **{k: v for k, v in actual.items() if v}}
                if section == "tests":
                    row["kind"] = expected["kind"]
                    if expected["expected"] and row["expected"] != expected["expected"]:
                        self.gaps.append(record_name(row) + " · 验收条件与计划不一致")
                        row["original"] = expected["expected"]
                if section == "levels" and expected["objective"] != row["objective"]:
                    row["original"] = expected["objective"]
            merged.append(row)
        merged.extend(existing.values())
        return merged

    def picture(self, r, reference=False):
        name = record_name(r)
        path = r.get("image" if reference else "screenshot")
        digest = r.get("preview_sha256")
        try:
            bound = reference and r.get("_bound")
            if bound:
                n = r.get("image_number")
                if type(n) is not int or n < 1 or not digest:
                    raise ValueError()
            if bound and (self.images or not path):
                if n > len(self.images):
                    raise ValueError()
                encoded = self.images[n - 1]
                if not isinstance(encoded, str) or len(encoded) > IMAGE_LIMIT * 1.34:
                    raise ValueError()
                raw = base64.b64decode(encoded, validate=True)
            else:
                file = local_file(self.root, path)
                if not file or file.stat().st_size > IMAGE_LIMIT:
                    raise ValueError()
                raw = file.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            if len(raw) > IMAGE_LIMIT or (digest and sha != digest.lower()):
                raise ValueError()
            if bound and sha not in self.media:
                from io import BytesIO
                from PIL import Image
                try:
                    with Image.open(BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as im:
                        if im.width * im.height > 24_000_000:
                            raise ValueError()
                        im.load()
                except (Image.DecompressionBombError, SyntaxError, EOFError) as exc:
                    raise ValueError() from exc
            if not reference and sha in self.references:
                self.gaps.append(name + " · 请用运行截图替换参考图")
                return
            if sha not in self.media:
                self.media[sha] = image_uri(raw)
            (self.references if reference else self.runtime).add(sha)
            r["_sha"] = sha
        except (OSError, ValueError):
            self.gaps.append(name + (" · 参考图缺失或摘要不符" if reference else " · 截图缺失或格式无效"))

    def import_runs(self):
        # Only read paths expressly selected in progress.json. Do not crawl
        # other captures or mark a gameplay test passed from a page load.
        selected = self.progress.get("runs", [])
        if not isinstance(selected, list):
            self.gaps.append("runs 需为采集记录路径数组")
        for name in items(selected):
            path = local_file(self.root, name)
            try:
                if not path or path.suffix.lower() != ".json" or path.stat().st_size > 2 * 1024 * 1024:
                    raise ValueError()
                run = read_json(path)
                redact(run)
                width, height = items(run.get("viewport"))
                counts = [run.get(k) for k in ("runtime_errors", "console_errors", "external_requests")]
                if any(type(n) is not int or n < 0 for n in [width, height, *counts]):
                    raise ValueError()
            except (ValueError, OSError):
                self.gaps.append("无法读取试玩记录 · " + (clean(name) or "检查路径"))
                continue
            failed = run.get("completed") is not True or run.get("overflow") is not False or any(counts)
            if failed and not any(r.get("_fixed") and r.get("run") == name for r in self.records["tests"]):
                self.gaps.append(name + " · 核对采集异常，关联失败及复测记录")
            device = "模拟触控" if run.get("touch_simulated") else "桌面"
            summary = dict(name=clean(name), viewport=f"{width} × {height} · {device}",
                           actions=trace(run.get("steps")), errors=f"运行 {counts[0]} · 控制台 {counts[1]} · 外部请求 {counts[2]}",
                           overflow={True: "有", False: "无"}.get(run.get("overflow"), "未测"),
                           capture="已完成" if run.get("completed") is True else "未完成")
            self.runs.append(summary)
            if not items(run.get("frames")):
                self.gaps.append(name + " · 采集没有画面")
            for frame in items(run.get("frames")):
                if not re.fullmatch(r"[A-Za-z0-9_-]+\.png", clean(frame)):
                    self.gaps.append(name + " · 采集画面名称无效")
                    continue
                shot = dict(name=clean(frame), screenshot=(path.parent / frame).relative_to(self.root).as_posix())
                self.picture(shot)
                self.runs.append(shot)

    def verify(self):
        if not self.progress:
            self.gaps.append("未提供进度记录，计划条目均待核实")
        if not local_file(self.root, self.entry):
            self.gaps.append("未找到游戏入口文件，请核对 entry")
        if not clean(self.progress.get("build")):
            self.gaps.append("补充本次核验的构建版本")
        if self.mode not in ("levels", "single"):
            self.gaps.append("请注明模式 levels 或 single")
        if self.mode == "single" and self.base["requested"] > 1:
            self.gaps.append("单局模式与计划要求的关卡数不符")
        for key in ("references", "assets", "knowledge"):
            if key == "assets" and self.base["craft"]:
                continue
            if not self.records[key] and not clean(self.progress.get(key + "_reason")):
                self.gaps.append("缺少" + SECTIONS[key] + "记录或未采用原因")
            for r in self.records[key]:
                if r.get("_catalog_only"):
                    continue
                if r.get("status") == "na" and r.get("reason") and key != "references":
                    continue
                required = {"references": ("source", "observed", "adoption"),
                            "knowledge": ("source", "usage"), "assets": ("source", "license", "usage", "evidence")}
                missing = [field for field in required[key] if not r.get(field)]
                if missing:
                    self.gaps.append(record_name(r) + " · 补充 " + " / ".join(missing))
                if key == "references":
                    self.picture(r, True)
                if key == "assets" and r.get("file") and not local_file(self.root, r["file"]):
                    self.gaps.append(record_name(r) + " · 素材文件未找到")
        for section, entries in self.records.items():
            if section != "references":
                for r in entries:
                    if r.get("screenshot"):
                        self.picture(r)
        self.check_work()
        self.check_tests()
        self.import_runs()
        if self.base["craft"]:
            self.check_assets()
        if self.base["item_icons"]:
            self.check_panel_items()
        if self.base["frames"]:
            self.check_scene_art()
        if self.base["drawing"].get("version")==1:
            from visual_trace import verify
            self.visual_audit = verify(self,self.base["drawing"])
        if self.base["depth"]:
            self.check_depth()
        if not self.runtime:
            self.gaps.append("缺少可读取的运行截图")
        for key, label in (("untested", "未测"), ("todo", "待办")):
            value = self.progress.get(key, [])
            if not isinstance(value, list):
                self.gaps.append(label + "需为字符串数组")
            for item in items(value):
                self.gaps.append(label + " · " + (clean(item) or "补充说明"))

    def check_scene_art(self):
        # File identity and links are checkable offline. A person still has to
        # assess the rendered subject, hierarchy and readability in these frames.
        tests = {t["id"]: t for t in self.records["tests"] if t.get("id")}
        def capture(key):
            test = tests.get(key, {})
            if test.get("_fixed"):
                test = tests.get(test.get("retest"), {})
            return test.get("_sha") if test.get("_done") else None

        if self.base["drawing"].get("version")==1:
            from visual_trace import size_and_difference
            try:
                pair = [tests.get(k,{}) for k in ("craft-scene","craft-change")]
                a,b = [tests.get(v.get("retest"),{}) if v.get("_fixed") else v for v in pair]
                size,_,_ = size_and_difference(self.root,a.get("screenshot"),b.get("screenshot"))
                if (any(not a.get(k) or a.get(k)!=b.get(k) for k in ("viewport","scenario","state","level"))
                        or a["viewport"]!=f"{size[0]}x{size[1]}"):
                    self.gaps.append("动作前后须同视口、同场景、同状态和关卡，截图按 CSS 像素保存")
            except (OSError,ValueError,ImportError,TypeError,AttributeError):
                self.gaps.append("动作前后缺少相同尺寸、像素有改变的实机截图或缺 Pillow")
        seen = set()
        for key in self.base["frames"]:
            digest = capture(key)
            if not digest or digest in seen:
                self.gaps.append(key + " · 需要独立实机截图，操作前后及窄屏不可复用同一文件")
            seen.add(digest)
        bound = set()
        for role in self.base["visible_roles"]:
            records = [r for r in self.records["assets"] if (r.get("role") or r.get("id")) == role]
            valid = False
            for row in records:
                if not row.get("_done"):
                    continue
                binding = row.get("binding", "")
                identity = (row.get("_file_hash"), binding)
                if not binding or binding == row.get("file") or identity in bound:
                    continue
                if not capture(row.get("evidence")):
                    continue
                bound.add(identity)
                valid = True
            if not valid:
                self.gaps.append(self.base["asset_roles"][role] +
                                 " · 需要工程文件、不同的实际绑定节点或切片 binding 与有截图的通过测试 ID")

    def check_depth(self):
        # Verify observations, not the truth of the gameplay or external calls.
        tests = {row["id"]: row for row in self.records["tests"] if row.get("id")}

        def passed(key):
            row = tests.get(key, {})
            if row.get("_fixed"):
                row = tests.get(row.get("retest"), {})
            return row if row.get("_done") and row.get("_sha") else {}

        observed = {}
        for key in self.base["depth_ids"]:
            row = tests.get(key, {})
            if key not in DEPTH_PAIR and row.get("status") == "na" and row.get("reason"):
                continue
            test = passed(key)
            if not test or test.get("actual") == test.get("expected"):
                self.gaps.append(key + " · 需要实际观察及通过的截图记录，返修后再测")
                continue
            missing = [k for k in DEPTH_FIELDS[key] if not test.get(k)]
            if missing:
                self.gaps.append(key + " · 补充 " + " / ".join(missing))
                continue
            observed[key] = test
            if key == "depth-variation" and normalize_goal(test["before"]) == normalize_goal(test["after"]):
                self.gaps.append("depth-variation · 说明不同情境中的具体决策和代价，只改关卡编号不算差异")
            if key == "depth-touch":
                self.check_touch(test)
        if all(k in observed for k in DEPTH_PAIR):
            low, active = (observed[k] for k in DEPTH_PAIR)
            if any(low[k] != active[k] for k in ("scenario", "metric")):
                self.gaps.append("操作对照 · 需使用同一起点 scenario 和同一指标 metric")
            if any(low[k] == active[k] for k in ("steps", "_sha")):
                self.gaps.append("操作对照 · 最低操作与主动策略需要不同的输入和独立截图")
            if any(t["outcome"] not in ("win", "loss", "partial", "endless", "free") for t in (low, active)):
                self.gaps.append("操作对照 · outcome 需为 win / loss / partial / endless / free")
            if self.base["depth"].get("mode") != "experience":
                if active["outcome"] == "loss":
                    self.gaps.append("主动策略尚未通过，补测能达成目标的玩法")
                if low["outcome"] == active["outcome"] and self.same_result(low["value"], active["value"]):
                    self.gaps.append("操作对照 · 结果与指标相同，请调整策略收益或难度并复测")
        sources = mapping(self.base["depth"].get("sources"))
        for section, label in (("knowledge", "知识"), ("assets", "素材")):
            if not sources.get(section) or (section == "assets" and self.base["library_disabled"]):
                continue
            logs = self.records[section]
            if not any(r.get("query") for r in logs):
                self.gaps.append(label + " · 缺少真实检索 query，无法访问时保留缺口")
            for row in logs:
                if row.get("status") == "na":
                    if not row.get("reason") and section == "knowledge":
                        self.gaps.append(record_name(row) + " · 说明知识条目未采用的原因")
                    continue
                if section == "assets" and row.get("origin") != "library":
                    continue
                if not row.get("query") or not passed(row.get("evidence")):
                    self.gaps.append(record_name(row) + " · 需要真实检索 query 和带截图的通过测试编号 evidence")
                if section == "assets" and (not row.get("binding") or row["binding"] == row.get("file")):
                    self.gaps.append(record_name(row) + " · 补充素材实际绑定节点或事件 binding")

    @staticmethod
    def same_result(a, b):
        if a.casefold() == b.casefold():
            return True
        try:
            x, y = (Decimal(v.replace(",", "")) for v in (a, b))
            return x.is_finite() and y.is_finite() and x == y
        except InvalidOperation:
            return False

    def check_touch(self, row):
        def pair(value, sep):
            match = re.fullmatch(r"(\d{1,5})\s*" + sep + r"\s*(\d{1,5})", value)
            return tuple(map(int, match.groups())) if match else ()

        viewport = pair(row["viewport"], "[xX×]")
        inside, outside = (pair(row[k], "[,，]") for k in ("hit", "miss"))
        if (not viewport or not inside or not outside or inside == outside
                or any(a >= b for point in (inside, outside) for a, b in zip(point, viewport))):
            self.gaps.append("depth-touch · 记录 viewport 宽x高及视口内两个不同的目标内外点 hit / miss，各填 x,y")

    def check_panel_items(self):
        supplied = self.progress.get("panel_items", [])
        entries = self.records["panel_items"] = []
        if not isinstance(supplied, list) or len(rows(supplied)) != len(supplied):
            self.gaps.append("panel_items 需要逐项填写升级选项对象")
        reason = clean(self.progress.get("panel_items_reason"))
        if not supplied and (len(reason) < 4 or reason.lower() in ("none", "无升级项", "暂无升级")):
            self.gaps.append("逐项填写 panel_items 的 name、art、screenshot、usage。无升级选项时用 panel_items_reason 说明具体原因")
        seen = set()
        for raw in rows(supplied):
            row = {k: clean(raw.get(k)) if isinstance(raw.get(k), str) else ""
                   for k in ("name", "art", "screenshot", "usage")}
            entries.append(row)
            title = "升级选项 · " + record_name(row)
            if not row["name"] or row["name"] in seen:
                self.gaps.append(title + " · 缺少可区分的选项名称 name")
            seen.add(row["name"])
            art = local_file(self.root, row["art"])
            digest = asset_hash(self.root, row["art"])
            if not art or not digest or digest in self.runtime or digest in self.references:
                self.gaps.append(title + " · art 需指向工程内的图标或绘制代码，不能用面板截图代替")
            if len(row["usage"]) < 4 or row["usage"] == row["name"]:
                self.gaps.append(title + " · usage 需说明图标的可见位置和升级效果")
            self.picture(row)

    def check_assets(self):
        planned = self.base["asset_roles"]
        logs = self.records["assets"]
        roles, linked, original = set(), set(), set()
        disabled = self.base["library_disabled"]
        reason = join(["计划已停用素材库" if disabled else "", self.progress.get("assets_reason")])
        if not any(r.get("query") for r in logs) and not reason:
            self.gaps.append("未记录素材检索，请补充实际查询或用 assets_reason 说明原因")
        tests = {r.get("id"): r for r in self.records["tests"]}
        for row in logs:
            key = row.get("role") or (row.get("id") if row.get("id") in planned else "")
            title = record_name(row)
            issues = []
            if not key:
                issues.append("缺少角色 role")
            roles.add(key)
            row["_role"] = planned.get(key, key)
            row["_query"] = row.get("query")
            if row.get("status") == "na":
                row["_origin"] = "检索后未采用" if row["_query"] else "不适用"
                if not row.get("reason"):
                    issues.append("说明未采用原因")
            else:
                kind = row.get("origin")
                row["_origin"] = {"library": "素材库", "original": "原创或程序绘制"}.get(kind)
                if not row["_origin"]:
                    issues.append("注明 origin 为 library 或 original")
                required = ["source", "license", "usage", "evidence"]
                candidate = {}
                if kind == "library":
                    if disabled:
                        issues.append("当前计划已停用素材库，不能登记为库内采用")
                    candidate = self.base["candidates"].get(row.get("source"), {})
                    if candidate and not row.get("license"):
                        row["license"] = candidate["license"]
                    required.append("query")
                elif kind == "original" and row["_query"]:
                    required.append("reason")
                missing = [k for k in required if not row.get(k)]
                if missing:
                    issues.append("补充 " + " / ".join(missing))
                if row.get("status") not in (None, "", "done", "passed"):
                    issues.append("尚未完成")
                related = tests.get(row.get("evidence"))
                if related:
                    if not related.get("_done"):
                        issues.append("关联的实测记录尚未通过")
                    elif not row.get("screenshot") and related.get("_sha"):
                        row["_sha"] = related["_sha"]
                digest = row["_file_hash"] = asset_hash(self.root, row.get("file"))
                source_file = row.get("original_file")
                claimed = row.get("sha256", "").lower()
                supplied = candidate.get("sha256", claimed)
                if candidate and claimed and supplied != claimed:
                    issues.append("此 ID 的填报摘要与计划候选不一致")
                if not digest:
                    issues.append("工程文件缺失或不可读")
                elif digest in self.runtime or digest in self.references:
                    issues.append("不得用运行截图或参考图代替素材文件")
                if kind == "library" or supplied:
                    original_hash = asset_hash(self.root, source_file) if source_file else digest
                    if not original_hash or supplied != original_hash:
                        issues.append("核对清单 SHA-256 与原文件，加工后用 original_file 指向原件")
                    elif original_hash in self.runtime or original_hash in self.references:
                        issues.append("素材原件不能是运行截图或参考图")
                    else:
                        row["_check"] = "与计划候选同 ID 文件摘要一致" if candidate else "与本次填报摘要一致"
                        if source_file:
                            row["_source_hash"] = original_hash
                if not issues:
                    row["_done"] = True
                    (linked if kind == "library" else original).add(digest)
            if issues:
                self.gaps.append(title + " · " + "，".join(issues))
        for key, name in planned.items():
            if key not in roles:
                self.gaps.append("未记录素材用途 · " + name + "，未使用可注明原因")
        if not (linked or original) and not reason:
            self.gaps.append("缺少有工程文件的素材应用或原创记录")
        self.asset_summary = join([f"按工程文件摘要去重，库内 {len(linked)} 份，原创 {len(original)} 份。",
                                   "仅核对本地文件与填报记录，检索和授权请核对来源。", reason])

    def check_work(self):
        if not self.records["tasks"] or all(r.get("status") == "na" for r in self.records["tasks"]):
            self.gaps.append("缺少开发任务")
        roles = set()
        objectives = {}
        levels = self.records["levels"]
        if len(levels) < self.base["requested"]:
            self.gaps.append(f"要求 {self.base['requested']} 关，仅记录 {len(levels)} 关")
        if not levels and self.mode == "levels":
            self.gaps.append("缺少逐关进度")
        if self.mode == "single" and not levels and not all(self.game[k] for k in ("success", "failure", "replay")):
            self.gaps.append("补充单局目标、失败条件和重开方式")
        for key in ("tasks", "pages", "levels"):
            for r in self.records[key]:
                name = record_name(r)
                status = r.get("status", "pending")
                if key == "pages":
                    role = ROLE_ALIAS.get(r.get("role"), r.get("role"))
                    roles.add(role)
                if status == "na" and r.get("reason") and (key == "tasks" or
                        (key == "pages" and (role not in ROLES or (role == "save" and self.mode == "single")))):
                    continue
                if key == "levels":
                    goal = normalize_goal(r.get("objective", ""))
                    if not goal or not r.get("failure") or (len(levels) > 1 and not r.get("change")):
                        self.gaps.append(name + " · 核对目标、挑战变化和失败条件")
                    # A shared goal can have distinct layouts, rules or budgets.
                    challenge = normalize_goal(clean(r.get("change")))
                    signature = (goal, challenge)
                    if goal and signature in objectives:
                        self.gaps.append(name + " · 关卡目标重复且挑战变化相同，请与 " + objectives[signature] + " 区分")
                    objectives[signature] = name
                if status not in ("done", "passed"):
                    self.gaps.append(name + " · " + ("核对豁免条件与原因" if status == "na" else STATUS.get(status, "未知状态")))
                elif not r.get("evidence"):
                    self.gaps.append(name + " · 实现缺少证据")
                else:
                    r["_done"] = True
        for role, label in ROLES.items():
            if role not in roles:
                self.gaps.append("未记录页面或操作 · " + label)

    def check_tests(self):
        tests = self.records["tests"]
        passed = set()
        for r in tests:
            r.setdefault("status", "untested")
            if r.get("kind") not in ("acceptance", "regression"):
                self.gaps.append(record_name(r) + " · 注明验收或回归")
            if r["status"] == "passed" and all(r.get(k) for k in ("steps", "expected", "actual")):
                if r.get("id") in self.craft_tests and (not r.get("_sha") or r["actual"] == r["expected"]):
                    r["_missing"] = "补充实际运行截图与具体观察"
                    continue
                r["_done"] = True
                if r.get("kind") == "regression":
                    passed.add(r.get("id"))
        with_screen = {r["id"] for r in tests if r.get("_done") and r.get("_sha") and r.get("id")}
        for r in tests:
            required = r.get("id") in self.craft_tests and r["id"] in ("craft-scene", "craft-economy")
            if r.get("_done") or (r["status"] == "na" and r.get("reason") and not required):
                continue
            if r["status"] == "failed" and r.get("fix") and r.get("retest") and r.get("retest") in passed and r.get("actual"):
                if r.get("id") in self.craft_tests and r["retest"] not in with_screen:
                    self.gaps.append(record_name(r) + " · 复测缺运行截图")
                    continue
                r["_fixed"] = True
                continue
            note = {"failed": "失败，补充返修及通过的回归记录", "passed": "缺步骤、预期或实测"}.get(r["status"], "未通过验收")
            self.gaps.append(record_name(r) + " · " + r.get("_missing", note))
        for kind, name in (("acceptance", "验收"), ("regression", "回归")):
            if not any(r.get("kind") == kind and (r.get("_done") or r.get("_fixed")) for r in tests):
                self.gaps.append("缺少有实测记录且通过的" + name)


FIELDS = {
    "tasks": (("owner", "负责人"), ("depends", "前置任务"), ("accept", "验收条件")),
    "pages": (("role", "用途"), ("action", "操作"), ("target", "去向")),
    "levels": (("original", "计划目标"), ("objective", "目标"), ("target", "目标值"), ("moves", "步数"),
               ("change", "挑战变化"), ("hint", "提示"), ("failure", "失败条件"), ("verify", "验收方式"), ("reward", "奖励")),
    "references": (("source", "出处"), ("screens", "对应页面"), ("basis", "计划观察"), ("fit", "适用范围"),
                   ("limit", "限制"), ("observed", "读图记录"), ("adoption", "实际取舍")),
    "assets": (("_role", "角色"), ("_query", "检索记录"), ("_origin", "取用方式"),
               ("source", "来源"), ("license", "授权"), ("file", "工程文件"), ("_file_hash", "文件 SHA-256"),
               ("_source_hash", "原件 SHA-256"), ("_check", "校验依据"), ("binding", "实际节点或切片"), ("usage", "使用位置与处理")),
    "knowledge": (("query", "检索记录"), ("source", "调用来源"), ("usage", "应用与取舍")),
    "panel_items": (("art", "图标或绘制代码"), ("usage", "显示位置与升级效果"), ("screenshot", "面板截图")),
    "tests": (("steps", "步骤"), ("original", "计划验收"), ("expected", "预期"), ("actual", "实测"),
              ("scenario", "对照条件"), ("outcome", "实际结果"), ("metric", "比较指标"), ("value", "实测值"),
              ("before", "初始对策"), ("after", "后续对策"), ("viewport", "视口"), ("hit", "目标内"), ("miss", "目标外"),
              ("run", "采集记录"), ("fix", "返修"), ("retest", "复测编号")),
    "runs": (("viewport", "视口"), ("capture", "采集状态"), ("actions", "操作顺序"), ("errors", "错误与请求"), ("overflow", "画面溢出")),
}


def fields(row, labels):
    pairs = "".join(f"<dt>{label}</dt><dd>{esc(row[k])}</dd>" for k, label in labels if row.get(k))
    return f"<dl>{pairs}</dl>" if pairs else ""


def card(report, section, row, shown):
    name = esc(record_name(row))
    status = row.get("status", "pending" if section in ("tasks", "pages", "levels") else "")
    label = STATUS.get(status, "状态未知" if status else "")
    tone = "warn" if status == "failed" else ""
    if row.get("_done"):
        tone = "ok"
    elif status in ("done", "passed"):
        label, tone = "证据不足", "warn"
    if row.get("_fixed"):
        label = "失败后已复测"
    if section == "tests":
        label = {"acceptance": "验收", "regression": "回归"}.get(row.get("kind"), "测试") + " · " + label
    body = fields(row, FIELDS[section] + (("evidence", "证据"), ("reason", "说明")))
    sha = row.get("_sha")
    media = ""
    if sha:
        kind = "计划参考图 · 摘要一致" if section == "references" and row.get("_bound") and row.get("preview_sha256") else (
            "本地参考图" if section == "references" else "运行截图")
        if sha in shown:
            media = f'<a class="link" href="#p{sha}">{kind} ↗ {sha[:12]}</a>'
        else:
            shown.add(sha)
            media = (f'<figure id="p{sha}"><a href="#p{sha}"><img loading="lazy" src="{report.media[sha]}" alt="{name}"></a>'
                     f'<figcaption>{kind} · SHA-256 {sha[:12]} <a href="#{section}">收起</a></figcaption></figure>')
        if section == "references" and row.get("_bound") and (row["source"], sha) in report.pairs:
            frame, job, assessment = report.pairs[row["source"], sha]
            media = (f'<div class="pair">{media}<figure><a href="#p{frame}">'
                     f'<img loading="lazy" src="{report.media[frame]}" alt="运行截图 · {esc(job)}"></a>'
                     f'<figcaption>实机对照 · {esc(job)} · {frame[:12]}</figcaption></figure></div>'
                     f'<p class="note">实测记录　{esc(assessment)}</p>')
    elif section == "references" and not row.get("_catalog_only"):
        media = '<p class="missing">原图未核实，不能据此确认视觉细节。</p>'
    return (f'<article><div><header><h3>{name}</h3><b class="{tone}">{label}</b></header>'
            f'{body}</div>{media}</article>')


STYLE = """
*{box-sizing:border-box}html{background:#f4f3ed;color:#193331;font:16px/1.65 system-ui,"Microsoft YaHei",sans-serif}
body{max-width:1110px;margin:auto;padding:32px 4vw 64px}a{color:inherit;text-underline-offset:4px}
h1,h2,h3,p,figure,dl{margin:0}h1{font-size:clamp(28px,4vw,50px);line-height:1.24;letter-spacing:-.03em;margin:20px 0 10px}
h2{font-size:22px;margin:36px 0 14px}h2 small{font:15px monospace;color:#477770;margin-right:14px}
h3{font-size:17px;line-height:1.55}small,dt,figcaption,.note{color:#56716e;font-size:14px}
.top,header,nav,figcaption{display:flex;align-items:baseline;justify-content:space-between;gap:12px}
.top{font-size:13px;letter-spacing:.06em;font-weight:600}main,article,dd{overflow-wrap:anywhere;min-width:0}
.hero{background:#143b37;color:#fafbf4;padding:clamp(18px,4vw,40px);border-radius:18px;margin:18px 0}
.hero p,.hero dt{color:#d5e6e1}.hero dl{margin-top:20px}.hero h1{max-width:24em}
.stats{margin-top:26px;display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid #4d6b66;padding-top:18px;gap:18px}
strong{display:block;color:#d5f1b2;font:500 34px/1.2 system-ui;font-variant-numeric:tabular-nums}
.stats span{font-size:13px}nav{flex-wrap:wrap;font-size:14px;margin:24px 0}nav a{text-decoration:none}
nav a:hover,.link{color:#116e62;text-decoration:underline}.note{margin:10px 0 16px}
article{border-top:1px solid #ccd5cf;background:#fffefa;padding:19px 21px}
article:first-of-type{border-radius:12px 12px 0 0}article:last-of-type{border-radius:0 0 12px 12px}
article:only-of-type{border-radius:12px}b{flex:none;background:#eeefec;border-radius:5px;padding:2px 8px;font-size:13px;color:#556563}
b:empty{display:none}.ok{background:#dff2e9;color:#115f50}.warn,.missing{color:#99421e;background:#ffebdb}
.missing{padding:10px 15px;margin-top:16px;border-radius:6px}.link{font-size:14px}
dl{display:grid;grid-template-columns:7em 1fr;gap:5px 12px;margin-top:12px}dd{margin:0;font-size:15px;white-space:pre-wrap}
figure{margin-top:14px;background:#eeefea;border-radius:8px;padding:12px}img{display:block;width:100%;max-height:380px;object-fit:contain;cursor:zoom-in}
figure:target img{max-height:none;cursor:auto}figure:target{outline:2px solid #25635d}
.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:12px}
.pair img{height:310px}.pair figure:target{grid-column:1/-1}.pair figure:target img{height:auto}
figcaption{font:13px/1.6 monospace;padding-top:10px}figure:not(:target) figcaption a{display:none}
details{padding:18px 24px;border-radius:12px;background:#fff6e7;color:#753d23}summary{font-weight:700;cursor:pointer}
ol{margin-bottom:0;padding-left:24px}li{padding:5px 0}footer{margin-top:36px;border-top:1px solid #ccd5cf;padding-top:20px}
@media(max-width:650px){body{padding:18px 12px}.top,header{flex-wrap:wrap}.stats{grid-template-columns:repeat(2,1fr)}
dl{grid-template-columns:4em 1fr;gap:6px 10px}article{padding:14px}nav{justify-content:start;gap:8px 19px}.top{font-size:12px}}
@media print{nav{display:none}article,figure{break-inside:avoid}body{padding:0}*{print-color-adjust:exact}img{max-height:60vh}}
"""


def reference_status(report):
    refs = [r for r in report.records["references"] if r.get("_bound")]
    verified = [r for r in refs if r.get("_sha")]
    notes = sum(bool(r.get("observed") and r.get("adoption")) for r in verified)
    paired = sum((r["source"], r["_sha"]) in report.pairs for r in verified)
    status = (f"计划图源 {len(refs)} · 本地可读 {len(verified)} · 有读图和取舍记录 {notes} · 有实机对照 {paired}。")
    if len(verified) < len(refs):
        status += "核对原回包中的图片块、图号和摘要。若只保存了结构化结果，补用本地同摘要原件。"
    elif not refs:
        status += "本次没有可核对的计划图源。目录查询和示例图不能证明收到参考图。"
    quota = report.base.get("quota", {})
    if quota.get("remaining") == 0 or quota.get("status") == "exhausted":
        status += "图片额度已用完，停止补图。"
    return status


def preview_references(report):
    """Render only locally verified plan pictures, before the first drawing job."""
    from visual_trace import folder
    status = reference_status(report)
    print(status)
    seen = set()
    content = "".join(card(report, "references", r, seen) for r in report.records["references"])
    private = folder(report.root)
    # A host may support local image viewing without an HTML renderer. Export only
    # validated original bytes under digest-derived names. Never replace another file.
    for sha, uri in report.media.items():
        mime, encoded = uri.split(",", 1)
        ext = mime.split("/")[1].split(";")[0]
        file = private / f"reference-{sha}.{ext}"
        if file.is_symlink():
            raise ValueError("Unsafe reference path")
        if file.exists():
            if asset_hash(report.root, file.relative_to(report.root).as_posix()) != sha:
                raise ValueError("Saved reference changed")
        else:
            with file.open("xb") as handle:
                handle.write(base64.b64decode(encoded, validate=True))
        print("Inspect", file.relative_to(report.root).as_posix())
    out = private / "REFERENCE.html"
    save_report(out, MARK + f"""<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'">
<title>绘制前核图</title><style>{STYLE}</style></head><body><main id="references">
<div class="top">U9　/　绘制前核图　·　仅限本地对照</div><h1>{esc(report.base['title']) or '参考图与取舍'}</h1>
<p>{esc(status)}</p><p class="note">点开实图。先找出玩家操作的物件、视觉焦点和留白，再确定本作要改什么。
只按标明的用途借鉴。缺图时原创补足，不重复付费策划。</p>{content}</main></body></html>""")
    print("Open .u9-art/REFERENCE.html before drawing. Keep .u9-art private.")


def render(report):
    data, base = report.progress, report.base
    title = esc(data.get("title")) or esc(base["title"]) or "游戏开发进度"
    stamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")
    mode = {"single": "单局", "levels": "关卡制"}.get(report.mode, "模式未注明")
    origin = "已读取计划" if report.has_plan else "未提供计划，无法核对计划覆盖"
    origin += " · " + getattr(report, "lookup_status", "线上检索未核对")
    counts = []
    for key, caption in (("tasks", "有证据的任务"), ("tests", "有实测的通过记录")):
        entries = report.records[key]
        counts.append((f"{sum(bool(r.get('_done')) for r in entries)} / {len(entries)}", caption))
    counts.extend([(len(report.runtime), "运行截图"), (len(report.gaps), "待核对与返修")])
    stats = "".join(f"<span><strong>{n}</strong>{label}</span>" for n, label in counts)
    info = fields({"build": data.get("build"), "entry": report.entry, **report.game},
                  (("build", "构建版本"), ("entry", "工程入口"), ("loop", "玩法循环"),
                   ("success", "达成条件"), ("failure", "失败条件"), ("replay", "重开")))
    sections = dict(SECTIONS)
    entries = dict(report.records)
    if base["item_icons"]:
        sections["panel_items"] = "升级选项与图标"
    if report.runs:
        sections["runs"] = "运行采集"
        entries["runs"] = report.runs
    nav = "".join(f'<a href="#{k}">{v}</a>' for k, v in sections.items())
    parts = [MARK, f"""<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{title} · 开发进度</title><style>{STYLE}</style></head><body><main>
<div class="top"><span>U9　/　游戏开发进度</span><time>{stamp}</time></div>
<div class="hero"><div>{origin}　·　{mode}</div><h1>{title}</h1><p>{esc(base['goal'])}</p>
{info}<div class="stats">{stats}</div></div>
<p class="note">计划用于对照，实施与测试结果来自本地记录。脚本仅检查记录和文件，不运行游戏，也不授予开发、验收或发布许可。</p>
<nav><a href="#gaps">待修清单</a>{nav}</nav>"""]
    if report.gaps:
        todo = "".join(f"<li>{esc(item)}</li>" for item in report.gaps)
        parts.append(f'<details id="gaps" open><summary>待修与未测 · {len(report.gaps)}</summary><ol>{todo}</ol></details>')
    else:
        parts.append('<p id="gaps">记录检查未发现缺项，仍需核对实际运行表现。</p>')
    if getattr(report, "play_audit", None):
        review = report.play_audit
        parts.append("<section><h2>关键操作与实机复核</h2>")
        for line in review:
            parts.append("<article>" + esc(line) + "</article>")
        parts.append("</section>")
    if report.visual_audit:
        parts.append("<section><h2>从构图到实机</h2><p>逐层隐藏检查可见变化。调用方自报仍需对照工具日志，像素变化需结合画面判断。</p>")
        for line in report.visual_audit:
            parts.append("<article>"+esc(join(line))+"</article>")
        parts.append("</section>")
    shown = set()
    for n, (key, heading) in enumerate(sections.items(), 1):
        parts.append(f'<section id="{key}"><h2><small>{n:02}</small>{heading}</h2>')
        note = {"levels": join([base["basis"], base["phases"]]),
                "assets": report.asset_summary,
                "references": join([reference_status(report), base["advice"], "点图查看大图。画面效果需人工判断，档案图仅用于对照。"]),
                "knowledge": "计划建议，尚需核对实际调用 · " + base["suggestions"] if base["suggestions"] else ""}.get(key)
        if note:
            parts.append(f'<p class="note">{esc(note)}</p>')
        if not entries[key]:
            empty = "单局按达成条件、失败与重开核对。" if key == "levels" and report.mode == "single" else "未记录"
            parts.append(f'<article>{esc(data.get(key + "_reason")) or empty}</article>')
        for r in entries[key]:
            parts.append(card(report, key, r, shown))
        parts.append("</section>")
    parts.append('<footer class="note">本地离线报告　·　含参考图与运行证据，请按来源授权范围保存。　<a href="#">返回顶部</a></footer></main></body></html>')
    return "".join(parts)


def save_report(out, text):
    if out.suffix.lower() != ".html" or out.is_symlink():
        raise ValueError("Invalid HTML path")
    if out.exists():
        with out.open("rb") as f:
            if not f.read(len(LEGACY_MARK)).startswith((MARK.encode(), LEGACY_MARK.encode())):
                raise ValueError("Refusing to overwrite an unrelated file")
    with tempfile.NamedTemporaryFile(dir=out.parent, delete=False) as tmp:
        name = Path(tmp.name)
        try:
            tmp.write(text.encode("utf-8"))
            tmp.close()
            os.replace(name, out)
        finally:
            name.unlink(missing_ok=True)


LOOKUPS = {"genre":"get_catalog","project":"get_catalog","screens":"search_archived_screens",
           "skills":"list_skills","assets":"list_assets"}
RECEIPT_TOOLS = {**LOOKUPS, "references":"find_best_references"}


def local_drawing():
    """A project-owned layout still needs image-call and visible-use checks without a plan."""
    roles = [("opening","home"), ("stage-1","hud"), ("action","hud"), ("controls","hud"),
             ("payoff","victory"), ("failure","failure")]
    return dict(version=1, references=[], jobs=[dict(id=k,state=s,source_ids=[],improve="") for k,s in roles])


def session(root, create=False):
    """New build marker persists independently of an editable progress template."""
    from uuid import uuid4
    path = root / ".u9-build.json"
    if path.is_symlink():
        raise ValueError("Unsafe build marker")
    if create and not path.exists():
        with path.open("x", encoding="utf8") as handle:
            json.dump({"build_id":uuid4().hex, "access":"connected", "reason":"",
                       "receipts":[], "decisions":{}},handle,indent=2)
    if not path.exists():
        return {}
    row = read_json(path)
    if not isinstance(row.get("build_id"), str) or not re.fullmatch("[a-f0-9]{32}", row["build_id"]):
        raise ValueError("Invalid build marker")
    return row


def check_lookups(root, has_plan):
    state = session(root)
    if not state:
        return "未建立在线检索记录，不能认定用过线上服务", []
    mode = state.get("access")
    if mode in ("offline","unavailable"):
        reason = state.get("reason")
        proof = isinstance(reason,str) and reason.strip()
        if mode == "offline":
            return "明确离线，未核验线上服务", ([] if proof else ["离线须有明确的禁网或未获外部访问许可的依据"])
        return "线上能力未核验", ["检索服务不可用，记录真实错误，不能认定通过线上检查"]
    if mode not in ("connected","free"):
        return "须确认检索范围", ["access 须为 connected、free、offline 或 unavailable"]
    found = set()
    issues = []
    receipts = state.get("receipts")
    if not isinstance(receipts, list) or len(rows(receipts)) != len(receipts):
        issues.append("目录回执须为对象数组")
    for item in rows(receipts):
        step = item.get("step")
        if (not isinstance(step,str) or step not in RECEIPT_TOOLS or item.get("tool") != RECEIPT_TOOLS[step]
                or item.get("build_id") != state["build_id"]
                or not isinstance(item.get("result_sha256"), str) or not re.fullmatch("[a-f0-9]{64}", item["result_sha256"])
                or type(item.get("count")) is not int or item["count"] < 0):
            issues.append("目录回执与本项目或查询步骤不符")
            continue
        found.add(step)
    for step, tool in LOOKUPS.items():
        if step not in found:
            issues.append("缺少本次免费查询回执 " + tool + " · " + step)
    decisions = mapping(state.get("decisions"))
    for name in ("screens","skills","assets"):
        if not isinstance(decisions.get(name),str) or not decisions[name].strip():
            issues.append("补充候选、取舍或真实未命中原因 · " + name)
    if mode == "connected" and not has_plan:
        issues.append("缺少策划回包，核实授权并用同一 delivery_id 恢复。只允许免费查询时用 free 并说明原因")
    if mode == "free" and (not isinstance(state.get("reason"),str) or not state["reason"].strip()):
        issues.append("记录只使用免费目录的原因")
    scope = "已提供策划" if has_plan else "仅目录，未核验付费交付"
    extra = " · 已核对选图回执" if "references" in found else ""
    return f"本地核对查询回执 {len(found.intersection(LOOKUPS))}/5{extra} · {scope}。回执与采用分开核对", issues


def begin_recipe(root, goal, actions):
    """Preserve edited recipes, old build markers and unrelated project files."""
    from build_recipe import build_recipe
    path = root / "recipe.json"
    if path.is_symlink():
        raise ValueError("Unsafe recipe")
    if path.exists():
        recipe = read_json(path)
        if recipe.get("version") != 1 or not isinstance(recipe.get("actions"), list):
            raise ValueError("Unrecognized recipe.json")
        print("Reusing recipe.json. Check its actions against the current request.")
    else:
        recipe = build_recipe(goal, actions or None)
        with path.open("x", encoding="utf-8") as handle:
            json.dump(recipe, handle, ensure_ascii=False, indent=2)
    print("Review recipe.json before production. Core actions:",
          ", ".join(clean(row.get("label")) for row in rows(recipe["actions"])) or "add the actual player actions")


def uses_recipe(root, state):
    if state.get("recipe"):
        return True
    # A client may rewrite the marker using the old schema. Keep the action
    # checks for our drafts, without claiming unrelated files in older games.
    if not (root / "recipe.json").is_file():
        return False
    from play_checks import read
    try:
        doc = read(root, "recipe.json")
    except (ValueError, OSError, RuntimeError, RecursionError):
        return False
    return (isinstance(doc, dict) and doc.get("version") == 1
            and isinstance(doc.get("actions"), list) and isinstance(doc.get("production"), list))


def review_enabled(root, state):
    """Leave projects made before the joint art and knowledge review opt-in."""
    if state.get("review_version") == 1:
        return True
    if not (root / "recipe.json").is_file():
        return False
    from play_checks import read
    try:
        return mapping(mapping(read(root, "recipe.json")).get("art_direction")).get("version") == 1
    except (ValueError, OSError, RuntimeError, RecursionError):
        return False


def review_templates(root):
    from art_review import template as art_template
    from knowledge_effect import template as effect_template
    for filename, make in (("art-review.json", art_template), ("knowledge-effects.json", effect_template)):
        path = root / filename
        if not path.exists() and not path.is_symlink() and not (root / "work" / filename).exists():
            with path.open("x", encoding="utf8") as f:
                json.dump(make(), f, ensure_ascii=False, indent=2)


def review_audit(report, state):
    from art_review import verify as visual
    from knowledge_effect import verify as effects
    enabled = review_enabled(report.root, state)
    result = []
    for label, name, check in (("同屏美术", "art-review.json", visual),
                               ("知识效果", "knowledge-effects.json", effects)):
        if not enabled and not any((folder / name).is_file() for folder in (report.root, report.root / "work")):
            continue
        try:
            outcome = check(report.root)
        except (OSError, ValueError, RuntimeError, RecursionError, TypeError, AttributeError, KeyError):
            outcome = dict(status="incomplete", gaps=["检查 " + name + " 与证据文件"])
        report.gaps.extend(label + " · " + clean(g) for g in outcome.get("gaps", []))
        status = {"pass": "记录齐备", "fail": "需返修"}.get(outcome.get("status"), "证据不足")
        if check is visual:
            result.append(f"{label} · {status} · 已核对 {outcome.get('frames', 0)} 帧 · 画风与动作须看实图复核")
        else:
            result.append(join([label, status, clean(outcome.get("summary"))]))
            linked = {row["id"] for row in outcome.get("results", [])
                      if row.get("outcome") in ("adopted", "improved", "unchanged", "regressed")}
            for row in report.records["knowledge"]:
                if (row.get("source") and row.get("usage") and row.get("status") != "na"
                        and row.get("id") not in linked):
                    report.gaps.append("知识效果 · " + record_name(row) + " 缺同 ID 的采用记录")
            for row in outcome.get("results", []):
                if "primary" in row:
                    m = row["primary"]
                    result.append(join([clean(row["id"]), clean(m["metric"]),
                                        f"{m['before']:.4g} → {m['after']:.4g}",
                                        f"{row['cases']} 个配对用例", clean(row["outcome"])]))
    return result


def recipe_actions(root):
    from play_checks import definitions, read
    recipe = read(root, "recipe.json")
    if not isinstance(recipe, dict) or recipe.get("version") != 1 or not rows(recipe.get("actions")):
        raise ValueError("Define the actual actions in recipe.json")
    definitions(recipe["actions"])
    return recipe["actions"]


def play_audit(report, state):
    """Track query, adoption and tested use separately, including free builds."""
    from play_checks import verify
    required = []
    if state.get("recipe") or (report.root / "recipe.json").exists():
        try:
            required = recipe_actions(report.root)
        except (ValueError, OSError, RuntimeError, RecursionError):
            report.gaps.append("缺少或无法读取 recipe.json 的核心操作，请核对本次需求")
    result = verify(report.root, required=required)
    report.gaps.extend("操作复核 · " + msg for msg in result["gaps"])
    status = {"pass": "记录通过", "fail": "需返修", "incomplete": "证据不足"}[result["status"]]
    audit = [join([status, "操作 " + "、".join(result["actions"]), f"截图 {result['frames']} 张",
                   "检查 " + "、".join(result["checks"])])]
    tested = {r["id"] for r in report.records["tests"] if r.get("_done") and r.get("_sha") and r.get("id")}
    for section, step, title in (("knowledge", "skills", "知识"), ("assets", "assets", "素材")):
        receipts = [r for r in rows(state.get("receipts")) if r.get("step") == step]
        used = [r for r in report.records[section] if r.get("status") != "na" and r.get("source")
                and r.get("usage") and r.get("origin") != "original"]
        backed = [r for r in used if r.get("evidence") in tested and (section != "assets" or r.get("binding"))]
        audit.append(f"{title} · 查询 {len(receipts)} 次 · 有结果 {sum(type(r.get('count')) is int and r['count'] > 0 for r in receipts)} 次"
                     f" · 记录采用 {len(used)} 项 · 关联通过测试和截图 {len(backed)} 项")
        for r in used:
            if r not in backed:
                report.gaps.append(title + " · " + record_name(r) + " 请用 evidence 关联带图的通过测试，素材须填写 binding")
    return audit


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--project", type=Path, default=Path.cwd(), help="existing game directory")
    cli.add_argument("--plan", type=Path, help="MCP result or structuredContent (default GAME/plan.json)")
    cli.add_argument("--progress", type=Path, help="local record (default GAME/progress.json)")
    cli.add_argument("--out", type=Path, help="HTML destination (default GAME/PROGRESS.html)")
    cli.add_argument("--goal", help="with --preflight, prepare an editable local recipe.json")
    cli.add_argument("--action", action="append", help="explicit player action, repeat as needed with --goal")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true", help="write a new editable template, never overwrite")
    mode.add_argument("--check", action="store_true", help="export, then exit 1 for gaps, 0 for complete records")
    mode.add_argument("--preflight", action="store_true", help="start a private lookup record before production")
    mode.add_argument("--verify-lookups", action="store_true", help="verify the free catalogue replies for this build")
    args = cli.parse_args(argv)
    if (args.goal and not args.preflight) or (args.action and not args.goal):
        cli.error("Use --preflight --goal for action planning")
    try:
        root = args.project.resolve(strict=True)
        if not root.is_dir():
            cli.error("--project must be a game directory")
        plan = args.plan or root / "plan.json"
        progress = args.progress or root / "progress.json"
        out = args.out or root / "PROGRESS.html"
        if plan.resolve() == progress.resolve() or out.resolve() in (plan.resolve(), progress.resolve()):
            cli.error("Use different paths for plan, progress and report")
        has_plan = args.plan is not None or plan.exists()
        if args.preflight:
            current = session(root, True)
            if args.goal:
                new_recipe = not (root / "recipe.json").exists()
                begin_recipe(root, args.goal, args.action)
                current["recipe"] = "recipe.json"
                if new_recipe:
                    current["review_version"] = 1
                if review_enabled(root, current):
                    review_templates(root)
                    print("Keep the free list_skills response. Pick an application card, save a baseline, compare the same inputs and inspect full frames in art-review.json.")
                marker = root / ".u9-build.json"
                with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=root, delete=False) as tmp:
                    json.dump(current, tmp, ensure_ascii=False, indent=2)
                os.replace(tmp.name, marker)
            print("build_id", current["build_id"])
            print("Save per-step build_receipt and decisions in .u9-build.json. Free queries first: get_catalog genre/project, search_archived_screens, list_skills, list_assets. File delivery and credit authorization are separate.")
            return 0
        raw = read_json(plan) if has_plan else {}
        log = read_json(progress) if not args.init and (args.progress is not None or progress.exists()) else {}
        redact(raw, log)
        data, design, images = read_plan(raw) if has_plan else ({}, {}, [])
        if args.verify_lookups:
            if not session(root):
                print("Missing .u9-build.json. Run --preflight before starting.")
                return 1
            status, errors = check_lookups(root, has_plan)
            print(status, *errors, sep="\n")
            if has_plan:
                preview = Report(root, baseline(data, design), log, images, True, preview=True)
                preview_references(preview)
                errors.extend(preview.gaps)
                for issue in preview.gaps:
                    print(issue)
            else:
                print("未提供计划图源。目录回执不含参考图，按授权范围原创绘制。")
            return int(bool(errors))
        base = baseline(data, design)
        if not has_plan and (args.init or session(root)):
            base["drawing"] = local_drawing()
        if args.init:
            if progress.suffix.lower() != ".json" or progress.exists() or progress.is_symlink():
                cli.error("Choose a new progress JSON path. Existing records are preserved.")
            if not has_plan or mapping(design.get("scene_art")).get("drawing"):
                current = session(root, True)
                print("Run --verify-lookups before drawing. Free catalogue checks use build_id", current["build_id"])
            template = starter(base, root)
            if uses_recipe(root, session(root)):
                from play_checks import template as action_template
                if review_enabled(root, session(root)):
                    review_templates(root)
                actions = recipe_actions(root)
                checks = root / "play-checks.json"
                if not checks.exists():
                    with checks.open("x", encoding="utf-8") as f:
                        json.dump(action_template(actions), f, ensure_ascii=False, indent=2)
                for r in template["knowledge"]:
                    r.update(query="", evidence="", reason="")
                for r in template["assets"]:
                    r.setdefault("binding", "")
                print("Fill play-checks.json with actual measurements and project-relative frames.")
            with progress.open("x", encoding="utf-8") as f:
                json.dump(template, f, ensure_ascii=False, indent=2)
            print("Created progress template. Fill actual evidence before checking.")
            return 0
        report = Report(root, base, log, images, has_plan)
        report.lookup_status, errors = check_lookups(root, has_plan)
        report.gaps.extend(errors)
        state = session(root)
        if uses_recipe(root, state) or (root / "play-checks.json").exists():
            report.play_audit = play_audit(report, state)
        if review_enabled(root, state) or any(
                (folder / name).is_file() for folder in (root, root / "work")
                for name in ("art-review.json", "knowledge-effects.json")):
            report.play_audit = getattr(report, "play_audit", []) + review_audit(report, state)
        save_report(out, render(report))
        print(f"Exported offline HTML. Gaps: {len(report.gaps)}. Runtime images: {len(report.runtime)}.")
        return int(args.check and bool(report.gaps))
    except (OSError, ValueError, AttributeError, TypeError, RecursionError, RuntimeError) as exc:
        cli.error(f"Cannot export ({type(exc).__name__}). Check JSON, project and output paths. Use a new .html file.")


if __name__ == "__main__":
    sys.exit(main())
