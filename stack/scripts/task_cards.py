#!/usr/bin/env python3
"""Write one markdown card per coding task (29 small burnish tasks, 12 joined tasks) and an index.

A card holds the prompt the model gets, the test and fixture files with the exact expected values, and how to run
them. Each reference solution is run through its tests first; the card quotes that run's last line as the pass line.
It then links task names in docs/*.md to the cards (in a table row the first mention per row, in prose the first per
section; code, existing links and file paths are left alone) and lists on each card the sections that mention it.
Usage: python3 stack/scripts/task_cards.py [--burnish ~/burnish/eval/coding] [--out docs/tasks]"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RUN = {"python": (["python3", "-s", "-E", "test.py"], "_runner.py"),
       "bash": (["bash", "test.sh"], "assert.sh"),
       "kotlin": (["bash", "test.sh"], "TestKit.kt")}
FENCE = {".py": "python", ".sh": "bash", ".kt": "kotlin"}


def system_prompt(burnish):
    # the writer's system message, read from the harness so the cards follow it
    ns = {}
    src = (burnish / "run_coding_eval.py").read_text()
    start = src.index("SYSTEM = (")
    exec(src[start:src.index(")\n", start) + 2], ns)
    return ns["SYSTEM"]


def run_ref(burnish, tdir, task):
    cmd, helper = RUN[task["lang"]]
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copy(burnish / "lib" / helper, work / helper)
        for f in tdir.iterdir():
            if f.name.lower().startswith(("test", "fixture")):
                shutil.copy(f, work / f.name)
        shutil.copy(next(tdir.glob("ref.*")), work / task["file"])
        proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=600)
    return proc.returncode, (proc.stdout + proc.stderr).strip().splitlines()[-1]


def block(text, lang=""):
    ticks = "````" if "```" in text else "```"
    return f"{ticks}{lang}\n{text.rstrip()}\n{ticks}\n"


def anchor(heading, seen):
    a = re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
    n = seen.get(a, 0)
    seen[a] = n + 1
    return f"{a}-{n}" if n else a


def link_docs(docs, cards):
    """Link task names in docs/*.md to their cards; return task -> [(doc, section, anchor)] of the mentions."""
    word = re.compile(r"(?<![\w/.`\-\[])(" + "|".join(sorted(cards, key=len, reverse=True)) + r")(?![\w/`\-]|\.\w)")
    skip = re.compile(r"`[^`]*`|\[[^\]]*\]\([^)]*\)|<[^>]*>")
    mentions = {t: [] for t in cards}
    for doc in sorted(docs.glob("*.md")):
        lines, fenced, seen = doc.read_text().split("\n"), False, {}
        section, sect_anchor, linked = doc.stem, "", set()
        for i, line in enumerate(lines):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            if line.startswith("#"):
                section = line.lstrip("#").strip()
                sect_anchor, linked = anchor(section, seen), set()
                continue
            row = line.lstrip().startswith("|")
            # links from an earlier run count as mentions, so a rerun links nothing new
            done = set(re.findall(r"\[(\w+)\]\(tasks/", line))
            linked |= done

            def sub(m):
                t = m.group(1)
                if t in done or (not row and t in linked):
                    return t
                done.add(t)
                linked.add(t)
                return f"[{t}](tasks/{cards[t]})"

            parts, pos = [], 0
            for m in skip.finditer(line):
                parts += [word.sub(sub, line[pos:m.start()]), m.group(0)]
                pos = m.end()
            parts.append(word.sub(sub, line[pos:]))
            lines[i] = "".join(parts)
            for t in re.findall(r"\[(\w+)\]\(tasks/", lines[i]):
                if t in mentions and (doc.name, section, sect_anchor) not in mentions[t]:
                    mentions[t].append((doc.name, section, sect_anchor))
        doc.write_text("\n".join(lines))
    return mentions


def card(n, label, tdir, task, last, system, burnish, mentions):
    lang, fname = task["lang"], task["file"]
    cmd, helper = RUN[lang]
    tests = sorted(f for f in tdir.iterdir() if f.name.lower().startswith("test"))
    fixtures = sorted(f for f in tdir.iterdir() if f.name.lower().startswith("fixture"))
    md = [f"# {n:02d}. {tdir.name}\n",
          f"Set: {label}. Language: {lang}. The model writes one file: `{fname}`.\n",
          "## Prompt\n",
          "System message:\n", block(system),
          "User message (the task text, exactly as the model gets it; a `\\n` in the task file is a real line"
          " break here too):\n", block(task["prompt"].strip(), "markdown"),
          "## What a correct result looks like\n",
          f"- The reply is one fenced code block with the whole `{fname}`.",
          f"- Put it in a folder with the files below and run `{' '.join(cmd)}`.",
          f"- Pass: the last line is `{last}` and the exit code is 0 (the reference solution prints exactly that).",
          "- Fail: any `FAIL <name>` line, a lower count, or a compile error. The FAIL line names the check and"
          " shows expected vs actual.",
          "- The tests below hold the exact expected values: a few `check`/`assert`/`eq` lines are enough to"
          " spot-check a reply by hand.\n",
          "## How to check\n",
          block("\n".join(["mkdir check && cd check",
                           f"# save the model's code as {fname}",
                           f"# save from this card: {', '.join(f.name for f in tests + fixtures + [Path(helper)])}",
                           " ".join(cmd)]), "bash")]
    if mentions:
        md += ["## Results that mention this task\n"] + [
            f"- [{doc} › {section}](../{doc}#{a})" if a else f"- [{doc}](../{doc})" for doc, section, a in mentions]
        md.append("")
    for f in tests:
        md += [f"## Test file `{f.name}`\n", block(f.read_text(), FENCE.get(f.suffix, ""))]
    for f in fixtures:
        md += [f"## Fixture `{f.name}`\n", block(f.read_text())]
    md += [f"## Helper `{helper}`\n", block((burnish / "lib" / helper).read_text(), FENCE[Path(helper).suffix])]
    return "\n".join(md)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--burnish", default=os.path.expanduser("~/burnish/eval/coding"), help="burnish's eval/coding dir")
    p.add_argument("--out", default=str(REPO / "docs" / "tasks"))
    args = p.parse_args()
    burnish, out = Path(args.burnish), Path(args.out)
    sets = [("small", burnish / "tasks", "29 small tasks"),
            ("joined", REPO / "stack/eval/tasks-joined", "12 joined tasks"),
            ("joined", REPO / "stack/eval/tasks-joined2", "12 joined tasks")]
    system = system_prompt(burnish)
    out.mkdir(parents=True, exist_ok=True)
    index = ["# Coding tasks\n",
             "One card per task: the prompt, the tests with the expected values, and how to run them. Written by"
             " `python3 stack/scripts/task_cards.py`. Which tasks fail most: [hosted-compare.md](../hosted-compare.md"
             "#per-task); why the joined tasks fail: [joined-failures.md](../joined-failures.md). Each card lists the doc"
             " sections that mention its task.\n",
             "| # | task | set | language | tests (reference run) | doc sections that mention it |",
             "|---|---|---|---|---|---|"]
    bad = 0
    found = []
    for kind, root, label in sets:
        for tdir in sorted(t.parent for t in root.glob("*/task.toml")):
            n = len(found) + 1
            task = tomllib.loads((tdir / "task.toml").read_text())
            rc, last = run_ref(burnish, tdir, task)
            if rc != 0:
                bad += 1
                print(f"reference fails: {tdir.name}: {last}", file=sys.stderr)
            found.append((n, f"{n:02d}-{kind}-{tdir.name}.md", label, tdir, task, last))
            print(f"{n:02d} {tdir.name}: {last}")
    mentions = link_docs(out.parent, {tdir.name: name for _, name, _, tdir, _, _ in found})
    for n, name, label, tdir, task, last in found:
        (out / name).write_text(card(n, label, tdir, task, last, system, burnish, mentions[tdir.name]))
        index.append(f"| {n} | [{tdir.name}]({name}) | {label} | {task['lang']} | {last.split()[0]} |"
                     f" {len(mentions[tdir.name])} |")
    (out / "index.md").write_text("\n".join(index) + "\n")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
