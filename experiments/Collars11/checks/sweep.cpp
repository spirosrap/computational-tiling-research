// Equality-pattern verification. Each column inside a 512-bit word is
// an independent partition. No inference crosses from one column to another.
#include <algorithm>
#include <vector>
#include <cassert>
#include <array>
#include <string>
#include <iostream>
#include <fstream>
#include <cstdint>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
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

struct Sweep{

 array<int,11>roots{};
 vector<int> offset,data;

 vector<Bits> col;
 vector<string> cases;
 long long counts[12][2]{};
 string labels=string(11,'A');
 ofstream out;
 explicit Sweep(const string&dir):
  out(dir+"/open"){
  ifstream f(dir+"/circuit");assert(f&&out);
  int n,m,b;f>>n;assert(n>0);col.resize(n+110);
  auto get=[&](){int t;assert(f>>t&&t>=0&&t<col.size());return t;};
  for(int&x:roots)x=get();
  for(int i=0;i<n;i++){
   assert(f>>m&&m>0);offset.push_back(data.size());data.push_back(m);
   while(m--){
    assert(f>>b&&b>=0);data.push_back(b);
    while(b--)data.push_back(get());
   }
  }
  string junk;assert(f&&!(f>>junk));
 }
 void process(){
  if(cases.empty())return;
  Bits full{};fill(col.begin(),col.begin()+110,Bits{});
  for(int j=0;j<cases.size();j++){
   full.set(j);auto&k=cases[j];int p=0;
   for(int x=0;x<11;x++)for(int y=x+1;y<11;y++){
    col[p+(k[x]==k[y]?0:55)].set(j);++p;
   }
   assert(p==55);
  }
  fill(col.begin()+110,col.end(),full);
  // Start with every possibility and repeatedly intersect with supports.
  // A column can only lose bits. No limit on the number of rounds.
  bool changed;
  do{
   changed=false;
   for(int i=0;i<offset.size();i++){
    auto&v=col[110+i];if(v.zero())continue;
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
  for(int i=0;i<cases.size();i++)if(live.has(i)){
   int n=*max_element(cases[i].begin(),cases[i].end())-'A'+1;
   ++counts[n][1];out<<cases[i]<<"\n";
  }
  cases.clear();
 }
 void partitions(int p,int n){
  if(p<11){
   for(int j=0;j<=n;j++){
    labels[p]=char('A'+j);partitions(p+1,n+(j==n));
   }
   return;
  }
  ++counts[n][0];cases.push_back(labels);
  if(cases.size()==64*WIDTH)process();
 }
 void run(){
  partitions(0,0);process();out.close();assert(out);
  long long S[14]{1};for(int i=1;i<=11;i++){
   for(int n=i;n>0;n--)S[n]=S[n-1]+n*S[n];
   S[0]=0;
  }
  cout<<"values\tall\topen\n";
  for(int n=1;n<=11;n++){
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
