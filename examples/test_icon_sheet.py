"""Offline checks for the original-art icon exporter. Uses only synthetic fixtures."""

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    raise unittest.SkipTest("Install Pillow to exercise icon_sheet.py") from None


SCRIPT = Path(__file__).resolve().parents[1] / "skills/uten-game-dev/scripts/icon_sheet.py"
SPEC = importlib.util.spec_from_file_location("icon_sheet", SCRIPT)
sheet = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sheet)


class IconSheetTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "original.png"
        self.out = self.root / "icons"
        self.names = ["coin", "mail", "gear-1", "宝石"]
        # Deliberately non-square cells, distinct colors and a translucent edge.
        self.image = Image.new("RGBA", (128, 96))
        for i, color in enumerate(("yellow", "white", "blue", "red")):
            row, col = divmod(i, 2)
            x, y = col * 64, row * 48
            self.image.paste(color, (x + 8, y + 4, x + 40, y + 36))
        self.image.putpixel((7, 4), (80, 100, 200, 51))
        self.image.save(self.source)

    def export(self, key="none"):
        return sheet.split_sheet(self.source, self.out, 2, 2, self.names, key)

    def test_cli_manifest_and_small_preview(self):
        original = self.source.read_bytes()
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--input", str(self.source), "--out", str(self.out),
             "--columns", "2", "--rows", "2", "--names", *self.names, "--key", "none"],
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.source.read_bytes(), original)
        manifest = json.loads((self.out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["source"]["file"], self.source.name)
        self.assertEqual(manifest["source"]["size"], [128, 96])
        self.assertEqual(manifest["source"]["sha256"], hashlib.sha256(original).hexdigest())
        self.assertEqual(manifest["icons"][0]["bbox"], [7, 4, 40, 36])
        self.assertEqual(manifest["icons"][-1]["cell"], [64, 48, 128, 96])
        for i, icon in enumerate(manifest["icons"]):
            self.assertEqual(icon["name"], self.names[i])
            self.assertEqual(icon["file"], self.names[i] + ".png")
            self.assertEqual((icon["row"] - 1, icon["column"] - 1), divmod(i, 2))
            path = self.out / icon["file"]
            self.assertEqual(icon["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            with Image.open(path) as image:
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(image.size, (64, 48))
                self.assertEqual(image.tobytes(), self.image.crop(icon["cell"]).tobytes())
        with Image.open(self.out / manifest["preview"]) as preview:
            self.assertEqual(preview.size, (64, 48))
            self.assertEqual(preview.getpixel((42, 34)), (255, 0, 0, 255))

    def test_key_is_exact_and_supports_rgb(self):
        rgb = Image.new("RGB", self.image.size, "#ff00ff")
        rgb.paste(self.image, mask=self.image.getchannel("A"))
        rgb.putpixel((30, 20), (254, 0, 255))
        rgb.save(self.source)
        with self.assertRaisesRegex(ValueError, "edge"):
            self.export()
        self.assertFalse(self.out.exists())
        self.out.mkdir()
        manifest = self.export("FF00ff")
        self.assertEqual(manifest["key"], "ff00ff")
        with Image.open(self.out / "coin.png") as icon:
            self.assertEqual(icon.getpixel((1, 1))[3], 0)
            self.assertEqual(icon.getpixel((30, 20)), (254, 0, 255, 255))

    def test_empty_cell_does_not_leave_partial_tiles(self):
        self.image.paste((0, 0, 0, 0), (64, 48, 128, 96))
        self.image.save(self.source)
        with self.assertRaisesRegex(ValueError, r"empty.*row 2, column 2"):
            self.export()
        self.assertFalse(self.out.exists())

    def test_touching_any_edge_rejected(self):
        for xy in [(64, 60), (127, 60), (80, 48), (80, 95)]:
            with self.subTest(xy=xy):
                image = self.image.copy()
                image.putpixel(xy, (100, 50, 30, 1))
                image.save(self.source)
                with self.assertRaisesRegex(ValueError, r"edge.*row 2, column 2"):
                    self.export()
                self.assertFalse(self.out.exists())

    def test_unsafe_or_ambiguous_names(self):
        for name in ["../outside", "a/b", "a\\b", "COIN", "ＰＲＮ", "CoM1", "x.exe", "", ".", "Preview"]:
            with self.subTest(name=name):
                self.names[3] = name
                with self.assertRaises(ValueError):
                    self.export()
        self.assertEqual(list(self.root.iterdir()), [self.source])

    def test_invalid_grid_or_key(self):
        for cols, rows, count in [(0, 1, 0), (-2, -2, 4), (2, 2, 3), (3, 1, 3), (1, 5, 5)]:
            with self.subTest(cols=cols, rows=rows):
                with self.assertRaises(ValueError):
                    sheet.split_sheet(self.source, self.out, cols, rows, [str(i) for i in range(count)])
        with self.assertRaisesRegex(ValueError, "key"):
            self.export("pink")
        self.assertFalse(self.out.exists())

    def test_does_not_overwrite_existing_art(self):
        self.out.mkdir()
        old = self.out / "coin.png"
        old.write_bytes(b"existing file")
        with self.assertRaises(FileExistsError):
            self.export()
        self.assertEqual(old.read_bytes(), b"existing file")
        self.assertEqual(list(self.out.iterdir()), [old])
