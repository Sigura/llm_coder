#!/usr/bin/env python3
"""Re-run the current hidden tests on the code stored in joined-task result files (no model calls).

Reads burnish and eval_pair result JSONs (read-only), writes <out>/<name>-rescored.json and prints pass@1/pass@2 and
quality before and after. --tasks limits the re-run to some tasks; the others keep their stored outcome.
"""
import argparse
import copy
import importlib.util
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tool_versions import tool_versions


def load_runner(path: Path):
    spec = importlib.util.spec_from_file_location("run_coding_eval", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("results", nargs="+", type=Path)
    ap.add_argument("--burnish", type=Path, default=Path.home() / "burnish/eval/coding")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--tasks", help="comma-separated task ids to re-run (default: all)")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--python", default="python3", help="interpreter for the python tests (default: python3 on PATH)")
    args = ap.parse_args()
    rce = load_runner(args.burnish / "run_coding_eval.py")
    cmd, helper, compiler = rce.RUNNERS["python"]
    rce.RUNNERS["python"] = ([args.python, *cmd[1:]], helper, compiler)
    tools = tool_versions(args.python)
    print("tools:", json.dumps(tools), flush=True)
    only = set(args.tasks.split(",")) if args.tasks else None
    args.out.mkdir(parents=True, exist_ok=True)

    for src in args.results:
        data = json.loads(src.read_text())
        task_dir = Path(data["args"]["task_dir"])
        tasks = {t["id"]: t for t in rce.load_tasks(task_dir, "*", {"python", "bash", "kotlin"})}
        attempts = data["args"]["attempts"]
        before = rce.summarize(data["results"], attempts)["all"]
        new = copy.deepcopy(data)
        jobs = [(r, a) for r in new["results"] if only is None or r["id"] in only for a in r["attempts"]]

        def rerun(job):
            r, a = job
            code = rce.extract_code(a["reply"])
            if code is not None:
                a["passed"], output = rce.run_tests(tasks[r["id"]], code)
                a["output"] = output[-rce.FEEDBACK_CHARS:]

        with ThreadPoolExecutor(args.jobs) as ex:
            list(ex.map(rerun, jobs))
        after = rce.summarize(new["results"], attempts)
        new.update(summary=after, rescored_from=str(src), rescored_tasks=sorted(only) if only else "all",
                   rescore_tools=tools)
        out = args.out / f"{src.stem}-rescored.json"
        out.write_text(json.dumps(new, indent=1))
        a = after["all"]
        changed = [f"{r0['id']} {''.join('+' if x['passed'] else '-' for x in r0['attempts'])}"
                   f"->{''.join('+' if x['passed'] else '-' for x in r1['attempts'])}"
                   for r0, r1 in zip(data["results"], new["results"])
                   if [x["passed"] for x in r0["attempts"]] != [x["passed"] for x in r1["attempts"]]]
        print(f"{src.name}: pass@1 {before['pass@1']}->{a['pass@1']} pass@2 {before['pass@2']}->{a['pass@2']} "
              f"tests@2 {before['tests@2']}->{a['tests@2']}  {'; '.join(changed) or 'no change'}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
