#pragma once
#include "ringlog.hpp"

#include <string>
#include <vector>

#include "testkit.h"

using namespace ringlog;

template <class R>
static std::vector<int> items(const R& r) {
    std::vector<int> v;
    for (std::size_t i = 0; i < r.size(); i++) v.push_back(r[i]);
    return v;
}

template <class F>
static bool throws_out_of_range(F f) {
    try {
        f();
    } catch (const std::out_of_range&) {
        return true;
    } catch (...) {
    }
    return false;
}
