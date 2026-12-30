// Equality-pattern verification. Each column inside a 512-bit word is
// an independent partition. No inference crosses from one column to another.
#include "equations.hpp"
constexpr int WIDTH=8;
struct Bits{
 uint64_t x[WIDTH]{};
 void set(int i){x[i/64]|=1ULL<<(i%64);}
 bool has(int i)const{return (x[i/64]>>(i%64))&1;}
 Bits& operator&=(const Bits&b){for(int i=0;i<WIDTH;i++)x[i]&=b.x[i];return *this;}
 Bits& operator|=(const Bits&b){for(int i=0;i<WIDTH;i++)x[i]|=b.x[i];return *this;}
 bool operator!=(const Bits&b)const{for(int i=0;i<WIDTH;i++)if(x[i]!=b.x[i])return true;return false;}
 bool zero()const{for(auto a:x)if(a)return false;return true;}
};
struct Option{string code;vector<int> terms,mixed;};
struct Sweep{
 vector<Known>good;
 array<int,13>roots{};
 vector<int> offset,data;
 vector<Option> acute;
 vector<Bits> col;
 vector<string> cases;
 long long counts[14][9]{};
 string labels=string(13,'A');
 ofstream out;
 explicit Sweep(const string&dir):
  good(models((dir+"/families").c_str())),out(dir+"/open"){
  ifstream f(dir+"/circuit");assert(f&&out);
  int n,m,b;f>>n;assert(n>0);col.resize(n+156);
  auto get=[&](){int t;assert(f>>t&&t>=0&&t<col.size());return t;};
  for(int&x:roots)x=get();
  for(int i=0;i<n;i++){
   assert(f>>m&&m>0);offset.push_back(data.size());data.push_back(m);
   while(m--){
    assert(f>>b&&b>=0);data.push_back(b);
    while(b--)data.push_back(get());
   }
  }
  assert(f>>m&&m==411);acute.resize(m);
  for(auto&v:acute){
   f>>v.code;assert(v.code.size()==3||v.code=="free");
   for(auto T:{&v.terms,&v.mixed}){
    assert(f>>b&&b>=0);while(b--)T->push_back(get());
   }
  }
  string junk;assert(f&&!(f>>junk));
 }
 bool covered(const Shape&s)const{
  for(auto&h:good)if(h.covers(s))return true;
  return false;
 }
 void process(){
  if(cases.empty())return;
  Bits full{};fill(col.begin(),col.begin()+156,Bits{});
  for(int j=0;j<cases.size();j++){
   full.set(j);auto&k=cases[j];int p=0;
   for(int x=0;x<13;x++)for(int y=x+1;y<13;y++){
    col[p+(k[x]==k[y]?0:78)].set(j);++p;
   }
   assert(p==78);
  }
  fill(col.begin()+156,col.end(),full);
  // Start with every possibility and repeatedly intersect with supports.
  // A column can only lose bits. No limit on the number of rounds.
  bool changed;
  do{
   changed=false;
   for(int i=0;i<offset.size();i++){
    auto&v=col[156+i];if(v.zero())continue;
    const int*p=data.data()+offset[i];int m=*p++;Bits approx{};
    while(m--){
     Bits possible=v;int n=*p++;
     for(int j=0;j<n;j++)possible&=col[p[j]];
     p+=n;approx|=possible;
     if(!(approx!=v))break;
    }
    if(approx!=v){v=approx;changed=true;}
   }
  }while(changed);
  Bits live=full;
  for(int j:roots)live&=col[j];
  if(!live.zero()){
   map<string,Bits> sum;
   for(auto&z:acute){
    Bits alive=live;for(int a:z.terms)alive&=col[a];
    if(alive.zero())continue;
    sum[z.code]|=alive;
    for(int a:z.mixed){Bits p=alive;p&=col[a];sum["free"]|=p;}
   }
   Bits loose=sum["free"];
   for(int j=0;j<cases.size();j++)if(live.has(j)){
    Shape t;assert(t.valid(cases[j]));auto&r=counts[t.n];++r[4];
    bool any=false,missing=false;
    for(auto&[tag,b]:sum)if(b.has(j)){
     if(loose.has(j)&&tag!="free")continue;
     any=true;++r[5];Shape u=t;if(!demand(u,tag))continue;
     ++r[6];if(covered(u))continue;
     ++r[7];missing=true;
     out<<cases[j]<<" "<<tag<<" "<<t.n-u.rank<<"\n";
    }
    assert(any);r[8]+=missing;
   }
  }
  cases.clear();
 }
 void partitions(int p,int n){
  if(p<13){
   for(int j=0;j<=n;j++){
    labels[p]=char('A'+j);partitions(p+1,n+(j==n));
   }
   return;
  }
  auto&r=counts[n];++r[0];bool same=false;
  for(int i:{0,3,8,9,12})same|=labels[i]==labels[6];
  if(!same)return;
  ++r[1];Shape t;bool ok=t.valid(labels);assert(t.n==n);if(!ok)return;
  ++r[2];if(covered(t))return;
  ++r[3];cases.push_back(labels);
  if(cases.size()==64*WIDTH)process();
 }
 void run(){
  partitions(0,0);process();out.close();assert(out);
  long long S[14]{1};for(int i=1;i<=13;i++){
   for(int n=i;n>0;n--)S[n]=S[n-1]+n*S[n];
   S[0]=0;
  }
  cout<<"values\tall\tG\tpositive\tuncovered\tmarks\toptions\tlinear\tresidual\tpatterns\n";
  for(int n=1;n<=13;n++){
   assert(counts[n][0]==S[n]);cout<<n;
   for(auto x:counts[n])cout<<"\t"<<x;
   cout<<"\n";
  }
  cout.flush();assert(cout);
 }
};
int main(int argc,char**argv){
 assert(argc==2);Sweep v(argv[1]);v.run();
}
