"""Exercise the portable CLI in a new project for every test. No service calls."""

import base64
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "skills/uten-game-dev/scripts/game_progress.py"
PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
RAW = base64.b64decode(PNG)
SHA = hashlib.sha256(RAW).hexdigest()


def plan():
    drawing = dict(source_id="archive:42", preview_sha256=SHA, image_number=2,
                   layout_only=True, fit={"advice": "只借间距"}, ticket="opaque-service-credential")
    screen = {"screen": "play", "label": "局内", "reference_drawing": drawing}
    design = {
        "tasks": [dict(id="art", output="制作背景", owner="美术", accept="层级可辨", status="passed")],
        "screens": [dict(id="play", role="hud", label="局内")],
        "visual_review": {"screens": [screen]},
        "planning": {"level_basis": "阶段建议，非新增关卡数量",
                     "levels": [dict(id="intro", phase="首轮教学"), dict(id="recovery", phase="恢复")],
                     "references": [dict(id="R1", source_id="archive:42", game="参考游戏", image_number=2, sha256=SHA)]},
        "gameplay": dict(success="接住目标", failure="超时", replay="再次进入"),
        "first_play": {"steps": [dict(id="start", label="启动", action="按开始", check="仅开启一次")]},
    }
    return {"result": {"structuredContent": {"design_plan": design, "workflow": {"can_implement": True}},
                       "content": [{"type": "text", "text": "never print raw blocks"},
                                   {"type": "image", "data": "a2V5"},
                                   {"type": "text"}, {"type": "image", "data": PNG}]}}


def single():
    return {
        "title": "单局记录", "mode": "single", "build": "r4",
        "tasks": [dict(id="play", status="done", evidence="构建 r4 输入可用")],
        "pages": [dict(id=r, role=r, status="done", evidence="手动操作两次") for r in ("home", "play", "result", "retry")]
                 + [dict(id="save", role="save", status="na", reason="单局不保留进度")],
        "gameplay": dict(success="接住目标", failure="超时", replay="再次进入"),
        "references_reason": "没有外部参考", "assets_reason": "程序绘制", "knowledge_reason": "用户要求本地开发",
        "tests": [dict(id="a", kind="acceptance", status="passed", steps="点击", expected="击中", actual="击中",
                       screenshot="截图.png"),
                  dict(id="b", kind="regression", status="passed", steps="连按重开", expected="只重置一次", actual="重置一次")],
    }


class TestProgress(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "游戏"
        self.root.mkdir()
        self.out = self.root / "PROGRESS.html"
        self.progress = self.root / "progress.json"
        (self.root / "index.html").write_text("game", encoding="utf-8")
        (self.root / "截图.png").write_bytes(RAW)

    def write(self, data, name="progress.json"):
        (self.root / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8-sig")

    def cli(self, *args, code=0):
        run = subprocess.run([sys.executable, "-B", "-X", "utf8", str(SCRIPT), "--project", str(self.root), *args],
                             capture_output=True, encoding="utf-8", timeout=15)
        self.assertEqual(run.returncode, code, run.stderr + run.stdout)
        self.assertNotIn("Traceback", run.stderr)
        return self.out.read_text(encoding="utf-8") if self.out.exists() else ""

    def test_offline_missing_inputs_and_no_accidental_overwrite(self):
        self.assertIn("未提供计划", self.cli())
        self.assertIn("未提供进度记录", self.cli("--check", code=1))
        self.cli("--out", str(self.root / "index.html"), code=2)
        self.assertEqual((self.root / "index.html").read_text(), "game")
        self.cli("--init")
        before = self.progress.read_bytes()
        self.cli("--init", code=2)
        self.assertEqual(self.progress.read_bytes(), before)
        self.progress.write_text("{malformed")
        self.cli("--check", code=2)

    def test_mcp_image_binding_stage_model_and_no_claims_from_plan(self):
        self.write(plan(), "plan.json")
        self.cli("--init")
        draft = json.loads(self.progress.read_text(encoding="utf-8"))
        self.assertEqual(draft["mode"], "single")
        self.assertFalse(draft["levels"])
        self.assertEqual(draft["tasks"][0]["status"], "pending")
        self.assertEqual(draft["tests"][0]["status"], "untested")
        self.assertEqual(draft["tests"][0]["expected"], "仅开启一次")
        self.assertEqual(draft["pages"][0]["role"], "play")
        self.assertEqual(draft["references"][0]["id"], "R1")
        self.assertNotIn("opaque-service-credential", str(draft))
        draft["references"][0].update(observed="左侧留白", adoption="改成竖排")
        draft["title"] = "<script>alert(1)</script>"
        draft["todo"] = ["opaque-service-credential", "Authorization: Bearer PRIVATE", "https://example.com/hi?key=PRIVATE"]
        self.write(draft)
        text = self.cli("--check", code=1)
        for value in ("参考游戏", "archive:42", "只借间距", "仅可参考布局", "左侧留白", "改成竖排",
                      "data:image/png;base64," + PNG, "0 / 1", "&lt;script&gt;", "https://example.com/hi"):
            self.assertIn(value, text)
        for value in ("opaque-service-credential", "never print raw blocks", "can_implement", "PRIVATE", "<script>", str(self.root)):
            self.assertNotIn(value, text)

    def test_missing_and_tampered_mcp_images_cannot_count_as_runtime(self):
        data = plan()
        self.write(data, "plan.json")
        self.write(single())
        text = self.cli("--check", code=1)
        self.assertIn("请用运行截图替换参考图", text)
        drawing = data["result"]["structuredContent"]["design_plan"]["visual_review"]["screens"][0]["reference_drawing"]
        drawing["preview_sha256"] = "0" * 64
        self.write(data, "plan.json")
        self.progress.unlink()
        text = self.cli("--check", code=1)
        self.assertIn("摘要不符", text)
        self.assertNotIn(PNG, text)
        self.write(data["result"]["structuredContent"], "plan.json")
        self.assertIn("原图未核实", self.cli("--check", code=1))

    def test_catalog_only_retains_source_without_demanding_or_inventing_a_picture(self):
        entry = dict(id="R1", source_id="archive:4", scope="目录记录", image_number=None,
                     game="档案游戏", title="场景", observation="未验证的画面描述")
        self.write(dict(design_plan=dict(planning=dict(references=[entry])),
                        references=[dict(source_id="archive:4", image_attached=False)]), "plan.json")
        self.cli("--init")
        ref = json.loads(self.progress.read_text(encoding="utf-8"))["references"][0]
        self.assertEqual(ref["status"], "na")
        ref.update(image="截图.png", observed="冒充已看图", adoption="冒充已采用")
        self.write(dict(single(), references=[ref]))
        text = self.cli("--check")
        for label in ("档案游戏", "archive:4", "目录记录，未附图", "记录检查未发现缺项"):
            self.assertIn(label, text)
        for label in ("参考图缺失", "未验证的画面描述", "冒充已", "计划参考图 · 摘要一致", "仅可参考布局"):
            self.assertNotIn(label, text)

    def test_catalog_exemption_never_masks_a_bound_or_partial_preview(self):
        data = plan()
        design = data["result"]["structuredContent"]["design_plan"]
        row = design["planning"]["references"][0]
        row.update(scope="目录记录", image_number=None)
        row.pop("sha256")
        self.write(dict(single(), references=[dict(id="R1", status="na", reason="未提供",
                                                   image="截图.png", _catalog_only=True)]))
        data["result"]["content"].pop()
        self.write(data, "plan.json")
        self.assertIn("参考图缺失或摘要不符", self.cli("--check", code=1))
        design.pop("visual_review")
        row["image_number"] = 1
        self.write(data, "plan.json")
        self.assertIn("参考图缺失或摘要不符", self.cli("--check", code=1))

    def test_single_local_game_and_repaired_failure(self):
        data = single()
        self.write(data)
        self.assertIn("记录检查未发现缺项", self.cli("--check"))
        data["tests"][0].update(status="failed", actual="超时", fix="调整判定")
        self.write(data)
        self.assertIn("失败，补充返修", self.cli("--check", code=1))
        data["tests"][0]["retest"] = "b"
        data["tests"][1].update(steps="点击", expected="击中", actual="击中")
        self.write(data)
        text = self.cli("--check")
        self.assertIn("失败后已复测", text)
        self.assertIn("调整判定", text)
        data["tests"][1].pop("actual")
        self.write(data)
        self.assertIn("缺少有实测记录且通过的回归", self.cli("--check", code=1))

    def test_page_omissions_duplicate_levels_and_unfinished_work(self):
        levels = [dict(id=str(i), objective=f"第{i}关 找到出口", challenge="换路线", failure="时间耗尽",
                       verify="计时", reward="下一关") for i in (1, 2)]
        self.write({"design_plan": {"planning": {"levels": levels}}, "ui_storyboard": {"requested_levels": 3}}, "plan.json")
        data = single()
        data.update(todo=["修复边界"], untested=["断网启动"])
        data["pages"].pop(2)
        data["tasks"][0].pop("evidence")
        self.write(data)
        text = self.cli("--check", code=1)
        for value in ("未记录页面或操作 · 结算", "关卡目标重复", "仅记录 2 关", "单局模式与计划",
                      "修复边界", "断网启动", "换路线", "下一关", "实现缺少证据"):
            self.assertIn(value, text)

    def test_no_escaped_paths_or_fake_images(self):
        (self.root.parent / "outside.png").write_bytes(RAW)
        (self.root / "fake.png").write_text("<svg onload='bad()'/>")
        data = single()
        data["tests"][0]["screenshot"] = "../outside.png"
        data["tests"][1]["screenshot"] = "fake.png"
        data["assets"] = [dict(id="1", source="本地", license="自制", usage="背景", evidence="打开页面", file="../outside.png")]
        self.write(data)
        text = self.cli("--check", code=1)
        self.assertIn("素材文件未找到", text)
        self.assertIn("缺少可读取的运行截图", text)
        self.assertNotIn(PNG, text)
        self.assertNotIn("bad()", text)

    def test_playtest_runs_require_explicit_selection_and_preserve_error_history(self):
        capture = dict(viewport=[390, 844], touch_simulated=True, runtime_errors=0, console_errors=0,
                       external_requests=0, completed=True, overflow=False,
                       steps=[{"click": [15, 76]}, {"shot": "go"}], frames=["001-go.png"])
        folder = self.root / "qa"
        folder.mkdir()
        (folder / "001-go.png").write_bytes(RAW)
        self.write(capture, "qa/run.json")
        data = single()
        data["tests"][0].pop("screenshot")
        self.write(data)
        self.assertNotIn("390 × 844", self.cli("--check", code=1))
        data["runs"] = ["qa/run.json"]
        self.write(data)
        text = self.cli("--check")
        for value in ("390 × 844 · 模拟触控", "click(15, 76)", PNG):
            self.assertIn(value, text)
        self.write(dict(capture, runtime_errors=1), "qa/run.json")
        self.assertIn("采集异常", self.cli("--check", code=1))
        data["tests"] = []
        self.write(data)
        self.assertIn("缺少有实测记录且通过的验收", self.cli("--check", code=1))

    def test_direct_build_round_and_endless_modes_keep_objectives_and_real_checks(self):
        for basis in ("单局体验，以下为局内节点，不另加关卡", "无尽模式，以下为同一局内的节奏变化"):
            planning = dict(level_basis=basis, levels=[dict(id="round", phase="挑战", objective="躲开障碍",
                                                           failure="碰撞", challenge="间距收窄")])
            quality = dict(required=[dict(id="play", test="第一次操作"), dict(id="retest", test="回放原输入")])
            self.write(dict(design_plan=dict(planning=planning, quality=quality)), "plan.json")
            self.cli("--init")
            draft = json.loads(self.progress.read_text(encoding="utf-8"))
            self.assertEqual(draft["mode"], "single")
            self.assertEqual(draft["levels"][0]["objective"], "躲开障碍")
            self.assertEqual([r["kind"] for r in draft["tests"]], ["acceptance", "regression"])
            self.assertEqual(draft["tests"][1]["expected"], "回放原输入")
            self.assertEqual(draft["tests"][1]["status"], "untested")
            self.progress.unlink()

    def craft(self, management=True, **options):
        roles = [dict(id="icons", label="物件与按钮"), dict(id="scene", label="可操作场景"), "sound"]
        self.write({"design_plan": {"world_craft": dict(roles=roles, management=management, **options)}}, "plan.json")
        self.cli("--init")
        template = json.loads(self.progress.read_text(encoding="utf-8"))
        self.assertEqual([r["role"] for r in template["assets"]], ["icons", "scene", "sound"])
        data = dict(single(), assets=template["assets"], assets_reason="")
        for t in template["tests"]:
            if t["id"].startswith("craft-"):
                self.assertEqual(t["status"], "untested")
                t.update(status="passed", steps="改造一间工坊", actual="工坊转动，余额扣除两枚", screenshot="截图.png")
                data["tests"].append(t)
        self.assertEqual(any(t["id"] == "craft-economy" for t in data["tests"]), management)
        icon, scene, sound = data["assets"]
        raw = b"<svg>%s</svg>" % b"hammer"
        (self.root / "hammer.svg").write_bytes(raw)
        icon.update(origin="library", query="hammer", source="icons/file/001", license="CC0",
                    file="hammer.svg", sha256=hashlib.sha256(raw).hexdigest(), usage="工坊等级旁", evidence="craft-icons")
        scene.update(origin="original", source="本地绘制", license="原创", query="mill",
                     reason="错位透视的候选无法用于平视场景", file="index.html", usage="左边的水磨坊", evidence="craft-scene")
        sound.update(status="na", reason="指定无声")
        return data

    def test_scene_proof_needs_distinct_frames_and_visible_bindings(self):
        evidence = dict(frames=["craft-scene", "craft-change", "craft-narrow"], roles=["object", "icons"])
        self.write(dict(design_plan=dict(scene_art=dict(evidence=evidence),
                                         world_craft=dict(roles=["object", "icons"]))), "plan.json")
        self.cli("--init")
        template = json.loads(self.progress.read_text(encoding="utf-8"))
        data = dict(single(), assets=template["assets"])
        for t in template["tests"]:
            if t["id"].startswith("craft-"):
                t.update(status="passed", steps="抓住风筝", actual="线绷直并拉起风筝", screenshot="截图.png")
                data["tests"].append(t)
        for row in data["assets"]:
            self.assertEqual(row["binding"], "")
            row.update(origin="original", source="本地绘制", license="原创", file="index.html",
                       usage="拖动风筝", evidence="craft-scene", binding="kite")
        self.write(data)
        gaps = self.cli("--check", code=1)
        self.assertIn("独立实机截图", gaps)
        self.assertIn("binding", gaps)
        data["assets"][1]["binding"] = "windGauge"
        # Two additional tiny, local PNG fixtures with different file digests.
        for t in data["tests"]:
            if t["id"] in ("craft-change", "craft-narrow"):
                t["screenshot"] = t["id"] + ".png"
                png = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="
                       if t["id"] == "craft-change" else
                       "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNgYAAAAAMAASsJTYQAAAAASUVORK5CYII=")
                (self.root / t["screenshot"]).write_bytes(base64.b64decode(png))
        self.write(data)
        self.cli("--check")
        self.assertIn("windGauge", self.out.read_text(encoding="utf-8"))
        data["assets"][0]["evidence"] = "not-a-test"
        self.write(data)
        self.assertIn("binding", self.cli("--check", code=1))

    def test_upgrade_options_need_art_usage_and_actual_panel_capture(self):
        data = self.craft(item_icons=True)
        self.assertEqual(json.loads(self.progress.read_text(encoding="utf-8"))["panel_items"], [])
        self.write(data)
        self.assertIn("panel_items_reason", self.cli("--check", code=1))
        data.update(panel_items=[], panel_items_reason="本局只有即时交易，玩家没有可升级的设施")
        self.write(data)
        self.assertIn("即时交易", self.cli("--check"))
        data.update(panel_items=[dict(name="铁匠铺", art="hammer.svg", usage="首行锤头，产量翻倍", screenshot="截图.png"),
                                 dict(name="水磨坊", art="index.html", usage="次行水轮，磨粉耗时减半", screenshot="截图.png")])
        self.write(data)
        report = self.cli("--check")
        for text in ("升级选项与图标", "铁匠铺", "水磨坊", "磨粉耗时减半"):
            self.assertIn(text, report)
        self.assertEqual(report.count("data:image/png;base64,"), 1)
        data["panel_items"][1].update(art="../fake.png", usage="", screenshot="index.html")
        self.write(data)
        report = self.cli("--check", code=1)
        for text in ("图标或绘制代码", "usage", "截图缺失或格式无效"):
            self.assertIn(text, report)

    def test_upgrade_options_only_for_enabled_management_plans(self):
        for args in ({}, dict(management=False, item_icons=True), dict(icons=False, item_icons=True)):
            self.craft(**args)
            self.assertNotIn("panel_items", json.loads(self.progress.read_text(encoding="utf-8")))
            self.progress.unlink()

    def test_shared_asset_plan_verified_files_and_explained_rejections(self):
        data = self.craft()
        data["assets"].append(dict(data["assets"][0], id="hud", usage="升级消耗栏"))
        self.write(data)
        text = self.cli("--check")
        for item in ("工坊等级旁", "hammer", "错位透视", "指定无声", "升级消耗栏", "库内 1 份，原创 1 份",
                     "经营取舍", data["assets"][0]["sha256"], hashlib.sha256(b"game").hexdigest()):
            self.assertIn(item, text)
        self.assertEqual(text.count("data:image/png;base64,"), 1)
        self.assertNotIn("未记录素材检索", text)

    def test_new_craft_plan_rejects_missing_and_tampered_files_and_skipped_roles(self):
        data = self.craft()
        icon, scene, sound = data["assets"]
        (self.root / "hammer.svg").write_bytes(b"changed")
        del data["assets"][-1]
        scene["reason"] = ""
        self.write(data)
        text = self.cli("--check", code=1)
        for item in ("核对清单 SHA-256", "补充 reason", "未记录素材用途 · sound"):
            self.assertIn(item, text)
        icon.update(file="截图.png", sha256=SHA, _done="true")
        scene["file"] = "../outside.jpg"
        self.write(data)
        text = self.cli("--check", code=1)
        self.assertIn("不得用运行截图或参考图代替素材文件", text)
        self.assertIn("工程文件缺失或不可读", text)

    def test_edited_library_art_keeps_original_checksum_and_search(self):
        data = self.craft(False)
        icon = data["assets"][0]
        icon["original_file"] = icon["file"]
        icon["file"] = "processed.svg"
        (self.root / "processed.svg").write_bytes(b"modified icon")
        self.write(data)
        text = self.cli("--check")
        self.assertIn(hashlib.sha256(b"modified icon").hexdigest(), text)
        self.assertIn(icon["sha256"], text)
        self.assertNotIn("craft-economy", text)
        icon.update(original_file="../hammer.svg", query="", sha256="")
        self.write(data)
        text = self.cli("--check", code=1)
        self.assertIn("补充 query", text)
        self.assertIn("核对清单 SHA-256", text)

    def test_original_only_and_exemptions_do_not_invent_library_usage(self):
        data = self.craft(False)
        icon, scene, sound = data["assets"]
        data["assets"][0] = {"id": "icons", "status": "na", "reason": "用户仅需文字交互"}
        scene.update(query="", reason="")
        for test in data["tests"]:
            if test["id"] in ("craft-panel", "craft-icons"):
                test.update(status="na", reason="直接在对象上操作，无菜单或图标", screenshot="")
        self.write(data)
        self.assertIn("未记录素材检索", self.cli("--check", code=1))
        data.update(assets_reason="只允许本地素材")
        self.write(data)
        text = self.cli("--check")
        self.assertIn("库内 0 份，原创 1 份", text)
        self.assertIn("只允许本地素材", text)
        sound.update(reason="")
        self.write(data)
        self.assertIn("说明未采用原因", self.cli("--check", code=1))

    def test_craft_needs_observations_and_test_screenshots_including_retests(self):
        data = self.craft()
        tests = {r["id"]: r for r in data["tests"]}
        tests["craft-scene"].update(status="na", reason="无测试")
        tests["craft-economy"].update(screenshot="")
        tests["craft-panel"].update(actual=tests["craft-panel"]["expected"])
        tests["craft-icons"].update(status="failed", actual="图标溢出", fix="缩放", retest="b")
        data["assets"][0]["evidence"] = "b"
        self.write(data)
        text = self.cli("--check", code=1)
        self.assertIn("复测缺运行截图", text)
        self.assertIn("关联的实测记录尚未通过", text)
        self.assertIn("经营取舍 · 补充实际运行截图与具体观察", text)
        self.assertIn("面板与按钮 · 补充实际运行截图与具体观察", text)
        tests["b"].update(screenshot="截图.png")
        tests["craft-panel"].update(actual="次日按钮灰显，待命文案可读")
        tests["craft-scene"].update(status="passed", reason="")
        tests["craft-economy"].update(screenshot="截图.png")
        self.write(data)
        self.assertIn("失败后已复测", self.cli("--check"))

    def test_actual_library_file_must_match_planned_id_even_with_overridden_hash(self):
        data = self.craft()
        item = data["assets"][0]
        meta = json.loads((self.root / "plan.json").read_text(encoding="utf-8-sig"))
        meta["design_plan"]["material_set"] = dict(candidates=[
            dict(id=item["source"], sha256=item["sha256"], license="CC BY 3.0 · 作者署名")])
        self.write(meta, "plan.json")
        item.update(sha256="", license="")
        self.write(data)
        text = self.cli("--check")
        self.assertIn("CC BY 3.0 · 作者署名", text)
        self.assertIn("与计划候选同 ID 文件摘要一致", text)
        changed = b"substitute"
        (self.root / item["file"]).write_bytes(changed)
        item["sha256"] = hashlib.sha256(changed).hexdigest()
        self.write(data)
        text = self.cli("--check", code=1)
        self.assertIn("填报摘要与计划候选不一致", text)
        self.assertIn("库内 0 份", text)

    def depth_records(self, mode="challenge"):
        data = self.craft(False)
        fixture = self.root / "plan.json"
        meta = json.loads(fixture.read_text(encoding="utf-8-sig"))
        checks = [{"id": "depth-" + key, "label": key, "test": "要有实测证据"}
                  for key in ("minimal", "active", "variation", "replay", "touch")]
        meta["design_plan"]["quality"] = {"play_depth": dict(version=1, checks=checks, mode=mode,
            sources={"knowledge": True, "assets": True})}
        self.write(meta, "plan.json")
        self.progress.unlink()
        self.cli("--init")
        template = json.loads(self.progress.read_text(encoding="utf-8"))
        self.assertEqual(template["knowledge"][0]["query"], "")
        self.assertEqual(template["assets"][0]["binding"], "")
        data["assets"][0]["binding"] = "shop.drawOffer"
        data["knowledge"] = [dict(id="feedback", query="timing", source="game-feel",
                                  usage="成功时高亮一次", evidence="depth-active")]
        tests = {t["id"]: t for t in template["tests"] if t["id"].startswith("depth-")}
        self.assertEqual(len(tests), 5)
        for row in tests.values():
            row.update(status="passed", screenshot="截图.png", steps="按按钮", actual="操作后目标发生改变")
        self.assertEqual(tests["depth-active"]["scenario"], "")
        self.assertEqual(tests["depth-touch"]["miss"], "")
        (self.root / "active.png").write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII="))
        tests["depth-minimal"].update(scenario="第 1 关", metric="交付数", value=0, outcome="loss", steps="重复选择第一项")
        tests["depth-active"].update(scenario="第 1 关", metric="交付数", value=3, outcome="win",
                                     steps="按时搭配订单", screenshot="active.png")
        tests["depth-touch"].update(viewport="390x844", hit="133,411", miss="152,400")
        tests["depth-variation"].update(before="按到达时间", after="先处理即将超时的订单")
        data["tests"].extend(tests.values())
        return data, tests

    def test_depth_comparison_requires_matching_start_distinct_inputs_and_real_files(self):
        data, tests = self.depth_records()
        self.write(data)
        text = self.cli("--check")
        for item in ("按到达时间", "timing", "390x844", "active", "交付数", "shop.drawOffer"):
            self.assertIn(item, text)
        tests["depth-minimal"].update(outcome="win", value="3.00", scenario="第 2 关")
        tests["depth-active"].update(screenshot="截图.png")
        tests["depth-variation"].update(before="第 1 关收集", after="第 2 关收集")
        tests["depth-touch"].update(hit="999,123")
        self.write(data)
        text = self.cli("--check", code=1)
        for item in ("指标相同", "同一起点", "独立截图", "只改关卡编号", "两个不同的目标内外点"):
            self.assertIn(item, text)
        tests["depth-minimal"].update(status="na", reason="跳过")
        self.write(data)
        self.assertIn("需要实际观察", self.cli("--check", code=1))

    def test_depth_sources_need_queries_links_and_binding_or_visible_explanation(self):
        data, tests = self.depth_records()
        data["assets"][0].update(binding="", evidence="missing")
        data["knowledge"][0].update(query="", evidence="b")
        self.write(data)
        text = self.cli("--check", code=1)
        for item in ("缺少真实检索 query", "带截图的通过测试编号", "绑定节点或事件"):
            self.assertIn(item, text)
        data["knowledge"] = [dict(id="attempt", query="puzzle", status="na", reason="服务返回空条目")]
        data["assets"][0] = dict(id="icons", query="gear", status="na", reason="服务返回空条目")
        self.write(data)
        self.assertIn("服务返回空条目", self.cli("--check"))

    def test_depth_respects_experience_and_retest(self):
        data, tests = self.depth_records("experience")
        tests["depth-minimal"].update(outcome="free", value="绘制完成")
        tests["depth-active"].update(outcome="free", value="绘制完成")
        tests["depth-replay"].update(status="na", reason="没有结算或重开，允许持续创作")
        self.write(data)
        self.cli("--check")
        tests["depth-active"].update(status="failed", fix="修复进度", retest="b")
        self.write(data)
        self.assertIn("需要实际观察", self.cli("--check", code=1))
        data["tests"].append(dict(tests["depth-active"], id="repair", kind="regression", status="passed",
                                  fix="", retest="", actual="恢复画布并完成绘制"))
        tests["depth-active"]["retest"] = "repair"
        self.write(data)
        self.assertIn("失败后已复测", self.cli("--check"))

    def test_planned_opt_out_does_not_require_search_or_allow_claiming_library_use(self):
        data = self.craft()
        meta = json.loads((self.root / "plan.json").read_text(encoding="utf-8-sig"))
        meta["design_plan"]["material_set"] = {"status": "disabled"}
        self.write(meta, "plan.json")
        self.write(data)
        self.assertIn("不能登记为库内采用", self.cli("--check", code=1))
        data["assets"][0] = dict(id="icons", status="na", reason="无图标要求")
        data["assets"][1].update(query="", reason="")
        self.write(data)
        text = self.cli("--check")
        self.assertIn("计划已停用素材库", text)
        self.assertNotIn("未记录素材检索", text)


if __name__ == "__main__":
    unittest.main()
