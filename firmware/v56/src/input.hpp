#pragma once
#include <stdint.h>
struct Contact {
    bool last=false, down=false;
    uint32_t changed=0;
    bool press(bool raw,uint32_t now){
        if(raw!=last){last=raw;changed=now;}
        if(raw==down || uint32_t(now-changed)<25)return false;
        down=raw;
        return down;
    }
};
struct Dial {
    int prev=-1,total=0;
    int step(int ab){
        static constexpr int8_t dir[]={0,1,-1,0,-1,0,0,1,1,0,0,-1,0,-1,1,0};
        if(prev>=0){
            if((prev^ab)==3) total=0;
            else total+=dir[prev*4+ab];
        }
        prev=ab;
        if(total>=4 || total<=-4){int v=total/4; total=0; return v;}
        return 0;
    }
};
// Short piezo ticks at launch and each digit lock. No delay loops.
inline int clickHz(uint32_t elapsed){
    if(elapsed<28)return 2550;
    if(elapsed<600 || elapsed>=1730)return 0;
    if(elapsed>=1680)return 3150;
    return (elapsed-600)%180<15?2350:0;
}
