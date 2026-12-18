#pragma once
// Host-only protocol model. No GPIO, power-control code, or safety guarantees.
#include "../WorldlineLogic/channels.hpp"
#include <cstddef>

namespace review {
using fixture::Word;
using Packet = std::array<uint8_t, 14>;

constexpr uint16_t crc16(const uint8_t* bytes, size_t n) {
    uint16_t crc = 0xffff;
    for (size_t i = 0; i < n; ++i) {
        crc ^= uint16_t(bytes[i]) << 8;
        for (unsigned j=0; j<8; ++j)
            crc = (crc & 0x8000) ? (crc << 1) ^ 0x1021 : crc << 1;
    }
    return crc;
}

constexpr Packet packet(uint16_t seq, Word w) {
    Packet p{0x41, uint8_t(seq>>8), uint8_t(seq)};
    for (unsigned i=0; i<w.size(); ++i) p[3+i]=w[i];
    auto crc=crc16(p.data(),12);
    p[12]=crc>>8;
    p[13]=uint8_t(crc);
    return p;
}

constexpr bool legal(const Word& word) {
    unsigned index=0;
    for (int width : {10,1,10,10,10,10,10,10}) {
        unsigned count=0;
        for (int n=0; n<width; ++n, ++index)
            count += (word[index/8] >> (index%8)) & 1;
        if (count>1) return false;
    }
    return !(word.back() & 0x80);
}

class Receiver {
    bool armed_=false, fresh_=false;
    uint16_t expected_=0;
    uint32_t last_=0;
    Word selected_{};
    bool trip() {
        armed_=fresh_=false;
        selected_={};
        return false;
    }
public:
    // Illustrative test values, not a real watchdog or a restart interlock.
    static constexpr uint32_t timeout=150;
    void restart(uint16_t expected, uint32_t now) {
        trip();
        expected_=expected;
        last_=now;
        armed_=true;
    }
    bool poll(uint32_t now, bool healthy) {
        if (!armed_ || !healthy || now-last_>=timeout) return trip();
        return fresh_;
    }
    bool accept(const uint8_t* p, size_t len, uint32_t now, bool healthy) {
        poll(now,healthy);
        if (!armed_ || !p || len!=14 || p[0]!=0x41 ||
            (p[1]*256u+p[2])!=expected_ ||
            crc16(p,12)!=(p[12]*256u+p[13])) return trip();
        Word w{};
        for (unsigned i=0; i<w.size(); ++i) w[i]=p[3+i];
        if (!legal(w)) return trip();
        selected_=w;
        ++expected_;
        last_=now;
        return fresh_=true;
    }
    Word selected() const {return selected_;}
};
} // namespace review
