// Pair inputs are sorted residues packed as i | (j<<6), 0<=i<=j<48.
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
using Short=uint16_t;
constexpr I W=48,N=1176,L=256;
void need(bool x){if(!x)throw std::runtime_error("mismatch");}
I pairword(I x,I y){return std::min(x,y)|(std::max(x,y)<<6);}
I rankof(I p){I a=p&63;return a*(97-a)/2+(p>>6)-a;}
I e[W],log7[49];
unsigned char observations[N];
Short inverse[W][49],dense[N],nextID[2][N];
I plus7(I a,I b){return ((a%7+b%7)%7)+7*((a/7+b/7)%7);}
I times(I a,I b){
    I x=a%7,y=a/7,u=b%7,v=b/7;
    return (x*u+42-y*v)%7+7*((x*v+y*u)%7);
}
I packed(I a,I b){
    // lane 0: xu; lane 1: xv+yu; lane 2: yv. Maximum 72 < 128.
    I w=((a%7)+128*(a/7))*((b%7)+128*(b/7));
    return ((w&127)+42-(w>>14))%7+7*(((w>>7)&127)%7);
}
I fast(I a,I b){return a&&b?e[(log7[a]+log7[b])%48]:0;}
I moment(I p){return plus7(e[p&63],e[p>>6]);}
I turn(I i,bool f){return f?(48-i)%48:(i+1)%48;}
struct Pair{
    static I make(I p){return p;}
    static I read(I w){return w;}
    static I move(I w,bool f){return pairword(turn(w&63,f),turn(w>>6,f));}
    static I observe(I w){return moment(w);}
};
struct Rank{
    static I make(I p){return rankof(p);}
    static I read(I w){return dense[w];}
    static I move(I w,bool f){return nextID[f][w];}
    static I observe(I w){return observations[w];}
};
template<I (*product)(I,I)>struct Hybrid{
    static I make(I p){return (((p&63)+(p>>6))%48)|(moment(p)<<6);}
    static I read(I w){return inverse[w&63][w>>6];}
    static I move(I w,bool f){
        I a=w&63;
        return (f?(48-a)%48:(a+2)%48)|(product(w>>6,e[f?(48-a)%48:1])<<6);
    }
    static I observe(I w){return w>>6;}
};
using Field=Hybrid<times>;
I mod48(int64_t n){int r=int(n%48);return I(r<0?r+48:r);}
struct Lift{
    int64_t total;
    I sum;
    void apply(int s,int64_t d){
        I factor=e[mod48(d-(s<0?total:0))];
        sum=times(sum,factor);
        total=s*total+2*d;
    }
    I read()const{return inverse[mod48(total)][sum];}
    int64_t spin()const{
        I p=read();return (total-(p&63)-(p>>6))/48;
    }
};
int64_t floor48(int64_t n){return (n-mod48(n))/48;}
void auditLift(){
    for(I p:dense)for(int a:{-3,0,2})for(int b:{-1,0,3}){
        int64_t x=48*a+int(p&63),y=48*b+int(p>>6);
        for(int s:{-1,1})for(int d:{-97,-48,-1,0,1,47,48,97}){
            Lift t{x+y,moment(p)};
            t.apply(s,d);
            int64_t u=s*x+d,v=s*y+d;
            need(t.read()==pairword(mod48(u),mod48(v)));
            need(t.spin()==floor48(u)+floor48(v));
            need(t.sum==moment(t.read()));
        }
    }
}
std::array<bool,L> ops;
std::vector<I> input(1<<18);
volatile U sink;
template<class F>double timeit(I count,F f){
    std::array<double,9> ns{};
    for(auto &x:ns){
        auto start=Clock::now();sink=f();
        x=std::chrono::duration<double,std::nano>(Clock::now()-start).count()/count;
    }
    std::sort(ns.begin(),ns.end());
    return ns[4];
}
template<class T>void bench(const char* name){
    for(I p:dense){
        I w=T::make(p);
        need(T::read(w)==p && T::observe(w)==moment(p));
        for(bool f:{false,true})need(T::move(w,f)==T::make(Pair::move(p,f)));
    }
    std::vector<I> codes(input.size());
    double build=timeit(input.size(),[&](){U h=0;for(I i=0;i<input.size();i++){codes[i]=T::make(input[i]);h+=codes[i];}return h;});
    double read=timeit(input.size(),[&](){U h=0;for(auto w:codes)h+=T::read(w);return h;});
    double immediate=timeit(input.size(),[&](){U h=0;for(I i=0;i<input.size();i++)h+=T::read(T::move(T::make(input[i]),ops[i%L]));return h;});
    U first=sink;
    std::cout<<name<<" "<<build<<" "<<read<<" "<<immediate<<" "<<first;
    for(bool observe:{false,true}){
        double step=timeit(4096*L,[&](){U h=0;for(I i=0;i<4096;i++){
            I w=T::make(input[i]);
            for(bool f:ops){w=T::move(w,f);if(observe)h+=T::observe(w);}
            h+=T::read(w);
        }return h;});
        std::cout<<" "<<step<<" "<<sink;
    }
    std::cout<<"\n";
}
void liftbench(){
    for(bool hybrid:{false,true}){
        double step=timeit(4096*L,[&](){U h=0;for(I i=0;i<4096;i++){
            I p=input[i];
            int64_t x=int64_t(p&63)-144,y=int64_t(p>>6)+96;
            if(hybrid){
                Lift t{x+y,moment(p)};
                for(bool f:ops)t.apply(f?-1:1,f?0:1);
                h+=U(t.spin())*4096+t.read();
            }else{
                for(bool f:ops){x=f?-x:x+1;y=f?-y:y+1;}
                h+=U(floor48(x)+floor48(y))*4096+pairword(mod48(x),mod48(y));
            }
        }return h;});
        std::cout<<(hybrid?"lift_field":"lift_direct")<<" "<<step<<" "<<sink<<"\n";
    }
}
int main(){
    auto start=Clock::now();
    e[0]=1;
    for(I i=1;i<48;i++)e[i]=times(e[i-1],15); // 1+2j
    for(I i=0;i<48;i++)log7[e[i]]=i;
    need(e[24]!=1&&e[16]!=1&&times(e[47],15)==1);
    for(I i=0;i<49;i++)for(I j=0;j<49;j++)
        need(times(i,j)==packed(i,j)&&times(i,j)==fast(i,j));
    for(auto &r:inverse)for(auto &x:r)x=65535;
    for(I x=0;x<48;x++)for(I y=x;y<48;y++){
        I p=pairword(x,y),w=Field::make(p),i=rankof(p);
        need(i<N&&inverse[w&63][w>>6]==65535);
        inverse[w&63][w>>6]=p;dense[i]=p;observations[i]=moment(p);
        for(bool f:{false,true})nextID[f][i]=rankof(Pair::move(p,f));
    }
    std::cout<<"combined setup/check ns "<<std::chrono::duration<double,std::nano>(Clock::now()-start).count()<<"\n";
    auditLift();
    I seed=31;
    auto draw=[&](){seed=1664525u*seed+1013904223u;return seed;};
    for(auto &f:ops)f=(draw()>>29)==0;
    for(auto &p:input)p=dense[(draw()>>8)%N];
    std::cout<<"mode build read immediate checksum chain checksum observe_each checksum (ns)\n";
    bench<Pair>("pair");bench<Rank>("dense");bench<Field>("field");
    bench<Hybrid<packed>>("packed");bench<Hybrid<fast>>("log");
    liftbench();
}
