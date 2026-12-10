"""Quality gate for stack/eval/tasks-new (docs/tasks-new.md, B2 and B3). Per task:

- the prompt is a TOML literal string, so the text the model sees is the file text byte for byte;
- the reference has fewer than 150 lines and passes all tests; alt.* (a second solution written from the task text
  alone) passes too, when present;
- 15 to 30 tests, every name starts with its step ("s1 ", "s2 ", "s3 "), each step has tests;
- one test run, compile included, takes under 5 s;
- an empty solution fails, and each mutant in mutants.json (one planted bug per step, a find/replace on the
  reference) fails at least one test of its step;
- every test name appears in the task's table in docs/tasks-new.md.

Usage: tasks_new_gate.py [TASK_ID ...]
"""
import json
import os
import re
import sys
import time
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EVAL = Path(os.environ.get("EVAL", Path.home() / "burnish/eval/coding"))
sys.path.insert(0, str(EVAL))
from run_coding_eval import load_tasks, run_tests  # noqa: E402

TASKS = REPO / "stack/eval/tasks-new"
DOC = REPO / "docs/tasks-new.md"


def doc_names(task_id: str) -> set[str]:
    """Test names in the first column of the table under the task's `### <id>` heading."""
    if not DOC.exists():
        return set()
    m = re.search(rf"^### {re.escape(task_id)}\b.*?(?=^### |\Z)", DOC.read_text(), flags=re.M | re.S)
    return set(re.findall(r"^\| `([^`]+)` \|", m.group(0), flags=re.M)) if m else set()


def gate(task: dict) -> list[str]:
    problems = []
    raw = (task["dir"] / "task.toml").read_text()
    m = re.search(r"^prompt = '''\n(.*?)'''$", raw, flags=re.M | re.S)
    if not m or m.group(1) != task["prompt"]:
        problems.append("prompt is not a TOML literal string equal to its parsed text")
    ref = next(task["dir"].glob("ref.*"))
    ref_code = ref.read_text()
    if len(ref_code.splitlines()) >= 150:
        problems.append(f"reference has {len(ref_code.splitlines())} lines (limit 150)")
    report: list = []
    start = time.monotonic()
    ok, out = run_tests(task, ref_code, report=report)
    seconds = time.monotonic() - start
    names = [n for n, _, _ in report]
    if not ok:
        problems.append(f"reference fails:\n{out[-1500:]}")
    if seconds >= 5:
        problems.append(f"test run took {seconds:.1f} s (limit 5)")
    if not 15 <= len(names) <= 30:
        problems.append(f"{len(names)} tests (want 15-30)")
    steps = {n[:2] for n in names}
    if any(not re.match(r"s[123] ", n) for n in names) or steps != {"s1", "s2", "s3"}:
        problems.append(f"test names must start with 's1 ', 's2 ', 's3 ', all three steps present: {sorted(steps)}")
    for alt in task["dir"].glob("alt.*"):
        ok, out = run_tests(task, alt.read_text())
        if not ok:
            problems.append(f"{alt.name} fails:\n{out[-1500:]}")
    ok, out = run_tests(task, "")
    if ok:
        problems.append("an empty solution passes")
    mutants = json.loads((task["dir"] / "mutants.json").read_text()) if (task["dir"] / "mutants.json").exists() else []
    for step in (1, 2, 3):
        if not any(mu["step"] == step for mu in mutants):
            problems.append(f"no mutant for step {step}")
    for i, mu in enumerate(mutants):
        if ref_code.count(mu["find"]) != 1:
            problems.append(f"mutant {i}: `find` occurs {ref_code.count(mu['find'])} times in {ref.name}")
            continue
        rep: list = []
        ok, out = run_tests(task, ref_code.replace(mu["find"], mu["replace"]), report=rep)
        failed = sorted({n for n, passed, _ in rep if not passed})
        if ok or not any(n.startswith(f"s{mu['step']} ") for n in failed) and rep:
            problems.append(f"mutant {i} (step {mu['step']}) is not caught by a step {mu['step']} test; failed: {failed}")
        print(f"  mutant {i} step {mu['step']}: {len(failed)} tests fail" + (" (no per-test report)" if not rep else ""))
    documented = doc_names(task["id"])
    if missing := [n for n in names if n not in documented]:
        problems.append(f"{len(missing)} tests not in the table of docs/tasks-new.md, e.g. {missing[:3]}")
    if extra := documented - set(names):
        problems.append(f"table rows without a test: {sorted(extra)[:3]}")
    print(f"{task['id']:12} {len(names)} tests ({', '.join(f'{s}: {sum(n.startswith(s) for n in names)}' for s in ('s1', 's2', 's3'))}), "
          f"ref {len(ref_code.splitlines())} lines, test run {seconds:.1f} s")
    return problems


def main():
    want = set(sys.argv[1:])
    langs = {"javascript", "c", "cpp", "glsl"}
    bad = 0
    for task in load_tasks(TASKS, "*", langs):
        if want and task["id"] not in want:
            continue
        problems = gate(task)
        for p in problems:
            print(f"  PROBLEM: {p}")
        bad += bool(problems)
    print(f"{bad} task(s) with problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
