#include <vector>
extern "C" void add(int n,int start,int count,const double*a,const double*b,double*o){
 std::vector<double> v(6*n);
 for(int j=0;j<3;j++)for(int i=0;i<n;i++)v[2*n*j+i]=v[2*n*j+n+i]=b[j*n+(n-i)%n];
 for(int i=start;i<start+count;i++){
  const double *y=v.data()+n-i;
  double c=a[i],u=a[n+i],s=a[2*n+i];
  #pragma clang loop vectorize(enable)
  for(int k=0;k<n;k++){
   o[k]+=c*y[k];
   o[n+k]+=u*y[k]-c*y[2*n+k];
   o[2*n+k]+=s*y[k]-2*u*y[2*n+k]+c*y[4*n+k];
  }
 }
}
