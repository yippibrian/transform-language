#include <array>
#include <vector>
#include <chrono>
#include <algorithm>
#include <iostream>
#include <random>
#include <numeric>
#include <stdexcept>
using namespace std;
using U=unsigned;
constexpr int L=128,G=6;
int ns[]={24,36,48,72,144,216,360};
int N(int i){return ns[i%7];}
struct Row{int r,a,b,t,x,y,h;};
struct Native{
 uint8_t r,a,b; int16_t t,x,y,h;
 Native()=default;
 Native(Row w):r(w.r),a(w.a),b(w.b),t(w.t),x(w.x),y(w.y),h(w.h){}
 operator Row()const{return {r,a,b,t,x,y,h};}
};
struct Word{uint64_t v;
 Word(Row w):v(uint64_t(w.r)|(uint64_t(w.a)<<3)|(uint64_t(w.b)<<9)|(uint64_t(w.t+128)<<15)|(uint64_t(w.x+128)<<24)|(uint64_t(w.y+128)<<33)|(uint64_t(w.h+16384)<<42)){}
 Word():v(0){}
 operator Row()const{return {int(v&7),int(v>>3&63),int(v>>9&63),int(v>>15&511)-128,int(v>>24&511)-128,int(v>>33&511)-128,int(v>>42&32767)-16384};}
};
void test(bool x){if(!x)throw logic_error("mismatch");}
Row step(int i,int seed,int r){
 int u=N(i)/G,v=N(i+1)/G,k=(seed+5*r)%12;
 int a=(v/gcd(u,v))*(1+k%3)%v;
 return {(r+seed)%G,a,(seed+2*r)%v,(k%3)-1,int(k%2==0),int(k%2==1),0};
}
template<bool known=false> Row cat(Row p,Row q,int v){
 int x=q.x,y=q.y;
 switch(unsigned(p.t)&3){case 1:x=-q.y;y=q.x;break;case 2:x=-q.x;y=-q.y;break;case 3:x=q.y;y=-q.x;}
 return {q.r,known?0:p.a*q.a%v,known?q.b:(q.a*p.b+q.b)%v,p.t+q.t,p.x+x,p.y+y,p.h+q.h+p.x*y-p.y*x};
}
int id(Row w,int x,int v){return w.r+G*((w.a*(x/G)+w.b)%v);}
struct Ask{int i,j,x;};
template<class T,bool full> struct Tree{
 struct Node{int v;vector<T> d;};
 array<Node,2*L> z;
 void leaf(int i,int seed){
  auto &n=z[L+i];n.v=N(i+1)/G;n.d.resize(full?N(i):G);
  for(int x=0;x<int(n.d.size());x++){
   Row w=step(i,seed,x%G);
   if(full){w.b=(w.a*(x/G)+w.b)%n.v;w.a=0;}
   n.d[x]=w;
  }
 }
 void merge(int i){
  auto &l=z[2*i],&r=z[2*i+1],&n=z[i];n.v=r.v;n.d.resize(l.d.size());
  for(int k=0;k<int(n.d.size());k++){
   Row w=l.d[k];n.d[k]=cat<full>(w,r.d[full?w.r+G*w.b:w.r],n.v);
  }
 }
 Tree(const vector<int>&s){for(int i=0;i<L;i++)leaf(i,s[i]);for(int i=L-1;i;i--)merge(i);}
 void set(int i,int s){leaf(i,s);for(i=(L+i)/2;i;i/=2)merge(i);}
 Row query(Ask q)const{
  Row w{q.x%G,0,q.x/G,0,0,0,0};
  auto use=[&](int i){auto &n=z[i];w=cat<full>(w,n.d[full?w.r+G*w.b:w.r],n.v);};
  int stack[10],k=0;
  for(int l=q.i+L,r=q.j+L;l<r;l/=2,r/=2){if(l&1)use(l++);if(r&1)stack[k++]=--r;}
  while(k)use(stack[--k]);return w;
 }
 size_t bytes(){size_t b=sizeof(z);for(auto &n:z)b+=n.d.capacity()*sizeof(T);return b;}
};
struct Direct{
 vector<array<Row,G>> v;
 Direct(const vector<int>&s):v(L){for(int i=0;i<L;i++)set(i,s[i]);}
 void set(int i,int s){for(int r=0;r<G;r++)v[i][r]=step(i,s,r);}
 Row query(Ask q)const{Row w{q.x%G,0,q.x/G,0,0,0,0};for(int i=q.i;i<q.j;i++)w=cat(w,v[i][w.r],N(i+1)/G);return w;}
 size_t bytes(){return sizeof(v)+v.capacity()*sizeof(v[0]);}
};
Row literal(Ask q,const vector<int>&s){
 int x=q.x,t=0,a=0,b=0,h=0;int dx[]={1,0,-1,0},dy[]={0,1,0,-1};
 for(int i=q.i;i<q.j;i++){
  int k=(s[i]+5*(x%6))%12,j=(t+k%2+512)%4;
  h+=a*dy[j]-b*dx[j];a+=dx[j];b+=dy[j];t+=k%3-1;
  int u=N(i)/6,v=N(i+1)/6;
  x=(x%6+s[i])%6+6*((((x/6)%gcd(u,v))*(v/gcd(u,v))*(k%3+1)+s[i]+2*(x%6))%v);
 }
 return {x%6,0,x/6,t,a,b,h};
}
using Clock=chrono::steady_clock;
double elapsed(Clock::time_point t){return chrono::duration<double,nano>(Clock::now()-t).count();}
volatile uint64_t sink;
template<class M>void bench(string name,vector<int>s,const vector<Ask>&qs,int gap){
 vector<double> times,build,edit;size_t bytes=0;
 for(int rep=0;rep<7;rep++){
 auto start=Clock::now();M m(s);build.push_back(elapsed(start)/1000);bytes=m.bytes();
 auto t=Clock::now();uint64_t sum=0;int k=0;
 for(auto q:qs){if(k%gap==0)m.set((k/gap)*37%L,k%47);k++;sum+=Word(m.query(q)).v;}
 times.push_back(elapsed(t)/qs.size());sink=sum;
 t=Clock::now();for(int i=0;i<4096;i++)m.set(i*37%L,i%47);
 edit.push_back(elapsed(t)/4096);sink=Word(m.query({0,L,3})).v;
 }
 auto med=[](auto v){sort(v.begin(),v.end());return v[3];};
 cout<<name<<" "<<gap<<" "<<bytes<<" "<<med(build)<<" "<<med(edit)<<" "<<med(times)<<endl;
}
int main(){
 mt19937 rng(71);vector<int>s(L);for(int &x:s)x=rng()%47;
 using D=Tree<Native,false>;using E=Tree<Native,true>;using A=Tree<Row,false>;using B=Tree<Word,false>;using C=Tree<Word,true>;
 D h(s);E e(s);A a(s);B b(s);C c(s);Direct d(s);vector<Ask>qs;
 for(int k=0;k<32768;k++){
  int i=rng()%L,j=i+1+rng()%(L-i);Ask q{i,j,int(rng()%N(i))};qs.push_back(q);
  if(k%16==0){int p=(k/16)*37%L;s[p]=k%47;h.set(p,s[p]);e.set(p,s[p]);a.set(p,s[p]);b.set(p,s[p]);c.set(p,s[p]);d.set(p,s[p]);}
  auto w=Word(literal(q,s)).v;for(auto z:{h.query(q),e.query(q),a.query(q),b.query(q),c.query(q),d.query(q)})test(Word(z).v==w);
 }
 for(int i=0;i<7;i++)for(int x=0;x<N(i);x++){
  Ask q{i,L,x};test(Word(literal(q,s)).v==Word(b.query(q)).v);
 }
 cout<<"method gap bytes build_us update_ns mixed_ns"<<endl;
 for(int g:{1,16,1024}){
 bench<Direct>("direct",s,qs,g);bench<A>("affine",s,qs,g);bench<D>("native",s,qs,g);bench<E>("native-full",s,qs,g);bench<B>("word",s,qs,g);bench<C>("full",s,qs,g);}
}
