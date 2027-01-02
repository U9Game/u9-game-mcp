"""Offline, paired checks for gameplay changes. See references/knowledge-effect.md."""
import argparse
import hashlib
import json
import math
from pathlib import Path

RECORD = "knowledge-effects.json"
OUTCOMES = ("candidate", "rejected", "adopted", "improved", "unchanged", "regressed", "incomplete")


def template():
    return dict(version=1, no_adoption_reason="", items=[
        dict(id="", decision="candidate", source="", card="", quote="", reason="", change="",
             implementation="", binding="", before="", after="", metric="", direction="", guards=[])
    ])


def text(value):
    return value.strip() if isinstance(value, str) else ""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def meaningful(value):
    return text(value).casefold() not in {"", "na", "n/a", "none", "todo", "ok", "pass", "done",
                                          "true", "false", "无", "待填", "通过", "已采用", "未采用"}


def number(value):
    return type(value) in (float, int) and abs(value) <= 1e14 and math.isfinite(value)


def content(root, name):
    key = text(name).replace("\\", "/")
    require(key and ":" not in key and not key.startswith("/") and ".." not in key.split("/"),
            "须使用项目内相对路径")
    path = (root / key).resolve(strict=True)
    require(path.is_relative_to(root) and path.is_file() and not path.name.lower().startswith(".env")
            and 0 < path.stat().st_size <= 16 * 1024 * 1024, "文件为空、过大或路径不安全")
    return path.read_bytes()


def pairs(rows):
    require(len(rows) == len(dict(rows)), "JSON 含重复键")
    return dict(rows)


def read(root, name):
    data = json.loads(content(root, name).decode("utf-8-sig"), object_pairs_hook=pairs)
    require(isinstance(data, dict), "需要 JSON 对象")
    return data


def measurement(root, implementation, conditions, cases):
    """Call from a test driver at capture time with the measurements for that build."""
    return dict(implementation=implementation, sha256=hashlib.sha256(content(Path(root).resolve(), implementation)).hexdigest(),
                conditions=conditions, cases=cases)


def source_check(root, row):
    name = text(row.get("source"))
    card, quote = text(row.get("card")), text(row.get("quote"))
    if name.lower().endswith(".json"):
        source = read(root, name)
        for key in ("result", "structuredContent"):
            if isinstance(source.get(key), dict):
                source = source[key]
        require(not source.get("isError") and not source.get("error"), "来源为错误响应")
        if card:
            cards = source.get("application_cards")
            matches = [c for c in cards if isinstance(c, dict) and c.get("id") == card] if isinstance(cards, list) else []
            require(len(matches) == 1 and meaningful(matches[0].get("change")), "原始响应缺少对应实践卡")
            if row.get("direction"):
                require(matches[0].get("direction") == row["direction"], "指标方向与实践卡不符")
            return bool(matches[0].get("guard"))
        value = json.dumps(source, ensure_ascii=False)
    else:
        require(not card and name.lower().endswith((".md", ".txt")), "来源须为原始响应或本地规则")
        value = content(root, name).decode("utf-8-sig")
    require(meaningful(quote) and len(quote) >= 6 and quote in value, "请逐字引用来源内可执行的规则")


def compare(before, after, spec):
    metric, direction = text(spec.get("metric")), spec.get("direction")
    epsilon = spec.get("epsilon", 0)
    require(metric and direction in ("higher", "lower") and number(epsilon) and epsilon >= 0,
            "需要指标名、higher 或 lower 及非负容差")
    values = []
    for cases in (before, after):
        require(all(isinstance(c, dict) and number(c.get(metric)) for c in cases.values()),
                "每个用例须记录同名有限数值指标")
        values.append([cases[k][metric] for k in before])
    a, b = values
    sign = 1 if direction == "higher" else -1
    changes = [(y - x) * sign for x, y in zip(a, b)]
    delta = math.fsum(changes) / len(before)
    outcome = "improved" if delta > epsilon else "regressed" if delta < -epsilon else "unchanged"
    return dict(metric=metric, direction=direction, before=math.fsum(a) / len(a), after=math.fsum(b) / len(b),
                delta=delta * sign, result=outcome, worse=[k for k, v in zip(before, changes) if v < -epsilon])


def inspect(root, row, result):
    decision = row.get("decision")
    require(decision in ("candidate", "rejected", "adopted"), "请选择 candidate、rejected 或 adopted")
    needs_guard = source_check(root, row)
    if decision != "adopted":
        require(meaningful(row.get("reason")), "请注明保留或放弃的原因")
        result["outcome"] = decision
        return
    implementation = content(root, row.get("implementation"))
    binding = text(row.get("binding"))
    require(meaningful(row.get("change")) and meaningful(binding) and len(binding) >= 4
            and binding.encode("utf8") in implementation, "请把改动绑定到实现文件的实际片段")
    result["outcome"] = "adopted"
    require(text(row.get("before")) and text(row.get("after")), "已采用，待补同条件前后测量")
    old, new = (read(root, row[k]) for k in ("before", "after"))
    require(new.get("implementation", row["implementation"]) == row["implementation"] and
            new.get("sha256") == hashlib.sha256(implementation).hexdigest(), "后测与当前实现摘要不符")
    baseline = content(root, old.get("implementation"))
    require(old.get("sha256") == hashlib.sha256(baseline).hexdigest() and baseline != implementation,
            "前测须绑定不同的原始实现快照")
    require(binding.encode("utf8") not in baseline, "绑定片段应能区分这次改动")
    require(meaningful(old.get("conditions")) and old["conditions"] == new.get("conditions"),
            "前后测试条件或输入协议不一致")
    a, b = old.get("cases"), new.get("cases")
    require(isinstance(a, dict) and a and all(meaningful(k) for k in a) and isinstance(b, dict) and a.keys() == b.keys(),
            "须提供相同的固定用例，不能漏记失败样本")
    guards = row.get("guards", [])
    require(isinstance(guards, list) and all(isinstance(g, dict) for g in guards), "guards 应为指标数组")
    require(not needs_guard or guards, "实践卡要求核对副作用，请填写对应守护指标及前后实测值")
    metrics = [compare(a, b, g) for g in [row, *guards]]
    require(len({m["metric"] for m in metrics}) == len(metrics), "守护指标不可重复")
    result.update(cases=len(a), primary=metrics[0], guards=metrics[1:],
                  outcome="regressed" if any(m["worse"] for m in metrics[1:]) else metrics[0]["result"])


def verify(root):
    root = Path(root).resolve()
    gaps, results, ids = [], [], set()
    errors = (ValueError, OSError, RuntimeError, RecursionError)

    def issue(exc):
        return str(exc) if type(exc) is ValueError else "检查记录格式、项目文件和相对路径"

    try:
        # Keep bindings relative to the project, even for archived records.
        # Never replace a present but invalid root record with an older copy.
        main = root / RECORD
        name = RECORD if main.exists() or main.is_symlink() else "work/" + RECORD
        doc = read(root, name)
        items = doc.get("items")
        require(doc.get("version") == 1 and isinstance(items, list), "检查版本和 items 数组")
        for i, row in enumerate(items, 1):
            key = text(row.get("id")) if isinstance(row, dict) else ""
            result = dict(id=key, outcome="incomplete")
            results.append(result)
            try:
                require(key and key not in ids, "知识 ID 为空或重复")
                ids.add(key)
                inspect(root, row, result)
                if result["outcome"] == "regressed":
                    gaps.append(key + " · 主指标均值或守护用例变差")
            except errors as exc:
                gaps.append((key or f"第 {i} 项") + " · " + issue(exc))
        if not any(r["outcome"] in ("adopted", "improved", "regressed", "unchanged") for r in results):
            require(meaningful(doc.get("no_adoption_reason")), "没有采用时请写明原因")
    except errors as exc:
        gaps.append(issue(exc))
    counts = {k: sum(r["outcome"] == k for r in results) for k in OUTCOMES}
    used = sum(counts[k] for k in ("adopted", "improved", "unchanged", "regressed"))
    summary = (f"候选 {counts['candidate']} · 放弃 {counts['rejected']} · 已采用 {used} · "
               f"待实测 {counts['adopted']} · 改善 {counts['improved']} · 持平 {counts['unchanged']} · "
               f"变差 {counts['regressed']} · 记录不全 {counts['incomplete']}")
    status = "fail" if counts["regressed"] else "incomplete" if gaps else "pass"
    return dict(status=status, gaps=gaps, summary=summary, counts=counts, results=results)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project", required=True, type=Path)
    cli.add_argument("--init", action="store_true")
    args = cli.parse_args(argv)
    if args.init:
        try:
            if (args.project / "work" / RECORD).exists():
                cli.error("An archived record already exists. Existing files preserved.")
            with (args.project / RECORD).open("x", encoding="utf8") as f:
                json.dump(template(), f, ensure_ascii=False, indent=2)
        except OSError:
            cli.error("Project not writable or record already exists. Existing files preserved.")
        return 0
    report = verify(args.project)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(report["status"] != "pass")


if __name__ == "__main__":
    raise SystemExit(main())
