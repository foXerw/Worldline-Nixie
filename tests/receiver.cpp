#include "../firmware/review/receiver.hpp"
#include "../firmware/display.hpp"
#include <cassert>
#include <iostream>

using namespace review;
int main() {
    constexpr uint8_t vector[]="123456789";
    static_assert(crc16(vector,9)==0x29b1);
    Receiver r;
    constexpr auto w=fixture::reading("1.048596");
    auto p=packet(65535,w);
    auto next=packet(0,w);
    assert(!r.accept(p.data(),14,0,true));
    r.restart(65535,UINT32_MAX-10);
    assert(!r.poll(UINT32_MAX-9,true));
    assert(r.accept(p.data(),14,UINT32_MAX-1,true));
    assert(r.accept(next.data(),14,5,true));
    assert(r.selected()==w && r.poll(154,true));
    assert(!r.poll(155,true) && r.selected()==Word{});
    auto later=packet(1,w);
    assert(!r.accept(later.data(),14,156,true));
    r.restart(65535,0);
    assert(r.accept(p.data(),14,0,true));
    assert(!r.accept(p.data(),14,1,true) && r.selected()==Word{});
    for (int i=0;i<112;++i) {
        auto bad=p;
        bad[i/8]^=1u<<(i%8);
        r.restart(65535,0);
        assert(!r.accept(bad.data(),14,0,true));
    }
    for (int len : {0,1,13,15}) {
        r.restart(65535,0);
        assert(!r.accept(p.data(),len,0,true));
    }
    r.restart(65535,0);
    assert(r.accept(p.data(),14,1,true));
    assert(!r.poll(2,false) && r.selected()==Word{});
    assert(!r.accept(next.data(),14,3,true));
    unsigned rejected=0;
    for (unsigned i=1;i<=71;++i) {
        assert(legal(fixture::single(i)));
        for (unsigned j=i+1;j<=71;++j) {
            auto pair=fixture::single(i);
            pair[(j-1)/8]|=1u<<((j-1)%8);
            auto tube=[](unsigned n){return n<11 ? 1u : n==11 ? 2u : 3+(n-12)/10;};
            bool same=tube(i)==tube(j);
            auto check=packet(0,pair);
            r.restart(0,0);
            assert(r.accept(check.data(),14,1,true)==!same);
            rejected+=same;
        }
    }
    assert(rejected==315);
    auto spare=w;
    spare[8]|=128;
    auto bad=packet(0,spare);
    r.restart(0,0);
    assert(!r.accept(bad.data(),14,1,true));
    for(unsigned t=0;t<=wl::last_stop_ms;++t)
        assert(legal(fixture::encode(wl::jump("1.048596",t))));
    std::cout<<"PASS: 2485 pairs, 315 conflicts, 112 bit flips, timeout, lockout, wraparound\n";
}
