#!/usr/bin/env python3
"""Check results/joined-failures/failures.csv against the stored runs (no model calls).

For each row it re-runs the hidden tests on the stored final-attempt code twice:
- with the tests of --orig-rev (the tests the rows were classified with) and compares hidden_failed/hidden_total and
  final_failing_tests;
- with the tests in the working tree and compares rescore_failed and solved_after_rescore (the row's task-run is
  solved after the rescore when any attempt passes the current tests).
For rows with a minimal_fix diff it applies the diff to the final code and compares the failed count with
minimal_fix_failed (tests of --orig-rev). It also checks that every quote in evidence_task_quote (fragments joined
by " ... ") is in the task text of --orig-rev word for word (whitespace runs count as one space).
Prints one line per mismatch and exits 1 if any. A result_file that is not on this machine is read from
results/joined-failures/rescored/<name>-rescored.json (same replies). A row whose test tool is missing is skipped,
and a Python row that differs while python3 is not the version recorded in the rescored file (rescore_tools) is
reported but not counted as a mismatch.
"""
import argparse
import csv
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tool_versions import tool_versions

REPO = Path(__file__).resolve().parents[2]
TASK_SETS = ("stack/eval/tasks-joined", "stack/eval/tasks-joined2")
RESCORED = REPO / "results/joined-failures/rescored"


def python_version(line: str | None) -> str | None:
    m = re.search(r"Python (\d+\.\d+)", line or "")
    return m[1] if m else None


def load_runner(path: Path):
    spec = importlib.util.spec_from_file_location("run_coding_eval", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def export_rev(rev: str, dest: Path) -> Path:
    tar = subprocess.run(["git", "-C", str(REPO), "archive", rev, *TASK_SETS], capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(tar)).extractall(dest, filter="data")
    return dest


def parse_output(output: str, lang: str) -> tuple[int | None, int | None, list[str]]:
    """(failed, total, failing names) from the harness output; failed/total None when no 'x/y passed' line."""
    if output.startswith("tests timed out"):
        return None, None, ["(tests timed out after 60 s)"]
    names = []
    for line in output.splitlines():
        if line.startswith("FAIL "):
            # python and kotlin print "FAIL name: error", bash prints "FAIL name"
            names.append(line[5:] if lang == "bash" else line[5:].split(": ", 1)[0])
    m = re.findall(r"^(\d+)/(\d+) passed", output, flags=re.M)
    if not m:
        return None, None, names
    passed, total = map(int, m[-1])
    return total - passed, total, names


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


CLASSES = ["1 missed", "2 edge", "3 logic", "4 integr.", "5 crash", "6 format", "7 cut off", "8 task/test"]


def print_tables(rows: list[dict]):
    """The tables of docs/joined-failures.md, counted from the CSV."""
    def table(key, title, groups):
        print(f"| {title} | rows | {' | '.join(CLASSES)} | low conf. | solved after rescore |")
        print("|---" * (len(CLASSES) + 4) + "|")
        for g in [*groups, "all"]:
            rs = [r for r in rows if g == "all" or r[key] == g]
            cells = [sum(r["class"] == c.split()[0] for r in rs) for c in CLASSES]
            print(f"| {g} | {len(rs)} | {' | '.join(map(str, cells))} | {sum(r['confidence'] == 'low' for r in rs)} | "
                  f"{sum(r['solved_after_rescore'] == 'yes' for r in rs)} |")
        print()

    table("setup", "setup", list(dict.fromkeys(r["setup"] for r in sorted(rows, key=lambda r: setup_order(r["setup"])))))
    table("lang", "language", ["python", "bash", "kotlin"])
    counts = {}
    for r in rows:
        for t in filter(None, r["final_failing_tests"].split("; ")):
            counts.setdefault((r["task"], t), []).append(r["setup"])
    print("| task | test | rows | setups |\n|---|---|---|---|")
    for (task, t), setups in sorted(counts.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:12]:
        print(f"| {task} | {t} | {len(setups)} | {len(set(setups))} |")
    print("\n| hidden tests failed in the final attempt | rows | classes |\n|---|---|---|")
    names = {c.split()[0]: c.split()[1].rstrip(".") for c in CLASSES}
    for label, lo, hi in [("1 or 2", 1, 2), ("3 to 5", 3, 5), ("6 or more", 6, 10 ** 9)]:
        rs = [r for r in rows if lo <= int(r["hidden_failed"]) <= hi]
        by = {}
        for r in rs:
            by[r["class"]] = by.get(r["class"], 0) + 1
        print(f"| {label} | {len(rs)} | "
              f"{', '.join(f'{names[c]} {n}' for c, n in sorted(by.items(), key=lambda kv: (-kv[1], kv[0])))} |")


def setup_order(setup: str) -> int:
    order = ["DeepSeek alone", "DS + Qwen3.8 review", "DS + Qwen3.8 review + compile gate", "DS + DeepSeek review",
             "DS>DS pair"]
    return order.index(setup) if setup in order else len(order)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", type=Path, default=REPO / "results/joined-failures/failures.csv")
    ap.add_argument("--burnish", type=Path, default=Path.home() / "burnish/eval/coding")
    ap.add_argument("--orig-rev", default="9fc6577^", help="git revision of the tests the rows were classified with")
    ap.add_argument("--rows", help="comma-separated CSV line numbers to check (header is line 1; default: all)")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--tables", action="store_true", help="only print the doc's tables counted from the CSV")
    args = ap.parse_args()
    rows = list(csv.DictReader(args.csv.open()))
    if args.tables:
        print_tables(rows)
        return 0
    rce = load_runner(args.burnish / "run_coding_eval.py")
    lines = set(map(int, args.rows.split(","))) if args.rows else None
    todo = [(i, r) for i, r in enumerate(rows, 2) if lines is None or i in lines]
    tools = tool_versions()
    print("tools:", json.dumps(tools), flush=True)
    here_python = python_version(tools["python3"])

    with tempfile.TemporaryDirectory(prefix="verify-failures-") as tmp:
        orig = export_rev(args.orig_rev, Path(tmp))
        task_cache = {}

        def task(root: Path, task_dir: str, tid: str) -> dict:
            key = (root, Path(task_dir).name, tid)
            if key not in task_cache:
                found = rce.load_tasks(root / "stack/eval" / Path(task_dir).name, tid, {"python", "bash", "kotlin"})
                task_cache[key] = found[0]
            return task_cache[key]

        def check(item):
            line, r = item
            src = Path(r["result_file"]).expanduser()
            rescored = RESCORED / f"{src.stem}-rescored.json"
            note = []
            if not src.exists():
                src = rescored
                note.append(f"read {rescored.relative_to(REPO)}")
            tool = rce.RUNNERS[r["lang"]][2]
            if shutil.which(tool) is None:
                return line, r, [], note + [f"skipped: `{tool}` is not on PATH"]
            if r["lang"] == "python" and rescored.exists():
                recorded = python_version((json.loads(rescored.read_text()).get("rescore_tools") or {}).get("python3"))
                if recorded and recorded != here_python:
                    note.append(f"python3 here is {here_python}, recorded {recorded}: a difference is not counted")
            data = json.loads(src.read_text())
            res = next(x for x in data["results"] if x["id"] == r["task"])
            task_dir = data["args"]["task_dir"]
            bad = []
            code = rce.extract_code(res["attempts"][-1]["reply"])
            if code is None:
                bad.append("final attempt has no code block")
                return line, r, bad, note
            ok, out = rce.run_tests(task(orig, task_dir, r["task"]), code)
            failed, total, names = parse_output(out, r["lang"])
            if failed is None and names == ["(tests timed out after 60 s)"]:
                failed = total = int(r["hidden_total"])
            if (failed, total) != (int(r["hidden_failed"]), int(r["hidden_total"])):
                bad.append(f"orig tests: {failed}/{total} failed, csv {r['hidden_failed']}/{r['hidden_total']}")
            csv_names = [n for n in r["final_failing_tests"].split("; ") if n]
            if sorted(names) != sorted(csv_names):
                bad.append(f"orig failing tests differ: run-only {sorted(set(names) - set(csv_names))}, "
                           f"csv-only {sorted(set(csv_names) - set(names))}")

            if r.get("minimal_fix"):
                with tempfile.TemporaryDirectory() as d:
                    src = Path(d, "solution")
                    src.write_text(code)
                    subprocess.run(["patch", "-s", str(src), str(args.csv.parent / r["minimal_fix"])], check=True)
                    _, fout = rce.run_tests(task(orig, task_dir, r["task"]), src.read_text())
                ff = parse_output(fout, r["lang"])[0]
                if str(ff) != r["minimal_fix_failed"]:
                    bad.append(f"minimal fix: {ff} failed, csv minimal_fix_failed {r['minimal_fix_failed']}")

            if "rescore_failed" in r:
                cur = task(REPO, task_dir, r["task"])
                solved = False
                for a in res["attempts"]:
                    c = rce.extract_code(a["reply"])
                    passed, out_a = rce.run_tests(cur, c) if c is not None else (False, "")
                    solved |= passed
                    if a is res["attempts"][-1]:
                        cf, _, cnames = parse_output(out_a, r["lang"])
                        if cf is None and cnames == ["(tests timed out after 60 s)"]:
                            cf = int(r["hidden_total"])
                if str(cf) != r["rescore_failed"]:
                    bad.append(f"current tests: final attempt fails {cf}, csv rescore_failed {r['rescore_failed']}")
                if ("yes" if solved else "no") != r["solved_after_rescore"]:
                    bad.append(f"current tests: solved={solved}, csv solved_after_rescore {r['solved_after_rescore']}")

            if "evidence_task_quote" in r and r["evidence_task_quote"]:
                prompt = norm(task(orig, task_dir, r["task"])["prompt"])
                for frag in r["evidence_task_quote"].split(" ... "):
                    if norm(frag) not in prompt:
                        bad.append(f"quote not in task text: {frag!r}")
            return line, r, bad, note

        n_bad = n_skip = n_other_python = 0
        with ThreadPoolExecutor(args.jobs) as ex:
            for line, r, bad, note in ex.map(check, todo):
                skipped = any(n.startswith("skipped") for n in note)
                other_python = bool(bad) and any(n.startswith("python3 here") for n in note)
                n_skip += skipped
                n_other_python += other_python
                n_bad += bool(bad) and not other_python
                status = ("not checked" if skipped else "ok" if not bad else
                          "differs, other Python (not counted)" if other_python else "MISMATCH")
                print(f"line {line:2} {r['task']:<16} {r['setup']:<34} s{r['seed']}: {status}", flush=True)
                for n in note + bad:
                    print(f"    {n}", flush=True)
    checked = len(todo) - n_skip - n_other_python
    print(f"{checked - n_bad}/{checked} rows match" + (f"; {n_skip} not checked (tool missing)" if n_skip else "")
          + (f"; {n_other_python} differ under another Python version (not counted)" if n_other_python else ""),
          flush=True)
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.exit(main())
