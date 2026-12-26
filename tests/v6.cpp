#include "../firmware/v6/src/receiver.hpp"
#include <cassert>
#include <string>
#include <iostream>
using namespace pod;
std::string wire(std::string target, std::string seed="4294967295", int elapsed=0,int light=95,int mute=1){
    return "{\"target\":\""+target+"\",\"seed\":"+seed+",\"elapsed\":"+std::to_string(elapsed)+
           ",\"light\":"+std::to_string(light)+",\"mute\":"+std::to_string(mute)+"}";
}
int main(){
    Receiver rx;
    State state;
    assert(std::string(rx.sample(0).digits)=="1048596");
    for(auto bad:{wire("10571024"), wire("1.2.3456"),wire("0.571024","4294967296"),
         wire("0.571024","01"),wire("0.571024","3",1681),wire("0.571024","1",0,101),
         wire("0.571024","1",0,24),wire("0.571024","0",0,95,2),wire("0.571024")+"x"})
        assert(!parse(bad,state));
    auto good=wire("0.571024");
    for(size_t n=0;n<good.size();n++)assert(!parse(good.substr(0,n),state));
    assert(parse(good,state) && state.seed==UINT32_MAX);
    uint32_t start=UINT32_MAX-995;
    rx.update(state,start);
    for(unsigned ms=0;ms<=1700;ms++){
        if(ms==800)rx.update(state,start+ms); // stale duplicate cannot rewind
        auto f=rx.sample(start+ms);
        std::string display=f.digits;
        display.insert(1,".");
        assert(display[1]=='.' && wl::worldline(display)==wl::jump("0.571024",ms,state.seed));
    }
    assert(std::string(rx.sample(50000).digits)=="0571024");
    assert(parse(wire("0.000001","0",1680,25),state));
    rx.update(state,50001);
    assert(rx.sample(50001).light==25 && std::string(rx.sample(50001).digits)=="0000001");
    assert(parse(wire("1.048596","2",0,100),state));rx.update(state,50002);
    assert(parse(wire("9.999999","3",0,100),state));rx.update(state,50003);
    assert(std::string(rx.sample(52000).digits)=="9999999");
    std::cout<<"V6 packet, rollover, animation, hold and preemption OK\n";
}
