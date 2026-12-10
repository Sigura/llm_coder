export ASAN_OPTIONS=exitcode=99:detect_leaks=0 UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1:exitcode=98
gcc -std=c17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all -O0 \
    sensor.c test.c -o t 2>&1 || { echo "0/1 passed (compile error)"; exit 1; }
./t
