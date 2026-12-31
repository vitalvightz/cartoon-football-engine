#include "practice/mind/sight.hpp"
#include "practice/mind/guess.hpp"
#include <iostream>
#include <iomanip>
#include <cmath>
using namespace mind;
int main() {
    float x,y,vx,vy,tx,ty,doubt;
    std::cout << std::setprecision(8);
    while (std::cin>>x>>y>>vx>>vy>>tx>>ty>>doubt) {
        const float carry=carries(1), fade=1-carry/KEEPS;
        const float px=x+vx*carry, py=y+vy*carry;
        const float distance=std::hypot(tx-px,ty-py);
        const float t0=soon(x,y,vx,vy,tx,ty,ORDINARY.top,ORDINARY.accel);
        const float t1=soon(px,py,vx*fade,vy*fade,tx,ty,ORDINARY.top,ORDINARY.accel);
        std::cout<<distance<<' '<<t0<<' '<<t1<<' '<<out_by(t1,doubt+strays_by(1))<<'\n';
    }
}
