#!/usr/bin/env python3
"""Tables of docs/rounds-study.md from results/rounds-study (no model calls).

rounds_study.py                 print the tables
rounds_study.py --diffs DIR     also write, for each task-run first solved in round 3 or 4, the diff of the solving
                                code against the best earlier version (for the test-fitting check)
"""
import argparse
import csv
import difflib
import glob
import json
import os
import re
from datetime import datetime
from statistics import mean

import pair_matrix as pm

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
RESULTS = os.path.join(ROOT, "results", "rounds-study")
FAILURES = os.path.join(ROOT, "results", "joined-failures", "failures.csv")
SETUPS = {"solo": "DeepSeek alone", "rq8": "DS + Qwen3.8 review"}
LABEL = re.compile(r"^(?P<end>\d{8}-\d{6})-rounds-(?P<setup>solo|rq8)-(?P<set>joined2?)-s(?P<seed>\d)\.json$")
NS = (2, 3, 4)
CHANGED_TASK = "sh_log_report"


def load_runs():
    runs = []
    for path in sorted(glob.glob(os.path.join(RESULTS, "*-rounds-*.json"))):
        m = LABEL.match(os.path.basename(path))
        if not m:
            continue
        with open(path) as f:
            d = json.load(f)
        runs.append({**m.groupdict(), "path": path, "data": d,
                     "start": datetime.strptime(d["meta"]["started"], "%Y-%m-%d %H:%M:%S"),
                     "stop": datetime.strptime(m["end"], "%Y%m%d-%H%M%S")})
    return runs


def solved_round(r):
    return next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)


def best_fraction(r, n):
    return max(pm.test_fraction(a) for a in r["attempts"][:n])


def minutes(r, n):
    return sum(a["seconds"] for a in r["attempts"][:n]) / 60


def pooled(runs):
    """setup -> seed -> list of task results over joined + joined2"""
    out = {}
    for run in runs:
        out.setdefault(run["setup"], {}).setdefault(run["seed"], []).extend(
            {**r, "set": run["set"]} for r in run["data"]["results"])
    return out


def per_seed_table(pool):
    print("| setup | seed | tasks | solved N=2 | solved N=3 | solved N=4 | quality N=2 | quality N=3 | quality N=4 "
          "| min per solved N=2 | min per solved N=4 |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for setup in SETUPS:
        rows = []
        for seed in sorted(pool.get(setup, {})):
            rs = pool[setup][seed]
            solved = {n: sum(1 for r in rs if (solved_round(r) or 99) <= n) for n in NS}
            quality = {n: mean(best_fraction(r, n) for r in rs) for n in NS}
            mps = {n: sum(minutes(r, n) for r in rs) / solved[n] if solved[n] else None for n in (2, 4)}
            rows.append((solved, quality, mps))
            print(f"| {SETUPS[setup]} | {seed} | {len(rs)} | " + " | ".join(str(solved[n]) for n in NS) + " | "
                  + " | ".join(f"{quality[n]:.3f}" for n in NS) + " | "
                  + " | ".join("—" if mps[n] is None else f"{mps[n]:.0f}" for n in (2, 4)) + " |")
        if len(rows) > 1:
            ms = {n: [m[n] for _, _, m in rows if m[n] is not None] for n in (2, 4)}
            print(f"| {SETUPS[setup]} | mean | {len(pool[setup][next(iter(pool[setup]))])} | "
                  + " | ".join(f"{mean(s[n] for s, _, _ in rows):.1f}" for n in NS) + " | "
                  + " | ".join(f"{mean(q[n] for _, q, _ in rows):.3f}" for n in NS) + " | "
                  + " | ".join(f"{mean(ms[n]):.0f}" if ms[n] else "—" for n in (2, 4)) + " |")


def task_grid(pool):
    cols = [(setup, seed) for setup in SETUPS for seed in sorted(pool.get(setup, {}))]
    by = {(setup, seed): {r["id"]: r for r in pool[setup][seed]} for setup, seed in cols}
    tasks = sorted({t for d in by.values() for t in d})
    print("\nRound in which each task-run was first solved (— = not solved in 4 rounds):\n\n| task | "
          + " | ".join(f"{SETUPS[s]} s{seed}" for s, seed in cols) + " |\n|---" + "|---" * len(cols) + "|")
    for t in tasks:
        cells = []
        for col in cols:
            r = by[col].get(t)
            rnd = solved_round(r) if r else None
            cells.append("—" if rnd is None else (f"**{rnd}**" if rnd > 2 else str(rnd)))
        print(f"| {t} | " + " | ".join(cells) + " |")


def guard_table(pool):
    print("\n| setup | seed | rounds 3-4 run | guard fired | task-runs where it fired |\n|---|---|---|---|---|")
    for setup in SETUPS:
        for seed in sorted(pool.get(setup, {})):
            rs = pool[setup][seed]
            live = sum(1 for r in rs for a in r["attempts"] if not a.get("replayed"))
            fired = [(r["id"], i + 1, a["keep_best"]["back_to_attempt"]) for r in rs
                     for i, a in enumerate(r["attempts"]) if a.get("keep_best")]
            where = ", ".join(f"{t} (after {i}, back to {b})" for t, i, b in fired) or "—"
            print(f"| {SETUPS[setup]} | {seed} | {live} | {len(fired)} | {where} |")


def failure_classes():
    out = {}
    with open(FAILURES) as f:
        for row in csv.DictReader(f):
            key = (row["task"], row["setup"], row["seed"])
            out[key] = f"{row['class']} {row['class_name']} ({row['confidence']})"
    return out


def newly_solved(pool, diffs_dir=None):
    classes = failure_classes()
    print("\n| setup | seed | task | solved in round | hidden tests at N=2 | failure class (failures.csv) |"
          "\n|---|---|---|---|---|---|")
    never = []
    for setup in SETUPS:
        for seed in sorted(pool.get(setup, {})):
            for r in pool[setup][seed]:
                rnd = solved_round(r)
                if rnd is not None and rnd <= 2:
                    continue
                if rnd is None:
                    if best_fraction(r, 4) <= best_fraction(r, 2):
                        never.append((setup, seed, r))
                    continue
                cls = classes.get((r["id"], SETUPS[setup], seed), "not classified")
                print(f"| {SETUPS[setup]} | {seed} | {r['id']} | {rnd} | {best_fraction(r, 2):.3f} | {cls} |")
                if diffs_dir:
                    write_diff(diffs_dir, setup, seed, r, rnd)
    print("\nNever improved (failed at N=4, best quality at N=4 not above N=2):\n\n"
          "| setup | seed | task | quality N=2 | quality N=4 | failure class |\n|---|---|---|---|---|---|")
    for setup, seed, r in never:
        cls = classes.get((r["id"], SETUPS[setup], seed), "not classified")
        print(f"| {SETUPS[setup]} | {seed} | {r['id']} | {best_fraction(r, 2):.3f} | {best_fraction(r, 4):.3f} | {cls} |")


def write_diff(diffs_dir, setup, seed, r, rnd):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "rce", os.path.expanduser("~/burnish/eval/coding/run_coding_eval.py"))
    rce = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rce)
    earlier = r["attempts"][:rnd - 1]
    best = max(range(len(earlier)), key=lambda i: (pm.test_fraction(earlier[i]), i))
    old = rce.extract_code(earlier[best]["reply"]) or ""
    new = rce.extract_code(r["attempts"][rnd - 1]["reply"]) or ""
    os.makedirs(diffs_dir, exist_ok=True)
    name = f"{setup}-s{seed}-{r['id']}-a{best + 1}-to-a{rnd}.diff"
    with open(os.path.join(diffs_dir, name), "w") as f:
        f.writelines(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                          f"attempt {best + 1}", f"attempt {rnd}"))


def load_and_context(runs):
    """Shared DeepSeek: samples with more than this job's one request running, or any queued, inside a run."""
    samples = []
    tsv = os.path.join(RESULTS, "server-load.tsv")
    if os.path.exists(tsv):
        with open(tsv) as f:
            for row in csv.DictReader(f, delimiter="\t"):
                if row["ds_running"] != "NA":
                    samples.append((datetime.strptime(row["time"], "%Y-%m-%d %H:%M:%S"),
                                    float(row["ds_running"]), float(row["ds_queued"])))
    print("\n| run | start | end | load samples | shared samples | max prompt tokens | capped | server rejected | "
          "live reply equal to an earlier one | logprobs |\n|---|---|---|---|---|---|---|---|---|---|")
    for run in runs:
        inside = [s for s in samples if run["start"] <= s[0] <= run["stop"]]
        shared = [s for s in inside if s[1] >= 2 or s[2] >= 1]
        atts = [a for r in run["data"]["results"] for a in r["attempts"] if not a.get("replayed")]
        maxp = max((a.get("prompt_tokens") or 0 for a in atts), default=0)
        capped = sum(1 for a in atts if a.get("capped"))
        rejected = sum(1 for a in atts if a.get("output", "").startswith("server rejected the request"))
        repeats = sum(1 for r in run["data"]["results"] for i, a in enumerate(r["attempts"])
                      if not a.get("replayed") and any(a["reply"] == b["reply"] for b in r["attempts"][:i]))
        lp = os.path.splitext(run["path"])[0] + "-logprobs.jsonl"
        if os.path.exists(lp):
            with open(lp) as f:
                entries = [json.loads(line) for line in f]
            lps = f"{sum(e['logprobs'] is not None for e in entries)} of {len(entries)} calls"
        else:
            lps = "no file"
        print(f"| {run['setup']} {run['set']} s{run['seed']} | {run['start']:%m-%d %H:%M} | {run['stop']:%m-%d %H:%M} | "
              f"{len(inside)} | {len(shared)} | {maxp} | {capped} | {rejected} | {repeats} | {lps} |")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--diffs", metavar="DIR")
    ap.add_argument("--results", default=RESULTS, help="result directory (default results/rounds-study)")
    args = ap.parse_args()
    globals()["RESULTS"] = args.results
    runs = load_runs()
    if not runs:
        raise SystemExit(f"no rounds-study results in {RESULTS}")
    pool = pooled(runs)
    per_seed_table(pool)
    print(f"\nWithout {CHANGED_TASK} (its task text changed between round 2 and 3):\n")
    per_seed_table({setup: {seed: [r for r in rs if r["id"] != CHANGED_TASK] for seed, rs in seeds.items()}
                    for setup, seeds in pool.items()})
    task_grid(pool)
    guard_table(pool)
    newly_solved(pool, args.diffs)
    load_and_context(runs)


if __name__ == "__main__":
    main()
