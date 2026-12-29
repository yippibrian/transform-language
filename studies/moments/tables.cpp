#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdint>
#include <random>
#include <vector>
#include <chrono>
#include <stdexcept>
using namespace std;
using U=uint32_t;
using T=chrono::steady_clock;
volatile uint64_t sink;
template<class F> double bench(F f,int count=1){
 double ts[5];
 for(double &t:ts){auto start=T::now();sink=f();t=chrono::duration<double,nano>(T::now()-start).count()/count;}
 sort(ts,ts+5);return ts[2];
}
U power(U e){U a=11,v=1;while(e){if(e&1)v=v*a%769;a=a*a%769;e>>=1;}return v;}
U pack(U x,U y){return x|(y<<10)|((x%12)<<20)|((x%16)<<24);}
int main(){
 array<U,768> tab{};
 auto regen=[&](){U y=1;for(U i=0;i<768;i++){tab[i]=pack(i,y);y=y*11%769;}return tab[767];};
 double rt=bench(regen);
 for(U i=0;i<768;i++)if(tab[i]!=pack(i,power(i))||(i&&power(i)==1))throw runtime_error("root");
 printf("codebook bytes %zu, regenerate ns %.1f\n",sizeof(tab),rt);
 mt19937 rng(101);
 for(U n:{192u,4096u}){
  const U seed[]={1,7,19,5,31,13,13,31,5,19,7,1};
  vector<U> p(n),full(n*n),tile(n*n),row(n);
  auto init=[&](){p[0]=0;for(U i=1;i<n;i++)p[i]=(p[i-1]+seed[(i-1)%12])%768;return p.back();};
  auto prefix=bench(init);
  auto d=[&](U i,U j){return (768+p[j]-p[i])%768;};
  auto addr=[&](U i,U j){return ((i/16)*(n/16)+j/16)*256+(i%16)*16+j%16;};
  auto build=[&](){for(U i=0;i<n;i++)for(U j=0;j<n;j++)full[i*n+j]=tab[d(i,j)];return full.back();};
  auto block=[&](){for(U i=0;i<n;i+=16)for(U j=0;j<n;j+=16)for(U a=i;a<i+16;a++)for(U b=j;b<j+16;b++)tile[addr(a,b)]=tab[d(a,b)];return tile.back();};
  auto b1=bench(build),b2=bench(block);
  for(U i=0;i<n;i++)for(U j=0;j<n;j++)if(full[i*n+j]!=tile[addr(i,j)])throw runtime_error("tile");
  printf("N %u prefix ns %.1f matrix bytes %zu row-major build ms %.3f tiled ms %.3f\n",n,prefix,full.size()*4,b1/1e6,b2/1e6);
  for(int mode=0;mode<4;mode++){
   const U Q=262144;vector<pair<U,U>> queries;
   for(U k=0;k<Q;k++){
    U i=rng()%n,j=rng()%n;
    if(mode==1){i=k/n%n;j=k%n;}
    if(mode==2){i=k%n;j=k/n%n;}
    if(mode==3){i=k/256%(n/16)*16+k%256/16;j=k/4096%(n/16)*16+k%16;}
    queries.emplace_back(i,j);
   }
   uint64_t ref=0;for(auto [i,j]:queries)ref+=full[i*n+j];
   auto run=[&](auto get){return bench([&](){uint64_t z=0;for(auto [i,j]:queries)z+=get(i,j);
     if(z!=ref)throw runtime_error("query");return z;},Q);};
   printf("mode %d ns/request full tile compact power seed-only lazy ",mode);
   printf("%.2f ",run([&](U i,U j){return full[i*n+j];}));
   printf("%.2f ",run([&](U i,U j){return tile[addr(i,j)];}));
   printf("%.2f ",run([&](U i,U j){return tab[d(i,j)];}));
   printf("%.2f ",run([&](U i,U j){U x=d(i,j);return pack(x,power(x));}));
   auto at=[&](U x){return (152*(x/12)+p[x%12])%768;};
   printf("%.2f ",run([&](U i,U j){return tab[(768+at(j)-at(i))%768];}));
   U last=n;
   auto lazy=[&](U i,U j){if(last!=i){for(U h=0;h<n;h++)row[h]=tab[d(i,h)];last=i;}return row[j];};
   printf("%.2f\n",run(lazy));
  }
 }
}
