#!/usr/bin/env python3
"""Tables for B3 (docs/rounds-study.md): the DS + Qwen3.8 review setup over 4 fresh rounds, without (ctl) and with
(mrk) the writer's five least confident lines of each draft named to the reviewer. Recounts everything from the result
files and their logprob side files. Usage: python3 results/review-marks-full/table.py [--diffs DIR]
(--diffs writes the diff of every task-run first solved in round 3 or 4, for the test fitting check)."""
import argparse
import glob
import importlib.util
import json
import os
import re
import sys
from datetime import datetime
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(HERE, "..", "..", "stack", "scripts"))
import pair_matrix as pm  # noqa: E402
from rounds_study import write_diff  # noqa: E402


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


b1 = module("b1_table", os.path.join(RESULTS, "reviewer-marks", "table.py"))
rce = module("rce", os.path.expanduser("~/burnish/eval/coding/run_coding_eval.py"))

LABEL = re.compile(r"^(?P<end>\d{8}-\d{6})-review-marks-full-(?P<arm>ctl|mrk)-(?P<set>joined2?|small)-s(?P<seed>\d)"
                   r"-r(?P<k>\d)\.json$")
GROUPS = {"harder": ("joined", "joined2"), "small": ("small",)}
ARMS = {"ctl": "control", "mrk": "marks"}
NS = (1, 2, 4)


def load():
    """{(arm, set, seed, sample): {"results": [...], "meta": ..., "end": ..., "side": [logprob entries]}}"""
    runs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "2*-review-marks-full-*.json"))):
        m = LABEL.match(os.path.basename(path))
        if not m:
            continue
        side = path[:-len(".json")] + "-logprobs.jsonl"
        with open(side) as f:
            entries = [json.loads(line) for line in f]
        runs[(m["arm"], m["set"], m["seed"], m["k"])] = {**b1.read(path), "end": m["end"], "side": entries}
    return runs


def solved_round(r):
    return next((i + 1 for i, a in enumerate(r["attempts"]) if a["passed"]), None)


def solved_by(r, n):
    rnd = solved_round(r)
    return rnd is not None and rnd <= n


def quality(r, n):
    return max(pm.test_fraction(a) for a in r["attempts"][:n])


def task_runs(runs, arm, k, sets):
    """{(set, seed, task): result} of one arm and sample"""
    return {(s, seed, r["id"]): r for (a, s, seed, kk), run in runs.items() if (a, kk) == (arm, k) and s in sets
            for r in run["results"]}


def reviews(run):
    """(task id, attempt number, attempt, review, draft reply, write-call logprobs) for every live review"""
    writes = {(e["task"], e["attempt"]): e["logprobs"] for e in run["side"] if e["call"] == "write"}
    for r in run["results"]:
        for i, a in enumerate(r["attempts"]):
            rev = a.get("review")
            if rev is None:
                continue
            draft = rev.get("draft_reply", a["reply"])
            yield r["id"], i + 1, a, rev, draft, writes.get((r["id"], i + 1))


def marked_lines(rev, draft, tokens):
    """The draft's five least confident lines: as shown to the reviewer (marks arm) or as they would have been
    (control, from the same call's logprobs)"""
    if "marks" in rev:
        return set(rev["marks"])
    if "marks_missing" in rev or tokens is None:
        return None
    found = rce.least_sure_lines(draft, [{"token": t, "logprob": lp} for t, lp in tokens], 5)
    return None if isinstance(found, str) else set(found[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diffs", metavar="DIR")
    args = ap.parse_args()
    runs = load()
    samples = sorted({k for *_, k in runs})
    for group, sets in GROUPS.items():
        if not any(s in sets for _, s, _, _ in runs):
            continue
        print(f"\n### {group} tasks\n\nPer arm and sample, summed over seeds (solved of the task-runs; quality = mean "
              "share of hidden tests passed by the best round so far; minutes over all rounds):\n")
        print("| arm | sample | task-runs | solved N=1 | solved N=2 | solved N=4 | quality N=4 | reviews | minutes "
              "| min per solved N=4 |\n|---|---|---|---|---|---|---|---|---|---|")
        for arm, name in ARMS.items():
            for k in samples:
                rs = list(task_runs(runs, arm, k, sets).values())
                if not rs:
                    continue
                solved = {n: sum(solved_by(r, n) for r in rs) for n in NS}
                minutes = sum(a["seconds"] for r in rs for a in r["attempts"]) / 60
                n_rev = sum("review" in a for r in rs for a in r["attempts"])
                per = f"{minutes / solved[4]:.1f}" if solved[4] else "—"
                print(f"| {name} | {k} | {len(rs)} | " + " | ".join(str(solved[n]) for n in NS)
                      + f" | {mean(quality(r, 4) for r in rs):.3f} | {n_rev} | {minutes:.0f} | {per} |")

        print(f"\nPaired gain of the marks, {group} tasks (sum over tasks of marks - control in solve rate over seeds "
              "and samples; 95% bootstrap interval over tasks; * = excludes 0):\n")
        print("| N | solved | quality |\n|---|---|---|")
        for n in (2, 4):
            rate, qual = {}, {}
            for arm in ARMS:
                for k in samples:
                    for (_, _, task), r in task_runs(runs, arm, k, sets).items():
                        rate.setdefault(arm, {}).setdefault(task, []).append(solved_by(r, n))
                        qual.setdefault(arm, {}).setdefault(task, []).append(quality(r, n))
            if set(ARMS) <= set(rate):
                rm = {a: {t: mean(v) for t, v in d.items()} for a, d in rate.items()}
                qm = {a: {t: mean(v) for t, v in d.items()} for a, d in qual.items()}
                print(f"| {n} | {pm.ci_cell(pm.paired_ci(rm['mrk'], rm['ctl']))} | "
                      f"{pm.ci_cell(pm.paired_ci(qm['mrk'], qm['ctl']))} |")

    print("\nPer task-run pairs (same task, seed and sample; both / neither / only first / only second; two-sided sign "
          "test on the discordant pairs):\n")
    print("| tasks | comparison | N | pairs | both | neither | only first | only second | sign test p |"
          "\n|---|---|---|---|---|---|---|---|---|")
    for group, sets in GROUPS.items():
        comps = [(f"control vs marks, sample {k}", ("ctl", k), ("mrk", k)) for k in samples]
        if len(samples) > 1:
            comps += [("control 1 vs control 2 (noise)", ("ctl", samples[0]), ("ctl", samples[1])),
                      ("marks 1 vs marks 2 (noise)", ("mrk", samples[0]), ("mrk", samples[1]))]
        for n in (2, 4):
            pooled_a, pooled_b = [], []
            for name, x, y in comps:
                a, b = task_runs(runs, *x, sets), task_runs(runs, *y, sets)
                common = sorted(set(a) & set(b))
                if not common:
                    continue
                va, vb = [solved_by(a[t], n) for t in common], [solved_by(b[t], n) for t in common]
                if x[0] != y[0]:
                    pooled_a += va
                    pooled_b += vb
                print(f"| {group} | {name} | {n} | {len(common)} | " + " | ".join(
                    f"{v:.2f}" if isinstance(v, float) else str(v) for v in b1.pairs(va, vb)) + " |")
            if len(samples) > 1 and pooled_a:
                print(f"| {group} | control vs marks, all samples | {n} | {len(pooled_a)} | " + " | ".join(
                    f"{v:.2f}" if isinstance(v, float) else str(v) for v in b1.pairs(pooled_a, pooled_b)) + " |")

    print("\nWhat the reviews did, all rounds (a draft is tested before a revision; a draft the reviewer calls OK is "
          "the round's file):\n")
    print("| tasks | arm | sample | reviews | OK on a passing draft | OK on a failing draft | passing draft revised "
          "| of these broken | failing draft revised | of these fixed |\n|---|---|---|---|---|---|---|---|---|---|")
    for group, sets in GROUPS.items():
        for arm, name in ARMS.items():
            for k in samples:
                c = dict.fromkeys(("rev", "ok_pass", "ok_fail", "pass_rev", "broken", "fail_rev", "fixed"), 0)
                for (a, s, _, kk), run in runs.items():
                    if (a, kk) != (arm, k) or s not in sets:
                        continue
                    for _, _, att, rev, _, _ in reviews(run):
                        c["rev"] += 1
                        if "draft_passed" not in rev:
                            c["ok_pass" if att["passed"] else "ok_fail"] += 1
                        elif rev["draft_passed"]:
                            c["pass_rev"] += 1
                            c["broken"] += not att["passed"]
                        else:
                            c["fail_rev"] += 1
                            c["fixed"] += att["passed"]
                if c["rev"]:
                    print(f"| {group} | {name} | {k} | " + " | ".join(str(v) for v in c.values()) + " |")

    print("\nUse of the marked lines (control: the five lines the same draft call would have marked):\n")
    print("| arm | sample | reviews with a defect | with marks known | naming a marked line | marked lines named "
          "| revisions changing a marked line | drafts without marks (reason) |\n|---|---|---|---|---|---|---|---|")
    for arm, name in ARMS.items():
        for k in samples:
            n_def = known = naming = named = changing = 0
            missing = {}
            for (a, _, _, kk), run in runs.items():
                if (a, kk) != (arm, k):
                    continue
                for _, _, att, rev, draft, tokens in reviews(run):
                    if "draft_passed" not in rev:
                        continue
                    n_def += 1
                    marked = marked_lines(rev, draft, tokens)
                    if marked is None:
                        why = rev.get("marks_missing", "no marks")
                        missing[why] = missing.get(why, 0) + 1
                        continue
                    known += 1
                    hit = b1.referenced(rev["verdict"]) & marked
                    naming += bool(hit)
                    named += len(hit)
                    old, new = b1.code(draft), b1.code(att["reply"])
                    if old is not None and new is not None:
                        changing += bool(b1.changed_lines(old, new) & marked)
            if n_def:
                why = "; ".join(f"{w}: {n}" for w, n in missing.items()) or "—"
                print(f"| {name} | {k} | {n_def} | {known} | {naming} | {named} | {changing} | {why} |")

    print("\nRound first solved, task-runs not solved in round 1 by both arms (— = not in 4 rounds):\n")
    print("| set | seed | sample | task | control | marks |\n|---|---|---|---|---|---|")
    for k in samples:
        everything = GROUPS["harder"] + GROUPS["small"]
        ctl, mrk = task_runs(runs, "ctl", k, everything), task_runs(runs, "mrk", k, everything)
        for key in sorted(set(ctl) & set(mrk)):
            rc, rm = solved_round(ctl[key]), solved_round(mrk[key])
            if rc == 1 and rm == 1:
                continue
            print(f"| {key[0]} | {key[1]} | {k} | {key[2]} | {rc or '—'} | {rm or '—'} |")

    if args.diffs:
        for (arm, s, seed, k), run in sorted(runs.items()):
            for r in run["results"]:
                rnd = solved_round(r)
                if rnd and rnd >= 3:
                    write_diff(args.diffs, f"{s}-{arm}-r{k}", seed, r, rnd)
        print(f"\ndiffs written to {args.diffs}")

    print("\nRuns: start, end, tool versions, rejected requests, DeepSeek load while the run lasted:\n")
    load_rows = []
    tsv = os.path.join(HERE, "server-load.tsv")
    if os.path.exists(tsv):
        with open(tsv) as f:
            next(f)
            for line in f:
                t, run_, que = line.rstrip("\n").split("\t")
                load_rows.append((datetime.strptime(t, "%Y-%m-%d %H:%M:%S"), run_, que))
    for (arm, s, seed, k), run in sorted(runs.items()):
        meta = run["meta"]
        start = datetime.strptime(meta["started"], "%Y-%m-%d %H:%M:%S")
        end = datetime.strptime(run["end"], "%Y%m%d-%H%M%S")
        during = [(r, q) for t, r, q in load_rows if start <= t <= end and r != "NA"]
        busy = sum(1 for r, q in during if float(r) > 1 or float(q) > 0)
        rejected = sum(1 for r in run["results"] for a in r["attempts"] if a["output"].startswith("server rejected"))
        tools = meta.get("tools", {})
        print(f"- {arm} {s} s{seed} sample {k}: {start:%m-%d %H:%M} to {end:%m-%d %H:%M}; python3 "
              f"{tools.get('python3')}; kotlinc {tools.get('kotlinc')}; rejected {rejected}; load samples "
              f"{len(during)}, with more than one request or a queue: {busy}")


if __name__ == "__main__":
    main()
