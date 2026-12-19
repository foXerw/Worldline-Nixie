#include "../firmware/review/hv5530.hpp"
#include <cassert>
#include <iostream>

int main() {
    using namespace study;
    Mask used;
    for (int n=1;n<=71;++n) {
        auto word=fixture::single(n);
        auto frame=expand(word);
        assert(frame && frame->count()==1);
        int bit=slot(n);
        assert(!used[bit]);
        used.set(bit);
        // Three ideal 32-stage devices, previous stage 32 feeds stage 1.
        std::array<uint32_t,3> regs{~0u,~0u,~0u};
        for (int i=95;i>=0;--i) {
            uint32_t input=(*frame)[i];
            for (auto& r: regs) {
                auto carry=r>>31;
                r=(r<<1)|input;
                input=carry;
            }
        }
        for (int j=0;j<3;++j)
            assert(regs[j]==(j==bit/32 ? (1u<<(bit%32)) : 0u));
        std::cout<<n<<','<<1+bit/32<<','<<1+bit%32<<','<<pj_pin(1+bit%32)<<','<<96-bit<<'\n';
    }
    assert(used.count()==71 && (~used).count()==25);
    auto demo=expand(fixture::reading("1.048596")).value();
    assert(demo.count()==8);
    for (int i : {0,10,20,24,39,46,72,79}) assert(demo[i]);
    assert(sinks(demo,false,true).none());
    assert(sinks(demo,false,false).all());
    assert(sinks(demo,true,true)==demo);
    assert((sinks(demo,true,false)&used).count()==63);
    assert(expand({})->none());
    fixture::Word spare{};
    spare[8]=128;
    assert(!expand(spare));
    int conflicts=0;
    for(int a=1;a<=71;++a) for(int b=a+1;b<=71;++b) {
        auto w=fixture::single(a);
        w[(b-1)/8]|=1u<<((b-1)%8);
        auto tube=[](int i){return i<=10?1:i==11?2:3+(i-12)/10;};
        assert(expand(w).has_value()==(tube(a)!=tube(b)));
        conflicts+=!expand(w);
    }
    assert(conflicts==315);
}
