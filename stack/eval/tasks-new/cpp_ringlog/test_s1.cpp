#include "test_common.hpp"

static void s1_push_and_index() {
    Ring<int, 3> r;
    EXPECT(r.empty());
    EXPECT(!r.push(1));
    EXPECT(!r.push(2));
    EXPECT((items(r) == std::vector<int>{1, 2}));
    EXPECT_EQ_INT(2, r.size());
    EXPECT(!r.full());
    EXPECT_EQ_INT(1, r.front());
    EXPECT_EQ_INT(2, r.back());
}

static void s1_overwrite_oldest() {
    Ring<int, 3> r;
    r.push(1);
    r.push(2);
    EXPECT(!r.push(3));
    EXPECT(r.full());
    EXPECT(r.push(4));
    EXPECT(r.push(5));
    EXPECT((items(r) == std::vector<int>{3, 4, 5}));
    EXPECT_EQ_INT(3, r.size());
}

static void s1_pop_front_and_wrap() {
    Ring<int, 3> r;
    for (int i = 1; i <= 7; i++) r.push(i);
    r.pop_front();
    EXPECT((items(r) == std::vector<int>{6, 7}));
    r.push(8);
    r.push(9);
    EXPECT((items(r) == std::vector<int>{7, 8, 9}));
    r[1] = 80;
    EXPECT_EQ_INT(80, r.at(1));
}

static void s1_exceptions() {
    Ring<int, 2> r;
    EXPECT(throws_out_of_range([&] { r.pop_front(); }));
    EXPECT(throws_out_of_range([&] { (void)r.front(); }));
    EXPECT(throws_out_of_range([&] { (void)r.back(); }));
    r.push(1);
    EXPECT(throws_out_of_range([&] { (void)r.at(1); }));
    EXPECT(!throws_out_of_range([&] { (void)r.at(0); }));
    const Ring<int, 2>& c = r;
    EXPECT_EQ_INT(1, c.at(0));
    EXPECT(throws_out_of_range([&] { (void)c.at(5); }));
}

static void s1_clear_capacity() {
    Ring<int, 4> r;
    r.push(1);
    r.push(2);
    r.clear();
    EXPECT(r.empty());
    EXPECT_EQ_INT(0, r.size());
    r.push(9);
    EXPECT_EQ_INT(9, r.front());
    static_assert(Ring<int, 4>::capacity() == 4);
    static_assert(Ring<char, 1>::capacity() == 1);
    EXPECT_EQ_INT(4, r.capacity());
}

static void s1_move_only_push() {
    Ring<std::string, 2> r;
    std::string a = std::string(100, 'a');
    r.push(std::move(a));
    const std::string b = "bb";
    r.push(b);
    EXPECT(r.back() == "bb");
    EXPECT(r.push(std::string("cc")));
    EXPECT(r.front() == "bb");
}

static void s1_capacity_one() {
    Ring<int, 1> r;
    EXPECT(!r.push(1));
    EXPECT(r.push(2));
    EXPECT_EQ_INT(2, r.front());
    EXPECT_EQ_INT(2, r.back());
    EXPECT_EQ_INT(1, r.size());
}

int main() {
    TEST("s1 push and index", s1_push_and_index);
    TEST("s1 overwrite oldest", s1_overwrite_oldest);
    TEST("s1 pop_front and wrap", s1_pop_front_and_wrap);
    TEST("s1 out_of_range", s1_exceptions);
    TEST("s1 clear and capacity", s1_clear_capacity);
    TEST("s1 push copy and move", s1_move_only_push);
    TEST("s1 capacity one", s1_capacity_one);
    return tk_finish();
}
