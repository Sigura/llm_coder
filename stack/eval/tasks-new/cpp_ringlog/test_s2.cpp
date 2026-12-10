#include "test_common.hpp"
#include <algorithm>
#include <numeric>

static void s2_range_for_order() {
    Ring<int, 4> r;
    for (int i = 1; i <= 6; i++) r.push(i);
    std::vector<int> seen;
    for (int x : r) seen.push_back(x);
    EXPECT((seen == std::vector<int>{3, 4, 5, 6}));
    Ring<int, 4> e;
    EXPECT(e.begin() == e.end());
}

static void s2_iterator_concepts() {
    static_assert(std::forward_iterator<Ring<int, 3>::iterator>);
    static_assert(std::forward_iterator<Ring<int, 3>::const_iterator>);
    static_assert(std::is_same_v<decltype(*std::declval<Ring<int, 3>::iterator>()), int&>);
    static_assert(std::is_same_v<decltype(*std::declval<Ring<int, 3>::const_iterator>()), const int&>);
    static_assert(std::is_convertible_v<Ring<int, 3>::iterator, Ring<int, 3>::const_iterator>);
    EXPECT(true);
}

static void s2_write_through_iterator() {
    Ring<int, 3> r;
    for (int i = 1; i <= 4; i++) r.push(i);
    for (int& x : r) x *= 10;
    EXPECT((items(r) == std::vector<int>{20, 30, 40}));
    auto it = r.begin();
    ++it;
    *it = 7;
    EXPECT_EQ_INT(7, r[1]);
}

static void s2_algorithms() {
    Ring<int, 5> r;
    for (int i = 1; i <= 8; i++) r.push(i * i);
    EXPECT_EQ_INT(5, std::distance(r.begin(), r.end()));
    EXPECT_EQ_INT(16 + 25 + 36 + 49 + 64, std::accumulate(r.begin(), r.end(), 0));
    auto it = std::find(r.begin(), r.end(), 49);
    EXPECT(it != r.end() && *it == 49);
    EXPECT(std::find(r.begin(), r.end(), 9) == r.end());
    std::vector<int> v(r.begin(), r.end());
    EXPECT((v == std::vector<int>{16, 25, 36, 49, 64}));
}

static void s2_const_iteration() {
    Ring<std::string, 2> r;
    r.push("a");
    r.push("b");
    r.push("c");
    const auto& c = r;
    std::string s;
    for (const std::string& x : c) s += x;
    for (auto it = r.cbegin(); it != r.cend(); it++) s += *it;
    Ring<std::string, 2>::const_iterator ci = r.begin();
    EXPECT(ci->size() == 1);
    EXPECT_EQ_STR("bcbc", s.c_str());
}

static void s2_postfix_and_copy() {
    Ring<int, 3> r;
    r.push(1);
    r.push(2);
    auto a = r.begin();
    auto b = a++;
    EXPECT_EQ_INT(1, *b);
    EXPECT_EQ_INT(2, *a);
    auto c = a;
    ++c;
    EXPECT(c == r.end());
    EXPECT(a != c);
}

int main() {
    TEST("s2 range-for oldest to newest", s2_range_for_order);
    TEST("s2 iterator concepts", s2_iterator_concepts);
    TEST("s2 write through iterator", s2_write_through_iterator);
    TEST("s2 standard algorithms", s2_algorithms);
    TEST("s2 const iteration", s2_const_iteration);
    TEST("s2 postfix increment and compare", s2_postfix_and_copy);
    return tk_finish();
}
