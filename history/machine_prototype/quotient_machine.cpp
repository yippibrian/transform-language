// Exploratory compiled conventional baseline: same online/oracle/full policy,
// bounded nonnegative uint32 cyclic coordinate arrays, sparse convolution.
#include <cstdint>
#include <vector>
#include <numeric>
#include <algorithm>
#include <chrono>
using V=std::vector<uint32_t>;
using Clock=std::chrono::steady_clock;
enum {REQ,ROT,CONV,DROP,EMIT};
enum {GREEDY,JOIN,ORACLE,FULL};
static V fold(const V& a,int d) {
    V b(d,0); for(size_t i=0;i<a.size();++i)b[i%d]+=a[i]; return b;
}
static void apply(V& a,V& tmp,int op,int k) {
    int d=a.size(); k%=d; tmp.resize(d);
    for(int i=0;i<d;++i) {
        auto j=i-k; if(j<0)j+=d;
        tmp[i]=a[j]+(op==CONV?a[i]:0u);
    }
    a.swap(tmp);
}
extern "C" int run_machine(const uint32_t* input,int n,const int* events,int count,
 int policy,const uint8_t* allowed,int recover,int opmask,uint32_t* output,
 int* info,uint64_t* phases,int instrument) {
    // info: output length, recoveries, insufficient, denied, bound rejection,
    // current resolution, replayed operations, peak payload capacity bytes
    std::fill(info,info+8,0); std::fill(phases,phases+6,0);
    auto mark=[&](){return instrument?Clock::now():Clock::time_point{};};
    auto add=[&](int j,Clock::time_point t){if(instrument)phases[j]+=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-t).count();};
    auto t=mark();
    V source(input,input+n),state=source,tmp;
    uint64_t mass=std::accumulate(source.begin(),source.end(),uint64_t(0));
    if(mass>=0xffffffffull)return -1;
    std::vector<std::pair<int,int>> history;
    int d=n,oracle=1;bool started=false;
    if(policy==ORACLE)for(int i=0;i<count;++i)if(events[2*i]==REQ||events[2*i]==EMIT){int k=events[2*i+1];if(k>0&&k<=n&&n%k==0&&allowed[k])oracle=std::lcm(oracle,k);}
    add(0,t);
    auto memory=[&](){info[7]=std::max(info[7],int(4*(source.capacity()+state.capacity()+tmp.capacity())+sizeof(std::pair<int,int>)*history.capacity()));};
    memory();
    for(int ix=0;ix<count;++ix){
        int op=events[2*ix],k=events[2*ix+1];
        t=mark();
        if(op==REQ||op==EMIT){
            if(k<=0||k>n||n%k||!allowed[k]){++info[3];add(4,t);continue;}
            int want=(policy==FULL?n:policy==ORACLE?oracle:policy==JOIN && started?std::lcm(d,k):k);
            if(!allowed[want])want=k; // never broaden unlicensed chart
            bool needs=(d%want!=0);
            if(needs&&source.empty()){++info[2];add(4,t);continue;}
            if(needs&&!recover){++info[3];add(4,t);continue;}
            add(4,t);started=true;
            if(want!=d){
                t=mark();
                if(!needs){state=fold(state,want);add(2,t);}
                else{
                    state=fold(source,want);for(auto e:history)apply(state,tmp,e.first,e.second);
                    ++info[1];info[6]+=history.size();add(3,t);
                }
                d=want;
            }
            if(op==EMIT){t=mark();auto result=fold(state,k);std::copy(result.begin(),result.end(),output);info[0]=k;add(5,t);}
        } else if(op==DROP) {V{}.swap(source);add(4,t);}
        else if(op==ROT||op==CONV){
            if(!(opmask&(1<<op))){++info[3];add(4,t);continue;}
            if(op==CONV&&mass*2>=0xffffffffull){++info[4];add(4,t);continue;}
            add(4,t); t=mark(); apply(state,tmp,op,k);
            if(op==CONV)mass*=2;
            history.emplace_back(op,k);add(1,t);
        }
        memory();
    }
    info[5]=d;return 0;
}

extern "C" void prepared_many(const uint32_t* input,int d,const int* events,int count,int reps,uint32_t* output) {
    V a(d),tmp(d);
    for(int r=0;r<reps;++r){
        std::copy(input+r*d,input+(r+1)*d,a.begin());
        for(int i=0;i<count;++i)apply(a,tmp,events[2*i],events[2*i+1]);
        std::copy(a.begin(),a.end(),output+r*d);
    }
}
