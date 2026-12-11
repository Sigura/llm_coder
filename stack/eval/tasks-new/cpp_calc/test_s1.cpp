#include "test_common.hpp"

static std::string show(std::string_view src) {
    std::string s;
    for (const Token& t : tokenize(src)) {
        static const char* kinds[] = {"N", "A", "O", "(", ")", "E"};
        s += std::string(kinds[(int)t.kind]) + ":" + t.text + "@" + std::to_string(t.pos) + " ";
    }
    return s;
}

static void s1_basic() {
    EXPECT_EQ_STR("N:12@0 O:+@3 A:x@5 E:@6 ", show("12 + x").c_str());
}
static void s1_all_kinds() {
    EXPECT_EQ_STR("A:a@0 O:=@1 (:(@2 N:1@3 O:-@4 N:2@5 ):)@6 O:*@7 O:/@8 O:^@9 E:@10 ", show("a=(1-2)*/^").c_str());
}
static void s1_numbers() {
    EXPECT_EQ_STR("N:3.25@0 N:007@5 N:10@9 E:@11 ", show("3.25 007 10").c_str());
}
static void s1_names() {
    EXPECT_EQ_STR("A:_a1@0 A:B_2c@4 N:12@9 A:ab@11 E:@13 ", show("_a1 B_2c 12ab").c_str());
}
static void s1_whitespace_and_end() {
    EXPECT_EQ_STR("E:@0 ", show("").c_str());
    EXPECT_EQ_STR("A:x@2 E:@5 ", show(" \tx\t ").c_str());
}
static void s1_dot_not_in_number() {
    EXPECT(throws_error([] { tokenize("3."); }, "unexpected character '.'", 1));
    EXPECT(throws_error([] { tokenize("1.5.2"); }, "unexpected character '.'", 3));
    EXPECT(throws_error([] { tokenize(".5"); }, "unexpected character '.'", 0));
}
static void s1_bad_characters() {
    EXPECT(throws_error([] { tokenize("1 % 2"); }, "unexpected character '%'", 2));
    EXPECT(throws_error([] { tokenize("a\nb"); }, "unexpected character '\n'", 1));
    EXPECT(throws_error([] { tokenize("x,y"); }, "unexpected character ','", 1));
}

int main() {
    TEST("s1 basic tokens", s1_basic);
    TEST("s1 all token kinds", s1_all_kinds);
    TEST("s1 numbers", s1_numbers);
    TEST("s1 names", s1_names);
    TEST("s1 whitespace and End", s1_whitespace_and_end);
    TEST("s1 dot not part of number", s1_dot_not_in_number);
    TEST("s1 bad characters", s1_bad_characters);
    return tk_finish();
}
