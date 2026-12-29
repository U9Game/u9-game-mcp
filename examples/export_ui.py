"""Export only the UI reference images bound to one saved UTen MCP tool result."""

import argparse
import base64
import hashlib
import json
import sys
from pathlib import Path


def pages(data):
    if "design_plan" in data:
        rows = data["design_plan"]["visual_review"]["screens"]
        if not rows:
            raise ValueError("No visual review screens in this plan.")
        return rows
    if "reference_drawing" in data or "requirements" in data or "handoff" in data:
        return [
            {
                "screen": data.get("requirements", {}).get("category") or "ui",
                "reference_drawing": data.get("reference_drawing"),
            }
        ]
    raise ValueError("Expected a plan_game_design or plan_ui_kit result.")


def image_bytes(job, images):
    # A storyboard or an asset sheet can occupy any of the other image slots.
    n = job.get("image_number")
    if type(n) is not int or n < 1:
        raise ValueError("invalid_image_number")
    if n > len(images):
        raise ValueError("missing_image_block")
    if not job.get("preview_sha256"):
        raise ValueError("missing_preview_sha256")
    try:
        raw = base64.b64decode(images[n - 1]["data"], validate=True)
    except (KeyError, TypeError, ValueError):
        raise ValueError("invalid_base64") from None
    if hashlib.sha256(raw).hexdigest() != job["preview_sha256"]:
        raise ValueError("digest_mismatch")
    if raw.startswith(b"\xff\xd8\xff"):
        return "jpg", raw
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png", raw
    if raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        return "webp", raw
    raise ValueError("unsupported_image")


def region(item):
    box = item.get("xywh_pct")
    if (
        isinstance(item.get("kind"), str)
        and isinstance(box, list)
        and len(box) == 4
        and all(type(x) in (int, float) and 0 <= x <= 100 for x in box)
    ):
        return {"kind": item["kind"], "xywh_pct": box}


def screen(row, images, files):
    # Allowlist fields. Never forward arbitrary text blocks, tool arguments or tickets.
    out = {
        k: row[k]
        for k in ("screen", "role", "label", "primary")
        if isinstance(row.get(k), str)
    }
    if isinstance(row.get("art_direction"), str):
        out["art_direction"] = row["art_direction"]
    job = row.get("reference_drawing") or {}
    source = job.get("source_id")
    if isinstance(source, str):
        out["source_id"] = source
    if not job:
        return dict(out, status="no_reference")
    if job.get("status", "attached") != "attached":
        status = job.get("status")
        return dict(
            out, status=status if status in ("quota", "suppressed") else "unavailable"
        )
    try:
        ext, raw = image_bytes(job, images)
    except ValueError as error:
        return dict(out, status=str(error))
    n = job["image_number"]
    name = f"ref-{n:02d}.{ext}"
    files[name] = raw
    restricted = job.get("layout_only") is not False
    out.update(
        status="attached",
        image=name,
        image_number=n,
        preview_sha256=job["preview_sha256"],
        layout_only=restricted,
        regions=[r for part in job.get("regions", []) if (r := region(part))],
    )
    if not restricted and (focus := region(job.get("focus") or {})):
        out["focus"] = focus
    if job.get("structure"):
        out["structure"] = [
            {"kind": part["kind"], "count": part["count"]}
            for part in job["structure"]
            if isinstance(part.get("kind"), str) and type(part.get("count")) is int
        ]
    if isinstance(job.get("redraw"), str):
        out["redraw"] = job["redraw"]
    return out


def export(response, folder):
    response = response.get("response", response)
    result = response.get("result", response)
    data = result.get("structuredContent") or result.get("structured_content")
    if result.get("isError") or result.get("is_error") or not isinstance(data, dict):
        raise ValueError("Expected a successful MCP result with structuredContent.")
    images = [b for b in result.get("content") or [] if b.get("type") == "image"]
    files = {}
    rows = [screen(row, images, files) for row in pages(data)]
    manifest = {
        "instructions": (
            "Open each named image before drawing. Compare focus, empty space, overlaps and control "
            "density at the same viewport and state. xywh_pct is left, top, width, height in percent. "
            "For layout_only use only local spatial relationships. Follow each redraw limit. "
            "Structure counts describe excerpts only. Check item rows and empty space in the image. "
            "Draw original controls and states with the scene. Never reuse reference pixels. "
            "If an image is absent or unseen, mark that screen unverified and treat art_direction as "
            "a suggestion only. Compare actual build frames."
        ),
        "screens": rows,
    }
    folder.mkdir()
    for name, raw in files.items():
        (folder / name).write_bytes(raw)
    (folder / "ui.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "response", type=Path, help="saved tool result or JSON-RPC response"
    )
    parser.add_argument("folder", type=Path, help="new local directory")
    args = parser.parse_args()
    try:
        rows = export(
            json.loads(args.response.read_text(encoding="utf-8-sig")), args.folder
        )
    except FileExistsError:
        parser.exit(1, "Output folder already exists. Choose a new folder.\n")
    except (OSError, ValueError, KeyError, AttributeError, TypeError) as error:
        parser.exit(
            1,
            f"Cannot export this result ({type(error).__name__}). Check input and output paths.\n",
        )
    for index, row in enumerate(rows, 1):
        print(f"Screen {index}: {row.get('image', row['status'])}")
    return 2 if any("image" not in row for row in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
