#pragma once
#include <array>
#include <cassert>
#include <cstdint>
#include <string>
#include <vector>

constexpr int LOW = 0, HIGH = 1, INPUT_PULLUP = 2, OUTPUT = 3, MSBFIRST = 1;
inline std::uint32_t fakeTime = 0;
inline int pins[40]{};
inline std::vector<std::uint8_t> queued;
inline std::array<std::uint8_t, 8> latched{};
inline std::uint32_t millis() { return fakeTime; }
inline void delay(std::uint32_t amount) { fakeTime += amount; }
inline void pinMode(int pin, int mode) { if (mode == INPUT_PULLUP) pins[pin] = HIGH; }
inline int digitalRead(int pin) { return pins[pin]; }
inline void digitalWrite(int pin, int value) {
    if (pin == 19 && value == HIGH) {
        assert(queued.size() == 8);
        for (int i = 0; i < 8; ++i) latched[i] = queued[i];
        queued.clear();
    }
    pins[pin] = value;
}
inline void shiftOut(int data, int clock, int order, std::uint8_t value) {
    assert(data == 23 && clock == 18 && order == MSBFIRST);
    assert(pins[19] == LOW);
    queued.push_back(value);
}
struct FakeSerial {
    char command = 0;
    std::string log;
    void begin(int baud) { assert(baud == 115200); }
    bool available() { return command != 0; }
    int read() { int c = command; command = 0; return c; }
    void print(char c) { log += c; }
    void println(const char* text = "") { log += text; log += '\n'; }
};
inline FakeSerial Serial;
