#pragma once
#include "../../WorldlineTrainer/display.hpp"

// Complete left-to-right frame. Zero is blank. Never use pin codes as GPIO.
struct Output {
    virtual void begin() = 0;
    virtual void present(const wl::Frame& frame) = 0;
    virtual ~Output() = default;
};

struct SerialPreview final : Output {
    void begin() override { Serial.println("WL preview only"); }
    void present(const wl::Frame& frame) override {
        if (!wl::valid(frame)) return;
        char text[9] = {};
        for (unsigned i = 0; i < 8; ++i)
            text[i] = !frame[i] ? ' ' : i == 1 ? '.' : '0' + (frame[i]-2)%10;
        Serial.println(text);
    }
};
