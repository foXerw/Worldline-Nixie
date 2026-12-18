#include "../firmware/WorldlineLogic/WorldlineLogic.ino"
#include "../firmware/display.hpp"
#include <iostream>

void send(char c) {Serial.cmd=c; loop();}
int main() {
    unsigned id=0;
    for(unsigned i=0; i<8; ++i) {
        for(unsigned p=1; p<=13; ++p) {
            fixture::Frame frame{};
            frame[i]=p;
            if(wl::valid(frame)) assert(fixture::encode(frame)==fixture::single(++id));
            else assert(fixture::encode(frame)==zero);
        }
    }
    assert(id==71);
    chain.set();
    setup();
    send('c');
    assert(Serial.log.find("ECHO OK")!=std::string::npos);
    assert(pins[25] && lamps.none());
    send('w');
    assert(!pins[25] && lamps.count()==8);
    for(int ch : {1,11,21,25,39,46,60,67}) assert(lamps[ch-1]);
    assert(fixture::reading("1.048596")==fixture::encode(wl::worldline("1.048596")));
    assert(fixture::reading("1.04859x")==zero);
    auto f=wl::worldline("1.048596");
    f[1]=3;
    assert(fixture::encode(f)==zero);
    send('x');
    assert(pins[25] && lamps.none());
    now=UINT32_MAX-700;
    send('t');
    for(unsigned i=0; i<71; ++i) {
        assert(!pins[25] && lamps.count()==1 && lamps[i]);
        now+=400;
        loop();
    }
    assert(pins[25] && lamps.none());
    send('p');
    assert(!pins[25] && lamps.count()==1 && lamps[10]);
    now+=10000;
    loop();
    assert(pins[25] && lamps.none());
    for(int level : {0,1}) {
        stuck=level;
        send('w');
        assert(pins[25] && !active);
    }
    stuck=-1;
    for(brokenStage=0;brokenStage<72;brokenStage+=8) {
        send('t');
        assert(pins[25] && !active);
    }
    brokenStage=-1;
    send('w');
    assert(active);
    send('?');
    assert(pins[25] && lamps.none());
    std::cout<<"PASS: 71 channels, marker, stuck echo, broken links, rollover, stop\n";
}
