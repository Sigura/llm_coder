#!/usr/bin/env python3
"""Table for docs/hosted-compare.md: hosted API models against the local runs, all scored with the same tests.
Recounts from the result files. Usage: python3 results/hosted-compare/table.py [--tasks]
--tasks: unsolved runs per task instead (29 tasks from these files, 12 joined tasks from
results/joined-failures/failures.csv)."""
import csv
import glob
import json
import os
import sys
from collections import defaultdict
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = ("1", "2", "3")
# row name -> result file glob with {s} for the seed
ROWS = {
    "GigaChat-4-37B-A4B (API)": "2*-GigaChat-4-37B-A4B-api-s{s}.json",
    "GigaChat-4-708B-A41B (API)": "2*-GigaChat-4-708B-A41B-api-s{s}.json",
    "deepseek-v4-flash (API)": "2*-deepseek-v4-flash-api-s{s}.json",
    "DeepSeek V4.1 Flash 1017 fp8 (local KT)": "baselines/2*-deepseek-v4.1-flash-kt-solo-a3-s{s}-rescored.json",
    "Qwen3.8-27B (local llama.cpp)": "baselines/2*-qwen3.8-27b-rec-s{s}-rescored-rescored.json",
    "Qwen4-35B-A3B UD-Q6_K (local llama.cpp)": "baselines/2*-qwen4-35b-a3b-q6k-rec-s{s}-rescored.json",
}


def stats(path):
    """pass@1, pass@2, tests@2 and seconds over the first 2 attempts (the local DeepSeek runs have 3)."""
    with open(path) as f:
        d = json.load(f)
    s = d["summary"]["all"]
    first2 = [a for r in d["results"] for a in r["attempts"][:2]]
    return {"tasks": s["tasks"], "pass@1": s["pass@1"], "pass@2": s["pass@2"], "tests@2": s["tests@2"],
            "seconds": sum(a["seconds"] for a in first2), "attempts": len(first2),
            "capped": sum(a["capped"] for a in first2),
            "ktokens": sum(a.get("completion_tokens") or 0 for a in first2) / 1000}


def cell(vals, fmt):
    return f"{fmt.format(mean(vals))} ({' / '.join(fmt.format(v) for v in vals)})"


SHORT = {"GigaChat-4-37B-A4B (API)": "Giga 37B", "GigaChat-4-708B-A41B (API)": "Giga 708B",
         "deepseek-v4-flash (API)": "DS API", "DeepSeek V4.1 Flash 1017 fp8 (local KT)": "DS KT",
         "Qwen3.8-27B (local llama.cpp)": "Qwen3.8", "Qwen4-35B-A3B UD-Q6_K (local llama.cpp)": "Qwen4"}
JOINED = {"DeepSeek alone": "DS alone", "DS + Qwen3.8 review": "+ Qwen3.8 review",
          "DS + Qwen3.8 review + compile gate": "+ review + gate", "DS + DeepSeek review": "+ DS review",
          "DS>DS pair": "DS pair"}


def task_table(fails, cols, of):
    """fails: task -> column -> unsolved runs. Hardest task first; a task links to its card in docs/tasks/."""
    cards = {os.path.basename(c)[3:-3].split("-", 1)[1]: os.path.basename(c)
             for c in glob.glob(os.path.join(HERE, "../../docs/tasks/[0-9]*.md"))}
    print("| task | " + " | ".join(cols.values()) + f" | of {of} |")
    print("|---|" + "---|" * (len(cols) + 1))
    for task, d in sorted(fails.items(), key=lambda kv: (-sum(kv[1].values()), kv[0])):
        name = f"[{task}](tasks/{cards[task]})" if task in cards else task
        print(f"| {name} | " + " | ".join(str(d.get(c, 0)) for c in cols) + f" | {sum(d.values())} |")
    print(f"| all tasks | " + " | ".join(str(sum(d.get(c, 0) for d in fails.values())) for c in cols) + " | |")


def tasks():
    fails = defaultdict(lambda: defaultdict(int))
    for name, pattern in ROWS.items():
        for seed in SEEDS:
            with open(sorted(glob.glob(os.path.join(HERE, pattern.format(s=seed))))[-1]) as f:
                for r in json.load(f)["results"]:
                    fails[r["id"]][name] += not any(a["passed"] for a in r["attempts"][:2])
    task_table(fails, SHORT, len(ROWS) * len(SEEDS))
    print()
    jfails = defaultdict(lambda: defaultdict(int))
    for task in glob.glob(os.path.join(HERE, "../../stack/eval/tasks-joined*/*/task.toml")):
        jfails[os.path.basename(os.path.dirname(task))]
    with open(os.path.join(HERE, "../joined-failures/failures.csv")) as f:
        for row in csv.DictReader(f):
            if row["solved_after_rescore"] == "no":
                jfails[row["task"]][row["setup"]] += 1
    task_table(jfails, JOINED, len(JOINED) * 2)


def main():
    rows = {}
    for name, pattern in ROWS.items():
        rows[name] = []
        for seed in SEEDS:
            found = sorted(glob.glob(os.path.join(HERE, pattern.format(s=seed))))
            if found:
                rows[name].append(stats(found[-1]))
    print("| model | seeds | pass@1 of 29 | pass@2 of 29 | tests@2 of 29 | seconds, 2 attempts |")
    print("|---|---|---|---|---|---|")
    for name, runs in rows.items():
        if not runs:
            print(f"| {name} | none | not run | not run | not run | not run |")
            continue
        assert all(r["tasks"] == 29 for r in runs), name
        print(f"| {name} | {len(runs)} | {cell([r['pass@1'] for r in runs], '{:.1f}')} | "
              f"{cell([r['pass@2'] for r in runs], '{:.1f}')} | {cell([r['tests@2'] for r in runs], '{:.2f}')} | "
              f"{cell([r['seconds'] for r in runs], '{:.0f}')} |")
    print()
    print("| model | attempts made, first 2 | attempts capped at max_tokens | completion tokens, thousands |")
    print("|---|---|---|---|")
    for name, runs in rows.items():
        if runs:
            print(f"| {name} | {cell([r['attempts'] for r in runs], '{:.1f}')} | "
                  f"{cell([r['capped'] for r in runs], '{:.1f}')} | {cell([r['ktokens'] for r in runs], '{:.0f}')} |")


if __name__ == "__main__":
    tasks() if "--tasks" in sys.argv[1:] else main()
