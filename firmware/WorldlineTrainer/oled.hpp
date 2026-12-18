#pragma once
#include <Wire.h>
#include "trainer.hpp"

namespace oled {
inline std::uint8_t address = 0;
inline std::uint8_t pixels[1024]{};

// Keep each I2C transaction within 32 bytes, including the SSD1306 control byte.
inline bool send(std::uint8_t control, const std::uint8_t* data, std::size_t size) {
    Wire.beginTransmission(address);
    Wire.write(control);
    Wire.write(data, size);
    return Wire.endTransmission() == 0;
}

inline bool begin() {
    if (!Wire.begin(21, 22, 400000)) return false;
    for (std::uint8_t candidate : {0x3c, 0x3d}) {
        Wire.beginTransmission(candidate);
        if (Wire.endTransmission() != 0) continue;
        address = candidate;
        // 128 x 64, internal charge pump, horizontal addressing.
        constexpr std::uint8_t init[] = {
            0xae, 0xd5, 0x80, 0xa8, 0x3f, 0xd3, 0x00, 0x40, 0x8d, 0x14,
            0x20, 0x00, 0xa1, 0xc8, 0xda, 0x12, 0x81, 0x65, 0xd9, 0xf1,
            0xdb, 0x40, 0xa4, 0xa6, 0x2e, 0xaf
        };
        return send(0, init, sizeof(init));
    }
    return false;
}

inline void rect(int x, int y, int width, int height) {
    for (int row = y; row < y + height; ++row)
        for (int col = x; col < x + width; ++col)
            pixels[128 * (row / 8) + col] |= 1u << (row % 8);
}

inline bool show(const wl::Frame& frame) {
    for (auto& byte : pixels) byte = 0;
    for (int pos = 0; pos < 8; ++pos) {
        const int x = 16 * pos + 1;
        const auto mask = trainer::segments(frame[pos]);
        if (mask & 0x01) rect(x + 2, 14, 10, 3);
        if (mask & 0x02) rect(x + 11, 17, 3, 13);
        if (mask & 0x04) rect(x + 11, 33, 3, 13);
        if (mask & 0x08) rect(x + 2, 46, 10, 3);
        if (mask & 0x10) rect(x, 33, 3, 13);
        if (mask & 0x20) rect(x, 17, 3, 13);
        if (mask & 0x40) rect(x + 2, 30, 10, 3);
        if (mask & 0x80) rect(x + 5, 45, 4, 4);
    }
    constexpr std::uint8_t window[] = {0x21, 0, 127, 0x22, 0, 7};
    if (!send(0, window, sizeof(window))) return false;
    for (int i = 0; i < 1024; i += 16)
        if (!send(0x40, pixels + i, 16)) return false;
    return true;
}
}  // namespace oled
