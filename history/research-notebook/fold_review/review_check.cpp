#include <cstdint>
#include <limits>
#include <cmath>
#include <memory>
#include <mutex>
#include <atomic>
#include <string>
#include <stdexcept>
#include <cassert>
#define main original_demo_main
#include "original.cpp"
#undef main
static FoldState from(int n,int w) { int r=(n%w+w)%w; return {(n-r)/w,r}; }
int main() {
 int f=0,p=0,t=0;
 for(int w=1;w<=20;++w) {
   FoldMachineCore c(w);
   for(int n=-40;n<=40;++n) for(int d=-10;d<=10;++d) {
     auto a=c.fold(from(n,w),d); assert(c.reconstruct(a)==n+d && 0<=a.residue && a.residue<w); ++f;
   }
   for(int u=1;u<=20;++u) {
     MultiWheelMachine mw({w,u},false);
     for(int n=-40;n<=40;++n) {assert(mw.project_residue(1,0,from(n,u))==from(n,w).residue);++p;}
   }
 }
 for(int w=1;w<=64;++w) { CoprimeChartAssets a(w);for(int r=0;r<w;++r){assert(a.snap(r)==snap_to_coprime(r,w));++t;}}
 std::cout<<"fold checks "<<f<<" projection checks "<<p<<" cached chart checks "<<t<<"\n";
 MultiWheelMachine m({12,60}); MultiWheelContext ctx(&m);
 MultiWheelState state{{from(4,12),from(4,60)}};
 std::vector<std::int64_t>d,c;
 ctx.set_use_coprime_charts_for_measurement(false);
 auto a=ctx.step(state,1,&d,&c);
 assert(c[0]==-2 && m.reconstruct_at_level(0,a.levels[0])==5);
 std::cout<<"flag disabled still curvature "<<c[0]<<"\n";
 ctx.set_correction_mode(CorrectionMode::PhysicalApply);
 auto b=ctx.step(state,1,&d,&c);
 assert(m.reconstruct_at_level(0,b.levels[0])==3 && m.reconstruct_at_level(1,b.levels[1])==5);
 auto drift=m.drift(0,1,b.levels[0],b.levels[1]);
 std::cout<<"physical correction coarse/fine 3/5 chart drift "<<drift<<" (reported post-generation pre-correction "<<d[0]<<")\n";
 assert(drift==0);
 MultiWheelMachine odd({5,10}), one({1,2});
 assert(odd.drift(0,1,from(3,5),from(1,10))==3);
 assert(one.drift(0,1,from(0,1),from(0,2))==1);
 assert(one.curvature(0,1,from(0,2),1)==1);
 std::cout<<"centered odd modulus 5: -2 becomes +3; modulus 1: zero becomes 1\n";
 MultiWheelMachine sieve({30});
 auto sh=sieve.sieve_shadow_map(0,{7});
 assert(sh[0] && !sh[5]);
 std::cout<<"nonfactor sieve p=7 at W=30: residue0 marked (n=30 is not divisible by 7); residue5 unmarked (n=35 divisible by 7)\n";
}
