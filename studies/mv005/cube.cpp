// Three generators: quarter turns X,Y,Z on sign triples. All 36 pairs with repeats.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using I=unsigned;
using U=uint64_t;
using Clock=std::chrono::steady_clock;
void need(bool b){if(!b)throw std::runtime_error("mismatch");}
I pairid(I x,I y){return std::min(x,y)+8*std::max(x,y);}
int coord(I v,I i){return (v>>i&1)?1:-1;}
int chi(I v){return coord(v,0)*coord(v,1)*coord(v,2);}
I source(I i,I k){return i==k?k:3-i-k;}
int sign(I i,I k){return (k+1)%3==i?-1:1;}
I apply(I v,I k){
    I d=0;
    for(I i=0;i<3;i++)d|=I(sign(i,k)*coord(v,source(i,k))>0)<<i;
    return d;
}
I raw[36],generators[3][8];
uint8_t nextid[3][64];
struct Direct{
    static I make(I p){return p;}
    static I move(I p,I k){return pairid(generators[k][p&7],generators[k][p>>3]);}
    static I read(I p){return p;}
};
struct Table:Direct{
    static I move(I p,I k){return nextid[k][p];}
};
// Each nibble is either offset by four (split), a residue (mod 15),
// or two ternary digits (sum, cross), normalized from {-2,0,2}.
template<int mode>struct Feature{
    static inline uint8_t decode[4096];
    static inline uint8_t lane[2][16];
    static I make(I p){
        I w=0;
        for(I i=0;i<3;i++){
            I cell=0;int a=0,b=0;
            for(I v:{p&7,p>>3}){
                int x=coord(v,i),t=chi(v);
                if constexpr(mode==0){a+=x;b+=x*t;}
                if constexpr(mode==1)a+=x*(t>0?1:2);
                if constexpr(mode==2)a+=x*(t>0?1:4);
            }
            if constexpr(mode==0)cell=(a+2)/2+4*((b+2)/2);
            if constexpr(mode==1)cell=a+4;
            if constexpr(mode==2)cell=(a+15)%15;
            w|=cell<<(4*i);
        }
        return w;
    }
    static void init(){
        for(auto &x:decode)x=255;
        for(I p:raw){I w=make(p);need(decode[w]==255);decode[w]=p;}
        for(int s:{-1,1})for(int x=0;x<16;x++){
            int y=0;
            if constexpr(mode==0)y=(1+s*((x%4)-1))+4*(1-s*((x/4)-1));
            if constexpr(mode==1){
                const int f[9]={-2,-3,-4,1,0,-1,4,3,2};
                if(x<9)y=4+s*f[x];
            }
            if constexpr(mode==2)y=(60+s*4*x)%15;
            lane[s<0][x]=uint8_t(y);
        }
    }
    static I move(I w,I k){
        I d=0;
        for(I i=0;i<3;i++)d|=I(lane[sign(i,k)<0][(w>>(4*source(i,k)))&15])<<(4*i);
        return d;
    }
    static I read(I w){return decode[w];}
};
volatile U sink;
std::vector<I> inputs(1<<18),ops(256);
template<class F>double measure(I n,F f){
    std::array<double,9> ns{};
    for(double &x:ns){
        auto start=Clock::now();sink=f();
        x=std::chrono::duration<double,std::nano>(Clock::now()-start).count()/n;
    }
    std::sort(ns.begin(),ns.end());return ns[4];
}
template<class T>void bench(const char* name){
    for(I p:raw){
        need(T::read(T::make(p))==p);
        for(I k=0;k<3;k++)need(T::move(T::make(p),k)==T::make(Direct::move(p,k)));
    }
    std::vector<I> codes(inputs.size());
    auto build=measure(inputs.size(),[&](){U s=0;for(I i=0;i<inputs.size();i++){codes[i]=T::make(inputs[i]);s+=codes[i];}return s;});
    auto read=measure(inputs.size(),[&](){U s=0;for(I w:codes)s+=T::read(w);return s;});
    auto chain=measure(4096*256,[&](){U s=0;for(I i=0;i<4096;i++){
        I w=T::make(inputs[i]);
        for(I k:ops)w=T::move(w,k);
        s+=T::read(w);
    }return s;});
    std::cout<<name<<" "<<build<<" "<<read<<" "<<chain<<" "<<sink<<"\n";
}
int main(){
    I n=0;
    for(I k=0;k<3;k++)for(I v=0;v<8;v++)generators[k][v]=apply(v,k);
    for(I i=0;i<8;i++)for(I j=i;j<8;j++){
        I p=pairid(i,j);raw[n++]=p;
        for(I k=0;k<3;k++)nextid[k][p]=Direct::move(p,k);
    }
    Feature<0>::init();Feature<1>::init();Feature<2>::init();
    I seed=31;
    auto draw=[&](){seed=1664525u*seed+1013904223u;return seed>>8;};
    for(I &p:inputs)p=raw[draw()%36];
    for(I &k:ops)k=draw()%3;
    std::cout<<"cube build read chain_ns/step checksum\n";
    bench<Direct>("direct");bench<Table>("table");bench<Feature<0>>("moments");
    bench<Feature<1>>("split");bench<Feature<2>>("mod15");
}
