#include <algorithm>
#include <array>
#include <vector>
#include <iostream>
#include <fstream>
#include <chrono>
#include <random>
#include <stdexcept>
#include <map>
using namespace std;
using U=uint64_t;using V=array<int,3>;
constexpr int L=128,S=300;
void check(bool b){if(!b)throw runtime_error("failed");}
vector<V> R;int mul[24][24],ax[24],turn[3],represent[3];
V rot(int f,V v){V o;for(int i=0;i<3;i++){int z=R[f][i];o[i]=z>0?v[z-1]:-v[-z-1];}return o;}
int idx(V v){auto i=find(R.begin(),R.end(),v);check(i!=R.end());return i-R.begin();}
void init(){
 V p={1,2,3};int parity=1;
 do{parity=1;for(int i=0;i<3;i++)for(int j=0;j<i;j++)if(p[i]<p[j])parity=-parity;
 for(int a:{1,-1})for(int b:{1,-1})R.push_back({a*p[0],b*p[1],a*b*parity*p[2]});
 }while(next_permutation(p.begin(),p.end()));
 for(int i=0;i<24;i++){ax[i]=abs(R[i][2])-1;represent[ax[i]]=i;
 for(int j=0;j<24;j++)mul[i][j]=idx(rot(i,R[j]));}
 turn[0]=idx({-2,1,3});turn[1]=idx({3,1,2});turn[2]=idx({1,-3,2});
 check(mul[turn[0]][turn[1]]!=mul[turn[1]][turn[0]]);
}
struct W{int x,f;V d;int c,e;};
U pack(W w){return U(w.x)|(U(w.f)<<9)|(U(w.d[0]+128)<<14)|(U(w.d[1]+128)<<23)|(U(w.d[2]+128)<<32)|(U(w.c)<<41)|(U(w.e)<<49);}
W unpack(U u){return {int(u&511),int(u>>9&31),{int(u>>14&511)-128,int(u>>23&511)-128,int(u>>32&511)-128},int(u>>41&255),int(u>>49)};}
int offsets[]={0,60,150},P[]={2,3,5};
W leaf(int x,int a,int s,bool exc=false){
 int m=(x>=60)+(x>=150),r=x%30,b=r%2,t=r/2%3,q=r/6,h=(x-offsets[m])/30;
 int e=(q+2*t+a+h+s)%3;
 if(exc)e=(e+1)%3;
 int n=(t+b+e+s)%3;
 int B=b^((t+q+s+e)&1),T=(t+(e==1?2:1)*b+h+a)%3,Q=(q*(1+e)+t+s+a)%5;
 int H=n==m?h:(s+q+e)%P[n];
 V d{};d[(e+b)%3]=t==2?-1:1;
 return {offsets[n]+B+2*T+6*Q+30*H,turn[e],d,int(n!=m),e};
}
W join(W a,W b){
 V v=rot(a.f,b.d);for(int j=0;j<3;j++)a.d[j]+=v[j];
 return {b.x,mul[a.f][b.f],a.d,a.c+b.c,b.e};
}
struct Q{int i,j,x,f;};
using Seeds=array<int,L>;
W raw(Q q,const Seeds&s){
 W w{q.x,q.f,{},0,0};
 for(int i=q.i;i<q.j;i++)w=join(w,leaf(w.x,ax[w.f],s[i]));
 return w;
}
template<int K,int B,class T>struct Model{
 Seeds s;vector<T> tab;
 static T store(W w){if constexpr(is_same_v<T,U>)return pack(w);else return w;}
 W get(int i,int x,int f)const{auto v=tab[(i*K+(K==3?ax[f]:f))*S+x];if constexpr(is_same_v<T,U>)return unpack(v);else return v;}
 void rebuild(int i){
 for(int f=0;f<K;f++)for(int x=0;x<S;x++){
  int a=K==3?represent[f]:f;
  W w{x,0,{},0,0};
  if constexpr(B==0){
   if(i<L){w=get(2*i,x,a);w=join(w,get(2*i+1,w.x,mul[a][w.f]));}
   else w=leaf(x,ax[a],s[i-L]);
  }else{
   for(int k=i*B;k<(i+1)*B;k++)w=join(w,leaf(w.x,ax[mul[a][w.f]],s[k]));
  }
  tab[(i*K+f)*S+x]=store(w);
 }}
 Model(Seeds z):s(z),tab((B?L/(B?B:1):2*L)*K*S){
 if constexpr(B==0){for(int i=2*L-1;i;i--)rebuild(i);}
 else for(int i=0;i<L/B;i++)rebuild(i);
 }
 void edit(int i,int v){s[i]=v;if constexpr(B==0){for(i+=L;i;i/=2)rebuild(i);}else rebuild(i/B);}
 W query(Q q)const{
 W w{q.x,q.f,{},0,0};
 auto use=[&](int i){w=join(w,get(i,w.x,w.f));};
 if constexpr(B==0){
 int z[10],k=0;
 for(int l=L+q.i,r=L+q.j;l<r;l/=2,r/=2){if(l&1)use(l++);if(r&1)z[k++]=--r;}
 while(k)use(z[--k]);
 }else{
 int i=q.i;
 for(;i<q.j&&i%B;i++)w=join(w,leaf(w.x,ax[w.f],s[i]));
 for(;i+B<=q.j;i+=B)use(i/B);
 for(;i<q.j;i++)w=join(w,leaf(w.x,ax[w.f],s[i]));
 }
 return w;}
 size_t bytes(){return sizeof(*this)+tab.capacity()*sizeof(T);}
};
struct Shared{
 Seeds s;vector<U> tab;
 Shared(Seeds z):s(z),tab(31*3*S){
 for(int seed=0;seed<31;seed++)for(int a=0;a<3;a++)for(int x=0;x<S;x++)tab[(seed*3+a)*S+x]=pack(leaf(x,a,seed));}
 void edit(int i,int v){s[i]=v;}
 W query(Q q)const{W w{q.x,q.f,{},0,0};
 for(int j=q.i;j<q.j;j++)w=join(w,unpack(tab[(s[j]*3+ax[w.f])*S+w.x]));
 return w;}
 size_t bytes(){return sizeof(*this)+tab.capacity()*sizeof(U);}
};
struct Raw{
 Seeds s;Raw(Seeds z):s(z){}
 W query(Q q)const{return raw(q,s);}
 void edit(int i,int v){s[i]=v;}
 size_t bytes(){return sizeof(*this);}
};
using C=chrono::steady_clock;
double ns(C::time_point t){return chrono::duration<double,nano>(C::now()-t).count();}
volatile U sink;
template<class M>void bench(string name,Seeds s,const vector<Q>&qs,int gap,const vector<U>&ref){
 vector<double> bs,ts,es;size_t bytes=0;
 for(int rep=0;rep<4;rep++){
 auto t=C::now();M m(s);bs.push_back(ns(t)/1e6);bytes=m.bytes();
 vector<U> got(qs.size());double edits=0;int ne=0;
 t=C::now();
 for(int i=0;i<int(qs.size());i++){
 if(i%gap==0){auto st=C::now();m.edit(ne*37%L,(ne*7+2)%31);edits+=ns(st);ne++;}
 got[i]=pack(m.query(qs[i]));}
 ts.push_back(ns(t)/qs.size());es.push_back(edits/ne/1000);
 check(got==ref);sink=got.back();}
 auto med=[](auto v){sort(v.begin()+1,v.end());return v[2];};
 cout<<name<<" "<<gap<<" "<<bytes<<" "<<med(bs)<<" "<<med(es)<<" "<<med(ts)<<endl;
}
int main(){
 init();mt19937 gen(901);Seeds s;for(int &v:s)v=gen()%31;
 vector<Q>qs;for(int k=0;k<16384;k++){int i=gen()%L,j=i+1+gen()%(L-i);qs.push_back({i,j,int(gen()%S),int(gen()%24)});}
 ofstream f("oracle.tsv");for(int v:s)f<<v<<" ";f<<endl;
 for(int i=0;i<512;i++){auto q=qs[i];auto w=raw(q,s);f<<q.i<<" "<<q.j<<" "<<q.x<<" "<<q.f<<" "<<w.x<<" "<<w.f<<" "<<w.d[0]<<" "<<w.d[1]<<" "<<w.d[2]<<" "<<w.c<<" "<<w.e<<endl;}
 cout<<"method gap bytes build_ms edit_us mixed_ns"<<endl;
 for(int gap:{128,4096}){
 Seeds z=s;vector<U>ref;int ne=0;
 for(int i=0;i<int(qs.size());i++){if(i%gap==0){z[ne*37%L]=(ne*7+2)%31;ne++;}ref.push_back(pack(raw(qs[i],z)));}
 bench<Shared>("shared",s,qs,gap,ref);
 bench<Raw>("raw",s,qs,gap,ref);
 bench<Model<3,1,U>>("leaf",s,qs,gap,ref);
 bench<Model<3,8,U>>("blocks",s,qs,gap,ref);
 bench<Model<3,0,W>>("native",s,qs,gap,ref);
 bench<Model<3,0,U>>("packed",s,qs,gap,ref);
 bench<Model<24,0,U>>("full",s,qs,gap,ref);}
 return 0;
}
