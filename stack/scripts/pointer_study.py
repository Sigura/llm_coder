"""Pointer study (A3, docs/rounds-study.md): does naming the five least confident lines of the round-2 code help
round 3?

  pointer_study.py build ROUNDS_RESULT OUT_JSON   score the round-2 reply of every task-run not solved by round 2
                                                   (score_logprobs.py) and write {task id: pointer sentence}
  pointer_study.py table RESULTS_DIR              round 3 solved with and without the pointer, per setup and seed

The scores are kept next to OUT_JSON as <OUT_JSON stem>-logprobs.jsonl.
"""
import json
import re
import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).parent))
from logprob_study import code_lines  # noqa: E402
from score_logprobs import context, encoding, llm_root, score  # noqa: E402

BOTTOM = 5


def pointer(reply: str, tokens: list[list]) -> str:
    cl, why = code_lines(reply, tokens)
    if cl is None:
        raise SystemExit(why)
    worst = sorted(cl["lines"], key=lambda n: mean(cl["lines"][n]))[:BOTTOM]
    shown = "; ".join(f"line {n + 1}: `{cl['src'][n].strip()}`" for n in sorted(worst))
    return (f"Check these {len(worst)} lines of your previous file first, the ones you were least sure about when "
            f"writing it: {shown}.")


def build(result_path: Path, out: Path):
    result = json.loads(result_path.read_text())
    key = (llm_root() / "secrets/deepseek-v4.1-flash-1017.key").read_text().strip()
    enc = encoding()
    side = out.with_name(out.stem + "-logprobs.jsonl")
    pointers = {}
    with side.open("w") as f:
        for run in result["results"]:
            if len(run["attempts"]) < 2 or any(a["passed"] for a in run["attempts"][:2]):
                continue
            reply = run["attempts"][1]["reply"]
            tokens = score(enc, context(result, run, 2), reply, key)
            f.write(json.dumps({"task": run["id"], "attempt": 2, "call": "scored", "logprobs": tokens}) + "\n")
            pointers[run["id"]] = pointer(reply, tokens)
            print(f"{run['id']:16} {len(tokens)} tokens scored")
    out.write_text(json.dumps(pointers, indent=1) + "\n")


def table(results_dir: Path):
    rows = {}
    for path in sorted(results_dir.glob("*-rounds-pointer-*.json")):
        m = re.search(r"rounds-pointer-(ctl|ptr)-(\w+)-(joined2?)-s(\d)\.json$", path.name)
        if not m:
            continue
        arm, setup, tset, seed = m.groups()
        data = json.loads(path.read_text())
        live = [r for r in data["results"] if len(r["attempts"]) >= 3 and not any(a["passed"] for a in r["attempts"][:2])]
        solved = [r["id"] for r in live if r["attempts"][2]["passed"]]
        row = rows.setdefault((setup, seed), {"ctl": [0, 0, []], "ptr": [0, 0, []]})
        row[arm][0] += len(solved)
        row[arm][1] += len(live)
        row[arm][2] += solved
    print("| setup | seed | task-runs | solved in round 3 without pointer | with pointer |\n|---|---|---|---|---|")
    total = {"ctl": 0, "ptr": 0, "n": 0}
    for (setup, seed), row in sorted(rows.items()):
        n = row["ctl"][1]
        print(f"| {setup} | {seed} | {n} | {row['ctl'][0]} ({', '.join(row['ctl'][2]) or '-'}) | "
              f"{row['ptr'][0]} ({', '.join(row['ptr'][2]) or '-'}) |")
        total["ctl"] += row["ctl"][0]
        total["ptr"] += row["ptr"][0]
        total["n"] += n
    print(f"| all | | {total['n']} | {total['ctl']} | {total['ptr']} |")


def main():
    if sys.argv[1] == "build":
        build(Path(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1] == "table":
        table(Path(sys.argv[2]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
