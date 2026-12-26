#include "../firmware/v56/src/input.hpp"
#include <cassert>
int main(){
    Contact key;
    assert(!key.press(true,0) && !key.press(false,5));
    assert(!key.press(true,10) && !key.press(true,34));
    assert(key.press(true,35) && !key.press(true,5000));
    assert(!key.press(false,5001) && !key.press(false,5030) && !key.down);
    assert(!key.press(true,0xfffffff0) && key.press(true,10));
    Dial d;
    assert(!d.step(3) && !d.step(2) && !d.step(3));
    assert(!d.step(2) && !d.step(0) && !d.step(1) && d.step(3)==1);
    assert(!d.step(1) && !d.step(0) && !d.step(2) && d.step(3)==-1);
    assert(!d.step(0) && !d.total);
    int clicks=0;
    for(int i=0;i<1800;i++) clicks+=clickHz(i)>0 && (!i || !clickHz(i-1));
    assert(clicks==8 && !clickHz(1730));
}
