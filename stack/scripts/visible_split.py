"""Split each joined task's hidden tests into a visible and a held-out half (rounds study A2, docs/rounds-study.md).

The names come from a run of the reference solution with per-test reporting. A unit is a Python test function, a
Kotlin check block, or a bash check call site (a loop's checks stay together). Units are taken in file order within
each part of the test file (the `# ---` / `// ---` markers); each goes to the half with fewer tests in that part so
far (tie: fewer tests overall, then visible), so each part is split as evenly as its units allow.

Usage: visible_split.py [--check] OUT_JSON   (--check: verify OUT_JSON against a fresh run instead of writing it)
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EVAL = Path(os.environ.get("EVAL", Path.home() / "burnish/eval/coding"))
sys.path.insert(0, str(EVAL))
from run_coding_eval import load_tasks, run_tests  # noqa: E402

SETS = ("tasks-joined", "tasks-joined2")
TEST_FILE = {"python": "test.py", "bash": "test.sh", "kotlin": "Test.kt"}


def parts_by_line(text: str) -> list[tuple[int, str]]:
    return [(i, m.group(1).strip()) for i, line in enumerate(text.splitlines(), 1)
            if (m := re.match(r"\s*(?:#|//) ---\s*(.*)", line))]


def part_of(line: int, parts: list[tuple[int, str]]) -> str:
    name = "(before the first part)"
    for start, part in parts:
        if start <= line:
            name = part
    return name


def static_lines(task: dict, text: str) -> dict[str, int]:
    """Test name -> line of its definition, for Python and Kotlin (bash names come with their line at run time)."""
    pat = r"^def (test_\w+)\(" if task["lang"] == "python" else r'check\("((?:[^"\\]|\\.)*)"'
    return {m.group(1): text[:m.start()].count("\n") + 1 for m in re.finditer(pat, text, flags=re.M)}


def split_task(task: dict) -> dict:
    text = (task["dir"] / TEST_FILE[task["lang"]]).read_text()
    parts = parts_by_line(text)
    report: list = []
    passed, output = run_tests(task, (task["dir"] / f"ref{Path(task['file']).suffix}").read_text(), report=report)
    if not passed:
        raise SystemExit(f"{task['id']}: reference fails:\n{output[-2000:]}")
    lines = static_lines(task, text) if task["lang"] != "bash" else {}
    units: dict[int, list[str]] = {}
    for name, _, line in report:
        site = line if task["lang"] == "bash" else lines[name]
        units.setdefault(site, [])
        if name not in units[site]:
            units[site].append(name)
    by_part: dict[str, list[int]] = {}
    for site in sorted(units):
        by_part.setdefault(part_of(site, parts), []).append(site)
    visible, heldout, part = [], [], {}
    for p, sites in by_part.items():
        count = [0, 0]
        for site in sites:
            # the half with fewer tests in this part, on a tie the one with fewer overall, then visible
            half = min((0, 1), key=lambda h: (count[h], len((visible, heldout)[h]), h))
            (visible, heldout)[half].extend(units[site])
            count[half] += len(units[site])
            for name in units[site]:
                part[name] = p
    if len(set(visible + heldout)) != len(visible) + len(heldout):
        raise SystemExit(f"{task['id']}: a test name falls in both halves")
    return {"visible": visible, "heldout": heldout, "part": part}


def verify(task: dict, split: dict):
    ref = (task["dir"] / f"ref{Path(task['file']).suffix}").read_text()
    for half in ("visible", "heldout"):
        report: list = []
        ok, output = run_tests(task, ref, only=split[half], report=report)
        ran = {name for name, _, _ in report}
        if not ok or ran != set(split[half]):
            raise SystemExit(f"{task['id']} {half}: filtered run ran {len(ran)} of {len(split[half])} names, "
                             f"ok={ok}\n{output[-1000:]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    result = {}
    for s in SETS:
        for task in load_tasks(REPO / "stack/eval" / s, "*", {"python", "bash", "kotlin"}):
            result[task["id"]] = split_task(task)
            verify(task, result[task["id"]])
            r = result[task["id"]]
            per_part = {}
            for name in r["visible"] + r["heldout"]:
                v = per_part.setdefault(r["part"][name], [0, 0])
                v[0 if name in r["visible"] else 1] += 1
            print(f"{task['id']:16} visible {len(r['visible']):3}  held-out {len(r['heldout']):3}  "
                  + "  ".join(f"{p}: {a}/{b}" for p, (a, b) in per_part.items()))
    if args.check:
        stored = json.loads(Path(args.out).read_text())
        if stored != result:
            raise SystemExit(f"{args.out} differs from a fresh split")
        print(f"{args.out}: matches")
    else:
        Path(args.out).write_text(json.dumps(result, indent=1) + "\n")
        print(f"written {args.out}")


if __name__ == "__main__":
    main()
