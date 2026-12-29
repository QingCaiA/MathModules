"""Run the finite-set walkthrough, or try a single JSON problem."""
import argparse
import json
from pathlib import Path
from mm_lemmas import synthesize
from mathmodules_bridge import search


def main():
    parser = argparse.ArgumentParser(description="对照符号条件，保留待核前提。")
    parser.add_argument("file", type=Path, nargs="?", help="读取一个 UTF-8 JSON 问题")
    parser.add_argument("--search", help="按关键词查声明与方法示例")
    args = parser.parse_args()
    if args.search is not None:
        if args.file:
            parser.error("请单独使用 --search")
        print(json.dumps(search(args.search, limit=20), ensure_ascii=False, indent=2))
        return
    path = args.file or Path(__file__).parent / "examples" / "finite.json"
    try:
        problem = json.loads(path.read_text("utf-8-sig"))
        if args.file:
            print(json.dumps(synthesize(problem), ensure_ascii=False, indent=2))
            return
        print("目标  bij A f（f 是 A 到自身的双射）")
        for step, extra in enumerate(([], ["finite A"]), 1):
            facts = problem["given"] + extra
            result = synthesize(dict(problem, given=facts))
            route = result["candidates"][0]
            print(f"{step}. 已知  {', '.join(facts)}")
            if route["complete"]:
                print("   这条路线没有缺口。")
            else:
                print("   还缺  " + ", ".join(route["missing"]))
        print("试算只检查给出的条件。请另行证明前提，并核对所用规则。")
    except (OSError, ValueError, KeyError, TypeError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
