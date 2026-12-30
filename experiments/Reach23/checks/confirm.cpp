// Read three disjoint subsequences of the direct walk stream. Verify each
// lattice quotient and its disk, or replay a geometric exclusion. Unmatched
// exceptions must be checked with the half-grid Python verifier.
#include "fan.hpp"
#include "engine.hpp"
#include "disks.hpp"
#include <memory>
#include <cstring>
struct Stream{
 FILE* f;
 Word k=0;
 explicit Stream(const string& name){
  f=fopen(name.c_str(),"rb");assert(f);next();
 }
 void next(){
  unsigned char a[8];size_t m=fread(a,1,8,f);
  k=0;
  if(!m){assert(feof(f)&&!ferror(f));return;}
  assert(m==8);
  for(int i=7;i>=0;i--)k=k*256+a[i];
  assert(k>=3);
 }
 int byte(){int x=fgetc(f);assert(x>=0&&x<=255);return x;}
 void finish(){assert(!k&&fclose(f)==0);}
};
using I=long long;
I total=0,coarse[3]{},neg[5]{},calls[5]{},maxcalls[5]{},positive[13]{};
I passed=0,roots=0,faces=0,alternate=0,refer=0,skipped=0;
bool disks_required=true;
void periodic(Stream& in,const Shape& poly){
 using namespace disks;
 m=in.byte();w=in.byte();b=in.byte();n=poly.n;
 assert(m>=1&&m<=12&&0<=b&&b<w&&w<=n*m/2&&n*m%(2*w)==0);
 h=n*m/(2*w);
 for(int i=0;i<m;i++){
  int r=0,s=0,t=0;
  if(i){r=in.byte();s=in.byte();t=in.byte();}
  assert(r<12&&s<w&&t<h);
  // Column vectors carry adjacent lattice rays to adjacent rays.
  auto a=step6[r%6],c=step6[(r+(r<6?1:5))%6];
  for(int j=0;j<n;j++){
   auto [x,y]=poly.points[j];
   int u=x*a.x+y*c.x,v=x*a.y+y*c.y;
   int z=(u%3+3)%3;
   assert(z>0&&(v-z)%3==0);
   P[i][j]={(u-z)/3+s,(v-z)/3+t,z-1};
  }
 }
 setup();positive[m]++;passed++;
 if(disks_required){
  array<int,7> size{};
  int i=0;
  for(;i<m;i++){roots++;if(ball(i,size)==7)break;}
  if(i==m){cerr<<"undetermined root "<<poly.name()<<"\n";abort();}
  alternate+=i!=0;
  for(int x:size)faces+=x*n;
 }
 in.next();
}
int probe(const Shape& poly,fans::Test& test){
 test.setup(poly);
 auto track=[](int j,I nodes){maxcalls[j]=max(maxcalls[j],nodes);calls[j]+=nodes;};
 int v=test.assess(3,650,false);track(0,test.nodes);
 if(!v)return 0;
 if(v==2){v=test.assess(3,1100,true);track(1,test.nodes);}
 if(!v)return 1;
 if(v==2){v=test.assess(3,20000,true);track(2,test.nodes);}
 if(!v)return 2;
 vector<V> body;for(int j=0;j<poly.n;j++)body.push_back({poly.points[j].first,poly.points[j].second});
 Frontier a;a.setup(body);a.smart=true;
 int angular=0;
 try{angular=a.survives(3,100000);}catch(int){angular=2;}
 track(3,a.nodes);if(!angular)return 3;
 int high=test.assess(3,300000,true);track(4,test.nodes);
 if(!high)return 4;
 cerr<<"unresolved "<<poly.name()<<" "<<v<<" "<<angular<<" "<<high<<"\n";abort();
}
int main(int argc,char**argv){
 assert(argc==4||argc==5);int n=stoi(argv[1]);assert(n>0&&n<=24);
 string prefix=argv[2],mode=argv[3];assert(mode=="all"||mode=="positive"||mode=="quotients");
 disks_required=mode!="quotients";
 FILE* out=nullptr;if(argc==5){assert(mode=="all");out=fopen(argv[4],"wb");assert(out);}
 fans::init();group();fans::Test test;Shape q;
 Stream early(prefix+".per"),late(prefix+".ext"),hard(prefix+".high");
 Word one=1;assert(*reinterpret_cast<unsigned char*>(&one)==1);
 for(;;){
  Word k;size_t z=fread(&k,1,8,stdin);
  if(!z){assert(feof(stdin)&&!ferror(stdin));break;}
  assert(z==8&&k>=3);
  total++;coarse[k%3]++;
  if(k%3)continue;
  if(coarse[0]%1000000==0)cerr<<coarse[0]<<" active, "<<passed<<" periods, "<<refer<<" for joint checks\n";
  int a=k==early.k,b=k==late.k,c=k==hard.k;
  assert(a+b+c<=1);
  if(a||b||c||mode=="all"){
   q.unpack(k/3);assert(q.n==n);q.body();
   if(a||b)periodic(a?early:late,q);
   else if(c){q.print();hard.next();refer++;}
   else{
    ++neg[probe(q,test)];
    if(out)assert(fwrite(&k,8,1,out)==1);
   }
  }else skipped++;
 }
 assert(fflush(stdout)==0&&!ferror(stdout));
 if(out)assert(fclose(out)==0);
 early.finish();late.finish();hard.finish();
 I reconcile=passed+refer+skipped;for(I x:neg)reconcile+=x;assert(reconcile==coarse[0]);
 auto show=[](string name,auto&list){cerr<<name;for(I x:list)cerr<<" "<<x;cerr<<"\n";};
 cerr<<"order "<<n<<" simple "<<total<<" mode "<<mode<<" skipped "<<skipped<<"\n";
 show("stored",coarse);show("closed",neg);show("calls",calls);show("maximum",maxcalls);
 show("periods",positive);cerr<<"joint "<<refer<<" periodic "<<passed<<" roots "<<roots
 <<" alternate "<<alternate<<" disk triangles "<<faces<<"\n";
}
