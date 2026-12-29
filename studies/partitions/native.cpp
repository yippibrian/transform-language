// C++17. Two distinct markers on a 48-cycle. One turn followed by two counts.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using U = uint64_t;
using Id = uint16_t;
struct Pair {unsigned a,b;};
constexpr U parity0=0xf000f0000ff0ULL, parity1=0x0f00f0f00f00ULL;
unsigned tag(U w){
    return __builtin_parityll(w&parity0) + 2*__builtin_parityll(w&parity1);
}
unsigned point(unsigned x){
    constexpr unsigned t[3][4]={{0,0,0,0},{0,1,2,3},{0,2,3,1}};
    return t[(x%12)/4][(x%16)/4];
}
constexpr U mask=(U(1)<<48)-1;
constexpr U m12=1+(U(1)<<12)+(U(1)<<24)+(U(1)<<36);
constexpr U m16=1+(U(1)<<16)+(U(1)<<32);
U encode(Pair p){return (U(1)<<p.a)|(U(1)<<p.b);}
U spin(U w,unsigned k){return ((w<<k)|(w>>(48-k)))&mask;}
unsigned observe(U w){return __builtin_popcountll(w&m12)+4*__builtin_popcountll(w&m16);}
unsigned obs(Pair p){return (p.a%12==0)+(p.b%12==0)+4*((p.a%16==0)+(p.b%16==0));}
Pair rotate_pair(Pair p,unsigned k){return {(p.a+k)%48,(p.b+k)%48};}
void need(bool ok){if(!ok)throw std::runtime_error("mismatch");}
volatile U sink;
using Clock=std::chrono::steady_clock;
template<class F> void test(const char* name,F f){
    std::array<double,9> ms{};
    for(auto& time:ms){
        auto start=Clock::now();
        sink=f();
        time=std::chrono::duration<double,std::nano>(Clock::now()-start).count()/1048576;
    }
    std::sort(ms.begin(),ms.end());
    std::cout<<name<<" ns/item "<<ms[4]<<" checksum "<<sink<<"\n";
}
int main(){
    std::vector<Pair> p;
    Id rank[48][48]={};
    for(unsigned a=0;a<48;a++)for(unsigned b=a+1;b<48;b++){
        rank[a][b]=rank[b][a]=Id(p.size());
        p.push_back({a,b});
    }
    std::vector<U> words;
    std::vector<uint8_t> answers;
    std::vector<std::array<Id,48>> next(p.size());
    std::vector<std::array<uint8_t,48>> fused(p.size()), tags(p.size());
    auto start=Clock::now();
    for(unsigned i=0;i<p.size();i++){
        words.push_back(encode(p[i]));
        answers.push_back(obs(p[i]));
        for(unsigned k=0;k<48;k++){
            Pair q=rotate_pair(p[i],k);
            next[i][k]=rank[q.a][q.b];
            fused[i][k]=obs(q);
            tags[i][k]=point(q.a)^point(q.b);
        }
    }
    std::cout<<"preparation us "<<std::chrono::duration<double,std::micro>(Clock::now()-start).count()<<"\n";
    for(unsigned i=0;i<p.size();i++)for(unsigned k=0;k<48;k++){
        U w=spin(words[i],k);
        need(tags[i][k]==tag(w));
        need(tag(w)==(point(p[next[i][k]].a)^point(p[next[i][k]].b)));
        need(w==words[next[i][k]] && observe(w)==fused[i][k] && fused[i][k]==answers[next[i][k]]);
        for(unsigned j=0;j<48;j++)need(spin(w,j)==spin(words[i],(j+k)%48));
    }
    struct Input {Id i; unsigned char k;};
    std::vector<Input> inputs;
    uint32_t seed=43;
    auto draw=[&](){seed=1664525u*seed+1013904223u;return seed;};
    for(int i=0;i<1048576;i++){
        Id x=Id((draw()>>8)%1128);
        inputs.push_back({x,static_cast<unsigned char>((draw()>>8)%48)});
    }
    auto run=[&](const char* label,auto fn){
        test(label,[&](){U total=0;for(auto v:inputs)total+=fn(v.i,v.k);return total;});
    };
    run("tag after turn, coordinates",[&](Id i,unsigned k){auto q=rotate_pair(p[i],k);return point(q.a)^point(q.b);});
    run("tag after turn, word",[&](Id i,unsigned k){return tag(spin(words[i],k));});
    run("tag after turn, table",[&](Id i,unsigned k){return tags[i][k];});
    run("coordinate pair",[&](Id i,unsigned k){return obs(rotate_pair(p[i],k));});
    run("word from coordinates",[&](Id i,unsigned k){return observe(spin(encode(p[i]),k));});
    run("prepared word",[&](Id i,unsigned k){return observe(spin(words[i],k));});
    run("state table",[&](Id i,unsigned k){return answers[next[i][k]];});
    run("answer table",[&](Id i,unsigned k){return fused[i][k];});
}
