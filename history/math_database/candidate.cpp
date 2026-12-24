#define main prior_native_benchmark_main
#include "../native_alphabets/native.cpp"
#undef main
extern "C" void candidates(const uint32_t*a,const uint32_t*b,uint32_t*out,size_t n,int packed){
    if(packed)simd_packed(a,b,out,n);else simd_direct(a,b,out,n);
}
