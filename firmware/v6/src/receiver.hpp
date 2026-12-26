#pragma once
#include "../../WorldlineTrainer/display.hpp"
#include <cstring>
namespace pod {
struct State {
    char target[9]="1.048596";
    uint32_t seed=0,elapsed=wl::last_stop_ms,light=95;
};
// Deliberately accept only the compact V5.6 state schema and field order.
inline bool parse(std::string_view s, State &result){
    auto take=[&](std::string_view p){
        if(s.substr(0,p.size())!=p)return false;
        s.remove_prefix(p.size());return true;
    };
    auto number=[&](uint32_t &v){
        size_t len=0;v=0;
        while(!s.empty() && s[0]>='0' && s[0]<='9'){
            uint32_t digit=s[0]-'0';
            if((len && !v) || v>(UINT32_MAX-digit)/10)return false;
            v=v*10+digit;s.remove_prefix(1);++len;
        }
        return len!=0;
    };
    State t;
    if(!take("{\"target\":\"") || s.size()<8 || !wl::worldline(s.substr(0,8))[1])return false;
    memcpy(t.target,s.data(),8);s.remove_prefix(8);
    uint32_t mute;
    if(!take("\",\"seed\":") || !number(t.seed) ||
       !take(",\"elapsed\":") || !number(t.elapsed) || t.elapsed>wl::last_stop_ms ||
       !take(",\"light\":") || !number(t.light) || t.light<25 || t.light>100 ||
       !take(",\"mute\":") || !number(mute) || mute>1 || s!="}")return false;
    result=t;return true;
}
struct Frame {
    char digits[8]={}; // Seven ASCII numerals plus NUL, never send a numeral to V2.
    uint8_t light;
};
struct Receiver {
    State s;
    uint32_t anchor=0;
    void update(const State &next,uint32_t now){
        auto progress=next.elapsed;
        if(s.seed==next.seed && !memcmp(s.target,next.target,8)){
            advance(now);
            if(progress<s.elapsed)progress=s.elapsed;
        }
        s=next;s.elapsed=progress;anchor=now;
    }
    void advance(uint32_t now){
        auto dt=now-anchor;
        auto remaining=wl::last_stop_ms-s.elapsed;
        s.elapsed+=dt<remaining?dt:remaining;
        anchor=now;
    }
    Frame sample(uint32_t now){
        advance(now);
        auto pins=wl::jump(s.target,s.elapsed,s.seed);
        Frame out{};out.light=s.light;
        for(unsigned i=0,j=0;i<8;++i)
            if(i!=1)out.digits[j++]='0'+(pins[i]-2)%10;
        return out;
    }
};
}
