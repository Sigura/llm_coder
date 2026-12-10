# one test program per step, compiled in parallel; a compile error fails only that step's tests
export ASAN_OPTIONS=exitcode=99:detect_leaks=0 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1:exitcode=98
for s in 1 2 3; do
    g++ -std=c++20 -O0 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all \
        test_s$s.cpp -o t$s > build$s.log 2>&1 &
done
wait
passed=0 total=0 prev=""
for s in 1 2 3; do
    if [[ -x t$s ]]; then
        out=$(./t$s)
        grep -v -E '^[0-9]+/[0-9]+ passed$' <<<"$out"
        read -r p t < <(grep -E '^[0-9]+/[0-9]+ passed$' <<<"$out" | tail -1 | tr '/' ' ' | cut -d' ' -f1,2)
    else
        p=0 t=$(grep -c '^    TEST(' test_s$s.cpp)
        log=$(head -c 2500 build$s.log)
        if [[ $log == "$prev" ]]; then echo "step $s: compile error (same compiler output as above)"
        else echo "step $s: compile error"; echo "$log"; fi
        prev=$log
    fi
    passed=$((passed + ${p:-0})) total=$((total + t))
done
echo "$passed/$total passed"
[[ $passed -eq $total ]]
