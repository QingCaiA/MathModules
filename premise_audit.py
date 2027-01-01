"""Review the proof arguments of explicit Lean applications, offline.

A reviewed scan is a record, not a trusted proof or a claim of minimality.
Lean is never launched by this module. Only the specified JSON files are read.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path


DATA = Path(__file__).resolve().parent / "data"
FIELDS = {"built": "discharged", "special": "special", "kept": "remaining",
          "expanded": "expanded"}
NOTICE = ("按调用者、工具、应用序号及证明形参位置核对记录。特化、保留或待传入、"
          "展开输入均不计入本步补齐。本步补齐的数量不表示整项定理减少的假设数。"
          "摘要只用于比对扫描数据，不能认证来源、注释或证明。")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def string(x):
    return isinstance(x, str) and bool(x.strip())


def unique(pairs):
    row = dict(pairs)
    check(len(row) == len(pairs), "JSON 对象中存在重名字段")
    return row


def load(path):
    with path.open("rb") as source:
        raw = source.read(4_000_001)
    check(len(raw) <= 4_000_000, "单个输入不能超过 4 MB")
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def pin(scan):
    text = json.dumps(scan, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_argument(arg):
    check(isinstance(arg, dict) and set(arg) == {"head", "uses", "refs", "direct", "term"},
          "缺少或多余实参字段")
    uses, refs, direct = arg["uses"], arg["refs"], arg["direct"]
    check(isinstance(uses, list) and all(
        isinstance(u, list) and len(u) == 2 and type(u[0]) is int and u[0] >= 0
        and string(u[1]) for u in uses), "局部变量记录无效")
    check(isinstance(refs, list) and all(map(string, refs)) and string(arg["term"]),
          "实参依赖或项标识无效")
    check(arg["head"] is None or (string(arg["head"]) and arg["head"] in refs),
          "项头部与依赖不符")
    check([v[0] for v in uses] == sorted({v[0] for v in uses}), "局部变量位置重复或乱序")
    if direct is not None:
        check(type(direct) is int and len(uses) == 1 and uses[0][0] == direct
              and arg["head"] is None and not refs, "直接传参的位置不符")


def validate(scan):
    check(isinstance(scan, list) and scan, "扫描输入须为非空数组")
    seen, versions, signatures = set(), {}, {}
    for row in scan:
        check(isinstance(row, dict) and set(row) == {
            "caller", "tool", "callerBody", "toolBody", "context",
            "declared", "params", "applications"}, "扫描字段与版本不符")
        for role in ("caller", "tool"):
            name, body = row[role], row[role + "Body"]
            check(string(name) and string(body) and versions.setdefault(name, body) == body,
                  "同名声明的证明体标识不一致")
        key = (row["caller"], row["tool"])
        check(key not in seen, "重复扫描同一对声明")
        seen.add(key)
        params, ctx = row["params"], row["context"]
        check(isinstance(params, list) and isinstance(ctx, list) and all(
            isinstance(p, dict) and type(p.get("proof")) is bool and
            string(p.get("name")) and string(p.get("type")) for p in params + ctx),
            "缺少形参名、类型或命题标记")
        calls, declared = row["applications"], row["declared"]
        check(type(declared) is int and declared >= 0 and isinstance(calls, list) and calls
              and all(isinstance(args, list) and args for args in calls)
              and len(params) == max(declared, max(map(len, calls))), "形参与实参数量不符")
        for name, binders in ((row["caller"], ctx), (row["tool"], params[:declared])):
            check(signatures.setdefault(name, binders) == binders, "同名声明的形参不一致")
        for args in calls:
            for arg in args:
                validate_argument(arg)


def proof_slots(row, args):
    """Indices include data parameters. Expanded slots belong only to this call."""
    for i, param in enumerate(row["params"][:max(row["declared"], len(args))]):
        if param["proof"]:
            yield str(i + 1), param, args[i] if i < len(args) else None


def template(scan):
    validate(scan)
    rows = []
    for row in scan:
        calls = []
        for args in row["applications"]:
            slots = {}
            for index, param, arg in proof_slots(row, args):
                if int(index) > row["declared"]:
                    kind = "expanded"
                elif arg is None or arg["direct"] is not None:
                    kind = "kept"
                else:
                    kind = ""
                label = "未传入" if arg is None else (
                    arg["uses"][0][1] if arg["direct"] is not None else "")
                slots[index] = dict(name=param["name"], kind=kind, argument=label, reason="")
            calls.append(dict(arguments_sha256=pin(args), slots=slots, cases=[]))
        rows.append(dict(caller=row["caller"], tool=row["tool"], applications=calls))
    return dict(format=1, scan_sha256=pin(scan), boundaries=[], reviews=rows)


def classify(row, args, notes):
    expected = list(proof_slots(row, args))
    check(isinstance(notes, dict) and set(notes) == {i for i, _, _ in expected},
          "证明位置有遗漏、重复或混入了数据形参")
    groups = {field: [] for field in FIELDS.values()}
    for index, param, arg in expected:
        note = notes[index]
        check(isinstance(note, dict) and set(note) == {"name", "kind", "argument", "reason"}
              and note["name"] == param["name"] and all(map(string, note.values())),
              "请按位置逐项填写形参名、分类、实参与理由")
        kind = note["kind"]
        check(kind in FIELDS and (kind == "expanded") == (int(index) > row["declared"]),
              "声明前提与展开后输入不能混计")
        check((arg is None) == (note["argument"] == "未传入"), "待传位置与注释不符")
        if arg is None:
            check(kind == "kept", "部分应用未传入的前提必须保留")
        elif arg["direct"] is not None:
            # A bare variable may also come from a local binder. Without a
            # separate provenance record we conservatively retain it.
            check(kind in ("kept", "expanded") and note["argument"] == arg["uses"][0][1],
                  "直接转交的局部变量不能计作补齐或特化，实参名须一致")
        elif kind == "special":
            context = row["context"]
            check(all(i < len(context) and not context[i]["proof"] for i, _ in arg["uses"]),
                  "使用已有证明或局部绑定的实参不能只记作特化")
        groups[FIELDS[kind]].append(dict(note, index=int(index), type=param["type"],
                                        pending=arg is None, term=arg))
    return groups


def check_review(scan, review):
    validate(scan)
    check(isinstance(review, dict) and set(review) == {
        "format", "scan_sha256", "boundaries", "reviews"}
        and type(review["format"]) is int and review["format"] == 1,
        "审核文件格式不符")
    check(review["scan_sha256"] == pin(scan), "扫描记录已变化，须重新核对")
    cases = {}
    check(isinstance(review["boundaries"], list), "反例边界须为数组")
    for case in review["boundaries"]:
        check(isinstance(case, dict) and set(case) == {
            "id", "witness", "blocks", "preserves"} and all(map(string, case.values()))
            and case["id"] not in cases, "反例需有唯一编号、见证、反驳范围和保留范围")
        cases[case["id"]] = case
    reviews = review["reviews"]
    check(isinstance(reviews, list) and len(reviews) == len(scan), "审核条目数不符")
    rows = []
    for row, seen in zip(scan, reviews):
        check(isinstance(seen, dict) and set(seen) == {"caller", "tool", "applications"}
              and all(seen[k] == row[k] for k in ("caller", "tool")),
              "调用方或工具与审核表顺序不符")
        calls = seen["applications"]
        check(isinstance(calls, list) and len(calls) == len(row["applications"]),
              "应用次数不符")
        for ordinal, (args, notes) in enumerate(zip(row["applications"], calls), 1):
            check(isinstance(notes, dict) and set(notes) == {"arguments_sha256", "slots", "cases"}
                  and notes["arguments_sha256"] == pin(args), "实参摘要或应用次序不符")
            refs = notes["cases"]
            check(isinstance(refs, list) and all(string(c) and c in cases for c in refs)
                  and len(set(refs)) == len(refs), "反例引用缺失或重复")
            groups = classify(row, args, notes["slots"])
            rows.append(dict(kind="application", caller=row["caller"], tool=row["tool"],
                             occurrence=ordinal, cases=[cases[c] for c in refs], **groups))
    return rows, list(cases.values())


def audit(scan, review, mode="effects", query="", compact=False):
    """Count local slots only, without inheriting a peer's classification."""
    rows, cases = check_review(scan, review)
    term = query.strip().casefold()

    def hit(item):
        return not term or term in json.dumps(item, ensure_ascii=False).casefold()

    if mode == "boundaries":
        result = [c for c in cases if hit(c)]
        return dict(mode=mode, results=result, total=len(result),
                    notice="反例只针对 blocks 所列的推断。preserves 记录保留范围。")

    check(mode in ("effects", "shared", "calls"), "查询模式无效")
    if mode == "shared":
        peers = defaultdict(list)
        for row in rows:
            peers[row["tool"]].append(row)
        selected = [r for group in peers.values() if len(group) > 1 and any(map(hit, group))
                    for r in group]
    else:
        selected = [r for r in rows if hit(r)]
    counts = Counter(r["tool"] for r in selected)
    summary = dict(applications=len(selected), targets=len({r["caller"] for r in selected}),
                   by_tool=dict(counts))
    if mode == "calls":
        selected = [{k: r[k] for k in ("caller", "tool", "occurrence")} for r in selected]
    else:
        for field in FIELDS.values():
            summary[field] = sum(len(r[field]) for r in selected)
        summary["pending"] = sum(p["pending"] for r in selected for p in r["remaining"])
        if compact:
            for r in selected:
                r["case_ids"] = [case["id"] for case in r.pop("cases")]
                for field in FIELDS.values():
                    r[field] = [{k: p[k] for k in ("index", "name", "argument", "pending")}
                                for p in r[field]]
    return dict(mode=mode, summary=summary, results=selected, notice=NOTICE)


def main():
    parser = argparse.ArgumentParser(description="核对已扫描的 Lean 证明调用和逐项注释。")
    parser.add_argument("query", nargs="?", default="", help="按名称或内容过滤")
    parser.add_argument("--mode", choices=("effects", "shared", "calls", "boundaries"),
                        default="effects")
    parser.add_argument("--scan", type=Path, help="扫描输出 JSON")
    parser.add_argument("--review", type=Path, help="逐项审核 JSON")
    parser.add_argument("--template", action="store_true", help="从扫描记录生成待填模板")
    parser.add_argument("--compact", action="store_true")
    args = parser.parse_args()
    if args.template:
        if args.review or args.compact or args.query or args.mode != "effects":
            parser.error("--template 只能搭配 --scan")
    elif bool(args.scan) != bool(args.review):
        parser.error("--scan 和 --review 须成对提供")
    try:
        scan = load(args.scan or DATA / "premise_scan.json")
        if args.template:
            result = template(scan)
        else:
            review = load(args.review or DATA / "premise_review.json")
            result = audit(scan, review, args.mode, args.query, args.compact)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, RecursionError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
