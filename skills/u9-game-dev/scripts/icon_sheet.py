"""Split an original, evenly spaced icon sheet using Pillow, offline.

python icon_sheet.py --input art.png --out icons --columns 2 --rows 2 \
    --names coin gem mail repair --key none

Names are stems in reading order. Keep a clear pixel around each icon. Use
--key ff00ff for a solid magenta background, matched exactly. Add --tolerance
75 for a noisy key only when the artwork uses distinct colors. Boundaries
round to the nearest pixel so adjacent cells may differ by one pixel. PNGs
keep their cell size and anchor. Inspect preview.png at HUD scale before use.

Default checks count every nonzero alpha. For confirmed faint edge noise,
--alpha-floor 8 measures alpha >= 8 while leaving the exported pixels intact.
Inspect raw_edge_touch before accepting a cell. Verify the estimated ground
anchor in play, especially for poses with shadows or floating effects.
"""

import argparse
import hashlib
import io
import json
import re
import unicodedata
from pathlib import Path

from PIL import Image, ImageChops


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


def _load(raw, key, tolerance):
    if not 0 <= tolerance < 255 or (key == "none" and tolerance):
        raise ValueError("use tolerance 0..254 with an RGB key, or 0 for alpha")
    with Image.open(io.BytesIO(raw)) as source:
        if getattr(source, "is_animated", False):
            raise ValueError("supply a single still sheet")
        sheet = source.convert("RGBA")
    if key != "none":
        if not re.fullmatch(r"[0-9a-f]{6}", key):
            raise ValueError("use none or six hexadecimal digits for --key")
        # A pixel matches only if all three channels are within the threshold.
        # Leave the original alpha and colors untouched everywhere else.
        color = bytes.fromhex(key)
        mask = Image.new("L", sheet.size, 255)
        for channel, value in zip("RGB", color):
            lut = [255 if abs(x - value) <= tolerance else 0 for x in range(256)]
            mask = ImageChops.multiply(mask, sheet.getchannel(channel).point(lut))
        sheet.paste((0, 0, 0, 0), mask=mask)
    return sheet


def _edges(length, count):
    # Round half up at shared boundaries, never round the step and accumulate drift.
    if length < 3 * count:
        raise ValueError("each cell needs space for an icon and a one-pixel clear margin")
    return [(2 * index * length + count) // (2 * count) for index in range(count + 1)]


def _measure_cell(alpha, floor, position):
    """Measure the keyed cell without changing its export mask or trimming it."""
    w, h = alpha.size
    raw = alpha.getbbox()
    mask = alpha if floor == 1 else alpha.point([0] * floor + [255] * (256 - floor))
    box = mask.getbbox()
    if box is None:
        raise ValueError(f"empty icon: {position} at alpha >= {floor}")
    if 0 in box[:2] or box[2] == w or box[3] == h:
        raise ValueError(f"art touches cell edge: {position}; check --key and leave a clear margin")
    # Use the support span, not the visual center of a wide hat or raised tool.
    bottom = box[3]
    left, _, right, _ = mask.crop((0, bottom - 1, w, bottom)).getbbox()
    return dict(bbox=list(box), raw_bbox=list(raw),
                raw_edge_touch=0 in raw[:2] or raw[2] == w or raw[3] == h,
                anchor_px=[(left + right) / 2, bottom])


def split_sheet(source, out, columns, rows, names, key="none", tolerance=0, alpha_floor=1):
    """Validate every cell before creating files. Never replace existing assets."""
    source, out, key = Path(source), Path(out), key.lower()
    _validate_names(names, columns, rows)
    if type(alpha_floor) is not int or not 1 <= alpha_floor <= 255:
        raise ValueError("use an integer --alpha-floor from 1 to 255")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise FileExistsError(f"choose a new or empty output directory: {out}")
    raw = source.read_bytes()
    sheet = _load(raw, key, tolerance)
    width, height = sheet.size
    xs, ys = _edges(width, columns), _edges(height, rows)
    icons = []
    for i, name in enumerate(names):
        row, col = divmod(i, columns)
        cell = (xs[col], ys[row], xs[col + 1], ys[row + 1])
        w, h = cell[2] - cell[0], cell[3] - cell[1]
        position = f"{name} (row {row + 1}, column {col + 1})"
        measurements = _measure_cell(sheet.crop(cell).getchannel("A"), alpha_floor, position)
        icons.append(dict(name=name, file=f"{name}.png", origin="original",
                          row=row + 1, column=col + 1, cell=list(cell), size=[w, h], **measurements))

    scale = min(1, 32 / max(width / columns, height / rows))
    pw, ph = max(1, round(width * scale / columns)), max(1, round(height * scale / rows))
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
                    columns=columns, rows=rows, key=key, tolerance=tolerance, alpha_floor=alpha_floor,
                    preview="preview.png",
                    coordinates="1-based row/column; pixel boxes left,top,right,bottom (exclusive); "
                                "cell on sheet, bbox within cell at alpha >= alpha_floor; "
                                "raw_bbox and raw_edge_touch use all nonzero alpha after keying; "
                                "anchor_px is the bottom support midpoint from the cell's top left",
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
    parser.add_argument("--key", default="none", help="none for alpha, or RRGGBB")
    parser.add_argument("--tolerance", type=int, default=0, help="maximum key difference per RGB channel (0..254)")
    parser.add_argument("--alpha-floor", type=int, default=1,
                        help="minimum alpha for bounds and anchor checks only (1..255, default 1)")
    args = parser.parse_args()
    try:
        split_sheet(args.input, args.out, args.columns, args.rows, args.names,
                    args.key, args.tolerance, args.alpha_floor)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        parser.error(str(error))
    print(args.out / "manifest.json")


if __name__ == "__main__":
    main()
