"""Inspect in-game art at two scales. Local files only. See references/art-review.md."""
import argparse
import base64
import hashlib
import html
import io
import json
from pathlib import Path
from statistics import fmean, pstdev

RECORD = "art-review.json"
LABELS = {"material": "轮廓、材质与细节密度", "light": "光向、色温与明暗层次",
          "contact": "接触、投影或层级", "motion": "动作、受力与可见后果",
          "readability": "缩小或遮字后的辨识度"}
TITLES = {"previous": "调整前", "ready": "操作前", "action": "生效时", "unlabelled": "隐藏文字"}


def template():
    return dict(version=1, style="", reviewer="", views=[
        dict(name="", focus="", input="", ready="", action="", subject=[], context=[],
             previous="", change="", unlabelled="", review=dict.fromkeys(LABELS, ""), accepted=None)
    ])


def _note(s):
    return isinstance(s, str) and s.strip().casefold() not in {
        "", "-", "ok", "yes", "n/a", "na", "pass", "todo", "tbd", "true", "通过", "无", "已通过", "待定", "正常"}


def _path(root, name):
    if not isinstance(name, str):
        raise ValueError
    key = name.strip().replace("\\", "/")
    if ":" in key or key.startswith("/") or ".." in key.split("/"):
        raise ValueError
    p = (root / key).resolve(strict=True)
    if not p.is_relative_to(root) or not p.is_file() or p.name.lower().startswith(".env"):
        raise ValueError
    return p


def _rect(value, size):
    if not isinstance(value, list) or len(value) != 4 or not all(type(v) is int for v in value):
        return None
    x, y, w, h = value
    if min(x, y) < 0 or min(w, h) < 2 or x + w > size[0] or y + h > size[1]:
        return None
    return x, y, x+w, y+h


def _regions(row, size):
    a, b = (_rect(row.get(k), size) for k in ("subject", "context"))
    if a and b and (a[0] >= b[2] or b[0] >= a[2] or a[1] >= b[3] or b[1] >= a[3]):
        return a, b


def _sample(im, rect):
    # Deterministic grid of at most 96 x 96 positions. Contrast compares actual
    # adjacent pixels, even when sampling a large screenshot sparsely.
    left, top, right, bottom = rect
    sx, sy = (right-left+95)//96, (bottom-top+95)//96
    pixels = im.load()

    def luma(rgb):
        r, g, b = rgb
        return .213*r + .715*g + .072*b

    values, edges, chroma = [], [], []
    for y in range(top, bottom, sy):
        for x in range(left, right, sx):
            pixel = pixels[x, y]
            value = luma(pixel)
            values.append(value)
            chroma.append(max(pixel)-min(pixel))
            if x+1 < right:
                edges.append(abs(value-luma(pixels[x+1, y])))
            if y+1 < bottom:
                edges.append(abs(value-luma(pixels[x, y+1])))
    return dict(mean_luma=round(fmean(values), 2), contrast_sd=round(pstdev(values), 2),
                mean_chroma=round(fmean(chroma), 2), adjacent_delta=round(fmean(edges), 2))


def _inspect(path, row, include_image):
    from PIL import Image
    if path.suffix.lower() not in {".png", ".webp", ".jpg", ".jpeg"} or not 0 < path.stat().st_size <= 16*1024**2:
        raise ValueError
    raw = path.read_bytes()
    try:
        with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as im:
            if min(im.size) < 2 or im.width*im.height > 16_000_000 or getattr(im, "is_animated", False):
                raise ValueError
            if "A" in im.getbands() or "transparency" in im.info:
                if im.convert("RGBA").getchannel("A").getextrema()[0] != 255:
                    raise ValueError
            rgb = im.convert("RGB")
            if all(lo == hi for lo, hi in rgb.getextrema()):
                raise ValueError
            info = dict(size=list(rgb.size), pixels_sha256=hashlib.sha256(rgb.tobytes()).hexdigest())
            if regions := _regions(row, rgb.size):
                for key, box in zip(("subject", "context"), regions):
                    info[key] = _sample(rgb, box)
            url = ("data:image/" + im.format.lower() + ";base64," + base64.b64encode(raw).decode("ascii")
                   if include_image else None)
            return info, url
    except Image.DecompressionBombError as exc:
        raise ValueError from exc


def _review(root, board=None):
    missing, failed, views = [], [], []
    report = dict(status="incomplete", gaps=missing, frames=0, views=views,
                  artistic_verdict="human_review_required",
                  scale="0–255。区域数值只用于比较局部变化，不能证明风格一致或美术优劣。")
    try:
        root = Path(root).resolve(strict=True)
        main = root / RECORD
        source = _path(root, RECORD if main.exists() or main.is_symlink() else "work/" + RECORD)
        if source.stat().st_size > 512*1024:
            raise ValueError
        doc = json.loads(source.read_text("utf-8-sig"))
        if not isinstance(doc, dict) or type(doc.get("version")) is not int or doc["version"] != 1:
            raise ValueError
        rows = doc.get("views")
        if not isinstance(rows, list) or not 1 <= len(rows) <= 12 or not all(isinstance(r, dict) for r in rows):
            raise ValueError
    except (ValueError, OSError, RuntimeError, RecursionError):
        missing.append("请核对 art-review.json、版本及 1 至 12 组实机对照")
        return report
    if not _note(doc.get("style")) or not _note(doc.get("reviewer")):
        missing.append("补充本作的风格约定和复核者")
    names, actions = set(), set()
    board_bytes = 0
    for index, row in enumerate(rows, 1):
        prefix = f"画面 {index} · "
        name = row.get("name")
        if not _note(name) or name.strip() in names:
            missing.append(prefix + "需独立的视口或场景名称")
            name = str(index)
        names.add(name.strip())
        if not all(_note(row.get(k)) for k in ("focus", "input")):
            missing.append(prefix + "说明实际主体和触发动作")
        if bool(row.get("previous")) != _note(row.get("change")):
            missing.append(prefix + "迭代时同时提供 previous 和 change")
        frames = {}
        views.append(dict(name=name, frames=frames))
        digests = set()
        if board is not None:
            board.append("<h2>" + html.escape(name) + "</h2><section>")
        for key, title in TITLES.items():
            if key in ("previous", "unlabelled") and not row.get(key):
                continue
            try:
                path = _path(root, row.get(key))
                if board is not None:
                    board_bytes += path.stat().st_size
                    if board_bytes > 64*1024**2:
                        missing.append(prefix + "查看板原图总量超过 64 MiB，请分批生成")
                        continue
                info, url = _inspect(path, row, board is not None)
            except (ImportError, ValueError, OSError, RuntimeError, SyntaxError, OverflowError):
                missing.append(prefix + title + "需要有效的不透明项目内全景截图及 Pillow")
                continue
            frames[key] = info
            digest = info["pixels_sha256"]
            if digest in digests or (key == "action" and digest in actions):
                missing.append(prefix + title + "重复使用相同画面，需可区分的实机记录")
            digests.add(digest)
            if key == "action":
                actions.add(digest)
                if "subject" not in info:
                    missing.append(prefix + "请提供画面内不重叠的 subject、context 矩形 [x,y,w,h]")
            report["frames"] += 1
            if board is not None:
                board.append(f'<figure><figcaption>{title}</figcaption><div><img alt="{title}" src="{url}">')
                if key == "action" and "subject" in info:
                    width, height = info["size"]
                    for zone in ("subject", "context"):
                        x, y, w, h = row[zone]
                        board.append(f'<i class="{zone}" style="left:{x/width:.4%};top:{y/height:.4%};'
                                     f'width:{w/width:.4%};height:{h/height:.4%}"></i>')
                board.append("</div></figure>")
        if board is not None:
            board.append("</section>")
        if len({tuple(v["size"]) for v in frames.values()}) > 1:
            missing.append(prefix + "同组需使用相同分辨率，其他视口请另列")
        review = row.get("review") if isinstance(row.get("review"), dict) else {}
        notes = [review.get(key) for key in LABELS]
        for key, label in LABELS.items():
            if not _note(review.get(key)):
                missing.append(prefix + "复核 " + label)
        if all(map(_note, notes)) and len({s.strip() for s in notes}) == 1:
            missing.append(prefix + "各项需分别写观察结果")
        if row.get("accepted") is False:
            failed.append(prefix + "复核者要求返修，请重测")
        elif row.get("accepted") is not True:
            missing.append(prefix + "等待复核结论")
    missing.extend(failed)
    report["status"] = "fail" if failed else "incomplete" if missing else "pass"
    return report


def verify(root):
    """Check evidence, never infer artistic approval from image measurements."""
    return _review(root)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true")
    mode.add_argument("--board", nargs="?", const="ART-BOARD.html", help="New HTML filename under project")
    args = parser.parse_args(argv)
    try:
        root = args.project.resolve(strict=True)
        if args.init:
            if (root / "work" / RECORD).exists():
                parser.error("An archived record already exists. Existing files preserved.")
            with (root / RECORD).open("x", encoding="utf8") as out:
                json.dump(template(), out, ensure_ascii=False, indent=2)
            return 0
        board = [] if args.board is not None else None
        report = _review(root, board)
        if board is not None and report["frames"]:
            if (Path(args.board).name != args.board or ":" in args.board or "\\" in args.board
                    or not args.board.lower().endswith(".html")):
                raise ValueError
            with (root / args.board).open("x", encoding="utf8") as out:
                out.write("""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:">
<title>实机美术复核</title><style>body{background:#182126;color:#fafafa;font:16px system-ui;margin:3%}
section{display:flex;flex-wrap:wrap;gap:16px}figure{margin:0;max-width:100%}img{display:block;max-width:100%}
div{display:inline-block;max-width:100%;position:relative}i{display:none;position:absolute;outline:2px solid cyan}
.context{outline-color:orange}#zones:checked~section i{display:block}
#mini:checked~section figure{max-width:min(260px,100%)}#mini:checked~section img{max-height:340px}</style>
<h1>实机美术复核</h1><input type=checkbox checked id=mini><label for=mini>缩小查看</label>
<input type=checkbox id=zones><label for=zones>标出生效帧的取样框，青色为主体，橙色为环境</label>""")
                out.writelines(board)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return int(report["status"] != "pass")
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(f"{type(exc).__name__}: check project and use a new file name")


if __name__ == "__main__":
    raise SystemExit(main())
