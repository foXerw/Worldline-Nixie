#pragma once
// Host study only. No hardware control, power sequencing or safety function.
#include "receiver.hpp"
#include <bitset>
#include <optional>

namespace study {
using Mask = std::bitset<96>; // index 0 = first device, HVOUT1
constexpr int slot(int channel) {
    return channel<=31 ? channel-1 : channel<=51 ? channel : channel+12;
}
constexpr int pj_pin(int output) {return output<=15 ? output+29 : output-15;}

inline std::optional<Mask> expand(const fixture::Word& word) {
    if (!review::legal(word)) return std::nullopt;
    Mask m;
    for (int n=1;n<=71;++n)
        m[slot(n)]=(word[(n-1)/8]>>((n-1)%8))&1;
    return m;
}

// Table 3-2: true means conducting. Only steady states are modeled.
inline Mask sinks(Mask latched,bool bl,bool pol) {
    if (!bl) return pol ? Mask{} : ~Mask{};
    return pol ? latched : ~latched;
}
} // namespace study
