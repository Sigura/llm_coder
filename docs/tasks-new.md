# tasks-new: eight small three-step tasks

A separate task set for new languages. Its numbers form their own table and are never mixed with the 29 small tasks
or the 12 joined tasks.

Each task is one small module built in three steps. Step 2 uses step 1, and step 3 uses both. Every test name starts
with its step (`s1 `, `s2 `, `s3 `), so a result shows at which step a run broke.

## The tasks

| id | language | file | step 1 | step 2 | step 3 | tests (s1/s2/s3) |
|---|---|---|---|---|---|---|
| js_router | JavaScript, Node 22 | `router.js` | parse a path pattern (`:params`, `*` tail) | match a path against patterns, with priority rules | a router with middleware and errors | 27 (7/8/12) |
| js_loader | JavaScript, Node 22 | `loader.js` | cache with size limit and expiry, fake clock | async memoize, one pending call per key | batch loader, one batch per tick | 24 (8/6/10) |
| c_uart | C17, gcc 13 | `uart.c` | ring buffer of bytes | UART driver on fake registers | line protocol with checksum and timeout | 25 (5/8/12) |
| c_sensor | C17, gcc 13 | `sensor.c` | registers over a fake I2C bus | retries and error codes | temperature reader, unit conversion, moving average | 23 (5/8/10) |
| cpp_ringlog | C++20, g++ 13 | `ringlog.hpp` | fixed-size ring buffer template | iterators, range-for | log with levels and a filter view without copies | 20 (7/6/7) |
| cpp_calc | C++20, g++ 13 | `calc.hpp` | tokenizer | parser with precedence into a tree | evaluator with variables and errors | 25 (7/9/9) |
| glsl_sdf | GLSL 330 core | `shader.frag` | circle and rounded-box distances | union, cut, smooth union | a scene with a one-pixel soft edge | 16 (6/5/5) |
| glsl_color | GLSL 330 core | `shader.frag` | sRGB to linear and back | RGB to HSV and back | gradients blended in linear space | 16 (5/6/5) |

Files: `stack/eval/tasks-new/<id>/` holds `task.toml` (the text the model sees), `ref.*` (the reference),
`alt.*` (the second solution, see below), `mutants.json` (one planted bug per step), and the test files.

## How the tests run

The harness is burnish `eval/coding/run_coding_eval.py` (branch `claude/rounds-next`). It has four new languages:

- **JavaScript**: `node test.js` with `lib/testkit.js`. A test may be async; each has a 2 s limit.
- **C**: `test.sh` builds `gcc -std=c17 -O0 -Wall -Wextra -Werror -fsanitize=address,undefined
  -fno-sanitize-recover=all`. `lib/testkit.h` runs each test in a forked child, so a crash, a 2 s hang or a
  sanitizer error fails only that test. The fake device (registers or I2C bus) is a header given in the task text
  (`fixture_*.h`) and implemented by the test file.
- **C++**: the same flags with `-std=c++20`. There is one test program per step (`test_s1.cpp` ...), built in
  parallel. This keeps the build under 5 s, and a compile error in step 3 code fails only the step 3 tests.
- **GLSL**: `lib/glslkit.py` compiles the shader (with `glslangValidator` when it is on the PATH, then always with
  the driver) and renders it at 64 x 64 with Mesa llvmpipe through EGL surfaceless (OpenGL 4.5 core), from Python
  `ctypes`; no extra packages. Tests compare chosen pixels with values computed in Python from the formulas in the
  task text, with a tolerance of 2 of 255 per channel. A uniform `uMode` selects what the shader draws.

Every helper writes one result per test when `CE_TEST_REPORT` is set (the harness flag `--test-report`), and can
run only some tests (`CE_TESTS_ONLY`). The pilot records per-test results, so a result shows the step where a run
broke.

## Quality gate (B3)

`stack/scripts/tasks_new_gate.py` checks every task:

- The prompt is a TOML literal string (`'''`), so no escape changes it; the gate compares the parsed text with the
  file text.
- The reference has fewer than 150 lines and passes all tests.
- 15 to 30 tests, each named with its step.
- One test run, build included, takes under 5 s.
- An empty solution fails. Each planted bug (one per step) fails at least one test of its own step.
- Each test name is in the task's table below, with the sentence of the task text that supports it.

Result: all eight tasks pass. Test run times: JavaScript 0.1 s, C 0.5-1.4 s, GLSL 0.3-0.5 s, C++ 2.7-5.1 s.
The C++ times were measured while DeepSeek's KT server kept the CPUs busy (load average 55-70); one cpp_calc
run took 5.1 s. The model runs share the host with that server, so the C++ limit is tight.

Two things the gate found in my own work: a C++ evaluation-order bug in the cpp_calc reference (arguments of one
call read `i` before and after `i++`), and a test-helper bug (`EXPECT_EQ_STR` read a destroyed temporary
string; ASan caught it). Both are fixed.

## Test tables

Every hidden test, with the sentence of the task text that supports it. `stack/scripts/tasks_new_gate.py` checks
that each test name is in its table.

### js_router

| test | supporting sentence |
|---|---|
| `s1 literals and params` | "A piece that starts with `:` is a parameter ... becomes `{ type: "param", name }`"; "Every other piece is a literal and becomes `{ type: "literal", value }`" |
| `s1 empty pieces ignored` | "empty pieces are ignored, so `/a//b/` has the segments `a` and `b`, and `/` has no segments" |
| `s1 tail` | "A piece that is exactly `*` is the tail ... It is not put in `segments`; instead `tail` is `true`" |
| `s1 param name rules` | "Its name ... must match `[A-Za-z_][A-Za-z0-9_]*`"; "Throw a `TypeError` when: ... a parameter name is invalid (this includes an empty name, as in `/:`)" |
| `s1 not starting with slash` | "Throw a `TypeError` when: the pattern is not a string or does not start with `/`" |
| `s1 misplaced star` | "`*` is not the last piece; a piece contains `*` together with other characters" (`/**` is one piece with `*` and another character) |
| `s1 duplicate param` | "the same parameter name appears twice" |
| `s2 exact match and params` | "A pattern without a tail matches when the path has exactly as many pieces as the pattern has segments"; "`params` maps each parameter name to its piece" |
| `s2 path pieces not decoded, case-sensitive` | "Pieces are compared as they are: no decoding, case-sensitive"; "split into pieces like a pattern (empty pieces ignored)" |
| `s2 tail params` | "A pattern with a tail matches when the path has at least as many pieces ..."; "`params["*"]` is the remaining pieces joined with `/` (the empty string when none remain)" |
| `s2 literal beats param` | "At the first position where one has a literal and the other a parameter, the literal wins" |
| `s2 first differing position decides` | "compare the two patterns segment by segment from the left. At the first position ..." |
| `s2 no tail beats tail, longer tail beats shorter` | "a pattern without a tail wins over one with a tail; then, if both have a tail, the one with more segments wins" |
| `s2 tie goes to the first` | "then the one that comes first in `patterns` wins" |
| `s2 parse errors propagate, no match is null` | "It parses every pattern with `parsePattern` (its errors propagate) ... or `null` when none matches" |
| `s3 handler result and params` | "`ctx` is `{ params, state: {} }`, with the params of that match"; "answers `{ status: 200, body: <the handler's value> }`" |
| `s3 method case and async handler` | "Methods are compared after `toUpperCase()`"; "`handler(req, ctx)` returns a value or a Promise of one" |
| `s3 404 and 405` | "If no route of this method matches but a route of another method matches the path ... 405 ... If no route matches the path at all ... 404" |
| `s3 route priority within method` | "The route is chosen with the rules of step 2 among the routes with the request's method; for a tie, the route added first wins" |
| `s3 middleware order and state` | "Middlewares run for every request, in the order they were added"; "`next()` runs the rest of the chain and returns a Promise of its response" |
| `s3 middleware changes the response` | "A middleware returns ... the response to pass on: usually the one from `next()`, possibly changed"; "Middlewares run for every request" (also for a 404) |
| `s3 middleware answers without next` | "It may also return its own response without calling `next()`; then the rest of the chain does not run" |
| `s3 params empty on 404` | "In both cases `ctx.params` is `{}`" |
| `s3 errors become responses` | "the response is `{ status: err.status, body: err.message }` when `err.status` is an integer from 400 to 599, otherwise `{ status: 500, body: err.message }`" |
| `s3 middleware catches an error` | "an awaiting `next()` rejects with it, and a middleware may catch it and return a response" |
| `s3 next called twice` | "Calling `next()` a second time in the same middleware rejects with an `Error` whose message is `next() called twice`"; error reaches `handle` -> 500 |
| `s3 add parses at once` | "`pattern` is parsed at once (a `TypeError` is thrown here)" |

### js_loader

| test | supporting sentence |
|---|---|
| `s1 get set has delete` | "`get(key)`: the value, or `undefined` when absent"; "`set` ... Returns `this`"; "`has(key)`: `true` or `false`"; "`delete(key)`: `true` when a live entry was removed, else `false`" |
| `s1 Map-like keys` | "Keys are compared like `Map` keys" |
| `s1 expiry boundary` | "An entry expires when `now() - (time of its last set) >= ttlMs`" |
| `s1 set renews time, get does not` | "time of its last set"; "`set(key, value)`: ... sets its time to `now()`" |
| `s1 size counts live entries` | "`size` (a getter): the number of live entries at `now()`"; "`delete(key)`: `true` when a live entry was removed" |
| `s1 LRU eviction, get refreshes, has does not` | "A hit makes the entry the most recently used"; "set ... makes it the most recently used ... the least recently used entry"; "`has` ... does not change which entry is most recently used" |
| `s1 expired entries go before LRU` | "it first removes all expired entries and then, while still over the limit, the least recently used entry" |
| `s1 constructor checks` | "Throw a `RangeError` when `maxSize` is not an integer of at least 1 or `ttlMs` is not a number greater than 0"; "`now` ... defaults to `Date.now`" |
| `s2 returns a promise and caches` | "returns `load(key)`, which always returns a Promise"; "When the call resolves, the value is stored in `cache`" |
| `s2 cache hit skips fn` | "If `cache` has a live value for `key`, `load` resolves to it without calling `fn`" |
| `s2 one pending call per key` | "if a call of `fn` for `key` is still pending, `load` returns a Promise for that same call's result. `fn` is not called again" |
| `s2 rejection shared and not cached` | "When it rejects ... nothing is stored and every waiting `load` rejects with that error"; "Once a call has settled ... on a miss, calls `fn` again" |
| `s2 synchronous throw becomes rejection` | "always returns a Promise"; "When it rejects (or `fn` throws) ... every waiting `load` rejects with that error" |
| `s2 expired value is loaded again` | "If `cache` has a live value" (step 1: expiry); "a later `load` for the same key checks the cache again and, on a miss, calls `fn` again" |
| `s3 keys of one tick in one batch` | "every key queued before that callback runs goes into the same batch"; "one result per key, in the same order" |
| `s3 sent on nextTick, not before` | "The first key queued into an empty queue schedules the send with `process.nextTick`, so every key queued before that callback runs goes into the same batch" |
| `s3 duplicate keys sent once` | "A key already waiting in the current batch ... shares that result. It is not sent again" |
| `s3 cached keys skip the batch, results are cached` | "A key with a live value in `cache` resolves to it at once; it does not go into a batch"; "Every other result resolves them and is stored in `cache`" |
| `s3 key in flight is shared` | "or in a batch that was sent and has not settled, shares that result. It is not sent again" |
| `s3 maxBatch chunks in order` | "calls `batchFn` once per chunk of at most `maxBatch` keys (consecutive keys, in that order)" |
| `s3 Error result rejects that key only, not cached` | "A result that is an instance of `Error` rejects the loads of that key with it and is not cached" |
| `s3 batchFn rejects or throws` | "If `batchFn` rejects or throws, every load of that chunk rejects with that error" |
| `s3 wrong result length rejects the chunk` | "If the array has a different length than the chunk, every load of that chunk rejects with an `Error`" |
| `s3 load after a failure tries again` | "rejects the loads of that key with it and is not cached"; the key is then neither cached nor waiting, so "Other keys are queued" applies to a later load |

### c_uart

| test | supporting sentence |
|---|---|
| `s1 fifo order and counts` | "A FIFO of bytes"; "`ring_pop`: removes the oldest byte"; "`ring_count`: bytes stored. `ring_free`: `cap - ring_count`" |
| `s1 full and empty` | "`ring_push` ... Returns `false` and changes nothing when the ring is full"; "`ring_pop` ... Returns `false` and leaves `*out` alone when the ring is empty" |
| `s1 wraparound` | "A FIFO of bytes over the caller's `storage` of `cap` bytes" (order kept over many fills) |
| `s1 peek` | "`ring_peek`: copies the `i`-th oldest byte (0 = oldest) ... without removing it. Returns `false` when `i >= ring_count(r)`" |
| `s1 capacity one` | "`cap` >= 1" |
| `s2 init` | "`uart_init`: empties both rings, sets the overrun count to 0 and writes `UART_CTRL` = `UART_RXIE`" |
| `s2 receive in isr, read` | "while `STATUS` has `UART_RXNE`, read `UART_DATA` and push ... into the receive ring"; "`uart_read`: pops up to `max` bytes ... oldest first; returns how many" |
| `s2 overrun drops and counts` | "when that ring is full the byte is dropped and the overrun count goes up by one"; receive ring of `UART_RX_CAP` (32) bytes |
| `s2 low 8 bits of DATA` | "push its low 8 bits into the receive ring" |
| `s2 write sets TXIE, sends nothing itself` | "push all `n` bytes, set `UART_TXIE` in `UART_CTRL` ... It does not write `UART_DATA` itself" |
| `s2 isr sends one byte when TXE` | "if `STATUS` has `UART_TXE` and the transmit ring is not empty, pop one byte and write it to `UART_DATA` (one byte per call). Finally, if the transmit ring is empty, clear `UART_TXIE`"; the device "clears `UART_TXE`" on a write |
| `s2 write all or nothing` | "If the transmit ring has fewer than `n` free bytes, return `false` and change nothing"; "`n` = 0 returns `true`" |
| `s2 CTRL keeps other bits` | "(read, change, write; keep the other bits)" for both TXIE changes |
| `s3 send frame` | "A frame is one line: `<payload>*<checksum>\n`"; "the XOR of all payload bytes, written as exactly two hexadecimal digits"; "the checksum in uppercase digits" |
| `s3 send rejects invalid payload` | "The payload is 1 to `PROTO_MAX_PAYLOAD` bytes, each a printable ASCII byte from 0x20 to 0x7E other than `*`"; "An invalid payload returns `false` and sends nothing" |
| `s3 send when transmit ring is full` | "sends the frame with one `uart_write` call ... and returns what `uart_write` returned" (step 2: all or nothing, `UART_TX_CAP` 80) |
| `s3 receive line` | "`PROTO_LINE` when a complete line ... is a valid frame: the payload is copied to `out` with a terminating NUL"; "`PROTO_NONE` otherwise" |
| `s3 CRLF and lowercase hex` | "A `\r` right before the `\n` is allowed and ignored. Both uppercase and lowercase hex digits are accepted" |
| `s3 line split over polls` | "A partial line stays in the line buffer between calls" |
| `s3 one line per poll` | "stops after a `\n` ... bytes after that line stay in the receive ring for the next call" |
| `s3 checksum error` | "`PROTO_ERR_CHECKSUM` when the form is right but the checksum does not match"; "After an error, the line that caused it is gone" |
| `s3 format errors` | "`PROTO_ERR_FORMAT` when a complete line is not of the form above: no `*`, more than one `*`, not exactly two hex digits after it, an empty or invalid payload" |
| `s3 overflow` | "`PROTO_ERR_OVERFLOW` when a line is longer than `PROTO_MAX_PAYLOAD + 4` bytes before its `\n` ... Its bytes are dropped up to and including the next `\n`, and the error is returned when that `\n` arrives" |
| `s3 longest line fits` | 64 payload bytes + `*` + 2 digits + `\r` = 68 = `PROTO_MAX_PAYLOAD + 4`, which is not longer than the limit; "a trailing `\r` counted" |
| `s3 timeout drops partial line` | "`PROTO_ERR_TIMEOUT` when no complete line is buffered, part of a line is buffered, and `now_ms - (now_ms of the call that read its last byte) >= PROTO_TIMEOUT_MS`. The partial line is dropped" |

### c_sensor

| test | supporting sentence |
|---|---|
| `s1 read register` | "`reg_read`: `i2c_write_read(addr, {reg}, 1, val, 1)`"; "Each function makes exactly one bus call" |
| `s1 write register` | "`reg_write`: `i2c_write(addr, {reg, val}, 2)`" |
| `s1 read16 high byte first` | "`reg_read16`: `i2c_write_read(addr, {reg}, 1, buf, 2)`. The device sends the high byte first; `*val` is `buf[0] << 8 \| buf[1]`" |
| `s1 errors returned unchanged, value kept` | "returns that call's result unchanged (`I2C_OK` or the negative error). On an error the output value is left alone" |
| `s1 other address` | "returns that call's result unchanged" (the fake bus NACKs an address without a device) |
| `s2 ok without retry` | "`I2C_OK`: return `SENSOR_OK`"; "`delay_ms` is called only before a retry" |
| `s2 busy then ok` | "`I2C_BUSY`: try again ... Before the 2nd, 3rd and 4th try call `delay_ms` with 1, 2 and 4" |
| `s2 busy four times` | "If the 4th try is still busy, return `SENSOR_EBUSY`" (4 tries, delays 1, 2, 4) |
| `s2 NACK no retry` | "`I2C_NACK`: return `SENSOR_ENODEV` at once, no retry" (step 1: on an error the value is left alone) |
| `s2 other errors are EIO` | "any other negative value: return `SENSOR_EIO` at once, no retry"; "Any other result of a later try is handled as described here" |
| `s2 busy then NACK` | "Any other result of a later try is handled as described here" |
| `s2 write verify` | "`sensor_write_verify`: `sensor_write`, then `sensor_read` of the same register ... If the value read back is not `val`, return `SENSOR_EVERIFY`" |
| `s2 write verify errors` | "Return the first error" |
| `s3 init` | "`temp_init`: reads `TMP_REG_ID` ... Then writes `TMP_CONFIG_START` to `TMP_REG_CONFIG` with `sensor_write_verify`. Then empties the average window (`count` = 0, `next` = 0)" |
| `s3 init wrong id` | "if it is not `TMP_ID`, return `SENSOR_ENODEV`" (before any write) |
| `s3 init errors` | "The first error is returned at once"; `sensor_write_verify` returns `SENSOR_EVERIFY` when the value does not stick |
| `s3 conversion and rounding` | "the upper 12 bits are a two's complement number in units of 1/16 degree Celsius; the lower 4 bits are not used"; "round to the nearest integer, halves away from zero (401 gives 25063, -401 gives -25063)" |
| `s3 read uses retries` | "Register `TMP_REG_TEMP` is 16 bits (read it with `sensor_read16`)" (step 2 retries on busy) |
| `s3 failed read leaves state` | "A failed read does not touch the window or `*milli_c`"; "The first error is returned at once" |
| `s3 average` | "`temp_average`: the mean of the readings in the window ... Returns `SENSOR_ENODATA` and leaves `*milli_c` alone when the window is empty" |
| `s3 average window` | "the window keeps the last `TMP_AVG_N` readings, in `samples[next]` with `next` moving on by one modulo `TMP_AVG_N`, and `count` up to `TMP_AVG_N`" |
| `s3 average truncates toward zero` | "using C integer division (it truncates toward zero)" |
| `s3 fahrenheit` | "`milli_c * 9 / 5 + 32000` with C integer division. It does not overflow for any `milli_c` from -1000000 to 1000000" |

### cpp_ringlog

| test | supporting sentence |
|---|---|
| `s1 push and index` | "`push` ... append `v` as the newest element ... Return `true` when an element was dropped, else `false`"; "`front()`, `back()` ... the oldest and the newest element"; "`operator[]` ... the `i`-th oldest element" |
| `s1 overwrite oldest` | "When the ring is full, the oldest element is dropped first. Return `true` when an element was dropped"; "`full()`" |
| `s1 pop_front and wrap` | "`void pop_front()`: remove the oldest element"; "`at(std::size_t i)`: like `operator[]`" (writes through `operator[]`) |
| `s1 out_of_range` | "Throws `std::out_of_range` when empty" (`pop_front`, `front`, `back`); "`at` ... throws `std::out_of_range` when `i >= size()`" (and its `const` version) |
| `s1 clear and capacity` | "`void clear()`, and `static constexpr std::size_t capacity()` which returns `N`" |
| `s1 push copy and move` | "`bool push(const T& v)` and `bool push(T&& v)`"; "`T` is default constructible, copyable and movable" |
| `s1 capacity one` | "`N` is at least 1" |
| `s2 range-for oldest to newest` | "They go from the oldest element to the newest, so a range-for visits the elements in that order" |
| `s2 iterator concepts` | "Both iterator types satisfy `std::forward_iterator`. Dereferencing an `iterator` gives `T&`, a `const_iterator` gives `const T&`. An `iterator` converts to a `const_iterator`" |
| `s2 write through iterator` | "Writing through an `iterator` changes the element in the ring" |
| `s2 standard algorithms` | "Iterators work with standard algorithms, for example `std::find`, `std::distance`, `std::accumulate`, and `std::vector<T>(r.begin(), r.end())`" |
| `s2 const iteration` | "`begin()`, `end()` (both `const` and non-`const`), `cbegin()` and `cend()`"; "An `iterator` converts to a `const_iterator`"; `std::forward_iterator` needs `->` to work as for a pointer (`ci->size()`) |
| `s2 postfix increment and compare` | "Both iterator types satisfy `std::forward_iterator`" (postfix `++` returns the old position; equality) |
| `s3 seq and order` | "`seq` counts the writes of this log: 1 for the first write, then 2, 3"; "`begin()` and `end()` (`const`): iterate all kept entries, oldest first"; "`size()` is how many are kept" |
| `s3 dropped` | "`dropped()`: how many entries were dropped because the log was full"; "keeps the newest `N` entries" |
| `s3 filter by level` | "returns a view of the entries with `level >= min` (in the order of the enum above), oldest first"; "works in a range-for and with `std::ranges::distance`" |
| `s3 filter does not copy` | "iterating it gives `const Entry&` references to the same `Entry` objects that iterating the log gives" |
| `s3 filter sees later writes` | "The view holds a reference to the log, so entries written after the view was made show up when it is iterated again" |
| `s3 filter empty` | "a view of the entries with `level >= min`" (none match: distance 0) |
| `s3 count` | "`count(Level min) const`: how many kept entries have `level >= min`" |

### cpp_calc

| test | supporting sentence |
|---|---|
| `s1 basic tokens` | "Spaces and tabs between tokens are skipped"; "`text` is the token's text in the source and `pos` the index of its first character"; "ends with one `End` token whose `text` is empty and whose `pos` is `src.size()`" |
| `s1 all token kinds` | "`+ - * / ^ =` are `Op` tokens; `(` and `)` are `LParen` and `RParen`" |
| `s1 numbers` | "A number is one or more digits, optionally followed by `.` and one or more digits (`12`, `3.25`)"; "`text` is the token's text in the source" (`007` kept as written) |
| `s1 names` | "A name is a letter or `_`, followed by letters, digits and `_`" (`12ab` is a number, then a name) |
| `s1 whitespace and End` | "The list always ends with one `End` token ... `pos` is `src.size()`"; "Spaces and tabs between tokens are skipped" |
| `s1 dot not part of number` | "A `.` that is not followed by a digit is not part of the number"; "Any other character throws `Error("unexpected character 'c'", pos)`" |
| `s1 bad characters` | "Any other character throws `Error("unexpected character 'c'", pos)`, with that character in place of `c`" (a newline is not a space or tab) |
| `s2 precedence` | the grammar: `expr := term (('+' \| '-') term)*`, `term := unary (('*' \| '/') unary)*`; "For example `1 + 2*-x` gives `(1 + (2 * (-x)))`" |
| `s2 left associative` | "left associative" (expr and term) |
| `s2 power right associative, unary minus` | "right associative: 2^3^2 is 2^(3^2); -2^2 is -(2^2); 2^-1 is allowed" |
| `s2 brackets and unary` | "`unary := '-' unary \| power`"; "`primary := Number \| Name \| '(' expr ')'`"; "a number as its source text" |
| `s2 assignment` | "`line := Name '=' expr End` (an assignment: only when the line starts with a name followed by '=')"; "an assignment as `(<name> = <expr>)`" |
| `s2 unexpected tokens` | "any other token that does not fit: `Error("unexpected 'tok'", pos)` ... or `Error("unexpected end of input", pos)` when it is the `End` token" |
| `s2 bad assignments` | the grammar allows `=` only after a leading name; "at the first token that does not fit" |
| `s2 missing bracket` | "where a `)` is needed but another token is found: `Error("expected ')'", pos of that token)`"; `()`: a `)` where `primary` is needed is "unexpected" |
| `s2 tokenizer errors pass through` | "Tokenizer errors from step 1 come out of `parse` unchanged" |
| `s3 arithmetic` | "computes it with `double`. A number's value is its text read as a decimal number. `^` is `std::pow`" (with the step 2 grammar) |
| `s3 variables` | "An assignment computes the expression, stores it in the variable, and returns it. A variable keeps its value for later `eval` calls"; "`get` returns a variable's value, or no value when it was never assigned" |
| `s3 variables belong to one Calc` | "for later `eval` calls on the same `Calc`" |
| `s3 unknown variable` | "A name that is not a variable throws `Error("unknown variable 'x'", pos of the name)`"; "When `eval` throws, no variable changes" |
| `s3 division by zero` | "Division by zero throws `Error("division by zero", pos of the '/')`" |
| `s3 result not finite` | "A `+ - * / ^` whose result is not finite (infinite or NaN) throws `Error("result is not finite", pos of that operator)`" |
| `s3 first error, left to right` | "The left operand is computed before the right one, and the first error is thrown" |
| `s3 failed eval keeps variables` | "When `eval` throws, no variable changes"; parse errors (step 2) also throw from `eval` |
| `s3 parse errors from eval` | "`eval` parses the line (step 2)" |

### glsl_sdf

Expected pixels are computed in Python (`test.py`) from the formulas of the task text; a pixel's `p` is its center.

| test | supporting sentence |
|---|---|
| `s1 circle inside and center` | "Mode 1: a circle with center (32, 32) and radius 20"; "negative inside"; "the gray value `0.5 + d / 64.0`" |
| `s1 circle outside` | "positive outside" (far pixels clamp to white, as any color above 1 does in an 8-bit image) |
| `s1 circle near the outline` | "the Euclidean distance from `p` to the shape's outline"; "pixel centers are at x + 0.5, y + 0.5" |
| `s1 rounded box straight edges and inside` | "its straight edges lie at x = 12, x = 52, y = 20 and y = 44"; "exact on both sides" |
| `s1 rounded box corners` | "the set of points within distance 4 of the sharp box with center (32, 32) and half size (16, 8)"; "its corners are quarter circles of radius 4" |
| `s1 other modes draw black` | "A mode not listed below draws black"; "Alpha is always 1" |
| `s2 union` | "A, a circle with center (24, 32) and radius 14, and B, a rounded box with center (40, 32), half size (12, 8) and corner radius 2"; "Mode 3, union: `d = min(da, db)`" |
| `s2 union where the box is nearer` | "Mode 3, union: `d = min(da, db)`" (B's corner radius 2, in the sense of step 1) |
| `s2 cut` | "Mode 4, cut (B with A cut out): `d = max(db, -da)`" |
| `s2 smooth union blends` | "Mode 5, smooth union with `k = 8.0`: `h = clamp(...)`, `d = mix(db, da, h) - k * h * (1.0 - h)`" |
| `s2 smooth union far from the joint` | the same formula: far from the joint `h` is 0 or 1 and `d` is `db` or `da` |
| `s3 fill and background` | "Mode 6: background (0.1, 0.1, 0.15), shape color (0.95, 0.6, 0.2)"; "Colors are plain RGB values written as they are" |
| `s3 soft edge one pixel wide` | "The coverage is `c = clamp(0.5 - d, 0.0, 1.0)`, a soft edge one pixel wide. The color is `mix(background, shape color, c)`" |
| `s3 shift moves the scene` | "The scene shape is the smooth union of mode 5, evaluated at `p - uShift` (so `uShift` moves the scene)" |
| `s3 outline` | "Mode 7: the color of mode 6, then a white outline on top: `o = clamp(2.0 - abs(d), 0.0, 1.0)`" |
| `s3 outline follows the shift` | "evaluated at `p - uShift`" (modes 6 and 7) |

### glsl_color

Expected pixels are computed in Python (`test.py`, `colorsys` for HSV to RGB) from the formulas of the task text.

| test | supporting sentence |
|---|---|
| `s1 sRGB to linear` | "sRGB to linear: `c <= 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4)`"; "Mode 1: the sRGB color (x, y, 0.5) converted to linear"; "`x = (gl_FragCoord.x - 0.5) / 63.0`" |
| `s1 sRGB to linear, dark values` | the same formula, the `c / 12.92` part (x, y <= 3/63) |
| `s1 linear to sRGB` | "linear to sRGB: `c <= 0.0031308 ? c * 12.92 : 1.055 * pow(c, 1.0 / 2.4) - 0.055`"; "Mode 2" |
| `s1 linear to sRGB, dark values` | the same formula near 0 (pixel 0 is exactly 0, the linear part) |
| `s1 other modes draw black` | "A mode not listed below draws black"; "alpha is always 1" |
| `s2 RGB to HSV, red is largest` | "if `v == r`, `h = (g - b) / delta`"; "Then `h = h / 6`, and if `h < 0` add 1"; "written as (h, s, v)" |
| `s2 RGB to HSV, green and blue largest` | "else if `v == g`, `h = 2 + (b - r) / delta`; else `h = 4 + (r - g) / delta`" |
| `s2 RGB to HSV, negative hue wraps` | "HSV has hue `h` in [0, 1)"; "if `h < 0` add 1" |
| `s2 RGB to HSV, a tie takes the first case` | "Otherwise, with the first matching case: if `v == r` ..." (on the diagonal r == g) |
| `s2 HSV to RGB` | "HSV to RGB: the inverse: `h = 0` is red, `h = 1/3` green, `h = 2/3` blue ... `v` is the largest channel"; "Mode 4: the HSV color (x, y, 0.8) converted to RGB" |
| `s2 HSV to RGB, zero saturation is gray` | "`s = 0` gives gray `v`" |
| `s3 gradient ends` | "Mode 5: a horizontal gradient from `uColorA` at x = 0 to `uColorB` at x = 1" |
| `s3 gradient blends in linear space` | "Blending happens in linear space: convert the inputs to linear (step 1), mix there, and convert the result back to sRGB" |
| `s3 gradient, dark colors` | the same, through the linear parts of both curves |
| `s3 hue over background, full coverage` | "Mode 6: the hue color `hsv_to_rgb(x, 1, 1)` (step 2, read as sRGB) laid over the background `uBg` with coverage `y`" (y = 1: the hue color) |
| `s3 hue over background, partial coverage` | "the linear mix of `uBg` and the hue color with weight `y`" |

## Pilot (B4)

Question: are the eight tasks fair and hard enough to use in a study?

How: one run, DeepSeek V4.1 Flash alone (KT FP8), seed 1, up to 4 rounds with test feedback, same sampling as the
rounds study. A task-run stops when it is solved. Job `llm_coder-job-20261210-141050`, Dec 10 14:10 to 15:16.
Result: `results/tasks-new-pilot/20261210-151606-tasks-new-pilot-solo-s1.json`; table:
`python3 results/tasks-new-pilot/table.py`.

| task | solved in round | round 1 | round 2 | round 3 | round 4 | minutes |
|---|---|---|---|---|---|---|
| c_sensor | 1 | pass (23/23) | — | — | — | 5 |
| c_uart | 1 | pass (25/25) | — | — | — | 7 |
| cpp_calc | 1 | pass (25/25) | — | — | — | 9 |
| cpp_ringlog | 1 | pass (20/20) | — | — | — | 7 |
| glsl_color | 2 | breaks at s1 (0/16) | pass (16/16) | — | — | 6 |
| glsl_sdf | 1 | pass (16/16) | — | — | — | 4 |
| js_loader | 1 | pass (24/24) | — | — | — | 6 |
| js_router | not solved | build (0/27) | breaks at s3 (26/27) | breaks at s3 (26/27) | breaks at s3 (26/27) | 21 |

"breaks at sN" = the lowest step with a failing test; "build" = no test ran; — = no round (already solved).

In plain words:
- 6 of 8 pass in round 1, 7 of 8 by round 2. For a model this strong the tasks are on the easy side; most of the
  signal is in the rounds after a failure.
- glsl_color, round 1: the shader did not compile (line 50 assigns a `vec3` to a `float`). The compiler message
  reached the model and round 2 passed.
- js_router, round 1: a JavaScript syntax error (`const minLen = = ...`). Rounds 2-4 all failed the same test,
  `s3 next called twice`: a middleware that calls `next()` a second time must get a rejection with
  `next() called twice`, so `handle` answers `{ status: 500, ... }`. The model's router let the second call run and
  answered 200. The task text states this rule ("Calling `next()` a second time in the same middleware rejects with
  an `Error` whose message is `next() called twice`"), so this is a model failure, not a test the text does not
  support.
- The per-step results work as planned: each failure shows the step where it broke.
- With one run per task, a difference of 1-2 tasks between two later runs is noise.

Limits:
- **One seed, one setup.** This checks that the tasks and runners work, not how setups compare.
- **DeepSeek was shared**: the pilot ran next to A2, and in all 130 load samples (every 30 s) DeepSeek had more than
  one request running or queued. Minutes are longer than on an idle server.
- **C++ test time** (build included) was 2.7-5.1 s in the quality gate, measured while KT was busy. That is close
  to the 5 s target above.
