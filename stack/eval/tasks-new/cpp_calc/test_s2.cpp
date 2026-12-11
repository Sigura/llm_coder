#include "test_common.hpp"

static std::string p(std::string_view src) { return to_string(*parse(src)); }

static void s2_precedence() {
    EXPECT_EQ_STR("(1 + (2 * 3))", p("1+2*3").c_str());
    EXPECT_EQ_STR("((1 * 2) + 3)", p("1*2+3").c_str());
    EXPECT_EQ_STR("(1 + (2 * (-x)))", p("1 + 2*-x").c_str());
}
static void s2_left_assoc() {
    EXPECT_EQ_STR("((1 - 2) - 3)", p("1-2-3").c_str());
    EXPECT_EQ_STR("((8 / 4) / 2)", p("8/4/2").c_str());
    EXPECT_EQ_STR("((a - b) + c)", p("a-b+c").c_str());
}
static void s2_power() {
    EXPECT_EQ_STR("(2 ^ (3 ^ 2))", p("2^3^2").c_str());
    EXPECT_EQ_STR("(-(2 ^ 2))", p("-2^2").c_str());
    EXPECT_EQ_STR("(2 ^ (-1))", p("2^-1").c_str());
    EXPECT_EQ_STR("((2 * (3 ^ 2)) * 4)", p("2*3^2*4").c_str());
}
static void s2_brackets_and_unary() {
    EXPECT_EQ_STR("((1 + 2) * 3)", p("(1+2)*3").c_str());
    EXPECT_EQ_STR("(-(-x))", p("--x").c_str());
    EXPECT_EQ_STR("((-2) ^ 2)", p("(-2)^2").c_str());
    EXPECT_EQ_STR("3.50", p("((3.50))").c_str());
}
static void s2_assignment() {
    EXPECT_EQ_STR("(x = (1 + y))", p("x = 1 + y").c_str());
    EXPECT_EQ_STR("(x = (-2))", p("x=-2").c_str());
    EXPECT_EQ_STR("x", p("x").c_str());
}
static void s2_unexpected_tokens() {
    EXPECT(throws_error([] { parse("1 +"); }, "unexpected end of input", 3));
    EXPECT(throws_error([] { parse("1 2"); }, "unexpected '2'", 2));
    EXPECT(throws_error([] { parse("* 2"); }, "unexpected '*'", 0));
    EXPECT(throws_error([] { parse(")"); }, "unexpected ')'", 0));
    EXPECT(throws_error([] { parse(""); }, "unexpected end of input", 0));
}
static void s2_bad_assignments() {
    EXPECT(throws_error([] { parse("a = b = 1"); }, "unexpected '='", 6));
    EXPECT(throws_error([] { parse("1 = 2"); }, "unexpected '='", 2));
    EXPECT(throws_error([] { parse("(a) = 2"); }, "unexpected '='", 4));
    EXPECT(throws_error([] { parse("x ="); }, "unexpected end of input", 3));
}
static void s2_missing_bracket() {
    EXPECT(throws_error([] { parse("(1 + 2"); }, "expected ')'", 6));
    EXPECT(throws_error([] { parse("(1 + 2 3)"); }, "expected ')'", 7));
    EXPECT(throws_error([] { parse("()"); }, "unexpected ')'", 1));
}
static void s2_tokenizer_errors_pass() {
    EXPECT(throws_error([] { parse("1 + $"); }, "unexpected character '$'", 4));
}

int main() {
    TEST("s2 precedence", s2_precedence);
    TEST("s2 left associative", s2_left_assoc);
    TEST("s2 power right associative, unary minus", s2_power);
    TEST("s2 brackets and unary", s2_brackets_and_unary);
    TEST("s2 assignment", s2_assignment);
    TEST("s2 unexpected tokens", s2_unexpected_tokens);
    TEST("s2 bad assignments", s2_bad_assignments);
    TEST("s2 missing bracket", s2_missing_bracket);
    TEST("s2 tokenizer errors pass through", s2_tokenizer_errors_pass);
    return tk_finish();
}
