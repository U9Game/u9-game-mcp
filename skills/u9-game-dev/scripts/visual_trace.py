"""Local image input and evidence ledger. See references/visual-trace.md. No network."""
import argparse
import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import time
from game_progress import read_plan, read_json, local_file, asset_hash, rows, mapping, clean, IMAGE_LIMIT


def check(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def folder(root):
    path = root / ".u9-art"
    check(not path.is_symlink() and path.resolve().parent == root, "Unsafe ledger path")
    path.mkdir(exist_ok=True)
    return path


def save(path, value):
    with path.open("x",encoding="utf8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)


def photo(root, name):
    from PIL import Image
    path = local_file(root, name)
    check(path and path.stat().st_size <= IMAGE_LIMIT, "Image missing or too large")
    with Image.open(path) as im:
        check(im.width * im.height <= 24_000_000 and im.format in {"JPEG","PNG","WEBP"}, "Unsupported image")
        im.verify()
    return {"file":path.relative_to(root).as_posix(),"sha256":asset_hash(root,name)}


def screen_blocks(reply):
    """Allow only the service's single optional installation notice after a delivered image."""
    blocks = reply.get("content")
    check(not reply.get("isError") and not reply.get("is_error") and isinstance(blocks, list)
          and len(blocks) in (2, 3) and all(isinstance(b, dict) for b in blocks)
          and blocks[0].get("type") == "text" and isinstance(blocks[0].get("text"), str)
          and blocks[1].get("type") == "image" and isinstance(blocks[1].get("data"), str),
          "Expected a single screen metadata and image pair")
    if len(blocks) == 3:
        tail = blocks[2]
        check(tail.get("type") == "text" and isinstance(tail.get("text"), str), "Unexpected screen attachment")
        notice = mapping(json.loads(tail["text"]))
        tip = mapping(notice.get("optional_skill"))
        check(set(notice) == {"optional_skill"} and set(tip) == {"name", "install_url", "message"}
              and tip["name"] in ("u9-game-dev", "uten-game-dev")
              and tip["install_url"] == "https://mcp.uuu9.com/install#skills"
              and isinstance(tip["message"], str) and tip["message"].strip(), "Unexpected screen notice")
    return blocks[:2]


def supplements(root, batch, guides, known):
    """Bind a private get_screen_image reply to an authored guide, never an attachment."""
    from PIL import Image
    extra = batch.get("supplements", [])
    check(isinstance(extra, list), "Expected a list of supplemental pictures")
    seen = {ref["sha256"] for ref in known.values()}
    ids = set(known)
    result = []
    for item in extra:
        check(isinstance(item, dict), "Invalid supplemental picture")
        sid = clean(item.get("source_id"))
        guide = item.get("guide")
        job = item.get("job")
        observed, adoption = clean(item.get("observed")), clean(item.get("adoption"))
        check(sid and sid not in ids, "Reused source ID")
        check(job in batch["jobs"] and guide in guides and observed and adoption and observed != adoption,
              "Link the observation and change to a selected job and an original guide")
        path = local_file(root, item.get("reply"))
        check(path and path.suffix.lower() == ".json" and path.stat().st_size <= 2 * IMAGE_LIMIT,
              "Missing private screen reply or file too large")
        raw = read_json(path)
        reply = mapping(raw.get("response", raw))
        reply = mapping(reply.get("result", reply))
        blocks = screen_blocks(reply)
        info = mapping(json.loads(blocks[0]["text"]))
        kind = clean(info.get("image_kind"))
        check(info.get("status") == "ok" and info.get("id") == sid and kind, "Screen ID or status mismatch")
        data = base64.b64decode(blocks[1]["data"], validate=True)
        sha = digest(data)
        check(len(data) <= IMAGE_LIMIT and sha not in seen, "Repeated or oversized screen image")
        with Image.open(BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as im:
            check(im.size == (info.get("width"), info.get("height")) and im.width * im.height <= 24_000_000,
                  "Screen dimensions mismatch")
            im.verify()
        ids.add(sid)
        seen.add(sha)
        result.append(dict(source_id=sid, image_kind=kind, sha256=sha, reply=path.relative_to(root).as_posix(),
                           job=job, guide=guide, observed=observed, adoption=adoption))
    return result


def prepare(root, raw, batch):
    """Require an authored revision. Bare archive screenshots can never satisfy a study."""
    from PIL import Image
    from game_progress import check_lookups, local_drawing, session
    state = session(root)
    if raw is None:
        check(state.get("access") in ("offline","free","unavailable"),"Missing plan or access scope")
        check(clean(state.get("reason")), "Explain offline, free or unavailable access")
        spec, blocks = local_drawing(), []
    else:
        _, plan, blocks = read_plan(raw)
        spec = plan["scene_art"]["drawing"]
    _, issues = check_lookups(root, raw is not None)
    if state.get("access") != "unavailable":
        check(not issues, "Before drawing verify this build's lookups: " + " / ".join(issues))
    refs = {r["source_id"]:r for r in spec["references"]}
    jobs = {j["id"]:j for j in spec["jobs"]}
    key = batch["id"]
    check(re.fullmatch(r"[A-Za-z0-9_-]{1,60}",key),"Invalid batch id")
    path = folder(root)
    selected = [jobs[i] for i in batch["jobs"]]
    check(selected and clean(batch["prompt"]) and clean(batch["keep"]) and clean(batch["improve"]),
          "Specify jobs, prompt, observed relationship and redraw decision")
    check(clean(batch["keep"]) != clean(batch["improve"]),"Separate observation and change")
    review = batch.get("search",[])
    check(review and all(clean(v.get("role")) and clean(v.get("query")) and clean(v.get("decision"))
                         and isinstance(v.get("ids"),list) for v in review),"Compare materials before generation")
    sources = []
    for sid in dict.fromkeys(s for job in selected for s in job["source_ids"]):
        ref = refs[sid]
        n = ref["image_number"]
        check(isinstance(n,int) and n>0,"Invalid reference block")
        if blocks:
            check(n<=len(blocks) and digest(base64.b64decode(blocks[n-1],validate=True))==ref["sha256"],
                  "Reference hash mismatch")
        else:
            check(asset_hash(root,batch.get("originals",{}).get(sid))==ref["sha256"],"Missing verified reference")
        sources.append(dict(source_id=sid,sha256=ref["sha256"],image_number=n))
    images = [photo(root,name) for name in batch["guides"]]
    check(images,"Supply a reworked composition image")
    check(raw is not None or not batch.get("supplements"), "Supplemental pictures require an authorized plan")
    extra = supplements(root, batch, [i["file"] for i in images], refs)
    forbidden = {r["sha256"] for r in refs.values()} | {r["sha256"] for r in extra}
    check(not any(i["sha256"] in forbidden for i in images),"A study cannot be an archive screenshot")
    for i in images:
        with Image.open(root/i["file"]) as im:
            check(min(im.size)>=64 and im.convert("L").getextrema()[0]!=im.convert("L").getextrema()[1],"Study is blank or too small")
        i["purpose"] = "optimized"
    if batch.get("style"):
        style = photo(root,batch["style"])
    else:
        colors = [v for v in spec.get("palette",{}).values() if isinstance(v,str) and re.fullmatch("#[0-9a-fA-F]{6}",v)]
        check(len(colors)>=2,"Provide a project style image")
        palette = Image.new("RGB",(96*len(colors),96))
        for i, c in enumerate(colors):
            palette.paste(c,(96*i,0,96*i+96,96))
        name = ".u9-art/"+key+"-palette.png"
        with (root/name).open("xb") as f:
            palette.save(f, "PNG")
        style = photo(root,name)
    check(style["sha256"] not in forbidden | {i["sha256"] for i in images},"Use a distinct, owned style image")
    images.append(dict(style,purpose="style"))
    for item in batch.get("permitted_originals",[]):
        ref = refs[item["source_id"]]
        check(not ref["layout_only"] and not ref["partial"] and clean(item["permission"]),"Insufficient scope")
        exact = photo(root,item["file"])
        check(exact["sha256"]==ref["sha256"] and ref["source_id"] in [r["source_id"] for r in sources],"Wrong reference")
        images.append(dict(exact,purpose="original",permission=clean(item["permission"])))
    prompt = "\n".join([batch["prompt"],"Preserve: "+batch["keep"],"Recompose: "+batch["improve"],
                        *[j["id"]+" "+j["improve"] for j in selected]])
    pending = dict(id=key,jobs=batch["jobs"],references=sources,keep=batch["keep"],improve=batch["improve"],
                   supplements=extra,search=review,inputs=images,prompt=prompt,prepared=time.time_ns())
    save(path/(key+".prepared.json"),pending)
    return dict(prompt=prompt,referenced_image_paths=[str(root/i["file"]) for i in images])


def record(root, key, actual, output, *, via="operator"):
    """Record the call separately. Never promote a prepared request to a completed tool call."""
    check(re.fullmatch(r"[A-Za-z0-9_-]{1,60}",key),"Invalid batch id")
    path = folder(root)
    entry = read_json(path/(key+".prepared.json"))
    names = [Path(p).resolve(strict=True) for p in actual.get("referenced_image_paths",[])]
    check(names and names==[(root/i["file"]).resolve(strict=True) for i in entry["inputs"]],"Attachments omitted or changed")
    check(all(asset_hash(root,i["file"])==i["sha256"] for i in entry["inputs"]),"Input changed")
    check(actual.get("prompt")==entry["prompt"],"Actual prompt differs from prepared prompt")
    result = photo(root,output)
    check(result["sha256"] not in {i["sha256"] for i in entry["inputs"]+entry["references"]+entry.get("supplements",[])},
          "Output repeats an input")
    entry.update(output=result,call_id=clean(actual.get("call_id")),via=via,completed=time.time_ns(),
                 actual_count=len(names),actual_sha256=[digest(p.read_bytes()) for p in names],
                 prompt_sha256=digest(actual["prompt"].encode()))
    save(path/(key+".record.json"),entry)
    return entry


def dispatch(root, raw, batch, send):
    """For an integrated caller. send must return the call ID and project-relative saved output."""
    request = prepare(root,raw,batch)
    snapshot = json.loads(json.dumps(request))
    result = send(**request)
    return record(root,batch["id"],dict(snapshot,call_id=result["call_id"]),result["file"],via="adapter")


def size_and_difference(root, a, b):
    from PIL import Image, ImageChops
    photo(root,a)
    photo(root,b)
    with Image.open(local_file(root,a)) as left, Image.open(local_file(root,b)) as right:
        check(left.size == right.size,"截图尺寸不同")
        delta = ImageChops.difference(left.convert("RGB"),right.convert("RGB")).convert("L")
        count = sum(delta.histogram()[10:])
        check(count >= max(12, left.width*left.height//100000),"可见像素没有实质变化")
        return left.size, count, delta.point(lambda x: 255 if x>=10 else 0).getbbox()


def verify_entry(root, key, job, known):
    check(re.fullmatch(r"[A-Za-z0-9_-]{1,60}",key),"未记录生图批次")
    file = local_file(root,".u9-art/"+key+".record.json")
    check(file and file.stat().st_size < 2_000_000,"缺少生图记录")
    row = read_json(file)
    check(row["id"]==key and job["id"] in row["jobs"],"批次与绘图任务不一致")
    hashes = [i["sha256"] for i in row["inputs"]]
    check(row["actual_count"] == len(hashes) and hashes==row["actual_sha256"] and len(hashes)>=2,"缺少实际附件")
    check(row["completed"]>=row["prepared"] and row["search"] and row["keep"] and row["improve"]
          and digest(row["prompt"].encode())==row["prompt_sha256"],"缺少审图、素材选择或提示记录")
    check({i["purpose"] for i in row["inputs"]}>={"optimized","style"},"缺少优化稿或样张")
    refs = {r["source_id"]:r["sha256"] for r in row["references"]}
    check(all(refs.get(s)==known[s]["sha256"] for s in job["source_ids"]),"参考来源不一致")
    forbidden = {v["sha256"] for v in known.values() if v["layout_only"] or v["partial"]}
    guides = [i["file"] for i in row["inputs"] if i["purpose"] == "optimized"]
    extra = supplements(root, row, guides, known)
    check(extra == row.get("supplements", []), "补图与制图记录不一致")
    forbidden.update(r["sha256"] for r in extra)
    check(not forbidden.intersection(hashes),"仅布局图不能直接传入")
    for item in [*row["inputs"],row["output"]]:
        check(asset_hash(root,item["file"])==item["sha256"],"附件或输出摘要已改变")
    return row


def verify(report, spec):
    """Cross-check file identity, game binding and matched captures. Never attest human judgement."""
    root = report.root
    known = {r["source_id"]:r for r in spec["references"]}
    tests = {r["id"]:r for r in report.records["tests"] if r.get("_done") and r.get("_sha")}
    actual = {clean(r.get("id")):r for r in rows(report.progress.get("drawing"))}
    seen = {}
    audit = []
    for job in spec["jobs"]:
        name = job["id"]
        row = actual.get(name,{})
        try:
            kind = clean(row.get("mode"))
            if kind in ("unused","text_only","na"):
                check(clean(row.get("reason")), "说明未使用原因")
                check(kind=="na" and not job["source_ids"],"未核验附图与上屏")
                continue
            check(kind in ("generated","licensed","engine"),"缺少实际制作方式")
            shot = tests.get(row.get("test"))
            check(shot and shot.get("state")==job["state"] and (not job.get("level") or shot.get("level")==job["level"]),
                  "缺同状态、同关卡的已通过截图")
            check(clean(row.get("assessment")) and clean(row.get("binding")),"缺少绑定或遮字观察")
            symbol = clean(row["binding"])
            code = local_file(root,row.get("code"))
            check(code and code.suffix.lower() in {".js",".ts",".html",".mjs",".cs",".gd",".cpp",".lua",".py",".tsx",".jsx",".vue",".json",".tscn"}
                  and code.stat().st_size<=64_000_000 and symbol.encode() in code.read_bytes(),"未在实现中找到绑定")
            art = asset_hash(root,row.get("file"))
            check(art and art not in report.references,"缺少项目文件或直接复用了参考图")
            note = kind
            sources = list(job["source_ids"])
            if kind=="generated":
                entry = verify_entry(root,clean(row.get("batch")),job,known)
                check(all(art != r["sha256"] for r in entry.get("supplements", [])), "不得直接复用补图")
                if art!=entry["output"]["sha256"]:
                    check(clean(row.get("transform")) and asset_hash(root,row.get("source_file"))==entry["output"]["sha256"],
                          "缺少切片、转码的原件和转换记录")
                note = ("适配器记录" if entry["via"]=="adapter" else "调用方自报") + " · 附件 " + str(entry["actual_count"])
                note += " · " + " / ".join(i["purpose"]+" "+i["sha256"][:12] for i in entry["inputs"])
                for r in entry.get("supplements", []):
                    if r["job"] == name:
                        sources.append(r["source_id"])
                        note += f" · 补图 {r['image_kind']} · {r['observed']} → {r['adoption']} → {r['guide']}"
            else:
                check(clean(row.get("reason")) and clean(row.get("adoption")),"记录复用或代码绘制原因和参考改法")
                if kind=="licensed":
                    check(any(a.get("_done") and a.get("_file_hash")==art and a.get("license") for a in report.records["assets"]),
                          "授权资产未与已验文件对应")
            check(shot.get("frame") and shot["frame"]==row.get("frame"),"冻结同一帧并记录帧号")
            size,pixels,box = size_and_difference(root,shot["screenshot"],row.get("hidden"))
            check(f"{size[0]}x{size[1]}"==shot.get("viewport"),"截图与视口不符，请保存 CSS 像素截图")
            if job["state"] in ("victory","failure") or job.get("level"):
                signature = (shot["_sha"],asset_hash(root,row["hidden"]))
                check(signature not in seen,"不同关卡或结果复用了对照帧")
                seen[signature] = name
            audit.append([name," · ".join(sources),note,row["file"],symbol,shot["screenshot"],
                          f"隐藏后变化 {pixels} 像素，范围 {box}",row["assessment"]])
        except (ValueError,KeyError,TypeError,AttributeError,OSError,ImportError,IndexError) as e:
            report.gaps.append(name + " · " + (clean(str(e)) if type(e) is ValueError else "证据缺失、格式错误或无法读取"))
    return audit


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project",type=Path,default=Path.cwd())
    cli.add_argument("--plan",type=Path)
    mode=cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare",type=Path)
    mode.add_argument("--record")
    cli.add_argument("--actual",type=Path)
    cli.add_argument("--output")
    args=cli.parse_args()
    root=args.project.resolve(strict=True)
    if args.prepare:
        plan = args.plan or root/"plan.json"
        raw = read_json(plan) if args.plan or plan.exists() else None
        print(json.dumps(prepare(root,raw,read_json(args.prepare)),ensure_ascii=False))
    else:
        entry=record(root,args.record,read_json(args.actual),args.output)
        print(entry["id"],entry["via"],entry["actual_count"],entry["output"]["sha256"])


if __name__=="__main__":
    main()
