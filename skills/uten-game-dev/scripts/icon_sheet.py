"""Split an original, evenly spaced icon sheet using Pillow, offline.

python icon_sheet.py --input art.png --out icons --columns 2 --rows 2 \
    --names coin gem mail repair --key none

Names are stems in reading order. Keep a clear pixel around each icon. Use
--key ff00ff for a solid magenta background, matched exactly. The output PNGs
keep their cell size and anchor. Inspect preview.png at HUD scale before use.
"""

import argparse
import hashlib
import io
import json
import re
import unicodedata
from pathlib import Path

from PIL import Image


def _validate_names(names, columns, rows):
    if columns <= 0 or rows <= 0 or columns * rows != len(names):
        raise ValueError("use positive rows and columns and one name per cell")
    taken = {"preview", "con", "prn", "aux", "nul"}
    for name in names:
        key = unicodedata.normalize("NFKC", name).casefold()
        if (not re.fullmatch(r"\w[\w-]{0,63}", name) or not re.fullmatch(r"[\w-]+", key)
                or key in taken or re.fullmatch(r"(?:com|lpt)\d", key)):
            raise ValueError(f"unsafe, reserved or duplicate icon name {name!r}")
        taken.add(key)


def _load(raw, key):
    with Image.open(io.BytesIO(raw)) as source:
        if getattr(source, "is_animated", False):
            raise ValueError("supply a single still sheet")
        sheet = source.convert("RGBA")
    if key != "none":
        if not re.fullmatch(r"[0-9a-f]{6}", key):
            raise ValueError("use none or six hexadecimal digits for --key")
        # Only exact matches lose alpha. Keep translucent artwork unchanged.
        color = bytes.fromhex(key)
        from PIL import ImageChops
        mask = Image.new("L", sheet.size, 255)
        for channel, value in zip("RGB", color):
            equal = sheet.getchannel(channel).point(lambda x: 255 if x == value else 0)
            mask = ImageChops.multiply(mask, equal)
        sheet.paste((0, 0, 0, 0), mask=mask)
    return sheet


def split_sheet(source, out, columns, rows, names, key="none"):
    """Validate every cell before creating files. Never replace existing assets."""
    source, out, key = Path(source), Path(out), key.lower()
    _validate_names(names, columns, rows)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise FileExistsError(f"choose a new or empty output directory: {out}")
    raw = source.read_bytes()
    sheet = _load(raw, key)
    width, height = sheet.size
    if width % columns or height % rows:
        raise ValueError(f"{width}x{height} is not divisible by {columns} columns and {rows} rows")
    w, h = width // columns, height // rows
    icons = []
    for i, name in enumerate(names):
        row, col = divmod(i, columns)
        x, y = col * w, row * h
        cell = (x, y, x + w, y + h)
        box = sheet.crop(cell).getchannel("A").getbbox()
        position = f"{name} (row {row + 1}, column {col + 1})"
        if box is None:
            raise ValueError(f"empty icon: {position}")
        if 0 in box[:2] or box[2] == w or box[3] == h:
            raise ValueError(f"art touches cell edge: {position}; check --key and leave a clear margin")
        icons.append(dict(name=name, file=f"{name}.png", origin="original",
                          row=row + 1, column=col + 1, cell=list(cell), size=[w, h], bbox=list(box)))

    scale = min(1, 32 / max(w, h))
    pw, ph = max(1, round(w * scale)), max(1, round(h * scale))
    preview = Image.new("RGBA", (pw * columns, ph * rows))
    out.mkdir(parents=True, exist_ok=True)
    for icon in icons:
        tile = sheet.crop(icon["cell"])
        path = out / icon["file"]
        with path.open("xb") as stream:
            tile.save(stream, "PNG")
        icon["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        small = tile.resize((pw, ph), Image.Resampling.LANCZOS)
        preview.paste(small, ((icon["column"] - 1) * pw, (icon["row"] - 1) * ph))
    with (out / "preview.png").open("xb") as stream:
        preview.save(stream, "PNG")
    manifest = dict(source=dict(file=source.name, size=[width, height],
                                sha256=hashlib.sha256(raw).hexdigest()),
                    columns=columns, rows=rows, key=key, preview="preview.png",
                    coordinates="1-based row/column; pixel boxes left,top,right,bottom (exclusive); "
                                "cell on sheet, bbox within cell",
                    icons=icons)
    with (out / "manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(manifest, stream, indent=2, ensure_ascii=False)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--columns", required=True, type=int)
    parser.add_argument("--rows", required=True, type=int)
    parser.add_argument("--names", required=True, nargs="+", help="one file stem per cell, in reading order")
    parser.add_argument("--key", default="none", help="none for alpha, or exact RRGGBB")
    args = parser.parse_args()
    try:
        split_sheet(args.input, args.out, args.columns, args.rows, args.names, args.key)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        parser.error(str(error))
    print(args.out / "manifest.json")


if __name__ == "__main__":
    main()
