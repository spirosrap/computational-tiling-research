// Every shape is either checked by exhaustion here or emitted verbatim to the
// independent geometry verifier. There is no failure-by-timeout branch.
#include "engine.hpp"
#include <cstdio>
#include <fstream>
#include <unordered_map>
#include <cstdlib>
int number(const char*&s){
 while(*s==' ')s++;
 int a=1;if(*s=='-'){s++;a=-1;}
 assert(*s>='0'&&*s<='9');int n=0;
 do{n=n*10+*s-'0';s++;}while(*s>='0'&&*s<='9');
 return a*n;
}
uint64_t encode(const char*a){
 uint64_t k=1;int count=0;
 while(*a&&*a!=' '){
  assert(*a>='0'&&*a<='4'&&count<22);k=k*5+*a-'0';++a;++count;
 }
 assert(count>=3);return k;
}
struct Stats{long long negative[2]{},iterations[2]{},worst[2]{},p=0,h=0;};
int main(int argc,char**argv){
 assert(argc==5);
 group();char buffer[1024];
 ifstream labels(argv[1]);unordered_map<uint64_t,char> known;
 string key;char tag;
 while(labels>>tag>>key){
  assert(tag=='H'||tag=='P');auto k=encode(key.c_str());
  assert(!known.count(k));known[k]=tag;
 }
 assert(labels.eof()&&known.size()>0);
 FILE *in=fopen(argv[2],"r"),*rest=fopen(argv[3],"w"),*decisions=fopen(argv[4],"w");
 assert(in&&rest&&decisions);
 long long ncase=0;Stats stats[21];
 while(fgets(buffer,sizeof(buffer),in)){
  assert(*buffer=='P'&&buffer[1]==' ');
  const char*u=buffer+2;uint64_t k=encode(u);
  while(*u&&*u!=' ')u++;
  int n=number(u);number(u);assert(n>0&&n<=20);
  vector<V>P(n);
  for(auto&t:P){t.x=number(u);t.y=number(u);}
  assert(*u=='\n');
  auto it=known.find(k);Stats &s=stats[n];
  if(it!=known.end()){
   if(it->second=='P')++s.p;else ++s.h;
   fputs(buffer,rest);known.erase(it);
  }else{
   Frontier A;A.setup(P);
   // First try a cheap row ordering. On interruption or survival start
   // again with live row sizes. This second pass has no cutoff.
   bool again;
   try{again=A.survives(3,3500);}catch(int){again=true;}
   if(again){
    A.nodes=0;A.smart=true;A.placed.clear();A.back.clear();
    if(A.survives(3,0)){cerr<<"unexpected survivor "<<buffer;return 2;}
   }
   ++s.negative[again];s.iterations[again]+=A.nodes;s.worst[again]=max(s.worst[again],A.nodes);
   fprintf(decisions,"%llu %d %d %lld\n",(unsigned long long)k,n,int(again),A.nodes);
  }
  if(++ncase%500000==0)cerr<<ncase<<" cases, remaining referred "<<known.size()<<'\n';
 }
 assert(known.empty()&&feof(in));fclose(in);
 assert(!ferror(rest)&&fclose(rest)==0);assert(!ferror(decisions)&&fclose(decisions)==0);
 cout<<"order period special static dynamic nodes0 nodes1 largest0 largest1\n";
 for(int i=1;i<=20;i++){
  const Stats&s=stats[i];
  cout<<i<<" "<<s.p<<" "<<s.h<<" "<<s.negative[0]<<" "<<s.negative[1]<<" "<<s.iterations[0]<<" "<<s.iterations[1]<<" "<<s.worst[0]<<" "<<s.worst[1]<<'\n';
 }
 cout<<"PASS all "<<ncase<<" residual cases assigned\n";
}
