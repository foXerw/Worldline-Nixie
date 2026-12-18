#pragma once
#include "display.hpp"

namespace trainer {
using wl::Frame;

// Exercise numbers intentionally match the physical positions V1 ... V8.
// Zero in a Frame is blank, while zero on a seven-segment digit is pin 12.
constexpr std::uint8_t patterns[] = {
    0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f
};
constexpr std::uint8_t segments(std::uint8_t pin) {
    if (pin == 2) return 0x80;
    if (pin < 3 || pin > 12) return 0;
    return patterns[(pin - 2) % 10];
}

constexpr std::string_view targets[] = {"1.048596", "0.571024", "0.337187"};
constexpr std::uint32_t debounce_ms = 35;
constexpr std::uint32_t test_step_ms = 800;

class Button {
    bool raw_ = false;
    bool held_ = false;
    std::uint32_t changed_ = 0;
public:
    bool update(bool pressed, std::uint32_t now) {
        if (pressed != raw_) {
            raw_ = pressed;
            changed_ = now;
        }
        if (raw_ == held_ || now - changed_ < debounce_ms) return false;
        held_ = raw_;
        return held_;
    }
};

class Device {
    enum class Mode { Idle, Jump, Test };
    Mode mode_ = Mode::Jump;
    unsigned index_ = 0;
    std::uint32_t start_ = 0;
    std::array<char, 8> custom_{};

    std::string_view target() const {
        if (custom_[0]) return {custom_.data(), custom_.size()};
        return targets[index_];
    }
public:
    bool busy() const { return mode_ != Mode::Idle; }

    void begin(std::uint32_t now) {
        index_ = 0;
        custom_[0] = 0;
        start_ = now;
        mode_ = Mode::Jump;
    }

    bool setTarget(std::string_view text, std::uint32_t now) {
        if (busy() || wl::worldline(text)[1] == 0) return false;
        text.copy(custom_.data(), custom_.size());
        start_ = now;
        mode_ = Mode::Jump;
        return true;
    }

    void request(char command, std::uint32_t now) {
        if (busy()) return;
        if (command == 't') {
            mode_ = Mode::Test;
        } else if (command == 'j') {
            index_ = custom_[0] ? 0 : (index_ + 1) % (sizeof(targets) / sizeof(targets[0]));
            custom_[0] = 0;
            mode_ = Mode::Jump;
        } else return;
        start_ = now;
    }

    Frame frame(std::uint32_t now) {
        const auto elapsed = now - start_;  // unsigned subtraction handles millis() rollover
        if (mode_ == Mode::Test) {
            const auto step = elapsed / test_step_ms;
            if (step < 10) {
                const auto p = wl::digit_pin(step);
                return {p, 2, p, p, p, p, p, p};
            }
            if (step < 13) return wl::worldline("1.234567");
        }
        if (mode_ == Mode::Jump && elapsed < wl::last_stop_ms)
            return wl::jump(target(), elapsed, start_ ^ 0x1048596u);
        mode_ = Mode::Idle;
        return wl::worldline(target());
    }
};
}  // namespace trainer
