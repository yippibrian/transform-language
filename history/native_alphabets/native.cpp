#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <gmp.h>
#include <immintrin.h>
#include <random>
#include <vector>
using U=uint64_t; using Q=__uint128_t;
constexpr U E64=(U(1)<<32)-1, P64=U(0)-E64;
constexpr Q E128=(Q(1)<<64)-1, P128=Q(0)-E128;
inline U red64(Q x){
    U lo=U(x), h=U(x>>64), a=uint32_t(h), b=h>>32;
    U v=lo-b; if(lo<b)v-=E64;
    U add=(a<<32)-a, r=v+add; if(r<v)r+=E64;
    return r>=P64?r-P64:r;
}
inline U red64_mask(Q x){
    U lo=U(x),h=U(x>>64),a=uint32_t(h),b=h>>32;
    U v=lo-b; v-=E64&-U(lo<b);
    U r=v+((a<<32)-a); r+=E64&-U(r<v);
    return r-(P64&-U(r>=P64));
}
inline U red64_wide(Q x){
    U lo=U(x),h=U(x>>64),a=uint32_t(h),b=h>>32;
    __int128 v=__int128(lo)+((a<<32)-a)-b;
    if(v<0)v+=P64;
    if(v>=P64)v-=P64;
    return U(v);
}
inline Q red128(U x0,U x1,U x2,U x3){
    Q lo=(Q(x1)<<64)|x0, b=x3,a=x2;
    Q v=lo-b; if(lo<b)v-=E128;
    Q add=(a<<64)-a,r=v+add; if(r<v)r+=E128;
    return r>=P128?r-P128:r;
}
inline Q mul128(Q a,Q b){
    U a0=a,a1=a>>64,b0=b,b1=b>>64;
    Q p00=Q(a0)*b0,p01=Q(a0)*b1,p10=Q(a1)*b0,p11=Q(a1)*b1;
    Q c=(p00>>64)+U(p01)+Q(U(p10));
    Q d=(p01>>64)+(p10>>64)+U(p11)+(c>>64);
    return red128(U(p00),U(c),U(d),U(p11>>64)+U(d>>64));
}
inline Q mulgmp(Q a,Q b){
    static_assert(GMP_NUMB_BITS==64 && sizeof(mp_limb_t)==8);
    mp_limb_t x[2]={U(a),U(a>>64)},y[2]={U(b),U(b>>64)},z[4],q[3],r[2];
    const mp_limb_t p[2]={1,~U(0)};
    mpn_mul_n(z,x,y,2);
    mp_size_t n=4; while(n>0&&!z[n-1])--n;
    if(n<2)return z[0];
    mpn_tdiv_qr(q,r,0,z,n,p,2);
    return (Q(r[1])<<64)|r[0];
}
extern "C" U test_red64(U lo,U hi){return red64((Q(hi)<<64)|lo);}
extern "C" U test_red64_mask(U lo,U hi){return red64_mask((Q(hi)<<64)|lo);}
extern "C" U test_red64_wide(U lo,U hi){return red64_wide((Q(hi)<<64)|lo);}
extern "C" void test_red128(U x0,U x1,U x2,U x3,U* out){Q r=red128(x0,x1,x2,x3);out[0]=r;out[1]=r>>64;}
extern "C" void test_mul128(U a0,U a1,U b0,U b1,U* out){Q r=mul128((Q(a1)<<64)|a0,(Q(b1)<<64)|b0);out[0]=r;out[1]=r>>64;}
extern "C" void test_gmp(U a0,U a1,U b0,U b1,U* out){Q r=mulgmp((Q(a1)<<64)|a0,(Q(b1)<<64)|b0);out[0]=r;out[1]=r>>64;}
// Whole 48-position quotient portfolio at B=16: four native residues.
// Applicability bound includes source and kernel nonnegative mass < 15.
constexpr U M12=(U(1)<<48)-1,M16=~U(0),M8=(U(1)<<32)-1,M4=65535;
constexpr U F32=(U(1)<<32)-(U(1)<<16)+1;
inline U red32(U x){
    U a=uint16_t(x>>32),b=x>>48;
    int64_t v=int64_t(uint32_t(x))+int64_t((a<<16)-a)-int64_t(b);
    if(v<0)v+=F32;if(U(v)>=F32)v-=F32;
    return U(v);
}
inline U mersenne48(Q x){U r=U(x&M12)+U(x>>48);return r>=M12?r-M12:r;}
inline U mersenne64(Q x){U lo=x,hi=x>>64,r=lo+hi;if(r<lo)r++;return r==M16?0:r;}
extern "C" int portfolio_step(U* s,const U*k,U mass,int hasg){
    if(s[4]>=15||mass>=15||(s[4]&&mass>14/s[4]))return 0;
    s[0]=mersenne48(Q(s[0])*k[0]);s[1]=mersenne64(Q(s[1])*k[1]);
    s[2]=red32(s[2]*k[2]);if(hasg)s[3]=red64(Q(s[3])*k[3]);s[4]*=mass;return 1;
}
extern "C" int portfolio_q24(const U*s,U*out){
    U a=s[0],b=s[1]%M8,f=s[2];
    if(a>=M12||s[1]>=M16||f>=F32||a%M4!=b%M4)return 0;
    int64_t delta=(int64_t(b)-int64_t(a))/int64_t(M4);
    int64_t k=delta%65537;if(k<0)k+=65537;
    Q r=Q(a)+Q(M12)*U(k);
    constexpr Q L=Q(M12)*65537;
    U z=U(r%F32); U c=(f+F32-z)%F32;
    Q result=r+L*red32(c*U(2863278763ULL));out[0]=result;out[1]=result>>64;return 1;
}
inline uint32_t circular_key(uint32_t a,uint32_t b){
    U p=U(a)*__builtin_bswap32(b);
    // reversal means correlation at field 3; fields 4..6 wrap onto 0..2
    return uint32_t(p)+uint32_t(p>>32);
}
inline uint32_t direct_key(uint32_t a,uint32_t b){
    uint32_t out=0;
    for(unsigned k=0;k<4;k++){
        unsigned s=0;
        // coefficient k in cyclic convolution with reversed b
        for(unsigned j=0;j<4;j++) s+=((a>>(8*j))&255)*((b>>(8*((3+j-k)&3)))&255);
        out|=s<<(8*k);
    }
    return out;
}
extern "C" uint32_t test_key(uint32_t a,uint32_t b){return circular_key(a,b);}
extern "C" U test_linear(uint32_t a,uint32_t b){return U(a)*__builtin_bswap32(b);}
// 40 meaningful bits, 64-bit slot: four octets + squared Euclidean norm.
inline U dbkey(uint32_t a){
    unsigned norm=0;for(int i=0;i<4;i++){unsigned v=(a>>(8*i))&255;norm+=v*v;}
    return U(a)|(U(norm)<<32);
}
inline unsigned closest(U a,U b){
    uint32_t c=circular_key(uint32_t(a),uint32_t(b));
    unsigned best=0;for(int k=0;k<4;k++)best=std::max(best,(c>>(8*k))&255);
    return unsigned(a>>32)+unsigned(b>>32)-2*best;
}
inline unsigned closest_ref(uint32_t a,uint32_t b){
    unsigned best=999;
    for(unsigned k=0;k<4;k++){
        unsigned score=0;
        for(unsigned j=0;j<4;j++){int d=int((a>>(8*j))&255)-int((b>>(8*((j+k)&3)))&255);score+=d*d;}
        best=std::min(best,score);
    }
    return best;
}
extern "C" unsigned test_distance(uint32_t a,uint32_t b){return closest(dbkey(a),dbkey(b));}
extern "C" U test_exhaustive(){
    std::array<uint32_t,4096> words;
    for(unsigned i=0;i<4096;i++){words[i]=0;for(int k=0;k<4;k++)words[i]|=((i>>(3*k))&7)<<(8*k);}
    U checks=0;for(auto a:words)for(auto b:words){
        if(circular_key(a,b)!=direct_key(a,b)||closest(dbkey(a),dbkey(b))!=closest_ref(a,b))return 0;
        checks++;
    }
    return checks;
}
using KeyFn=void(*)(const uint32_t*,const uint32_t*,uint32_t*,size_t);
__attribute__((noinline)) void scalar_keys(const uint32_t*a,const uint32_t*b,uint32_t*out,size_t n){
    for(size_t i=0;i<n;i++)out[i]=direct_key(a[i],b[i]);
}
__attribute__((noinline)) void packed_keys(const uint32_t*a,const uint32_t*b,uint32_t*out,size_t n){
    for(size_t i=0;i<n;i++)out[i]=circular_key(a[i],b[i]);
}
__attribute__((noinline)) void simd_direct(const uint32_t*a,const uint32_t*b,uint32_t*out,size_t n){
    const auto ones=_mm256_set1_epi16(1),mask=_mm256_set1_epi32(255);
    // Eight records per vector. maddubs sums pairs of byte products, madd sums four.
    size_t i=0; for(;i+8<=n;i+=8){
        auto aa=_mm256_loadu_si256((const __m256i*)(a+i));
        auto bb=_mm256_loadu_si256((const __m256i*)(b+i)); auto res=_mm256_setzero_si256();
        const int idx[4][4]={{3,0,1,2},{2,3,0,1},{1,2,3,0},{0,1,2,3}};
        for(int k=0;k<4;k++){
            alignas(32) unsigned char sh[32];
            for(int j=0;j<8;j++)for(int l=0;l<4;l++)sh[4*j+l]=4*(j%4)+idx[k][l];
            auto x=_mm256_shuffle_epi8(bb,_mm256_load_si256((const __m256i*)sh));
            auto dot=_mm256_madd_epi16(_mm256_maddubs_epi16(aa,x),ones);
            res=_mm256_or_si256(res,_mm256_sllv_epi32(_mm256_and_si256(dot,mask),_mm256_set1_epi32(8*k)));
        }
        _mm256_storeu_si256((__m256i*)(out+i),res);
    }
    for(;i<n;i++)out[i]=direct_key(a[i],b[i]);
}
__attribute__((noinline)) void simd_packed(const uint32_t*a,const uint32_t*b,uint32_t*out,size_t n){
    const auto rev=_mm256_setr_epi8(3,2,1,0,7,6,5,4,11,10,9,8,15,14,13,12,3,2,1,0,7,6,5,4,11,10,9,8,15,14,13,12);
    size_t i=0; for(;i+8<=n;i+=8){
        auto aa=_mm256_loadu_si256((const __m256i*)(a+i));
        auto bb=_mm256_shuffle_epi8(_mm256_loadu_si256((const __m256i*)(b+i)),rev);
        auto e=_mm256_mul_epu32(aa,bb);
        auto o=_mm256_mul_epu32(_mm256_srli_epi64(aa,32),_mm256_srli_epi64(bb,32));
        e=_mm256_add_epi32(e,_mm256_srli_epi64(e,32));
        o=_mm256_add_epi32(o,_mm256_srli_epi64(o,32));
        auto r=_mm256_blend_epi32(e,_mm256_slli_epi64(o,32),0xaa);
        _mm256_storeu_si256((__m256i*)(out+i),r);
    }
    for(;i<n;i++)out[i]=circular_key(a[i],b[i]);
}
using ScanFn=void(*)(const uint32_t*,uint32_t,const uint32_t*,uint32_t*,size_t);
__attribute__((noinline)) void fused_direct(const uint32_t*a,uint32_t query,const uint32_t*norms,uint32_t*out,size_t n){
    const auto ones=_mm256_set1_epi16(1);
    const auto b0=_mm256_set1_epi32(query);
    const auto b1=_mm256_set1_epi32(std::rotl(query,8));
    const auto b2=_mm256_set1_epi32(std::rotl(query,16));
    const auto b3=_mm256_set1_epi32(std::rotl(query,24));
    size_t i=0;for(;i+8<=n;i+=8){
        auto aa=_mm256_loadu_si256((const __m256i*)(a+i));
        auto d0=_mm256_madd_epi16(_mm256_maddubs_epi16(aa,b0),ones);
        auto d1=_mm256_madd_epi16(_mm256_maddubs_epi16(aa,b1),ones);
        auto d2=_mm256_madd_epi16(_mm256_maddubs_epi16(aa,b2),ones);
        auto d3=_mm256_madd_epi16(_mm256_maddubs_epi16(aa,b3),ones);
        auto best=_mm256_max_epu32(_mm256_max_epu32(d0,d1),_mm256_max_epu32(d2,d3));
        auto sum=_mm256_loadu_si256((const __m256i*)(norms+i));
        _mm256_storeu_si256((__m256i*)(out+i),_mm256_sub_epi32(sum,_mm256_slli_epi32(best,1)));
    }
    for(;i<n;i++)out[i]=closest_ref(a[i],query);
}
__attribute__((noinline)) void fused_packed(const uint32_t*a,uint32_t query,const uint32_t*norms,uint32_t*out,size_t n){
    auto b=_mm256_set1_epi32(__builtin_bswap32(query));
    auto mask=_mm256_set1_epi32(255);size_t i=0;
    for(;i+8<=n;i+=8){
        auto aa=_mm256_loadu_si256((const __m256i*)(a+i));
        auto e=_mm256_mul_epu32(aa,b);
        auto o=_mm256_mul_epu32(_mm256_srli_epi64(aa,32),b);
        e=_mm256_add_epi32(e,_mm256_srli_epi64(e,32));
        o=_mm256_add_epi32(o,_mm256_srli_epi64(o,32));
        auto r=_mm256_blend_epi32(e,_mm256_slli_epi64(o,32),0xaa);
        auto best=_mm256_max_epu32(_mm256_max_epu32(_mm256_and_si256(r,mask),_mm256_and_si256(_mm256_srli_epi32(r,8),mask)),_mm256_max_epu32(_mm256_and_si256(_mm256_srli_epi32(r,16),mask),_mm256_srli_epi32(r,24)));
        auto sum=_mm256_loadu_si256((const __m256i*)(norms+i));
        _mm256_storeu_si256((__m256i*)(out+i),_mm256_sub_epi32(sum,_mm256_slli_epi32(best,1)));
    }
    for(;i<n;i++)out[i]=closest_ref(a[i],query);
}
// Independent scalar input layout, four bytes per record, native numeric storage same on little endian.
static U digest(const std::vector<uint32_t>&v){U s=0;for(auto x:v)s+=x;return s;}
template<typename Fn> double measure(Fn f,int trials=9){
    std::vector<double> t; for(int i=0;i<trials;i++){auto start=std::chrono::steady_clock::now(); f();auto end=std::chrono::steady_clock::now();t.push_back(std::chrono::duration<double,std::nano>(end-start).count());}
    std::sort(t.begin(),t.end());return t[t.size()/2];
}
template<class T,class F> __attribute__((noinline)) void chain(std::vector<T>&x,const std::vector<T>&a,int rounds,F f){
    for(int k=0;k<rounds;k++)for(size_t i=0;i<x.size();i++)x[i]=f(x[i],a[i]);
}
static volatile U sink;
int main(){
    static_assert(std::endian::native==std::endian::little);
    std::mt19937_64 rng(20261224);
    size_t n=1<<16; int rounds=32;
    std::vector<U> x(n),y(n),w(n),ref(n); std::vector<Q> xx(n),yy(n),ww(n),rr(n);
    for(size_t i=0;i<n;i++){x[i]=rng()%P64;y[i]=rng()%P64;xx[i]=((Q(rng())<<64)|rng())%P128;yy[i]=((Q(rng())<<64)|rng())%P128;}
    ref=x;chain(ref,y,rounds,[](U a,U b){return U(Q(a)*b%P64);});
    rr=xx;chain(rr,yy,rounds,[](Q a,Q b){return mulgmp(a,b);});
    auto b64=[&](const char*name,auto fn){double ns=measure([&]{w=x;chain(w,y,rounds,fn);sink=w[0];});if(w!=ref)std::abort();printf("%s %.3f ns/mul (includes state reset)\n",name,ns/(n*rounds));};
    b64("F constant %",[](U a,U b){return U(Q(a)*b%P64);});
    b64("F shift reduction",[](U a,U b){return red64(Q(a)*b);});
    b64("F mask reduction",[](U a,U b){return red64_mask(Q(a)*b);});
    b64("F signed wide reduction",[](U a,U b){return red64_wide(Q(a)*b);});
    auto b128=[&](const char*name,auto fn){double ns=measure([&]{ww=xx;chain(ww,yy,rounds,fn);sink=U(ww[0]);});if(ww!=rr)std::abort();printf("%s %.3f ns/mul (includes state reset)\n",name,ns/(n*rounds));};
    b128("G GMP mpn multiply/remainder",[](Q a,Q b){return mulgmp(a,b);});
    b128("G 4 native products + shift reduction",[](Q a,Q b){return mul128(a,b);});
    // latency of one evolving value, not instruction latency in isolation
    U va=1234567890123ULL;Q qa=(Q(va)<<64)|va;
    auto l64=[&](const char*name,auto f){U v=0;double ns=measure([&]{v=va;for(int k=0;k<1000000;k++)v=f(v,y[k&(n-1)]);sink=v;});printf("%s dependent %.3f ns/mul\n",name,ns/1000000);return v;};
    auto l128=[&](const char*name,auto f){Q v=0;double ns=measure([&]{v=qa;for(int k=0;k<1000000;k++)v=f(v,yy[k&(n-1)]);sink=U(v);});printf("%s dependent %.3f ns/mul\n",name,ns/1000000);return v;};
    if(l64("F %",[](U a,U b){return U(Q(a)*b%P64);})!=l64("F fold",[](U a,U b){return red64(Q(a)*b);}))std::abort();
    if(l64("F mask",[](U a,U b){return red64_mask(Q(a)*b);})!=l64("F wide",[](U a,U b){return red64_wide(Q(a)*b);}))std::abort();
    if(l128("G GMP",[](Q a,Q b){return mulgmp(a,b);})!=l128("G fold",[](Q a,Q b){return mul128(a,b);}))std::abort();
    std::vector<uint32_t> ka(n),kb(n),out(n),truth(n),extracted(n*4);
    std::vector<unsigned char> raw_a(n*4),raw_b(n*4);
    for(size_t i=0;i<n*4;i++){raw_a[i]=rng()%8;raw_b[i]=rng()%8;}
    auto prep=[&]{std::memcpy(ka.data(),raw_a.data(),n*4);std::memcpy(kb.data(),raw_b.data(),n*4);};
    prep();scalar_keys(ka.data(),kb.data(),truth.data(),n);
    printf("key construct copy %.3f ns/pair (validated 0..7 bytes)\n",measure([&]{prep();sink=ka[n/3];})/n);
    for(auto [name,f]:std::array<std::pair<const char*,KeyFn>,4>{{{"compiled coordinate",scalar_keys},{"compiled packed",packed_keys},{"AVX2 coordinate madd",simd_direct},{"AVX2 packed multiply",simd_packed}}}){
        auto fn=[&]{f(ka.data(),kb.data(),out.data(),n);sink=out[n/3];};fn();if(out!=truth){printf("mismatch %s\n",name);return 1;}
        printf("%s prepared %.3f ns/pair ",name,measure(fn)/n);
        auto extract=[&]{for(size_t i=0;i<n;i++)for(int k=0;k<4;k++)extracted[4*i+k]=(out[i]>>(8*k))&255;};
        printf("end-to-end + u32 outputs %.3f ns/pair\n",measure([&]{prep();fn();extract();sink=extracted[n/3];})/n);
        for(size_t i=0;i<n;i++)for(int k=0;k<4;k++)if(extracted[4*i+k]!=((truth[i]>>(8*k))&255))std::abort();
    }
    std::vector<U> records(n);std::vector<uint32_t> distances(n),wanted(n);
    const uint32_t query=kb[0];const U querykey=dbkey(query);
    auto create_db=[&]{for(size_t i=0;i<n;i++)records[i]=dbkey(ka[i]);};
    auto direct_scan=[&]{for(size_t i=0;i<n;i++)distances[i]=closest_ref(ka[i],query);sink=distances[n/3];};
    auto packed_scan=[&]{for(size_t i=0;i<n;i++)distances[i]=closest(records[i],querykey);sink=distances[n/3];};
    create_db();direct_scan();wanted=distances;packed_scan();if(distances!=wanted)std::abort();
    printf("DB build 64-bit slots with norm %.3f ns/record\n",measure([&]{create_db();sink=records[n/3];})/n);
    printf("DB native coordinate direct distance %.3f ns/record\n",measure(direct_scan)/n);
    printf("DB packed distance prepared %.3f ns/record, cold including build %.3f ns/record\n",measure(packed_scan)/n,measure([&]{create_db();packed_scan();})/n);
    // SIMD comparison: conventional precomputed coordinate norms allowed too.
    std::vector<uint32_t> queries(n,query),norms(n);
    for(size_t i=0;i<n;i++)norms[i]=unsigned(records[i]>>32)+unsigned(querykey>>32);
    auto score=[&]{for(size_t i=0;i<n;i++){unsigned best=0;for(int k=0;k<4;k++)best=std::max(best,(out[i]>>(8*k))&255);distances[i]=norms[i]-2*best;}sink=distances[n/3];};
    for(auto [name,f]:std::array<std::pair<const char*,KeyFn>,2>{{{"AVX2 coordinate + norms",simd_direct},{"AVX2 packed + norms",simd_packed}}}){
        auto scan=[&]{f(ka.data(),queries.data(),out.data(),n);score();};scan();if(distances!=wanted)std::abort();
        printf("DB %s prepared %.3f ns/record (query broadcasts and norms precomputed)\n",name,measure(scan)/n);
    }
    for(auto [name,f]:std::array<std::pair<const char*,ScanFn>,2>{{{"AVX2 fused coordinate",fused_direct},{"AVX2 fused packed",fused_packed}}}){
        auto scan=[&]{f(ka.data(),query,norms.data(),distances.data(),n);sink=distances[n/3];};
        scan();if(distances!=wanted)std::abort();
        printf("DB %s prepared %.3f ns/record (precomputed norms)\n",name,measure(scan)/n);
    }
    printf("key extraction separately %.3f ns/pair, digest %llu\n",measure([&]{for(size_t i=0;i<n;i++)for(int k=0;k<4;k++)extracted[4*i+k]=(out[i]>>(8*k))&255;sink=extracted[n/3];})/n,(unsigned long long)digest(out));
}
