#pragma once
#include "calc.hpp"

#include <string>
#include <vector>

#include "testkit.h"

using namespace calc;

/* runs f; true when it throws calc::Error with this message and pos (prints what it got otherwise) */
template <class F>
static bool throws_error(F f, const char* msg, std::size_t pos) {
    try {
        f();
    } catch (const Error& e) {
        if (std::string(e.what()) == msg && e.pos == pos) return true;
        printf("  got Error(\"%s\", %zu), want Error(\"%s\", %zu)\n", e.what(), e.pos, msg, pos);
        return false;
    } catch (const std::exception& e) {
        printf("  got another exception: %s\n", e.what());
        return false;
    }
    printf("  no exception, want Error(\"%s\", %zu)\n", msg, pos);
    return false;
}
