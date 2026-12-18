#pragma once
#include <array>
#include <cstdint>
#include <string_view>

namespace fixture {
using Frame = std::array<uint8_t, 8>; // physical IN-14 pin numbers; 0 = blank
using Word = std::array<uint8_t, 9>;  // U1 first in memory, U9 first on wire

constexpr unsigned channel(unsigned position, unsigned pin) {
    if (position < 1 || position > 8) return 0;
    if (position == 2) return pin == 2 ? 11 : 0;
    if (pin < 3 || pin > 12) return 0;
    return (position == 1 ? 1 : 12 + 10 * (position - 3)) + pin - 3;
}

constexpr Word single(unsigned n) {
    Word w{};
    if (n >= 1 && n <= 71) w[(n-1)/8] = 1u << ((n-1)%8);
    return w;
}

constexpr Word encode(Frame pins) {
    Word w{};
    for (unsigned i = 0; i < pins.size(); ++i) {
        if (!pins[i]) continue;
        const auto n = channel(i+1, pins[i]);
        if (!n) return {};
        w[(n-1)/8] |= 1u << ((n-1)%8);
    }
    return w;
}

constexpr Word reading(std::string_view text) {
    if (text.size() != 8 || text[1] != '.') return {};
    Frame frame{};
    for (unsigned i = 0; i < 8; ++i) {
        if (i == 1) frame[i] = 2;
        else if (text[i] >= '0' && text[i] <= '9')
            frame[i] = text[i] == '0' ? 12 : text[i]-'0'+2;
        else return {};
    }
    return encode(frame);
}
} // namespace fixture
