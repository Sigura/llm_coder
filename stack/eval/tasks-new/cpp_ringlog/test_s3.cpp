#include "test_common.hpp"
#include <ranges>

static void s3_seq_and_order() {
    Log<3> log;
    log.write(Level::Info, "a");
    log.write(Level::Warn, "b");
    std::vector<std::uint64_t> seqs;
    std::string texts;
    for (const Entry& e : log) {
        seqs.push_back(e.seq);
        texts += e.text;
    }
    EXPECT((seqs == std::vector<std::uint64_t>{1, 2}));
    EXPECT_EQ_STR("ab", texts.c_str());
    EXPECT_EQ_INT(2, log.size());
}

static void s3_dropped() {
    Log<2> log;
    for (int i = 0; i < 5; i++) log.write(Level::Debug, std::to_string(i));
    EXPECT_EQ_INT(3, log.dropped());
    EXPECT_EQ_INT(2, log.size());
    std::string texts;
    std::uint64_t last = 0;
    for (const Entry& e : log) {
        texts += e.text;
        last = e.seq;
    }
    EXPECT_EQ_STR("34", texts.c_str());
    EXPECT_EQ_INT(5, last);
}

static Log<6> sample() {
    Log<6> log;
    log.write(Level::Debug, "d1");
    log.write(Level::Error, "e1");
    log.write(Level::Info, "i1");
    log.write(Level::Warn, "w1");
    log.write(Level::Debug, "d2");
    log.write(Level::Info, "i2");
    return log;
}

static void s3_filter_levels() {
    Log<6> log = sample();
    std::string s;
    for (const Entry& e : log.filter(Level::Info)) s += e.text + " ";
    EXPECT_EQ_STR("e1 i1 w1 i2 ", s.c_str());
    s.clear();
    for (const Entry& e : log.filter(Level::Warn)) s += e.text + " ";
    EXPECT_EQ_STR("e1 w1 ", s.c_str());
    EXPECT_EQ_INT(6, std::ranges::distance(log.filter(Level::Debug)));
    EXPECT_EQ_INT(1, std::ranges::distance(log.filter(Level::Error)));
}

static void s3_filter_no_copy() {
    Log<6> log = sample();
    std::vector<const Entry*> all, view;
    for (const Entry& e : log) all.push_back(&e);
    for (const Entry& e : log.filter(Level::Warn)) view.push_back(&e);
    EXPECT_EQ_INT(2, view.size());
    EXPECT(view.size() == 2 && view[0] == all[1] && view[1] == all[3]);
}

static void s3_filter_sees_later_writes() {
    Log<3> log;
    log.write(Level::Error, "x");
    auto v = log.filter(Level::Error);
    EXPECT_EQ_INT(1, std::ranges::distance(v));
    log.write(Level::Error, "y");
    log.write(Level::Info, "z");
    log.write(Level::Error, "w");
    std::string s;
    for (const Entry& e : v) s += e.text;
    EXPECT_EQ_STR("yw", s.c_str());
}

static void s3_filter_empty() {
    Log<4> log;
    EXPECT_EQ_INT(0, std::ranges::distance(log.filter(Level::Debug)));
    log.write(Level::Debug, "d");
    EXPECT_EQ_INT(0, std::ranges::distance(log.filter(Level::Info)));
}

static void s3_count() {
    Log<6> log = sample();
    EXPECT_EQ_INT(6, log.count(Level::Debug));
    EXPECT_EQ_INT(4, log.count(Level::Info));
    EXPECT_EQ_INT(2, log.count(Level::Warn));
    EXPECT_EQ_INT(1, log.count(Level::Error));
    log.write(Level::Info, "i3");
    EXPECT_EQ_INT(6, log.count(Level::Debug));
    EXPECT_EQ_INT(5, log.count(Level::Info));
}

int main() {
    TEST("s3 seq and order", s3_seq_and_order);
    TEST("s3 dropped", s3_dropped);
    TEST("s3 filter by level", s3_filter_levels);
    TEST("s3 filter does not copy", s3_filter_no_copy);
    TEST("s3 filter sees later writes", s3_filter_sees_later_writes);
    TEST("s3 filter empty", s3_filter_empty);
    TEST("s3 count", s3_count);
    return tk_finish();
}
