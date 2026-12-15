#!/usr/bin/env python3
"""Tables for D1 and D3 (docs/prompt-repeat.md): DeepSeek alone, round 1, the first prompt sent once (control), twice
(repeat) or with as much unrelated filler (padding); the 5 shortest small tasks over 5 seeds; and the B1 review
design with the reviewer's input sent twice. Recounts everything from the result files.
Usage: python3 results/prompt-repeat/table.py"""
import glob
import json
import os
import re
import sys
from datetime import datetime
from math import comb
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "stack", "scripts"))
import pair_matrix as pm  # noqa: E402

D1 = re.compile(r"^(?P<end>\d{8}-\d{6})-prompt-repeat-(?P<arm>ctl|rep|pad)-r(?P<k>\d)-(?P<set>joined2?|new|small)"
                r"-s(?P<seed>\d)\.json$")
SHORT = re.compile(r"^(?P<end>\d{8}-\d{6})-prompt-repeat-short-(?P<arm>ctl|rep)-s(?P<seed>\d)\.json$")
REV = re.compile(r"^(?P<end>\d{8}-\d{6})-prompt-repeat-review-(?P<arm>ctl|rep)-(?P<set>joined2?)-s(?P<seed>\d)"
                 r"-r(?P<k>\d)\.json$")
SETS = ("joined", "joined2", "new", "small")
ARMS = {"ctl": "control", "rep": "repeat", "pad": "padding"}


def load(pattern):
    runs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "2*-prompt-repeat-*.json"))):
        m = pattern.match(os.path.basename(path))
        if m:
            with open(path) as f:
                run = json.load(f)
            key = tuple(v for k, v in m.groupdict().items() if k != "end")
            runs[key] = {**run, "end": m["end"]}
    return runs


def sign_test(b, c):
    n = b + c
    if not n:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def paired(a, b):
    common = sorted(set(a) & set(b))
    x, y = [a[t] for t in common], [b[t] for t in common]
    oa = sum(p and not q for p, q in zip(x, y))
    ob = sum(q and not p for p, q in zip(x, y))
    both = sum(p and q for p, q in zip(x, y))
    return len(common), both, len(common) - both - oa - ob, oa, ob, sign_test(oa, ob)


def first(run):
    return {r["id"]: r["attempts"][0] for r in run["results"]}


def load_rows():
    rows = []
    tsv = os.path.join(HERE, "server-load.tsv")
    if os.path.exists(tsv):
        with open(tsv) as f:
            next(f)
            for line in f:
                t, run_, que = line.rstrip("\n").split("\t")
                rows.append((datetime.strptime(t, "%Y-%m-%d %H:%M:%S"), run_, que))
    return rows


def run_line(name, run, rows):
    meta = run["meta"]
    start = datetime.strptime(meta["started"], "%Y-%m-%d %H:%M:%S")
    end = datetime.strptime(run["end"], "%Y%m%d-%H%M%S")
    during = [(r, q) for t, r, q in rows if start <= t <= end and r != "NA"]
    busy = sum(1 for r, q in during if float(r) > 1 or float(q) > 0)
    rejected = sum(1 for r in run["results"] for a in r["attempts"] if a["output"].startswith("server rejected"))
    tools = meta.get("tools", {})
    return (f"- {name}: {start:%m-%d %H:%M} to {end:%m-%d %H:%M}; python3 {tools.get('python3')}; kotlinc "
            f"{tools.get('kotlinc')}; node {tools.get('node')}; gcc {tools.get('gcc')}; rejected {rejected}; load "
            f"samples {len(during)}, with more than one request or a queue: {busy}")


def d1(runs, rows):
    if not runs:
        return
    cols = sorted({(arm, k) for arm, k, _, _ in runs}, key=lambda x: (list(ARMS).index(x[0]), x[1]))
    names = [f"{ARMS[a]} {k}" for a, k in cols]
    print("## D1: round 1, solved per set, seed and sample (quality = mean share of hidden tests passed)\n")
    print("| set | seed | tasks | " + " | ".join(names) + " | quality " + " / ".join(names) + " |")
    print("|---" * (len(cols) + 4) + "|")
    for s in SETS:
        if not any(s2 == s for _, _, s2, _ in runs):
            continue
        for seed in sorted({sd for _, _, s2, sd in runs if s2 == s}):
            cells, quals, n = [], [], "—"
            for a, k in cols:
                run = runs.get((a, k, s, seed))
                if run is None:
                    cells.append("—")
                    quals.append("—")
                    continue
                at = first(run)
                n = len(at)
                cells.append(str(sum(x["passed"] for x in at.values())))
                quals.append(f"{mean(pm.test_fraction(x) for x in at.values()):.3f}")
            print(f"| {s} | {seed} | {n} | " + " | ".join(cells) + f" | {' / '.join(quals)} |")
        tot = [sum(sum(x["passed"] for x in first(run).values()) for (a2, k2, s2, _), run in runs.items()
                   if (a2, k2, s2) == (a, k, s)) for a, k in cols]
        print(f"| {s} | all | | " + " | ".join(map(str, tot)) + " | |")

    def vec(arm, k, sets=SETS):
        return {(s, seed, t): x["passed"] for (a, kk, s, seed), run in runs.items() if (a, kk) == (arm, k)
                and s in sets for t, x in first(run).items()}

    print("\nPaired counts per task-run against control sample 1 (two-sided sign test on the discordant pairs):\n")
    print("| set | comparison | pairs | both | neither | only first | only second | sign test p |")
    print("|---|---|---|---|---|---|---|---|")
    for sets, label in [((s,), s) for s in SETS] + [(SETS, "all")]:
        for a, k in cols:
            if (a, k) == ("ctl", "1"):
                continue
            n, both, neither, oa, ob, p = paired(vec("ctl", "1", sets), vec(a, k, sets))
            if n:
                print(f"| {label} | control 1 vs {ARMS[a]} {k} | {n} | {both} | {neither} | {oa} | {ob} | {p:.2f} |")

    lengths = {}
    for (a, k, s, seed), run in runs.items():
        if (a, k) == ("ctl", "1"):
            for t, x in first(run).items():
                if x.get("prompt_tokens"):
                    lengths.setdefault((s, t), []).append(x["prompt_tokens"])
    order = sorted(lengths, key=lambda t: mean(lengths[t]))
    if order:
        cut = [order[:len(order) // 3], order[len(order) // 3:2 * len(order) // 3], order[2 * len(order) // 3:]]
        print("\nBy prompt length (tasks of all sets sorted by the control-1 prompt tokens, three groups of equal "
              "task count; solved task-runs / task-runs):\n")
        print("| group | tasks | prompt tokens | " + " | ".join(names) + " |\n|---|---|---|" + "---|" * len(cols))
        for name, group in zip(("short", "middle", "long"), cut):
            if not group:
                continue
            g = set(group)
            cells = []
            for a, k in cols:
                v = [ok for (s, seed, t), ok in vec(a, k).items() if (s, t) in g]
                cells.append(f"{sum(v)} / {len(v)}")
            lo, hi = mean(lengths[group[0]]), mean(lengths[group[-1]])
            print(f"| {name} | {len(group)} | {lo:.0f}-{hi:.0f} | " + " | ".join(cells) + " |")

    print("\nCost per set and arm (sums over the seeds; cached = prompt tokens the server reported as reused):\n")
    print("| set | arm | runs | mean prompt tokens | cached tokens | mean output tokens | minutes | rejected |")
    print("|---|---|---|---|---|---|---|---|")
    for s in SETS:
        for a, k in cols:
            rs = [run for (a2, k2, s2, _), run in runs.items() if (a2, k2, s2) == (a, k, s)]
            at = [x for run in rs for x in first(run).values()]
            if not at:
                continue
            pt = [x["prompt_tokens"] for x in at if x.get("prompt_tokens")]
            ct = [x["completion_tokens"] for x in at if x.get("completion_tokens")]
            cached = [x["cached_tokens"] for x in at if x.get("cached_tokens") is not None]
            rej = sum(x["output"].startswith("server rejected") for x in at)
            print(f"| {s} | {ARMS[a]} {k} | {len(rs)} | {mean(pt):.0f} | "
                  f"{sum(cached) if cached else 'not reported'} | {mean(ct):.0f} | "
                  f"{sum(x['seconds'] for x in at) / 60:.0f} | {rej} |")
    print("\nRuns:\n")
    for key, run in sorted(runs.items()):
        print(run_line(f"{ARMS[key[0]]} {key[1]} {key[2]} s{key[3]}", run, rows))


def short(runs, rows):
    if not runs:
        return
    print("\n## D3: the 5 shortest small tasks, round 1\n")
    print("| seed | control | repeat |\n|---|---|---|")
    for seed in sorted({sd for _, sd in runs}):
        print(f"| {seed} | " + " | ".join(
            str(sum(x["passed"] for x in first(runs[(a, seed)]).values())) if (a, seed) in runs else "—"
            for a in ("ctl", "rep")) + " |")
    v = {a: {(seed, t): x["passed"] for (a2, seed), run in runs.items() if a2 == a for t, x in first(run).items()}
         for a in ("ctl", "rep")}
    n, both, neither, oa, ob, p = paired(v["ctl"], v["rep"])
    print(f"\nPaired: {n} task-runs, both {both}, neither {neither}, only control {oa}, only repeat {ob}, "
          f"sign test p = {p:.2f}")
    print("\nRuns:\n")
    for (a, seed), run in sorted(runs.items()):
        print(run_line(f"short {ARMS[a]} s{seed}", run, rows))


def review(runs, rows):
    if not runs:
        return
    print("\n## D3: the reviewer's input twice (B1 design: stored round-1 drafts, one review and one revision)\n")
    print("| arm | sample | drafts | solved after revision | reviews OK | passing drafts broken by the review | "
          "reviewer minutes |\n|---|---|---|---|---|---|---|")
    vecs = {}
    for a in ("ctl", "rep"):
        for k in ("1", "2"):
            at = {(s, seed, t): x for (a2, s, seed, k2), run in runs.items() if (a2, k2) == (a, k)
                  for t, x in first(run).items()}
            if not at:
                continue
            vecs[(a, k)] = {t: x["passed"] for t, x in at.items()}
            revs = [x.get("review") or {} for x in at.values()]
            ok = sum(r.get("verdict", "").rstrip(".").upper() == "OK" for r in revs)
            broken = sum(bool(r.get("draft_passed")) and not x["passed"] for r, x in zip(revs, at.values()))
            minutes = sum(r.get("seconds", 0) for r in revs) / 60
            print(f"| {ARMS[a]} | {k} | {len(at)} | {sum(vecs[(a, k)].values())} | {ok} | {broken} | "
                  f"{minutes:.0f} |")
    print("\n| comparison | pairs | both | neither | only first | only second | sign test p |\n|---|---|---|---|---|---|---|")
    for name, x, y in (("control 1 vs repeat 1", ("ctl", "1"), ("rep", "1")),
                       ("control 2 vs repeat 2", ("ctl", "2"), ("rep", "2")),
                       ("control 1 vs control 2 (noise)", ("ctl", "1"), ("ctl", "2"))):
        if x in vecs and y in vecs:
            n, both, neither, oa, ob, p = paired(vecs[x], vecs[y])
            print(f"| {name} | {n} | {both} | {neither} | {oa} | {ob} | {p:.2f} |")
    print("\nRuns:\n")
    for (a, s, seed, k), run in sorted(runs.items()):
        print(run_line(f"review {ARMS[a]} {s} s{seed} sample {k}", run, rows))


def main():
    rows = load_rows()
    d1(load(D1), rows)
    short(load(SHORT), rows)
    review(load(REV), rows)


if __name__ == "__main__":
    main()
