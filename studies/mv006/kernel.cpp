// Bounded synthetic replay only. All values and partial sums below 2^53.
// Histograms are doubles holding integers; planes are contiguous.
#include <vector>
#include <cstdint>
#include <algorithm>
#ifdef __ARM_NEON
#include <arm_neon.h>
#endif
using D=double;

// C[k]=sum_i A[i]R[k-i]. R is B with the requested frame parity applied.
extern "C" void direct(int n,const D* a,const D* b,int s,D* out){
    std::vector<D> r(4*n);
    for(int i=0;i<n;i++){
        int j=(n-s*i)%n;
        r[j]=r[j+n]=b[i]; r[2*n+j]=r[3*n+j]=-s*b[n+i];
    }
    std::fill(out,out+2*n,0.0);
    for(int i=0;i<n;i++){
        D x=a[i],u=a[n+i];
        if(x==0)continue;
        const D* y=r.data()+n-i;
        int k=0;
#ifdef __ARM_NEON
        for(;k+2<=n;k+=2){
            auto v=vld1q_f64(y+k);
            vst1q_f64(out+k,vfmaq_n_f64(vld1q_f64(out+k),v,x));
            auto z=vfmaq_n_f64(vld1q_f64(out+n+k),v,u);
            vst1q_f64(out+n+k,vfmaq_n_f64(z,vld1q_f64(y+2*n+k),x));
        }
#endif
        for(;k<n;k++){
            out[k]+=x*y[k];
            out[n+k]+=u*y[k]+x*y[2*n+k];
        }
    }
}
// Each signed delta is applied before reading the next, including when both sides change.
extern "C" void batch(int n,D* hist,D* cache,int count,const int64_t* edits,int planes,D* sums,D* mass){
    for(int i=0;i<count;i++){
        int side=int(edits[3*i]);
        auto x=edits[3*i+1]; D w=D(edits[3*i+2]);
        int p=int((x%n+n)%n);
        D *a=hist+side*2*n,*b=hist+(1-side)*2*n;
        for(int plane=0;plane<planes;plane++){
            int s=plane? -1:1;
            int base=side?(n-s*p)%n:p;
            int step=side?1:-s;
            D *c=cache+plane*2*n;
            D h=side?-s*x*w:x*w, sign=side?w:-s*w;
            // Two runs, each without modular arithmetic in the inner loop.
            int cut=step>0?n-base:base+1;
            for(int pass=0;pass<2;pass++){
                int lo=pass?cut:0,hi=pass?n:cut;
                int start=pass?(step>0?0:n-1):base;
                for(int j=lo;j<hi;j++){
                    int k=start+step*(j-lo);
                    c[k]+=w*b[j]; c[n+k]+=h*b[j]+sign*b[n+j];
                }
            }
        }
        sums[side]+=x*w;mass[side]+=w;a[p]+=w;a[n+p]+=x*w;
    }
}
