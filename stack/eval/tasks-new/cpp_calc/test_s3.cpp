#include <cmath>

#include "test_common.hpp"

static bool near(double a, double b) { return std::fabs(a - b) <= 1e-9 * (1 + std::fabs(b)); }

static void s3_arithmetic() {
    Calc c;
    EXPECT(near(c.eval("1 + 2*3"), 7));
    EXPECT(near(c.eval("(1+2)*3"), 9));
    EXPECT(near(c.eval("7/2"), 3.5));
    EXPECT(near(c.eval("2^10"), 1024));
    EXPECT(near(c.eval("2^-1"), 0.5));
    EXPECT(near(c.eval("-2^2"), -4));
    EXPECT(near(c.eval("2^3^2"), 512));
    EXPECT(near(c.eval("10 - 4 - 3"), 3));
    EXPECT(near(c.eval("0.1 + 0.25"), 0.35));
}
static void s3_variables() {
    Calc c;
    EXPECT(near(c.eval("x = 4"), 4));
    EXPECT(near(c.eval("y = x * 2.5"), 10));
    EXPECT(near(c.eval("x + y"), 14));
    EXPECT(near(c.eval("x = x + 1"), 5));
    EXPECT(c.get("x").has_value() && near(*c.get("x"), 5));
    EXPECT(!c.get("z").has_value());
}
static void s3_separate_calcs() {
    Calc a, b;
    a.eval("v = 1");
    EXPECT(!b.get("v").has_value());
}
static void s3_unknown_variable() {
    Calc c;
    EXPECT(throws_error([&] { c.eval("1 + foo * 2"); }, "unknown variable 'foo'", 4));
    EXPECT(throws_error([&] { c.eval("x = x + 1"); }, "unknown variable 'x'", 4));
    EXPECT(!c.get("x").has_value());
}
static void s3_division_by_zero() {
    Calc c;
    EXPECT(throws_error([&] { c.eval("1 + 4 / (2 - 2)"); }, "division by zero", 6));
    EXPECT(throws_error([&] { c.eval("0/0"); }, "division by zero", 1));
}
static void s3_not_finite() {
    Calc c;
    EXPECT(throws_error([&] { c.eval("10^400"); }, "result is not finite", 2));
    EXPECT(throws_error([&] { c.eval("1 + (-8)^0.5"); }, "result is not finite", 8));
    c.eval("big = 10^300");
    EXPECT(throws_error([&] { c.eval("big * big"); }, "result is not finite", 4));
}
static void s3_first_error_left_to_right() {
    Calc c;
    EXPECT(throws_error([&] { c.eval("1/0 + nope"); }, "division by zero", 1));
    EXPECT(throws_error([&] { c.eval("nope + 1/0"); }, "unknown variable 'nope'", 0));
}
static void s3_failed_eval_keeps_variables() {
    Calc c;
    c.eval("a = 2");
    EXPECT(throws_error([&] { c.eval("a = 1/0"); }, "division by zero", 5));
    EXPECT(throws_error([&] { c.eval("a = (3"); }, "expected ')'", 6));
    EXPECT(near(*c.get("a"), 2));
}
static void s3_parse_errors_from_eval() {
    Calc c;
    EXPECT(throws_error([&] { c.eval("2 +* 3"); }, "unexpected '*'", 3));
}

int main() {
    TEST("s3 arithmetic", s3_arithmetic);
    TEST("s3 variables", s3_variables);
    TEST("s3 variables belong to one Calc", s3_separate_calcs);
    TEST("s3 unknown variable", s3_unknown_variable);
    TEST("s3 division by zero", s3_division_by_zero);
    TEST("s3 result not finite", s3_not_finite);
    TEST("s3 first error, left to right", s3_first_error_left_to_right);
    TEST("s3 failed eval keeps variables", s3_failed_eval_keeps_variables);
    TEST("s3 parse errors from eval", s3_parse_errors_from_eval);
    return tk_finish();
}
