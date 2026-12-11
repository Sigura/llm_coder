"""Token logprobs of a stored reply under DeepSeek, for replies stored without them (pointer study A3,
docs/rounds-study.md).

The writer's context is rebuilt as the harness builds it under --replay-attempts (system, task, then per earlier
attempt its final reply and "The tests failed" with its re-tested output), rendered with the model's own encoding
(encoding/encoding.py of the model repo, chat mode as under --no-think), the reply appended as the assistant turn,
and the whole text sent once to SGLang's /generate with max_new_tokens 0 and input logprobs. The tokens that fall in
the reply are kept, in the [[text, logprob], ...] form of the harness' logprobs side file.

  score_logprobs.py check RESULT_JSON ATTEMPT        score the stored live replies of ATTEMPT (1-based) that have
                                                      logprobs, and compare with the stored ones
  score_logprobs.py score RESULT_JSON ATTEMPT OUT    score ATTEMPT of every task-run not passed by then; OUT jsonl
"""
import importlib.util
import json
import re
import sys
import urllib.request
from pathlib import Path
from statistics import mean

REPO = Path(__file__).resolve().parents[2]
URL = "http://172.17.0.1:8080"
SYSTEM = ("You are an expert software engineer. Reply with the complete contents of the requested file in a single "
          "fenced code block. Do not omit any part of the file.")
FEEDBACK_CHARS = 3000


def llm_root() -> Path:
    line = next(x for x in (REPO / "stack/config/global.env").read_text().splitlines() if x.startswith("LLM_ROOT="))
    root = Path(line.split("=", 1)[1].strip("'\""))
    return root if root.is_absolute() else REPO / root


def encoding():
    model = next((llm_root() / "models/deepseek-v4.1-flash-1017-fp8").glob("*/encoding/encoding.py"))
    spec = importlib.util.spec_from_file_location("ds_encoding", model)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def task_prompt(task_dir: Path, task_id: str) -> tuple[str, str]:
    import tomllib
    t = tomllib.loads((task_dir / task_id / "task.toml").read_text())
    return f"{t['prompt'].strip()}\n\nWrite the file `{t['file']}`.", t["file"]


def context(result: dict, run: dict, upto: int) -> list[dict]:
    """Messages the writer saw before attempt `upto` (1-based), as under --replay-attempts."""
    prompt, file = task_prompt(Path(result["args"]["task_dir"]), run["id"])
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]
    for a in run["attempts"][:upto - 1]:
        msgs += [{"role": "assistant", "content": a["reply"]},
                 {"role": "user", "content": f"The tests failed:\n```\n{a['output'][-FEEDBACK_CHARS:]}\n```\n"
                                             f"Reply with the corrected complete `{file}`."}]
    return msgs


def align(full: str, texts: list[str]) -> list[tuple[int, int]]:
    """Character span in full of each token. The server may put its own BOS in front of the text's. Byte-level
    tokens that split a UTF-8 character (an em dash in 3 tokens) come back as U+FFFD: such a run of tokens is matched
    to the non-ASCII text up to the next whole token, and its first token gets the whole span."""
    for skip in range(3):
        spans, p, i = [(0, 0)] * skip, 0, skip
        while i < len(texts):
            if "\ufffd" not in texts[i]:
                if not full.startswith(texts[i], p):
                    break
                spans.append((p, p + len(texts[i])))
                p += len(texts[i])
                i += 1
                continue
            j = i
            while j < len(texts) and "\ufffd" in texts[j]:
                j += 1
            pat = "".join("[^\\x00-\\x7f]+?" if part[0] == "\ufffd" else re.escape(part)
                          for part in re.split("(\ufffd+)", "".join(texts[i:j])) if part)
            nxt = texts[j] if j < len(texts) else ""
            m = re.compile(pat + (f"(?={re.escape(nxt)})" if nxt else "$")).match(full, p)
            if not m:
                break
            spans += [(p, m.end())] + [(m.end(), m.end())] * (j - i - 1)
            p, i = m.end(), j
        else:
            if p == len(full):
                return spans
    raise SystemExit("token text does not line up with the rendered text")


def score(enc, msgs: list[dict], reply: str, key: str) -> list[list]:
    full = enc.encode_messages(msgs + [{"role": "assistant", "content": reply}], thinking_mode="chat")
    start = full.rfind(reply)
    if start < 0:
        raise SystemExit("reply not found in the rendered text")
    body = {"text": full, "sampling_params": {"max_new_tokens": 0, "temperature": 0},
            "return_logprob": True, "logprob_start_len": 0, "return_text_in_logprobs": True}
    req = urllib.request.Request(f"{URL}/generate", json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=3600) as resp:
        meta = json.load(resp)["meta_info"]
    toks = meta["input_token_logprobs"]
    spans = align(full, [t for _, _, t in toks])
    out = []
    for (lp, _, _), (a, b) in zip(toks, spans):
        if start <= a < start + len(reply) and lp is not None:
            out.append([full[a:b], lp])
    if "".join(t for t, _ in out) != reply[:sum(len(t) for t, _ in out)] or not out:
        raise SystemExit("token text does not line up with the reply")
    return out


def least_confident(reply: str, tokens: list[list], n: int = 5) -> list[int]:
    """0-based line numbers (within the last fenced block) of the n lines with the lowest mean token logprob, as in
    logprob_study.py."""
    sys.path.insert(0, str(Path(__file__).parent))
    from logprob_study import code_lines
    cl, why = code_lines(reply, tokens)
    if cl is None:
        raise SystemExit(why)
    return sorted(cl["lines"], key=lambda k: mean(cl["lines"][k]))[:n]


def main():
    mode, path, attempt = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])
    result = json.loads(path.read_text())
    key = (llm_root() / "secrets/deepseek-v4.1-flash-1017.key").read_text().strip()
    enc = encoding()
    if mode == "check":
        side = path.with_name(path.stem + "-logprobs.jsonl")
        stored = {(e["task"], e["call"]): e["logprobs"] for e in map(json.loads, side.read_text().splitlines())
                  if e["attempt"] == attempt and e["logprobs"]}
        for run in result["results"]:
            lp = stored.get((run["id"], "write"))
            if len(run["attempts"]) < attempt or lp is None or "review" in run["attempts"][attempt - 1]:
                continue
            a = run["attempts"][attempt - 1]
            if a.get("keep_best") or any(x.get("keep_best") for x in run["attempts"][:attempt - 1]):
                continue
            got = score(enc, context(result, run, attempt), a["reply"], key)
            n = min(len(got), len(lp))
            same = sum(g[0] == s[0] for g, s in zip(got, lp))
            diff = [abs(g[1] - s[1]) for g, s in zip(got, lp) if g[0] == s[0]]
            bottom = [least_confident(a["reply"], x) for x in (got, lp)]
            print(f"{run['id']:16} tokens scored {len(got)} stored {len(lp)}  same text {same}/{n}  "
                  f"mean |dlp| {mean(diff):.4f}  mean lp scored {mean(g[1] for g in got):.3f} "
                  f"stored {mean(s[1] for s in lp):.3f}  5 least confident lines shared "
                  f"{len(set(bottom[0]) & set(bottom[1]))}/5")
    else:
        out = Path(sys.argv[4])
        with out.open("a") as f:
            for run in result["results"]:
                if len(run["attempts"]) < attempt or any(a["passed"] for a in run["attempts"][:attempt]):
                    continue
                a = run["attempts"][attempt - 1]
                lp = score(enc, context(result, run, attempt), a["reply"], key)
                f.write(json.dumps({"task": run["id"], "attempt": attempt, "call": "scored", "logprobs": lp}) + "\n")
                print(f"{run['id']:16} {len(lp)} tokens")


if __name__ == "__main__":
    main()
