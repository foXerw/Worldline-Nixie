#pragma once

#include <array>
#include <cstdint>
#include <string_view>

namespace wl {

// One IN-14 cathode pin per position, left to right. Zero means blank.
// These are NOT GPIO numbers, driver bit indices or voltage levels.
using Frame = std::array<std::uint8_t, 8>;

constexpr std::uint8_t digit_pin(unsigned digit) {
    return digit > 9 ? 0 : digit == 0 ? 12 : digit + 2;
}

constexpr bool valid(Frame frame) {
    for (unsigned i = 0; i < frame.size(); ++i) {
        const auto pin = frame[i];
        if (pin == 0) continue;
        if (i == 1 ? pin != 2 : (pin < 3 || pin > 12)) return false;
    }
    return true;
}

// Reject malformed inputs as a whole. Never leave old cathodes selected.
constexpr Frame worldline(std::string_view text) {
    if (text.size() != 8 || text[1] != '.') return {};
    Frame out{};
    for (unsigned i = 0; i < out.size(); ++i) {
        if (i == 1) {
            out[i] = 2;
            continue;
        }
        if (text[i] < '0' || text[i] > '9') return {};
        out[i] = digit_pin(text[i] - '0');
    }
    return out;
}

constexpr Frame clock_frame(unsigned hours, unsigned minutes, unsigned seconds) {
    if (hours > 23 || minutes > 59 || seconds > 59) return {};
    return {0, 0, digit_pin(hours / 10), digit_pin(hours % 10),
            digit_pin(minutes / 10), digit_pin(minutes % 10),
            digit_pin(seconds / 10), digit_pin(seconds % 10)};
}

// Deterministic, non-blocking. The caller can skip frames without changing
// the time at which the last tube stops. V2 never cycles through numerals.
constexpr unsigned first_stop_ms = 600;
constexpr unsigned step_ms = 180;
constexpr unsigned last_stop_ms = first_stop_ms + 6 * step_ms;

constexpr Frame jump(std::string_view target, std::uint32_t elapsed_ms,
                     std::uint32_t seed = 1) {
    auto out = worldline(target);
    if (out[1] == 0 || elapsed_ms >= last_stop_ms) return out;
    for (unsigned i = 0; i < out.size(); ++i) {
        if (i == 1) continue;
        const auto order = i == 0 ? 0 : i - 1;
        if (elapsed_ms >= first_stop_ms + order * step_ms) continue;
        const auto tick = elapsed_ms / (50 + order * 3);
        const auto offset = (seed >> (order * 4)) & 15u;
        out[i] = digit_pin((offset + tick * (order % 2 ? 3 : 7)) % 10);
    }
    return out;
}
}  // namespace wl
