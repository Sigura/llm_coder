"""Reviewer marks (B1, docs/rounds-study.md): the writer's five least confident lines of its round-1 draft, for the
reviewer.

  reviewer_study.py marks RESULT OUT_JSON   score the round-1 reply of every task-run in the context the writer had
                                            (score_logprobs.py) and write {task id: sentence for the reviewer}

Lines are ranked by mean token logprob over the last code block; blank lines and lines holding only a comment are left
out. The scores go next to OUT_JSON as <OUT_JSON stem>-logprobs.jsonl, the marked line numbers as
<OUT_JSON stem>-lines.json.
"""
import json
import sys
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).parent))
from logprob_study import FENCE, code_lines  # noqa: E402
from score_logprobs import context, encoding, llm_root, score  # noqa: E402

BOTTOM = 5
COMMENT = ("#", "//", "/*", "* ", "*/")


def marked(reply: str, tokens: list[list]) -> tuple[list[int], list[str]]:
    cl, why = code_lines(reply, tokens)
    if cl is None:
        raise SystemExit(why)
    blocks = FENCE.findall(reply)
    if blocks[-1].splitlines() != cl["src"][:len(blocks[-1].splitlines())]:
        raise SystemExit("scored lines do not match the code the reviewer sees")
    lines = {n: lps for n, lps in cl["lines"].items() if not cl["src"][n].strip().startswith(COMMENT)}
    worst = sorted(sorted(lines, key=lambda n: mean(lines[n]))[:BOTTOM])
    return [n + 1 for n in worst], [cl["src"][n].strip() for n in worst]


def marks(result_path: Path, out: Path):
    result = json.loads(result_path.read_text())
    key = (llm_root() / "secrets/deepseek-v4.1-flash-1017.key").read_text().strip()
    enc = encoding()
    side = out.with_name(out.stem + "-logprobs.jsonl")
    sentences, numbers = {}, {}
    with side.open("w") as f:
        for run in result["results"]:
            reply = run["attempts"][0]["reply"]
            if not FENCE.search(reply):
                print(f"{run['id']:16} no code block, no marks")
                continue
            tokens = score(enc, context(result, run, 1), reply, key)
            f.write(json.dumps({"task": run["id"], "attempt": 1, "call": "scored", "logprobs": tokens}) + "\n")
            nums, src = marked(reply, tokens)
            numbers[run["id"]] = nums
            shown = "; ".join(f"line {n}: `{s}`" for n, s in zip(nums, src))
            sentences[run["id"]] = (f"The writer was least sure about these {len(nums)} lines when writing the file. "
                                    f"Check them first, then the rest: {shown}.")
            print(f"{run['id']:16} {len(tokens)} tokens scored, lines {nums}")
    out.write_text(json.dumps(sentences, indent=1) + "\n")
    out.with_name(out.stem + "-lines.json").write_text(json.dumps(numbers, indent=1) + "\n")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "marks":
        marks(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
