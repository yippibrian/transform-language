#include <cstdint>
#include <algorithm>
using I=int64_t;
static void fold(const I* a,I* b,int d){std::fill(b,b+d,0); for(int i=0;i<48;i++) b[i%d]+=a[i];}
static void step(I* a,const I* k,int d){I b[48]={};for(int i=0;i<d;i++)for(int j=0;j<d;j++)b[(i+j)%d]+=a[i]*k[j];std::copy(b,b+d,a);}
extern "C" void run(const I* src,const I* kernels,I* out,int n,int mode){
 I k48[3][48],k24[3][24],k16[3][16];
 for(int j=0;j<3;j++){std::copy(kernels+j*48,kernels+(j+1)*48,k48[j]);fold(k48[j],k24[j],24);fold(k48[j],k16[j],16);}
 for(int i=0;i<n;i++){I* dst=out+i*52;const I* s=src+i*48;
 if(!mode){I a[48];std::copy(s,s+48,a);for(auto& k:k48)step(a,k,48);fold(a,dst,12);fold(a,dst+12,16);fold(a,dst+28,24);}
 else{I a[24],b[16];fold(s,a,24);fold(s,b,16);for(int j=0;j<3;j++){step(a,k24[j],24);step(b,k16[j],16);}for(int j=0;j<12;j++)dst[j]=a[j]+a[j+12];std::copy(b,b+16,dst+12);std::copy(a,a+24,dst+28);}
 }}
