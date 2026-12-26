#define main replay_main
#include "space.cpp"
#undef main
int main(){
 init();mt19937 gen(901);Seeds s;for(int &v:s)v=gen()%31;
 using Tree=Model<3,0,U>;
 Tree base(s);
 auto exceptional=[&](int i){
 W a=base.query({0,64,i%S,i/S});
 a=join(a,leaf(a.x,ax[a.f],s[64],a.f==0&&a.x==240));
 W rel{a.x,0,{},0,0};
 for(int j:{193,97,49,25,13,7})rel=join(rel,base.get(j,rel.x,mul[a.f][rel.f]));
 return pack(join(a,rel));};
 auto regular=[&](int i){return pack(join({i%S,i/S,{},0,0},base.get(1,i%S,i/S)));};
 vector<U> full(7200);vector<pair<int,U>> patch;
 vector<int> ptr(7201),rank(7200),source(7200);
 auto t=C::now();
 for(int i=0;i<7200;i++)full[i]=exceptional(i);
 cout<<"materialize from existing tree us "<<ns(t)/1000<<endl;
 t=C::now();
 for(int i=0;i<7200;i++)if(regular(i)!=full[i])patch.emplace_back(i,full[i]);
 cout<<"diff us "<<ns(t)/1000<<" changed "<<patch.size()<<endl;
 auto key=[](W w){return w.f*S+w.x;};
 t=C::now();
 for(U v:full)ptr[key(unpack(v))+1]++;
 partial_sum(ptr.begin(),ptr.end(),ptr.begin());
 auto pos=ptr;
 for(int i=0;i<7200;i++){
 int k=key(unpack(full[i]));rank[i]=pos[k]-ptr[k];source[pos[k]++]=i;}
 cout<<"inverse index build us "<<ns(t)/1000<<endl;
 for(int i=0;i<7200;i++){
 W w{i%S,i/S,{},0,0};
 for(int j=0;j<L;j++)w=join(w,leaf(w.x,ax[w.f],s[j],j==64&&w.x==240&&w.f==0));
 check(full[i]==pack(w));check(source[ptr[key(w)]+rank[i]]==i);}
 auto sparse=[&](int i){auto it=lower_bound(patch.begin(),patch.end(),make_pair(i,U(0)));return it!=patch.end()&&it->first==i?it->second:regular(i);};
 array<U,113> bits{};array<int,113> prior{};vector<U> values;
 t=C::now();
 for(auto [i,v]:patch){bits[i/64]|=U(1)<<(i%64);values.push_back(v);}
 for(int j=1;j<113;j++)prior[j]=prior[j-1]+__builtin_popcountll(bits[j-1]);
 cout<<"bit index from patch us "<<ns(t)/1000<<" logical bytes "<<sizeof(bits)+sizeof(prior)+values.size()*8<<endl;
 auto masked=[&](int i){U w=bits[i/64],b=U(1)<<(i%64);
 return (w&b)?values[prior[i/64]+__builtin_popcountll(w&(b-1))]:regular(i);};
 for(int i=0;i<7200;i++)check(masked(i)==full[i]);
 vector<int> trace(262144);for(int &i:trace)i=gen()%7200;
 auto measure=[&](auto fn){vector<double>samples;for(int j=0;j<7;j++){
 U sum=0;auto start=C::now();for(int i:trace)sum+=fn(i);samples.push_back(ns(start)/trace.size());sink=sum;}
 sort(samples.begin(),samples.end());return samples[3];};
 for(int i=0;i<7200;i++)check(sparse(i)==full[i]);
 cout<<"hierarchy sparse mask full inverse_with_key_and_rank ns "<<measure(exceptional)<<" "<<measure(sparse)<<" "<<measure(masked)<<" "<<measure([&](int i){return full[i];})<<" "<<measure([&](int i){return source[ptr[key(unpack(full[i]))]+rank[i]];})<<endl;
 cout<<"sparse payload "<<sizeof(patch[0])*patch.size()<<" full "<<full.size()*sizeof(U)<<" inverse+rank "<<(source.size()+rank.size()+ptr.size())*sizeof(int)<<endl;
}
