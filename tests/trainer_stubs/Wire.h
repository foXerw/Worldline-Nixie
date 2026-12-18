#pragma once
#include <cassert>
#include <cstdint>
#include <vector>

struct FakeWire {
    int responding = 0;
    int address = 0;
    int writes = 0;
    std::vector<std::uint8_t> buffer, frame;
    bool begin(int data, int clock, int freq) {
        assert(data == 21 && clock == 22 && freq == 400000);
        return true;
    }
    void beginTransmission(int addr) { address = addr; buffer.clear(); }
    void write(std::uint8_t byte) { buffer.push_back(byte); }
    void write(const std::uint8_t* p, std::size_t n) { buffer.insert(buffer.end(), p, p+n); }
    int endTransmission() {
        assert(buffer.size() <= 32);
        if (address != responding) return 2;
        if (buffer.empty()) return 0;
        ++writes;
        if (buffer[0] == 0 && buffer.at(1) == 0x21) frame.clear();
        if (buffer[0] == 0x40) frame.insert(frame.end(), buffer.begin()+1, buffer.end());
        return 0;
    }
};
inline FakeWire Wire;
