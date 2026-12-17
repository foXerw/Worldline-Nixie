#include "../firmware/display.hpp"
#include <cassert>
#include <iostream>
#include <string>

int main() {
    constexpr wl::Frame blank{};
    constexpr wl::Frame reference{3, 2, 12, 6, 10, 7, 11, 8};
    constexpr auto target = "1.048596";
    assert(wl::worldline(target) == reference);
    assert((wl::worldline("0.000000") == wl::Frame{12, 2, 12, 12, 12, 12, 12, 12}));
    assert((wl::clock_frame(23, 59, 59) == wl::Frame{0, 0, 4, 5, 7, 11, 7, 11}));
    assert((wl::clock_frame(0, 0, 0) == wl::Frame{0, 0, 12, 12, 12, 12, 12, 12}));
    assert(wl::clock_frame(24, 0, 0) == blank);
    assert(wl::clock_frame(0, 60, 0) == blank);
    assert(wl::clock_frame(0, 0, 60) == blank);
    for (auto input : {"", "1048596", "1,048596", "1.04859", "1.0485967",
                       ".1048596", "a.048596", "0.04-596", "0.04859 "}) {
        assert(wl::worldline(input) == blank);
        assert(wl::jump(input, 30) == blank);
    }
    for (unsigned i = 0; i < 8; ++i) {
        auto invalid = reference;
        invalid[i] = (i == 1 ? 3 : 2);
        assert(!wl::valid(invalid));
        invalid[i] = 13;
        assert(!wl::valid(invalid));
        if (i == 1) continue;
        for (int d = 0; d < 10; ++d) {
            std::string input(target);
            input[i] = '0' + d;
            const auto frame = wl::worldline(input);
            assert(frame[i] == (d == 0 ? 12 : d + 2));
            assert(wl::valid(frame));
        }
    }
    for (unsigned seed : {0u, 1u, 0x1048596u, 0xffffffffu}) {
        for (unsigned ms = 0; ms <= 1800; ++ms) {
            const auto f = wl::jump(target, ms, seed);
            assert(wl::valid(f) && f[1] == 2);
            for (unsigned i = 0; i < 8; ++i) {
                assert(f[i] != 0);
                if (i != 1 && ms >= 600 + 180 * (i > 1 ? i - 1 : 0))
                    assert(f[i] == reference[i]);
            }
        }
        assert(wl::jump(target, UINT32_MAX, seed) == reference);
    }
    std::cout << "PASS   70 digit mappings, V2, 7204 jump frames, time and invalid inputs\n";
}
