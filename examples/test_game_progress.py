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


if __name__ == "__main__":
    unittest.main()
