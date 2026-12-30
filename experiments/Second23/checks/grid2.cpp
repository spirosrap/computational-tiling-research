// Independent checker using only occupied microtriangles in a single world
// coordinate system and rigid whole copies. No sector tokens, no overlap
// classification by relative poses, no use of a previous expansion table.
#include <algorithm>
#include <array>
#include <vector>
#include <iostream>
#include <fstream>
#include <cstdio>
#include <cassert>
#include <cstdint>
#include <string>
#include <unordered_set>
using namespace std;
#ifdef NDEBUG
#error Require assertions
#endif
struct Point{int a,b;};
struct Face{
 int a,b,d;
 int index()const{return 1024*a+2*b+d;}
};
constexpr int bias=1024*256;
int address(int a,int b){return 1024*a+2*b;}
Point act(int r,int a,int b){
 if(r>=6)swap(a,b);
 switch(r%6){
  case 0:return {a,b};
  case 1:return {-b,a+b};
  case 2:return {-a-b,a};
  case 3:return {-a,-b};
  case 4:return {b,-a-b};
  default:return {a+b,-a};
 }
}
Face moveby(int r,Face f){
 int a=f.a,b=f.b,d=f.d;
 Point u=act(r,a+d,b+d),v=act(r,a+1,b),w=act(r,a,b+1);
 int x=min({u.a,v.a,w.a}),y=min({u.b,v.b,w.b});
 return {x,y,int(x!=u.a||y!=u.b)*int(x!=v.a||y!=v.b)*int(x!=w.a||y!=w.b)};
}
int mul[12][12];
void prepare(){
 for(int i=0;i<12;i++)for(int j=0;j<12;j++){
  int count=0;
  for(int k=0;k<12;k++){
   auto ok=[&](int a,int b){
    Point p=act(j,a,b),q=act(i,p.a,p.b),z=act(k,a,b);
    return q.a==z.a&&q.b==z.b;
   };
   if(ok(1,0)&&ok(0,1)){mul[i][j]=k;count++;}
  }
  assert(count==1);
 }
}
template<class Function>void incident(Face f,Function apply){
 auto vertex=[&](int a,int b){
  apply(Face{a,b,0});apply(Face{a-1,b-1,1});
  for(int d=0;d<2;d++){apply(Face{a-1,b,d});apply(Face{a,b-1,d});}
 };
 vertex(f.a+f.d,f.b+f.d);vertex(f.a+1,f.b);vertex(f.a,f.b+1);
}
struct Pose{int r,a,b;};
struct Column{int r,a,b;};
struct Row{
 Face c;int cost;
 vector<Column> choices;
 bool built;
};
int signTable[12][128][128],stamp;
int vacant[2*bias];
unsigned char board[2*bias];
struct Grid{
 int len,n;
 Face forms[12][96];int point[12][96],halo[12][128];
 Row rows[128];
 vector<Pose>stack;
 long long nodes;
 int seen(int p)const{return board[bias+p];}
 bool fits(int r,int t)const{
  auto B=board+bias+t;
  for(int i=0;i<len;i++)if(B[point[r][i]])return false;
  return true;
 }
 void cover(int r,int t,bool v){
  auto B=board+bias+t;
  for(int i=0;i<len;i++)B[point[r][i]]=v;
 }
 void push(Pose p){
  assert(abs(p.a)<180&&abs(p.b)<180);
  stack.push_back(p);cover(p.r,address(p.a,p.b),true);
 }
 void pop(){
  auto p=stack.back();stack.pop_back();cover(p.r,address(p.a,p.b),false);
 }
 void setup(const vector<Face>&poly){
  ++stamp;assert(stamp>0);
  assert(poly.size()<=24);len=0;
  for(auto [x,y,s]:poly){
   auto split=[&](Face f){
    for(int r=0;r<12;r++){
     Face q=moveby(r,f);assert(abs(q.a)<=28&&abs(q.b)<=28);
     forms[r][len]=q;point[r][len]=q.index();
    }
    len++;
   };
   split({2*x+1,2*y,s});split({2*x,2*y+1,s});
   for(int t=0;t<2;t++)split({2*x+s,2*y+s,t});
  }
  // Avoid repeatedly testing eight adjacent cells before the rest of the body.
  for(int r=0;r<12;r++)for(int i=1;i<len;i++)swap(point[r][i],point[r][(i*37)%len]);
  assert(stack.empty());push({0,0,0});n=0;
  auto add=[&](Face f){
   int p=f.index();int &v=vacant[bias+p];
   if(seen(p)||v==stamp)return;
   v=stamp;assert(n<128);auto &q=rows[n++];q.c=f;q.built=false;q.cost=0;
   incident(f,[&](Face g){q.cost+=seen(g.index());});
  };
  for(int i=0;i<len;i++)incident(forms[0][i],add);
  sort(rows,rows+n,[](const Row&a,const Row&b){
   return a.cost>b.cost||(a.cost==b.cost&&a.c.index()<b.c.index());
  });
  for(int r=0;r<12;r++)for(int i=0;i<n;i++)halo[r][i]=moveby(r,rows[i].c).index();
 }
 int known(int r,int a,int b){
  assert(abs(a)<64&&abs(b)<64);
  int &u=signTable[r][a+64][b+64];
  if(abs(u)==stamp)return u>0;
  int t=address(a,b);
  // Test against the initial root with a dedicated membership field.
  for(int j=0;j<len;j++)if(vacant[bias+point[r][j]+t]==-stamp){u=-stamp;return false;}
  u=stamp;return true;
 }
 void generate(int i){
  auto &q=rows[i];if(q.built)return;
  q.built=true;q.choices.clear();
  Face c=q.c;
  for(int r=0;r<12;r++)for(int j=0;j<len;j++){
   Face f=forms[r][j];if(f.d!=c.d)continue;
   int a=c.a-f.a,b=c.b-f.b;
   if(known(r,a,b))q.choices.push_back({r,a,b});
  }
 }
 Pose product(Pose p,Column c){
  auto q=act(p.r,c.a,c.b);
  assert(abs(p.a+q.a)<180&&abs(p.b+q.b)<180);
  return {mul[p.r][c.r],p.a+q.a,p.b+q.b};
 }
 bool search(Pose focus,int d,int first,int from){
  ++nodes;
  auto const*marked=board+bias+address(focus.a,focus.b);
  int cur=from;
  while(cur<n&&marked[halo[focus.r][cur]])cur++;
  if(cur==n){
   if(d>1)for(int j=first;j<int(stack.size());j++){
    Pose v=stack[j];if((v.a|v.b)&1)continue;
    if(!search(v,d-1,stack.size(),0))return false;
   }
   return true;
  }
  int best=10000,at=cur;
  for(int i=cur;i<n;i++){
   if(marked[halo[focus.r][i]])continue;
   generate(i);
   int count=0;
   for(auto c:rows[i].choices){
    Pose p=product(focus,c);
    if(fits(p.r,address(p.a,p.b))&&++count>=best)break;
   }
   if(!count)return false;
   if(count<best){best=count;at=i;if(count==1)break;}
  }
  int later=cur+(at==cur);cur=at;

  for(auto c:rows[cur].choices){
   Pose p=product(focus,c);
   if(!fits(p.r,address(p.a,p.b)))continue;
   push(p);
   bool good=(d==1||((p.a|p.b)&1)||search(p,1,stack.size(),0))&&search(focus,d,first,later);
   pop();
   if(good)return true;
  }
  return false;
 }
 bool test(int depth){
  nodes=0;
  for(int j=0;j<len;j++)vacant[bias+point[0][j]]=-stamp;
  bool r=search(stack.front(),depth,1,0);
  assert(stack.size()==1);
  while(!stack.empty())pop();
  return r;
 }
};
static Grid G;
#include "needles.hpp"
int main(int argc,char**argv){
 assert(argc==4);string mode=argv[1];int order=stoi(argv[2]);
 assert(mode=="all"||mode=="gaps"||mode=="grid"||mode=="sample");
 assert(order>=0&&order<=24);
 prepare();smallgaps::init();smallgaps::Test test;
 long long counts[3]{},calls[3]{},longest[3]{};
 FILE* h=fopen(argv[3],"rb");assert(h);
 Word next=0;bool waiting=fread(&next,8,1,h)==1;long long skipped=0;
 Shape q;vector<Face> P;long long total=0,open=0;
 auto track=[&](int step,long long n){calls[step]+=n;longest[step]=max(longest[step],n);};
 for(;;){
  Word k;size_t n=fread(&k,1,8,stdin);
  if(!n){assert(!ferror(stdin)&&feof(stdin));break;}
  assert(n==8&&!(k%3));q.unpack(k/3);q.body();assert(!order||order==q.n);
  if(waiting&&next==k){skipped++;waiting=fread(&next,8,1,h)==1;continue;}
  if(++total%500000==0)cerr<<total<<" "<<counts[0]<<" "<<counts[1]<<" "<<counts[2]<<" remainder "<<open<<"\n";
  if(mode!="grid"){
   test.setup(q);test.smart=false;
   bool blocked=test.blocked(2,160);track(0,test.nodes);
   if(blocked){counts[0]++;continue;}
   if(test.nodes>160){
    test.smart=true;blocked=test.blocked(2,3200);track(1,test.nodes);
    if(blocked){counts[1]++;continue;}
   }
  }
  if(mode!="gaps"){
   P.clear();
   for(int j=0;j<q.n;j++){
    auto [x,y]=q.points[j];int z=(x%3+3)%3;
    assert(z>0&&(y-z)%3==0);P.push_back({(x-z)/3,(y-z)/3,z-1});
   }
   G.setup(P);bool positive=G.test(2);track(2,G.nodes);
   if(!positive){counts[2]++;continue;}
  }
  if(mode=="all"||mode=="grid"){
   cerr<<"unresolved "<<q.name()<<"\n";return 2;
  }
  assert(fwrite(&k,8,1,stdout)==1);open++;
 }
 assert(!waiting&&!ferror(h)&&feof(h)&&skipped>0);fclose(h);
 cerr<<"skipped "<<skipped<<" late records\n";
 assert(total==open+counts[0]+counts[1]+counts[2]&&total>0&&!fflush(stdout)&&!ferror(stdout));
 cerr<<"order "<<order<<" cases "<<total<<" unresolved "<<open<<"\n";
 for(int i=0;i<3;i++)cerr<<"stage "<<i<<" closed "<<counts[i]<<" calls "<<calls[i]<<" max "<<longest[i]<<"\n";
}
