#pragma once
#include <cassert>
#include <cstdint>
#include <bitset>
#include <string>

constexpr int INPUT_PULLDOWN=4,INPUT_PULLUP=1,OUTPUT=2,LOW=0,HIGH=1;
inline uint32_t now=0;
inline uint32_t millis() {return now;}
inline void delayMicroseconds(unsigned) {}
inline int pins[40]{};
inline std::bitset<72> chain, lamps;
inline int stuck=-1, brokenStage=-1;
inline void pinMode(int p,int mode) { if(mode==INPUT_PULLUP) pins[p]=HIGH; }
inline int digitalRead(int p) {
    assert(p==32);
    return stuck<0 ? int(chain[71]) : stuck;
}
inline void digitalWrite(int p,int value) {
    if(p==18 && value && !pins[p]) {
        assert(pins[25]);
        chain<<=1;
        chain[0]=pins[23];
        if(brokenStage>=0) chain[brokenStage]=false;
    }
    if(p==19 && value && !pins[p]) {
        assert(pins[25]);
        lamps=chain;
    }
    pins[p]=value;
}
struct SerialStub {
    char cmd=0;
    std::string log;
    void begin(int baud) {assert(baud==115200);}
    int available() {return cmd!=0;}
    int read() {auto c=cmd; cmd=0; return c;}
    void println(const char* s) {log+=s;}
    void printf(const char*,unsigned) {}
};
inline SerialStub Serial;
