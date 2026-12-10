#!/usr/bin/env python3
"""Tables for A1 (docs/rounds-study.md): four rounds on the 29 small tasks, DeepSeek alone vs DS + Qwen3.8 review.
Recounts everything from the result files in this directory. Usage: python3 results/rounds-small/table.py"""
import glob
import json
import os
import re
import sys
from datetime import datetime
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "stack", "scripts"))
import pair_matrix as pm  # noqa: E402

SETUPS = {"solo": "DeepSeek alone", "rq8": "DS + Qwen3.8 review"}
LABEL = re.compile(r"^(?P<end>\d{8}-\d{6})-rounds-small-(?P<setup>solo|rq8)-s(?P<seed>\d)\.json$")
NS = (2, 3, 4)


def load():
    runs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "2*-rounds-small-*.json"))):
        m = LABEL.match(os.path.basename(path))
        if m:
            with open(path) as f:
                runs[(m["setup"], m["seed"])] = {"data": json.load(f), "end": m["end"]}
    return runs


def solved_by(r, n):
    return any(a["passed"] for a in r["attempts"][:n])


def quality(r, n):
    return max(pm.test_fraction(a) for a in r["attempts"][:n])


def main():
    runs = load()
    print("Per seed (solved of 29 tasks, quality = mean share of hidden tests passed by the best attempt so far):\n")
    print("| setup | seed | solved N=2 | solved N=3 | solved N=4 | quality N=2 | quality N=3 | quality N=4 "
          "| live rounds | min per solved N=4 |\n|---|---|---|---|---|---|---|---|---|---|")
    for setup in SETUPS:
        rows = []
        for (s, seed), run in sorted(runs.items()):
            if s != setup:
                continue
            rs = run["data"]["results"]
            solved = {n: sum(solved_by(r, n) for r in rs) for n in NS}
            q = {n: mean(quality(r, n) for r in rs) for n in NS}
            live = sum(1 for r in rs for a in r["attempts"] if not a.get("replayed"))
            minutes = sum(a["seconds"] for r in rs for a in r["attempts"]) / 60
            rows.append((solved, q, minutes / solved[4] if solved[4] else None))
            print(f"| {SETUPS[setup]} | {seed} | " + " | ".join(str(solved[n]) for n in NS) + " | "
                  + " | ".join(f"{q[n]:.3f}" for n in NS) + f" | {live} | {rows[-1][2]:.1f} |")
        if len(rows) > 1:
            print(f"| {SETUPS[setup]} | mean | " + " | ".join(f"{mean(s[n] for s, _, _ in rows):.1f}" for n in NS)
                  + " | " + " | ".join(f"{mean(q[n] for _, q, _ in rows):.3f}" for n in NS) + " | | "
                  + f"{mean(m for _, _, m in rows if m):.1f} |")

    print("\nPaired gain of the review over solo (sum over tasks of the difference in solve rate over the seeds; "
          "95% bootstrap interval over tasks; * = excludes 0):\n")
    print("| N | solved: review - solo | quality: review - solo |\n|---|---|---|")
    for n in NS:
        rate, qual = {}, {}
        for setup in SETUPS:
            per = [run["data"]["results"] for (s, _), run in runs.items() if s == setup]
            if not per:
                continue
            rate[setup] = {t: mean(solved_by(next(r for r in rs if r["id"] == t), n) for rs in per)
                           for t in {r["id"] for r in per[0]}}
            qual[setup] = {t: mean(quality(next(r for r in rs if r["id"] == t), n) for rs in per)
                           for t in {r["id"] for r in per[0]}}
        if len(rate) == 2:
            print(f"| {n} | {pm.ci_cell(pm.paired_ci(rate['rq8'], rate['solo']))} | "
                  f"{pm.ci_cell(pm.paired_ci(qual['rq8'], qual['solo']))} |")

    print("\nRound in which each task-run was first solved (— = not in 4 rounds; bold = a live round):\n")
    cols = sorted(runs)
    print("| task | " + " | ".join(f"{s} s{seed}" for s, seed in cols) + " |\n|---" + "|---" * len(cols) + "|")
    tasks = sorted({r["id"] for run in runs.values() for r in run["data"]["results"]})
    for t in tasks:
        cells = []
        for col in cols:
            r = next(x for x in runs[col]["data"]["results"] if x["id"] == t)
            rnd = next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)
            live = rnd is not None and not r["attempts"][rnd - 1].get("replayed")
            cells.append("—" if rnd is None else (f"**{rnd}**" if live else str(rnd)))
        if any(c != "1" for c in cells):
            print(f"| {t} | " + " | ".join(cells) + " |")
    print("(tasks solved in round 1 by every run are left out)")

    print("\nRuns: start, end, tool versions, rejected requests, DeepSeek load while the run lasted:\n")
    load_rows = []
    tsv = os.path.join(HERE, "server-load.tsv")
    if os.path.exists(tsv):
        with open(tsv) as f:
            next(f)
            for line in f:
                t, run_, que = line.rstrip("\n").split("\t")
                load_rows.append((datetime.strptime(t, "%Y-%m-%d %H:%M:%S"), run_, que))
    for (setup, seed), run in sorted(runs.items()):
        meta = run["data"]["meta"]
        start = datetime.strptime(meta["started"], "%Y-%m-%d %H:%M:%S")
        end = datetime.strptime(run["end"], "%Y%m%d-%H%M%S")
        during = [(r, q) for t, r, q in load_rows if start <= t <= end and r != "NA"]
        busy = sum(1 for r, q in during if float(r) > 1 or float(q) > 0)
        rejected = sum(1 for r in run["data"]["results"] for a in r["attempts"]
                       if a["output"].startswith("server rejected"))
        tools = meta.get("tools", {})
        print(f"- {setup} s{seed}: {start:%m-%d %H:%M} to {end:%m-%d %H:%M}; python3 {tools.get('python3')}; "
              f"kotlinc {tools.get('kotlinc')}; rejected {rejected}; load samples {len(during)}, "
              f"with more than one request or a queue: {busy}")


if __name__ == "__main__":
    main()
