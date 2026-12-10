#!/usr/bin/env python3
"""Token-probability analysis of the rounds study (results/rounds-study, no model calls).

Only the code tokens of a reply count: the tokens inside the last fenced block (the code the tests ran). The
logprobs of an attempt are those of its last writer call (the revision when a review led to one).

1. Attempt level: do the confidence scores of a live attempt separate passed from failed attempts?
   mean token logprob, lowest line mean, share of tokens below -2.3 (p < 0.1). AUC (Mann-Whitney, ties count
   half; for the share the sign is flipped, so above 0.5 always means "more confident, more often solved").
   With fewer than 20 attempts or one class empty: counts only.
2. Line level: for a failed live attempt that a later attempt of the same task-run solved, are the lines the fix
   changed (difflib, replaced or deleted lines of the failed version) among its 5 least confident lines?
   Observed against the share expected by chance (5 random lines of the same attempt).
"""
import argparse
import difflib
import glob
import json
import os
import re
from math import comb
from statistics import mean

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
RESULTS = os.path.join(ROOT, "results", "rounds-study")
FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
LOW = -2.3
BOTTOM = 5
MIN_AUC = 20


def runs(results_dir):
    """(label, result dict, logprob entries) for finished and partial runs"""
    out = []
    for path in sorted(glob.glob(os.path.join(results_dir, "*rounds-*.json"))):
        name = os.path.basename(path)
        if name.endswith(".partial.json"):
            label, side = name[:-len(".partial.json")], path[:-len(".json")] + ".logprobs.jsonl"
        else:
            label, side = re.sub(r"^\d{8}-\d{6}-", "", name[:-len(".json")]), path[:-len(".json")] + "-logprobs.jsonl"
        with open(path) as f:
            data = json.load(f)
        entries = []
        if os.path.exists(side):
            with open(side) as f:
                entries = [json.loads(line) for line in f]
        out.append((label, data, entries))
    return out


def code_lines(reply, tokens):
    """Lines of the last fenced block with their token logprobs, or (None, reason).
    tokens: [[text, logprob], ...] of the call that produced reply; their text must start with the reply
    (the end-of-sequence token comes after it)."""
    # the stored reply has the think tags removed (the model can still think under --no-think); the tokens keep them
    tokens = [(t.replace("<think>", "").replace("</think>", ""), lp) for t, lp in tokens]
    starts, pos, i = [], 0, 0
    while i < len(tokens) and pos < len(reply):
        tok = tokens[i][0]
        if "�" not in tok:
            if not reply.startswith(tok, pos):
                return None, "token text does not match the reply"
            starts.append(pos)
            pos += len(tok)
            i += 1
            continue
        # byte tokens of a split multi-byte character decode to U+FFFD each: the run covers the reply characters up
        # to where the next whole token matches
        j = i
        while j < len(tokens) and "�" in tokens[j][0]:
            j += 1
        nxt = tokens[j][0] if j < len(tokens) else ""
        end = reply.find(nxt, pos + 1) if nxt and j < len(tokens) else len(reply)
        if end < 0 or end - pos > 4 * (j - i):
            return None, "token text does not match the reply"
        starts.extend([pos] * (j - i))
        pos, i = end, j
    if pos < len(reply):
        return None, "token text does not match the reply"
    reply_clean = re.sub(r"<think>.*?</think>", lambda m: " " * len(m[0]), reply, flags=re.S)
    blocks = list(FENCE.finditer(reply_clean))
    if not blocks:
        return None, "no fenced code block"
    start, end = blocks[-1].span(1)
    lines = {}
    for pos, (_, lp) in zip(starts, tokens):
        if start <= pos < end:
            line_no = reply.count("\n", start, pos)
            lines.setdefault(line_no, []).append(lp)
    src = reply[start:end].split("\n")
    # a token is counted on the line it starts in; blank lines carry only whitespace tokens and are left out
    scored = {n: lps for n, lps in lines.items() if n < len(src) and src[n].strip()}
    if not scored:
        return None, "no code tokens"
    return {"src": src, "lines": scored}, None


def scores(cl):
    lps = [lp for v in cl["lines"].values() for lp in v]
    return {"mean": mean(lps), "lowest_line": min(mean(v) for v in cl["lines"].values()),
            "share_low": sum(lp < LOW for lp in lps) / len(lps), "tokens": len(lps), "lines": len(cl["lines"])}


def auc(pos, neg):
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def collect(all_runs):
    attempts, problems = [], {}
    for label, data, entries in all_runs:
        calls = {}
        for e in entries:
            calls.setdefault((e["task"], e["attempt"]), []).append(e)
        for r in data["results"]:
            for i, a in enumerate(r["attempts"]):
                if a.get("replayed"):
                    continue
                es = calls.get((r["id"], i + 1))
                if not es:
                    problems.setdefault("no logprob entry", []).append(f"{label} {r['id']} a{i + 1}")
                    continue
                last = es[-1]
                if last["logprobs"] is None:
                    problems.setdefault("server returned no logprobs", []).append(f"{label} {r['id']} a{i + 1}")
                    continue
                cl, why = code_lines(a["reply"], last["logprobs"])
                if cl is None:
                    problems.setdefault(why, []).append(f"{label} {r['id']} a{i + 1}")
                    continue
                attempts.append({"run": label, "task": r["id"], "attempt": i + 1, "passed": a["passed"],
                                 "cl": cl, **scores(cl)})
    return attempts, problems


def attempt_level(attempts):
    pos = [a for a in attempts if a["passed"]]
    neg = [a for a in attempts if not a["passed"]]
    print(f"## 1. Attempt level\n\nLive attempts with code-token logprobs: {len(attempts)} "
          f"({len(pos)} passed, {len(neg)} failed; {sum(a['tokens'] for a in attempts)} code tokens).\n")
    print("| score | passed: mean | failed: mean | AUC |\n|---|---|---|---|")
    for key, sign, name in (("mean", 1, "mean token logprob"), ("lowest_line", 1, "lowest line mean"),
                            ("share_low", -1, f"share of tokens below {LOW}")):
        pm = f"{mean(a[key] for a in pos):.3f}" if pos else "—"
        nm = f"{mean(a[key] for a in neg):.3f}" if neg else "—"
        if len(attempts) < MIN_AUC or not pos or not neg:
            a_s = f"not computed ({len(attempts)} attempts, {len(pos)} passed)"
        else:
            a_s = f"{auc([sign * a[key] for a in pos], [sign * a[key] for a in neg]):.2f}"
        print(f"| {name} | {pm} | {nm} | {a_s} |")


def line_level(attempts, all_runs):
    reply_of = {}
    for label, data, _ in all_runs:
        for r in data["results"]:
            for i, a in enumerate(r["attempts"]):
                if a["passed"]:
                    reply_of.setdefault((label, r["id"]), a["reply"])
    rows, insert_only = [], 0
    for a in attempts:
        key = (a["run"], a["task"])
        if a["passed"] or key not in reply_of:
            continue
        m = FENCE.findall(reply_of[key])
        if not m:
            continue
        old, new = a["cl"]["src"], m[-1].split("\n")
        changed = set()
        for op, i1, i2, _, _ in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if op in ("replace", "delete"):
                changed.update(range(i1, i2))
        scored = a["cl"]["lines"]
        changed &= set(scored)
        if not changed:
            insert_only += 1
            continue
        line_means = sorted(scored, key=lambda n: mean(scored[n]))
        bottom = set(line_means[:BOTTOM])
        k, c = len(scored), len(changed)
        rows.append({"run": a["run"], "task": a["task"], "attempt": a["attempt"], "lines": k, "changed": c,
                     "changed_in_bottom": len(changed & bottom), "hit": bool(changed & bottom),
                     "p_hit": 1 - comb(k - c, min(BOTTOM, k)) / comb(k, min(BOTTOM, k)),
                     "p_line": min(BOTTOM, k) / k})
    print(f"\n## 2. Line level\n\nFailed live attempts with a later solving attempt: {len(rows) + insert_only} "
          f"({insert_only} where the fix only inserted lines, left out).\n")
    if not rows:
        print("No attempts to compare.")
        return
    print("| run | task | attempt | scored lines | changed lines | changed among 5 least confident | "
          "chance of at least one |\n|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['run']} | {r['task']} | {r['attempt']} | {r['lines']} | {r['changed']} | "
              f"{r['changed_in_bottom']} | {r['p_hit']:.2f} |")
    lines = sum(r["changed"] for r in rows)
    print(f"\nAttempts with a changed line among the {BOTTOM} least confident: {sum(r['hit'] for r in rows)} of "
          f"{len(rows)}, expected by chance {sum(r['p_hit'] for r in rows):.1f}.")
    print(f"Changed lines among the {BOTTOM} least confident: {sum(r['changed_in_bottom'] for r in rows)} of {lines}, "
          f"expected by chance {sum(r['changed'] * r['p_line'] for r in rows):.1f}.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", default=RESULTS)
    args = ap.parse_args()
    all_runs = runs(args.results)
    if not all_runs:
        raise SystemExit(f"no rounds-study results in {args.results}")
    attempts, problems = collect(all_runs)
    attempt_level(attempts)
    line_level(attempts, all_runs)
    if problems:
        print("\n## Live attempts left out\n")
        for why, items in problems.items():
            print(f"- {why}: {len(items)} ({', '.join(items)})")


if __name__ == "__main__":
    main()
