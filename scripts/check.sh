#!/usr/bin/env bash
# Cheap checks for this repo: Python syntax, bash syntax, and the table scripts that recount the docs' numbers.
# Prints only failures; exit 1 if any.
set -euo pipefail
cd "$(dirname "$0")/.."
command -v python3 >/dev/null || { echo "python3 not found" >&2; exit 1; }
fail=0

mapfile -t py < <(git ls-files '*.py' | grep -v '^llm/')
if ! out=$(python3 - "${py[@]}" 2>&1 <<'EOF'
import sys
bad = 0
for path in sys.argv[1:]:
    try:
        with open(path) as f:
            compile(f.read(), path, "exec")
    except SyntaxError as e:
        print(f"{path}:{e.lineno}: {e.msg}")
        bad = 1
sys.exit(bad)
EOF
); then echo "$out"; fail=1; fi

while IFS= read -r sh; do
    bash -n "$sh" 2>&1 || fail=1
done < <(git ls-files '*.sh' | grep -v '^llm/')

for t in results/*/table.py results/no-progress/replay.py; do
    if ! out=$(PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 "$t" 2>&1 >/dev/null); then
        echo "FAIL $t"; echo "$out" | tail -5; fail=1
    fi
done

exit $fail
