// C++17. Inputs are two distinct positions. Packed pair is a | b<<6, a<b.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using U=uint64_t;
using I=unsigned;
using Clock=std::chrono::steady_clock;
constexpr U mask=(U(1)<<48)-1;
constexpr I g=0x70707, N=1128;
I atom[48],mirror[3][64];
uint16_t raw[N],action[2][N];
volatile U sink;
void need(bool ok){if(!ok)throw std::runtime_error("verification failed");}
I paircode(I a,I b){return std::min(a,b)|(std::max(a,b)<<6);}
I rankof(I p){I a=p&63,b=p>>6;return a*(95-a)/2+b-a-1;}
I step(I v){return (v<<1)^((v>>17)*g);}
I reflect(I v){return mirror[0][v&63]^mirror[1][(v>>6)&63]^mirror[2][v>>12];}
I tag(I p){return atom[p&63]^atom[p>>6];}
I phase(I p){
    I a=p&63,b=p>>6,d=b-a;
    if(d>24){a=b;d=48-d;}
    return d==8||d==20?(a+d/2)%16:16;
}
template<I m> I turn(I x,bool f){return f?(x?m-x:0):(x+1==m?0:x+1);}
I direct(I p,bool f){return paircode(turn<48>(p&63,f),turn<48>(p>>6,f));}
U reverse64(U x){
    x=((x&0x5555555555555555ULL)<<1)|((x>>1)&0x5555555555555555ULL);
    x=((x&0x3333333333333333ULL)<<2)|((x>>2)&0x3333333333333333ULL);
    x=((x&0x0f0f0f0f0f0f0f0fULL)<<4)|((x>>4)&0x0f0f0f0f0f0f0f0fULL);
    return __builtin_bswap64(x);
}
struct Word{
    static U build(I p){return (U(1)<<(p&63))|(U(1)<<(p>>6));}
    static U move(U w,bool f){return f?((w&1)|(reverse64(w)>>15 & mask)):((w<<1)&mask)|(w>>47);}
    static I read(U w){return paircode(__builtin_ctzll(w),63-__builtin_clzll(w));}
};
struct Position{
    static U build(I p){return p;}
    static U move(U w,bool f){return direct(w,f);}
    static I read(U w){return w;}
};
I fieldmul(I a,I b){
    I c=0;
    while(b){
        if(b&1)c^=a;
        a=(a<<1)^((a>>5)*67);
        b>>=1;
    }
    return c;
}
uint16_t letters[48],decode12[4096],table12[2][4096];
struct Cubic{
    static U build(I p){return letters[p&63]^letters[p>>6];}
    static U move(U w,bool f){return table12[f][w];}
    static I read(U w){return decode12[w];}
};
struct Index{
    static U build(I p){return rankof(p);}
    static U move(U w,bool f){return action[f][w];}
    static I read(U w){return raw[w];}
};
I sort4(I a,I b){return std::min(a,b)|(std::max(a,b)<<4);}
I crt(I r,I c){return c+16*(((r+24-c)%12)/4);}
I cell(I r,I c){
    constexpr I m[3][4]={{0,0,0,0},{0,1,2,3},{0,2,3,1}};
    return m[r>>2][c>>2];
}
I two(I a,I b,I c,I d){return cell(a,c)^cell(b,d);}
bool crossed(I a,I b,I c,I d,I t){
    return ((a^c)&3) || (!((a^d)&3) && two(a,b,c,d)!=t);
}
template<int kind> struct Chart{
    static U build(I p){
        I a=p&63,b=p>>6;
        I r=sort4(a%12,b%12),c=sort4(a%16,b%16);
        U t=kind==0?((a%12>b%12)!=(a%16>b%16) && a%12!=b%12 && a%16!=b%16):
            kind==1?phase(p):kind==3?two(a%12,b%12,a%16,b%16):tag(p);
        return r|(c<<8)|(t<<16);
    }
    static U move(U w,bool f){
        I a=turn<12>(w&15,f),b=turn<12>((w>>4)&15,f);
        I c=turn<16>((w>>8)&15,f),d=turn<16>((w>>12)&15,f);
        U t=w>>16;
        if constexpr(kind==0)t=(a==b||c==d)?0:t^(a>b)^(c>d);
        if constexpr(kind==1)t=t==16?16:turn<16>(t,f);
        if constexpr(kind==2)t=f?reflect(t):step(t);
        if constexpr(kind==3){
            bool cross=crossed(w&15,(w>>4)&15,(w>>8)&15,(w>>12)&15,t);
            t=cross?two(a,b,d,c):two(a,b,c,d);
        }
        return sort4(a,b)|(sort4(c,d)<<8)|(t<<16);
    }
    static I read(U w){
        I a=w&15,b=(w>>4)&15,c=(w>>8)&15,d=(w>>12)&15,t=w>>16;
        I p=paircode(crt(a,c),crt(b,d));
        if constexpr(kind==0)return t?paircode(crt(a,d),crt(b,c)):p;
        if constexpr(kind==3)return crossed(a,b,c,d,t)?paircode(crt(a,d),crt(b,c)):p;
        if((a^c)&3)return paircode(crt(a,d),crt(b,c));
        if(a==b||c==d||((a^d)&3))return p;
        return (kind==1?phase(p):tag(p))==t?p:paircode(crt(a,d),crt(b,c));
    }
};
constexpr I len=256, streams=4096;
std::array<bool,len> ops;
template<class Fn> double measure(U n,Fn fn){
    std::array<double,7> times{};
    for(auto &v:times){
        auto start=Clock::now();
        sink=fn();
        v=std::chrono::duration<double,std::nano>(Clock::now()-start).count()/n;
    }
    std::sort(times.begin(),times.end());return times[3];
}
template<class T> void run(const char* name,const std::vector<I>& inputs){
    for(I p:raw){
        U w=T::build(p);
        need(T::read(w)==p);
        for(bool f:{false,true})need(T::move(w,f)==T::build(direct(p,f)));
    }
    std::vector<U> v(inputs.size());
    auto build=measure(v.size(),[&](){
        U h=0;for(I i=0;i<v.size();i++){v[i]=T::build(inputs[i]);h+=v[i];}return h;});
    auto read=measure(v.size(),[&](){U h=0;for(U w:v)h+=T::read(w);return h;});
    auto frequent=measure(v.size(),[&](){
        U h=0;
        for(I i=0;i<v.size();i++)h+=T::read(T::move(T::build(inputs[i]),ops[i%len]));
        return h;});
    U once=sink;
    auto sustained=measure(streams*len,[&](){
        U h=0;
        for(I i=0;i<streams;i++){
            U w=T::build(inputs[i]);
            for(bool f:ops)w=T::move(w,f);
            h+=T::read(w);
        }
        return h;
    });
    std::cout<<name<<" "<<build<<" "<<read<<" "<<frequent<<" "<<once<<" "<<sustained<<" "<<sink<<"\n";
}
int main(){
    auto start=Clock::now();
    atom[0]=1;
    for(I i=1;i<48;i++)atom[i]=step(atom[i-1]);
    for(I k=0;k<3;k++)for(I v=0;v<64;v++)for(I j=0;j<6;j++)
        if((v>>j)&1)mirror[k][v]^=atom[(48-6*k-j)%48];
    auto mid=Clock::now();
    for(I a=0;a<48;a++)for(I b=a+1;b<48;b++){
        I p=paircode(a,b),i=rankof(p);need(i<N&&raw[i]==0);raw[i]=p;
        for(bool f:{false,true})action[f][i]=rankof(direct(p,f));
    }
    std::cout<<"setup ns polynomial, dense "<<std::chrono::duration<double,std::nano>(mid-start).count()<<" "
             <<std::chrono::duration<double,std::nano>(Clock::now()-mid).count()<<"\n";
    start=Clock::now();
    for(I a=0;a<48;a++)letters[a]=a|(fieldmul(a,fieldmul(a,a))<<6);
    for(I p:raw){
        U w=Cubic::build(p);
        need(!decode12[w]);
        decode12[w]=p;
        for(bool f:{false,true})table12[f][w]=Cubic::build(direct(p,f));
    }
    std::cout<<"setup ns cubic "<<std::chrono::duration<double,std::nano>(Clock::now()-start).count()<<"\n";
    I seed=7;
    auto draw=[&](){return seed=1664525u*seed+1013904223u;};
    for(auto &f:ops)f=(draw()>>29)==0;
    std::vector<I> inputs(1<<18);
    for(I &p:inputs)p=raw[(draw()>>8)%N];
    std::cout<<"name build_ns/input read_ns/input one_step_ns checksum sustained_ns/step checksum\n";
    run<Position>("pair",inputs);run<Index>("dense",inputs);run<Word>("word",inputs);run<Cubic>("cubic",inputs);
    run<Chart<0>>("matching",inputs);run<Chart<3>>("two_bit",inputs);run<Chart<1>>("phase",inputs);run<Chart<2>>("polynomial",inputs);
}
