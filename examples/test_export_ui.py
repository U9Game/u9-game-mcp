"""Run with python -B -m unittest discover -s examples from the repository root."""

import base64
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from export_ui import export


PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
RAW = base64.b64decode(PNG)
IMAGE = {"type": "image", "data": PNG, "mimeType": "image/png"}
TEXT = {"type": "text", "text": "private message"}
REGION = {"kind": "场景插画", "xywh_pct": [0, 7.4, 100, 24.7]}
JOB = {
    "source_id": "archive:321",
    "image_number": 2,
    "layout_only": False,
    "preview_sha256": hashlib.sha256(RAW).hexdigest(),
    "regions": [REGION],
    "focus": REGION,
    "structure": [{"kind": "槽位", "count": 5, "unused": "private"}],
    "redraw": "保留物品上方的留白。",
    "ticket": "private ticket",
}


class TestExport(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "refs"
        self.blocks = [TEXT, dict(IMAGE, data="YWJj"), TEXT, IMAGE]

    def test_game_skips_unrelated_blocks_and_deduplicates(self):
        screens = [
            {"screen": "bag", "reference_drawing": JOB},
            {"screen": "home", "layout_image": 1},
            {"screen": "hud", "reference_drawing": dict(JOB, layout_only=True)},
        ]
        data = {
            "design_plan": {"visual_review": {"screens": screens}},
            "workflow": {"ticket": "private"},
        }
        result = {"content": self.blocks, "structuredContent": data}
        export({"result": result, "headers": {"Authorization": "private"}}, self.path)
        text = (self.path / "ui.json").read_text(encoding="utf-8")
        self.assertNotIn("private", text)
        bag, home, hud = json.loads(text)["screens"]
        self.assertEqual(
            {p.name for p in self.path.iterdir()}, {"ui.json", "ref-02.png"}
        )
        self.assertEqual((self.path / bag["image"]).read_bytes(), RAW)
        self.assertEqual(bag["focus"], REGION)
        self.assertEqual(bag["structure"], [{"kind": "槽位", "count": 5}])
        self.assertEqual(bag["redraw"], JOB["redraw"])
        self.assertEqual(home, {"screen": "home", "status": "no_reference"})
        self.assertTrue(hud["layout_only"])
        self.assertNotIn("focus", hud)
        with self.assertRaises(FileExistsError):
            export(result, self.path)

    def test_single_screen(self):
        data = {"requirements": {"category": "backpack"}, "reference_drawing": JOB}
        (row,) = export({"structured_content": data, "content": self.blocks}, self.path)
        self.assertEqual(row["screen"], "backpack")
        self.assertEqual(row["image"], "ref-02.png")

    def test_cli_exit_codes_and_saved_call_envelope(self):
        source = self.path.with_suffix(".json")
        script = Path(__file__).with_name("export_ui.py")
        for code, blocks in ((0, self.blocks), (2, []), (1, None)):
            result = {
                "structuredContent": {"reference_drawing": JOB},
                "content": blocks,
            }
            record = (
                {"request": "private", "response": {"result": result}}
                if blocks is not None
                else {}
            )
            source.write_text(json.dumps(record), encoding="utf-8-sig")
            target = self.path.with_name(f"run{code}")
            process = subprocess.run(
                [sys.executable, "-B", script, source, target], capture_output=True
            )
            self.assertEqual(process.returncode, code, process.stderr)
            self.assertEqual((target / "ui.json").exists(), code != 1)

    def test_missing_or_wrong_picture_never_falls_back(self):
        cases = [
            ({"status": "quota"}, self.blocks, "quota"),
            ({"status": "suppressed"}, self.blocks, "suppressed"),
            (JOB, [], "missing_image_block"),
            (dict(JOB, image_number=True), self.blocks, "invalid_image_number"),
            (dict(JOB, image_number=0), self.blocks, "invalid_image_number"),
            (dict(JOB, image_number=1), self.blocks, "digest_mismatch"),
            (dict(JOB, preview_sha256=None), self.blocks, "missing_preview_sha256"),
            (JOB, self.blocks[:-1] + [dict(IMAGE, data="!?")], "invalid_base64"),
        ]
        for index, (job, blocks, reason) in enumerate(cases):
            with self.subTest(reason=reason):
                folder = self.path.with_name(f"case{index}")
                result = {
                    "structuredContent": {"reference_drawing": job},
                    "content": blocks,
                }
                (row,) = export(result, folder)
                self.assertEqual(row["status"], reason)
                self.assertNotIn("image", row)
                self.assertEqual([p.name for p in folder.iterdir()], ["ui.json"])

    def test_reject_text_only_error_or_unrelated_tool(self):
        for result in (
            {"content": [TEXT]},
            {"isError": True},
            {"structuredContent": {"other": 1}},
        ):
            with self.assertRaises(ValueError):
                export(result, self.path)
        self.assertFalse(self.path.exists())
