// Exact comparison of the entire disjoint streams independent of order.
// The shard function is *only* a memory bound. Keys are compared verbatim.
#include <cstdio>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using Key=uint64_t;
static Key buffer[1<<17];
struct Reader{
 FILE* f;long long size=0;
 explicit Reader(const char* name){
  f=fopen(name,"rb");assert(f&&fseeko(f,0,SEEK_END)==0);size=ftello(f);
  assert(size>0&&size%8==0);size/=8;
 }
 void scan(vector<Key>& out,int a,int parts){
  assert(!fseeko(f,0,SEEK_SET));
  long long used=0;
  while(size_t m=fread(buffer,sizeof(Key),1<<17,f)){
   used+=m;
   for(size_t j=0;j<m;j++){
    Key k=buffer[j];assert(k>=3);
    if(int((k/3)%parts)==a)out.push_back(k);
   }
  }
  assert(feof(f)&&!ferror(f)&&used==size);
 }
};
int main(int argc,char**argv){
 assert(argc>=4);int parts=stoi(argv[1]);assert(1<=parts&&parts<=1000);
 Reader reference(argv[2]);vector<Reader> trials;
 for(int j=3;j<argc;j++)trials.emplace_back(argv[j]);
 long long total=0,counts[3]{};
 for(int part=0;part<parts;part++){
  vector<Key>a,b;size_t len=reference.size/parts*11/10;
  a.reserve(len);b.reserve(len);
  reference.scan(a,part,parts);
  for(auto &f:trials)f.scan(b,part,parts);
  assert(a.size()==b.size());
  sort(a.begin(),a.end());sort(b.begin(),b.end());
  Key last=0;
  for(size_t i=0;i<a.size();i++){
   assert(a[i]==b[i]&&a[i]/3>last);
   last=a[i]/3;counts[a[i]%3]++;total++;
  }
  cerr<<"shard "<<part+1<<"/"<<parts<<" "<<a.size()<<" cumulative "<<total<<"\n";
 }
 assert(total==reference.size);
 cout<<"PASS exactly "<<total<<" distinct, equal keys and classifications";
 for(auto v:counts)cout<<" "<<v;
 cout<<endl;
}
