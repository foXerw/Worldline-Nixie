// Host simulation only. Uses the real sketch and replaces hardware I/O.
#include "../firmware/WorldlineTrainer/WorldlineTrainer.ino"
#include <iostream>

void run_ms(unsigned ms) {
    for (unsigned n = 0; n < ms; n += 5) loop();
}

void type_serial(std::string_view text) {
    for (char c : text) {
        Serial.command = c;
        run_ms(5);
    }
}

int main() {
    using Bytes = std::array<std::uint8_t, 8>;
    constexpr Bytes home{0x06, 0x80, 0x3f, 0x66, 0x7f, 0x6d, 0x6f, 0x7d};
    constexpr Bytes next{0x3f, 0x80, 0x6d, 0x07, 0x06, 0x3f, 0x5b, 0x66};
    assert(trainer::segments(0) == 0 && trainer::segments(13) == 0);
    setup();  // No OLED, no 595 needed.
    assert(!hasScreen && pins[25] == HIGH);
    run_ms(1800);
    assert(latched == home && pins[25] == LOW);
    assert(Serial.log.find("1.048596\nREADY") != std::string::npos);

    // BOOT bounce and a sustained press. An extra serial jump while busy is ignored.
    pins[0] = LOW; run_ms(15); pins[0] = HIGH; run_ms(55);
    assert(!device.busy() && latched == home);
    pins[0] = LOW; run_ms(65); assert(device.busy());
    Serial.command = 'j'; run_ms(2200); assert(latched == next && !device.busy());
    pins[0] = HIGH; run_ms(45);

    for (int addr : {0x3d, 0x3c}) {
        Wire.responding = addr;
        hasScreen = oled::begin();
        assert(hasScreen && oled::address == addr);
        type_serial("s");
        assert(Serial.log.find(addr == 0x3c ? "OLED found: 0x3C" : "OLED found: 0x3D")
               != std::string::npos);
        writeDisplay(wl::worldline("1.048596"));
        assert(Wire.frame.size() == 1024 && latched == home);
        for (int y = 0; y < 64; ++y) {
            for (int x = 16; x < 32; ++x) {
                bool lit = (Wire.frame.at((y / 8) * 128 + x) & (1 << (y % 8))) != 0;
                assert(lit == (x >= 22 && x < 26 && y >= 45 && y < 49));
            }
        }
    }
    Wire.responding = 0;
    pins[27] = LOW; run_ms(70); pins[27] = HIGH; run_ms(1800);
    assert(!hasScreen && Serial.log.find("I2C error") != std::string::npos);
    assert(Serial.log.find("0.337187\nREADY") != std::string::npos);
    Serial.command = 'j'; run_ms(1750); assert(latched == home);
    Serial.command = 't';
    for (int i = 0; i < 10; ++i) {
        run_ms(800);
        assert(latched[1] == 0x80 && latched[7] == trainer::patterns[i]);
        for (unsigned j = 0; j < 8; ++j) if (j != 1) assert(latched[j] == latched[7]);
    }
    run_ms(1000);
    assert((latched == Bytes{0x06, 0x80, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07}));
    run_ms(1500); assert(latched == home);
    type_serial("0.012345\r\n");
    run_ms(1900);
    constexpr Bytes custom{0x3f, 0x80, 0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d};
    assert(latched == custom);
    type_serial("t"); run_ms(10500);
    assert(latched == custom && !device.busy());
    for (auto bad : {"0.0123456", "1.12", "8,123456", "-.123456", "a.123456", "6.00000x"}) {
        Serial.log.clear();
        type_serial(bad); type_serial("\n");
        assert(!device.busy() && latched == custom);
        assert(Serial.log.find("INVALID") != std::string::npos);
    }
    type_serial("j"); run_ms(1750); assert(latched == home);
    // Custom lines without a terminator are evaluated only after 600 ms of silence.
    fakeTime = UINT32_MAX - 350;
    type_serial("0.012345"); run_ms(490); assert(!device.busy());
    run_ms(200); assert(device.busy());
    run_ms(1800); assert(latched == custom);
    fakeTime = UINT32_MAX - 500;
    device.begin(fakeTime); run_ms(1900); assert(!device.busy() && latched == home);
    std::cout << "PASS   USB, both keys, two OLED addresses, I2C fallback, V8, V1-V8, self-test, serial input, millis rollover\n";
}
