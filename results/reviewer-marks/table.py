#!/usr/bin/env python3
"""Tables for B1 (docs/rounds-study.md): one Qwen3.8 review and one DeepSeek revision of the stored round-1 draft of
DeepSeek alone (12 harder tasks, seeds 1-2), without (ctl) and with (mrk) the writer's five least confident lines
named to the reviewer; two samples per arm. Recounts everything from the result files.
Usage: python3 results/reviewer-marks/table.py"""
import difflib
import glob
import json
import os
import re
import sys
from datetime import datetime
from math import comb
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(HERE, "..", "..", "stack", "scripts"))
import pair_matrix as pm  # noqa: E402

LABEL = re.compile(r"^(?P<end>\d{8}-\d{6})-reviewer-marks-(?P<arm>ctl|mrk)-(?P<set>joined2?)-s(?P<seed>\d)"
                   r"-r(?P<k>\d)\.json$")
ARMS = {"ctl": "control", "mrk": "marks"}
FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
NUM = re.compile(r"(\d+)(?:\s*[-–]\s*(\d+))?")
LEAD = re.compile(r"\s*[-*•]?\s*(?:lines?)?\s*:?\s*((?:\d+(?:\s*[-–]\s*\d+)?\s*(?:,|and)?\s*)+):", re.I)
IN_TEXT = re.compile(r"\blines?\s+(\d+)(?:\s*[-–]\s*(\d+))?", re.I)


def read(path):
    with open(path) as f:
        return json.load(f)


def load():
    runs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "2*-reviewer-marks-*.json"))):
        m = LABEL.match(os.path.basename(path))
        if m:
            runs[(m["arm"], m["set"], m["seed"], m["k"])] = {**read(path), "end": m["end"]}
    drafts = {}
    for path in glob.glob(os.path.join(RESULTS, "rounds-study", "2*-rounds-solo-joined*-s*.json")):
        m = re.search(r"rounds-solo-(joined2?)-s(\d)\.json$", path)
        for r in read(path)["results"]:
            drafts[(m[1], m[2], r["id"])] = r["attempts"][0]
    lines = {}
    for path in glob.glob(os.path.join(HERE, "marks-joined*-s*-lines.json")):
        m = re.search(r"marks-(joined2?)-s(\d)-lines\.json$", path)
        for task, nums in read(path).items():
            lines[(m[1], m[2], task)] = set(nums)
    return runs, drafts, lines


def code(reply):
    reply = re.sub(r"<think>.*?</think>", "", reply or "", flags=re.S)
    blocks = FENCE.findall(reply)
    return blocks[-1] if blocks else None


def referenced(verdict):
    """Line numbers a review names: at the start of a defect line ("12: ...", "line: 12, 14: ...", "line 12-14: ...")
    or as "line N" in its text."""
    pairs = []
    for row in verdict.splitlines():
        m = LEAD.match(row)
        if m:
            pairs += NUM.findall(m[1])
        pairs += IN_TEXT.findall(row)
    out = set()
    for a, b in pairs:
        a = int(a)
        out.update(range(a, int(b) + 1) if b and int(b) >= a and int(b) - a < 50 else [a])
    return out


def changed_lines(old, new):
    """1-based line numbers of `old` that are not kept unchanged in `new`."""
    old_l, new_l = old.splitlines(), new.splitlines()
    kept = set()
    for blk in difflib.SequenceMatcher(None, old_l, new_l, autojunk=False).get_matching_blocks():
        kept.update(range(blk.a, blk.a + blk.size))
    return {i + 1 for i in range(len(old_l)) if i not in kept}


def sign_test(b, c):
    n = b + c
    if not n:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def pairs(a, b):
    both = sum(x and y for x, y in zip(a, b))
    neither = sum(not x and not y for x, y in zip(a, b))
    only_a = sum(x and not y for x, y in zip(a, b))
    only_b = sum(y and not x for x, y in zip(a, b))
    return both, neither, only_a, only_b, sign_test(only_a, only_b)


def main():
    runs, drafts, lines = load()
    keys = sorted({(s, seed) for (_, s, seed, _) in runs})
    print("Per set, seed and sample (solved of the set's tasks; quality = mean share of hidden tests passed; the draft "
          "is the stored solo round 1):\n")
    print("| set | seed | tasks | draft solved | draft quality | control 1 | control 2 | marks 1 | marks 2 "
          "| quality c1 / c2 / m1 / m2 |\n|---|---|---|---|---|---|---|---|---|---|")
    totals = {}
    for s, seed in keys:
        ids = sorted(t for (s2, seed2, t) in drafts if (s2, seed2) == (s, seed))
        cells, quals = [], []
        for arm in ARMS:
            for k in ("1", "2"):
                run = runs.get((arm, s, seed, k))
                if run is None:
                    cells.append("—")
                    quals.append("—")
                    continue
                solved = sum(r["attempts"][0]["passed"] for r in run["results"])
                totals[(arm, k)] = totals.get((arm, k), 0) + solved
                cells.append(str(solved))
                quals.append(f"{mean(pm.test_fraction(r['attempts'][0]) for r in run['results']):.3f}")
        d = [drafts[(s, seed, t)] for t in ids]
        totals["draft"] = totals.get("draft", 0) + sum(a["passed"] for a in d)
        print(f"| {s} | {seed} | {len(ids)} | {sum(a['passed'] for a in d)} | "
              f"{mean(pm.test_fraction(a) for a in d):.3f} | " + " | ".join(cells) + f" | {' / '.join(quals)} |")
    print(f"| all | | {sum(1 for _ in drafts)} | {totals.get('draft', 0)} | | "
          + " | ".join(str(totals.get((arm, k), '—')) for arm in ARMS for k in ("1", "2")) + " | |")

    def solved_vec(arm, k):
        out = {}
        for (a, s, seed, kk), run in runs.items():
            if a == arm and kk == k:
                for r in run["results"]:
                    out[(s, seed, r["id"])] = r["attempts"][0]["passed"]
        return out

    print("\nPaired counts per draft (both / neither / only first / only second; two-sided sign test on the "
          "discordant pairs):\n")
    print("| comparison | pairs | both | neither | only first | only second | sign test p |\n|---|---|---|---|---|---|---|")
    comps = [("control vs marks, sample 1", ("ctl", "1"), ("mrk", "1")),
             ("control vs marks, sample 2", ("ctl", "2"), ("mrk", "2")),
             ("control 1 vs control 2 (noise)", ("ctl", "1"), ("ctl", "2")),
             ("marks 1 vs marks 2 (noise)", ("mrk", "1"), ("mrk", "2"))]
    for name, x, y in comps:
        a, b = solved_vec(*x), solved_vec(*y)
        common = sorted(set(a) & set(b))
        if not common:
            continue
        both, neither, oa, ob, p = pairs([a[t] for t in common], [b[t] for t in common])
        print(f"| {name} | {len(common)} | {both} | {neither} | {oa} | {ob} | {p:.2f} |")
    a1, a2, b1, b2 = (solved_vec(*x) for x in (("ctl", "1"), ("ctl", "2"), ("mrk", "1"), ("mrk", "2")))
    common = sorted(set(a1) & set(a2) & set(b1) & set(b2))
    if common:
        both, neither, oa, ob, p = pairs([a1[t] for t in common] + [a2[t] for t in common],
                                         [b1[t] for t in common] + [b2[t] for t in common])
        print(f"| control vs marks, both samples | {2 * len(common)} | {both} | {neither} | {oa} | {ob} | {p:.2f} |")
        ahead_c = sum(a1[t] + a2[t] > b1[t] + b2[t] for t in common)
        ahead_m = sum(b1[t] + b2[t] > a1[t] + a2[t] for t in common)
        print(f"\nPer draft, solves summed over both samples (independent drafts): control ahead {ahead_c}, marks ahead "
              f"{ahead_m}, tied {len(common) - ahead_c - ahead_m}; sign test p = {sign_test(ahead_c, ahead_m):.2f}")
        print("\n| arm | solved drafts kept solved (4 drafts x 2 samples) | unsolved drafts solved (20 x 2) |"
              "\n|---|---|---|")
        for name, x, y in (("control", a1, a2), ("marks", b1, b2)):
            kept = sum(v[t] for v in (x, y) for t in common if drafts[t]["passed"])
            new = sum(v[t] for v in (x, y) for t in common if not drafts[t]["passed"])
            n_solved = sum(1 for t in common if drafts[t]["passed"])
            print(f"| {name} | {kept} of {2 * n_solved} | {new} of {2 * (len(common) - n_solved)} |")

    print("\nUse of the marked lines (the same five lines per draft are counted in both arms):\n")
    print("| arm | sample | reviews | verdict OK | reviews naming a marked line | marked lines named "
          "| revisions | revisions changing a marked line | marked lines changed | identical reviews to the "
          "other sample |\n|---|---|---|---|---|---|---|---|---|---|")
    verdicts = {}
    for (arm, s, seed, k), run in runs.items():
        for r in run["results"]:
            verdicts[(arm, k, s, seed, r["id"])] = (r["attempts"][0].get("review") or {}).get("verdict")
    for arm in ARMS:
        for k in ("1", "2"):
            n_rev = ok = naming = named = n_revised = changing = n_changed = same = 0
            for (a, s, seed, kk), run in runs.items():
                if (a, kk) != (arm, k):
                    continue
                for r in run["results"]:
                    att = r["attempts"][0]
                    marked = lines.get((s, seed, r["id"]))
                    rev = att.get("review")
                    if rev is None or marked is None:
                        continue
                    n_rev += 1
                    other = verdicts.get((arm, "2" if k == "1" else "1", s, seed, r["id"]))
                    same += other is not None and other == rev["verdict"]
                    if rev["verdict"].rstrip(".").upper() == "OK":
                        ok += 1
                        continue
                    hit = referenced(rev["verdict"]) & marked
                    naming += bool(hit)
                    named += len(hit)
                    old, new = code(att["draft_replayed"]["reply"]), code(att["reply"])
                    if old is None or new is None:
                        continue
                    n_revised += 1
                    ch = changed_lines(old, new) & marked
                    changing += bool(ch)
                    n_changed += len(ch)
            print(f"| {ARMS[arm]} | {k} | {n_rev} | {ok} | {naming} | {named} | {n_revised} | {changing} | "
                  f"{n_changed} | {same} |")

    print("\nMinutes per arm (review + revision; the drafts' own time is not counted):\n")
    print("| arm | sample | minutes | reviewer minutes |\n|---|---|---|---|")
    for arm in ARMS:
        for k in ("1", "2"):
            rs = [r for (a, *_, kk), run in runs.items() if (a, kk) == (arm, k) for r in run["results"]]
            if rs:
                total = sum(r["attempts"][0]["seconds"] for r in rs) / 60
                rev = sum((r["attempts"][0].get("review") or {}).get("seconds", 0) for r in rs) / 60
                print(f"| {ARMS[arm]} | {k} | {total:.0f} | {rev:.0f} |")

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
