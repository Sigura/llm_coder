#!/usr/bin/env python3
"""Stored-results analyses for docs/config-study.md (no model calls).

config_study.py runs          every stored run with its setup key, writer, engine, task set and score
config_study.py discrim       per-task solve rate per writer and overall, tasks no DeepSeek setup misses, canary subset
config_study.py escalate      Qwen3.8 + compile gate first, DS + Qwen3.8 review only for the tasks Qwen fails
config_study.py vs-solo REF   every setup's paired net gain over the setup REF (e.g. ds-kt|solo|off), 29 tasks
"""
import glob
import itertools
import json
import os
import re
import sys
from statistics import mean, pstdev

import pair_matrix as pm

JOINED = {"tasks-joined", "tasks-joined2"}
KT_SINCE = "20261122"  # KTransformers FP8 replaced llama.cpp UD-Q2_K_XL as the DeepSeek server on :8080 (PR #5)
WRITER = {"deepseek-v4.1-flash": "ds", "qwen3.8-27b": "q8", "qwen3.6-35b-a3b-mtp": "q6"}
PAIR_DIRS = ["pair-eval", "pair-eval-joined", "pair-eval-joined2", "ff-study", "config-study"]
# joined runs rescored after the Dec 9 test fixes (rescore_joined.py, docs/joined-failures.md)
JOINED_RESCORED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "results", "joined-failures",
                               "rescored")


def load(path):
    rescored = os.path.join(JOINED_RESCORED, os.path.basename(path)[:-len(".json")] + "-rescored.json")
    if os.path.exists(rescored):
        with open(rescored) as f:
            return json.load(f)
    return pm.load(path)


def ds_engine(stamp):
    return "ds-kt" if stamp >= KT_SINCE else "ds-l"


def burnish_runs():
    for path in sorted(glob.glob(os.path.join(pm.BURNISH, "*.json"))):
        if path.endswith("-rescored.json"):
            continue
        base = os.path.basename(path)
        d = load(path)
        a = d["args"]
        writer = WRITER.get(a.get("model"))
        if not writer or a.get("ref") or a.get("rescore"):
            continue
        stamp = base[:8]
        if writer == "ds":
            writer = ds_engine(stamp)
        task_set = os.path.basename(a.get("task_dir") or "tasks")
        if task_set == "tasks" and len(d["results"]) != 29:
            continue
        rv = WRITER.get(a.get("review_model")) if a.get("review_url") else None
        if rv == "ds":
            rv = ds_engine(stamp)
        practice = "rplacebo" if a.get("review_placebo") else f"r{rv}" if rv else "solo"
        ff = a.get("feedback") or "off"
        rules = a.get("system_extra") and re.sub(r"^writer-|\.txt$", "", os.path.basename(a["system_extra"]))
        default_t = {"ds-kt": 1.0, "ds-l": 1.0}.get(writer, 0.7)
        # --attempts 3 is not in the key: attempts 1-2 follow the 2-attempt protocol, so pass@2 stays comparable
        ff += "".join(f"+{k}" for k, on in (
            (rules, rules), ("onfail", a.get("review_when") == "ff-fail"), ("br", a.get("feedback_before_review")),
            ("v1", a.get("review_when") == "test-fail"), ("replay", a.get("replay_first")),
            (f"pad{a.get('context_pad')}", a.get("context_pad")), ("thinkretry", a.get("think_retry")),
            (f"t{a.get('temperature')}", a.get("temperature") not in (None, default_t))) if on)
        m = re.search(r"-s(\d+)(?:-part)?$", base[:-5])
        yield {"file": base, "writer": writer, "setup": f"{writer}|{practice}|{ff}", "seed": m[1] if m else "?",
               "set": "joined" if task_set in JOINED else "29", "results": d["results"]}


def pair_runs():
    for sub in PAIR_DIRS:
        for path in sorted(glob.glob(os.path.join(pm.LLM_ROOT, "results", sub, "*-pair-*.json"))):
            if path.endswith("-rescored.json"):
                continue
            base = os.path.basename(path)
            label = re.sub(r"^\d{8}-\d{6}-", "", base[:-5])
            label = pm.LABEL_ALIAS.get(label[:-3], label[:-3]) + label[-3:]
            m = pm.LABEL.match(label)
            if not m:
                continue
            tag = m["tag"] or ""
            joined = sub != "pair-eval" and ("joined" in tag or sub.startswith("pair-eval-joined"))
            d = load(path)
            a = d["args"]
            practice = f"nav-{pm.MODELS[m['nav']][0]}" + "".join(
                f"-{k}" for k, on in (("tdd", a.get("tests_first")), ("keep", a.get("keep_unrevised")),
                                      ("testsrun", a.get("nav_tests_keep") == "run")) if on)
            rules = a.get("driver_system_extra") and re.sub(r"^writer-|\.txt$", "",
                                                            os.path.basename(a["driver_system_extra"]))
            ff = (a.get("feedback") or "off") + (f"+{rules}" if rules else "")
            writer = pm.MODELS[m["drv"]][0]
            writer = {"ds": "ds-kt", "dsl": "ds-l"}.get(writer, writer)
            yield {"file": base, "writer": writer, "setup": f"{writer}|{practice}|{ff}",
                   "seed": m["seed"], "set": "joined" if joined else "29", "results": d["results"]}


def all_runs():
    runs = list(burnish_runs()) + list(pair_runs())
    # a joined seed is two files (joined + joined2); pool them into one 12-task run
    out, pooled = [], {}
    for r in runs:
        if r["set"] == "29":
            if len(r["results"]) == 29:
                out.append(r)
            continue
        p = pooled.setdefault((r["setup"], r["seed"]), {**r, "results": [], "file": []})
        p["results"] += r["results"]
        p["file"].append(r["file"])
    out += [p for p in pooled.values() if len(p["results"]) == 12]
    return out


def by_setup(runs, task_set):
    out = {}
    for r in runs:
        if r["set"] == task_set:
            out.setdefault(r["setup"], []).append(r)
    return out


def cell(key):
    return key.replace("|", " / ")


def secs(r):
    return sum(a["seconds"] for a in r["attempts"])


def cmd_runs(runs):
    print("| setup | set | seed | pass@1 | pass@2 | quality | min | file |\n|---|---|---|---|---|---|---|---|")
    for r in sorted(runs, key=lambda r: (r["set"], r["setup"], r["seed"])):
        st = pm.stats(r["results"])
        q = mean(max(pm.test_fraction(a) for a in x["attempts"][:2]) for x in r["results"])
        files = r["file"] if isinstance(r["file"], str) else " + ".join(r["file"])
        print(f"| {cell(r['setup'])} | {r['set']} | {r['seed']} | {st['pass@1']} | {st['pass@2']} | {q:.3f} | "
              f"{st['seconds'] / 60:.0f} | {files} |")


def cmd_discrim(runs):
    for task_set in ("29", "joined"):
        setups = {k: v for k, v in by_setup(runs, task_set).items() if len(v) >= 2}
        rates = {k: pm.solve_rates(v) for k, v in setups.items()}
        tasks = sorted({t for rr in rates.values() for t in rr})
        writers = sorted({k.split("|")[0] for k in setups})
        print(f"\n## {task_set} tasks: {len(setups)} setups with >= 2 seeds, {sum(len(v) for v in setups.values())} runs\n")
        print("Solve rate (pass@2) per writer = mean over that writer's setups; spread = std of the per-setup rates "
              "across all setups; DS-all = solved in every seed of every DeepSeek-written setup.\n")
        head = ["task", *writers, "all", "DS setups min-max", "spread", "DS-all"]
        print("| " + " | ".join(head) + " |\n|" + "---|" * len(head))
        rows = []
        for t in tasks:
            per_w = {w: mean(rates[k][t] for k in rates if k.startswith(w + "|") and t in rates[k]) for w in writers
                     if any(k.startswith(w + "|") and t in rates[k] for k in rates)}
            ds = [rates[k][t] for k in rates if k.startswith("ds") and t in rates[k]]
            allr = mean(rates[k][t] for k in rates if t in rates[k])
            spread = pstdev([rates[k][t] for k in rates if t in rates[k]])
            ds_all = bool(ds) and min(ds) == 1.0
            rows.append((t, per_w, allr, ds, spread, ds_all))
            print(f"| {t} | " + " | ".join(f"{per_w[w]:.2f}" if w in per_w else "—" for w in writers) +
                  f" | {allr:.2f} | {f'{min(ds):.2f}-{max(ds):.2f}' if ds else '—'} | {spread:.2f} | {'yes' if ds_all else ''} |")
        sat = [r[0] for r in rows if r[5]]
        print(f"\nSolved in every seed of every DeepSeek setup ({len(sat)}): {', '.join(sat) or 'none'}")
        # canary: tasks that separate the top (DeepSeek) setups; ties broken by the spread over all setups
        ds_spread = {r[0]: (pstdev(r[3]) if len(r[3]) > 1 else 0.0, r[4]) for r in rows}
        canary = sorted((r[0] for r in rows if not r[5]), key=lambda t: ds_spread[t], reverse=True)
        print("Canary candidates (spread over DeepSeek setups, then over all): " +
              ", ".join(f"{t} ({ds_spread[t][0]:.2f}/{ds_spread[t][1]:.2f})" for t in canary[:12]))
        for n in (6, 8, 10):
            pick = canary[:n]
            full = {k: mean(r.values()) for k, r in rates.items()}
            part = {k: mean(r[t] for t in pick if t in r) for k, r in rates.items()}
            ds_keys = [k for k in rates if k.startswith("ds")]
            print(f"canary top {n}: Spearman vs all tasks over all setups {spearman(full, part):.2f}, "
                  f"over the {len(ds_keys)} DeepSeek setups {spearman(*({k: d[k] for k in ds_keys} for d in (full, part))):.2f}")


def spearman(a, b):
    keys = sorted(a)
    ra, rb = (ranks([d[k] for k in keys]) for d in (a, b))
    ma, mb = mean(ra), mean(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    var = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return cov / var if var else float("nan")


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def cmd_escalate(runs):
    """Every pairing of a stored Qwen3.8 + gate seed with a stored DS + Qwen3.8 review seed: a task Qwen solves costs
    its Qwen time; a task it fails costs its Qwen time plus the DS + review run's time and gets the latter's outcome."""
    s29 = by_setup(runs, "29")
    q = s29["q8|solo|compile"]
    targets = {name: s29[key] for name, key in (("DS + Qwen3.8 review, no FF", "ds-kt|rq8|off"),
                                               ("DS + Qwen3.8 review, compile gate", "ds-kt|rq8|compile"))}
    print("| escalation to | pairs | pass@2 | quality | min per run | min per solved | escalated tasks | "
          "default alone: pass@2 / quality / min per run / min per solved |\n|---|---|---|---|---|---|---|---|")
    for name, ds in targets.items():
        sims = []
        for qr, dr in itertools.product(q, ds):
            qi = {r["id"]: r for r in qr["results"]}
            di = {r["id"]: r for r in dr["results"]}
            solved = minutes = qual = esc = 0
            for t, r in qi.items():
                minutes += secs(r) / 60
                if pm.solved(r, 2):
                    solved += 1
                    qual += 1.0
                    continue
                esc += 1
                minutes += secs(di[t]) / 60
                solved += pm.solved(di[t], 2)
                qual += max(max(pm.test_fraction(a) for a in di[t]["attempts"][:2]),
                            max(pm.test_fraction(a) for a in r["attempts"][:2]))
            sims.append((solved, qual / 29, minutes, esc))
        base = [(pm.stats(d["results"])["pass@2"], mean(max(pm.test_fraction(a) for a in x["attempts"][:2])
                                                          for x in d["results"]),
                 sum(secs(x) for x in d["results"]) / 60) for d in ds]
        s, ql, mn, e = (mean(x[i] for x in sims) for i in range(4))
        bs, bq, bm = (mean(x[i] for x in base) for i in range(3))
        print(f"| {name} | {len(sims)} | {s:.1f} ({min(x[0] for x in sims)}-{max(x[0] for x in sims)}) | {ql:.3f} | "
              f"{mn:.0f} | {mn / s:.1f} | {e:.1f} | {bs:.1f} / {bq:.3f} / {bm:.0f} / {bm / bs:.1f} |")


def cmd_vs_solo(runs, ref_key):
    s29 = by_setup(runs, "29")
    if ref_key not in s29:
        sys.exit(f"no 29-task runs for {ref_key}; have: {', '.join(sorted(s29))}")
    ref = pm.solve_rates(s29[ref_key])
    ref_q = pm.task_quality(s29[ref_key])
    print(f"reference {ref_key}: {len(s29[ref_key])} seeds, pass@2 "
          f"{mean(pm.stats(r['results'])['pass@2'] for r in s29[ref_key]):.1f}\n")
    print("| setup | seeds | pass@2 | quality | tasks + / − | net [95% CI] | quality net, tasks [95% CI] |\n|---|---|---|---|---|---|---|")
    rows = []
    for key, rs in s29.items():
        if key == ref_key:
            continue
        rate, tq = pm.solve_rates(rs), pm.task_quality(rs)
        diff = [rate[t] - ref.get(t, 0) for t in rate]
        rows.append((mean(tq.values()), f"| {cell(key)} | {len(rs)} | {mean(pm.stats(r['results'])['pass@2'] for r in rs):.1f} | "
                     f"{mean(tq.values()):.3f} | +{sum(d for d in diff if d > 0):.1f} / −{-sum(d for d in diff if d < 0):.1f} | "
                     f"{pm.ci_cell(pm.paired_ci(rate, ref))} | {pm.ci_cell(pm.paired_ci(tq, ref_q))} |"))
    for _, row in sorted(rows, reverse=True):
        print(row)


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("runs", "discrim", "escalate", "vs-solo"):
        sys.exit(__doc__)
    runs = all_runs()
    cmd = sys.argv[1]
    if cmd == "runs":
        cmd_runs(runs)
    elif cmd == "discrim":
        cmd_discrim(runs)
    elif cmd == "escalate":
        cmd_escalate(runs)
    else:
        cmd_vs_solo(runs, sys.argv[2] if len(sys.argv) > 2 else "ds-l|solo|off")


if __name__ == "__main__":
    main()
