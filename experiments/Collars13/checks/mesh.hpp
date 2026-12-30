#pragma once
#include "length.hpp"
// Cross-check by a second geometry implementation. Compute all initial contacts
// and masks by rows of elementary triangles at the interior sample. Certify
// conflicts by numerical projections at each extreme point of the closed hull.
#include <iostream>
#include <vector>
#include <array>
#include <set>
#include <map>
#include <unordered_map>
#include <algorithm>
#include <cassert>
#include <string>
#include <cstdint>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
namespace mesh {
using P=pair<int,int>;using F=array<int,6>;using U=__uint128_t;
const F I={1,0,0,1,0,0};
const P dir[]={{1,0},{0,1},{-1,1},{-1,0},{0,-1},{1,-1}};
P operator+(P a,P b){return {a.first+b.first,a.second+b.second};}
P act(const F&m,P t){
 auto [x,y]=t;return {x*m[0]+y*m[1]+m[4],x*m[2]+y*m[3]+m[5]};
}
F times(const F&m,const F&f){
 auto [a,b,c,d,x,y]=m;auto [e,g,h,k,u,v]=f;
 return {a*e+b*h,a*g+b*k,c*e+d*h,c*g+d*k,a*u+b*v+x,c*u+d*v+y};
}
F inv(const F&f){
 auto [a,b,c,d,x,y]=f;int s=a*d-b*c;assert(s==1||s==-1);
 return {s*d,-s*b,-s*c,s*a,s*(b*y-d*x),s*(c*x-a*y)};
}
vector<F> group(){
 vector<F>T;
 for(F m:{I,F{0,1,1,0,0,0}})for(int i=0;i<6;i++){
  T.push_back(m);m=times(F{0,-1,1,1,0,0},m);
 }
 return T;
}
const vector<F>D=group();
int rot(F f){
 f[4]=f[5]=0;
 auto t=find(D.begin(),D.end(),f);assert(t!=D.end());return t-D.begin();
}
struct Piece{
 P v[13];int low,high,x0,x1;
 vector<vector<int>> rows;
 long long prepare(F g,P c[]){
  low=high=x0=x1=0;
  for(int i=0;i<13;i++){
   v[i]=act(g,c[i]);low=min(low,v[i].second);high=max(high,v[i].second);
   x0=min(x0,v[i].first);x1=max(x1,v[i].first);
  }
  rows.resize(high-low);
  for(int i=0;i<13;i++){
   auto s=v[i],t=v[(i+1)%13];if(s.second>t.second)swap(s,t);
   for(int y=s.second;y<t.second;y++){
    int u=(t.first-s.first)/(t.second-s.second);
    rows[y-low].push_back(2*s.first+(2*(y-s.second)+1)*u);
   }
  }
  long long cells=0;
  for(auto&r:rows){
   assert(r.size()%2==0);sort(r.begin(),r.end());
   for(int i=0;i<int(r.size());i+=2){assert(r[i]<r[i+1]);cells+=r[i+1]-r[i];}
  }
  return cells;
 }
 // Test real interval intersections in a common strip. Endpoint equality
 // is allowed. All possible changes of partition occur on mesh lines.
 bool common(const Piece&q,int x,int y)const{
  if(q.x0+x>=x1||q.x1+x<=x0)return false;
  for(int b=max(low,q.low+y);b<min(high,q.high+y);b++){
   const auto&u=rows[b-low];const auto&v=q.rows[b-y-q.low];
   int i=0,j=0;
   while(i<int(u.size())&&j<int(v.size())){
    if(u[i+1]<=v[j]+2*x)i+=2;
    else if(v[j+1]+2*x<=u[i])j+=2;
    else return true;
   }
  }
  return false;
 }
 bool has(int x,int y)const{
  if(y<low||y>=high)return false;
  const auto&row=rows[y-low];return (upper_bound(row.begin(),row.end(),x)-row.begin())%2==1;
 }
 int fan(int x,int y)const{
  int result=0;
  for(int d=0;d<3;d++){
   if(has(2*x-d,y))result|=1<<d;
   if(has(2*x-1+d,y-1))result|=8<<d;
  }
  return result;
 }
};
P operator-(P a,P b){return {a.first-b.first,a.second-b.second};}
P mul(int i,P a){return {i*a.first,i*a.second};}
constexpr int points=3; // sum at slot 0 and one or two primitive generating rays
int rprod[12][12],rev[12];
int lsb(U x){assert(x);return uint64_t(x)?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
struct Pose{
 int r=0;array<P,points> t{};
 bool operator==(const Pose&w)const{return r==w.r&&t==w.t;}
};
struct Box{
 int a,b,c,d,e,f;
 void init(const array<P,4>&pts){
  a=c=e=10000000;b=d=f=-10000000;
  for(auto [x,y]:pts){
   a=min(a,x);b=max(b,x);c=min(c,y);d=max(d,y);e=min(e,x+y);f=max(f,x+y);
  }
  assert(a<=b&&c<=d&&e<=f);
 }
 bool intersect(const Box&w,P v,int step)const{
  auto [x,y]=v;
  return b>=w.a+x+step&&w.b+x>=a+step&&d>=w.c+y+step&&w.d+y>=c+step&&f>=w.e+x+y+step&&w.f+x+y>=e+step;
 }
};
struct Key{
 size_t operator()(const Pose&p)const{
  uint64_t a=p.r;
  for(auto [x,y]:{p.t[0],p.t[1]})a=((a*1000003ULL)+(x+500000))*1000003ULL+y+500000;
  return (a^(a>>23))*0x9e3779b185ebca87ULL;
 }
};
struct Choice{Pose g;U supply,prev;};
struct Copy{Pose m,inverse;U parent;};
struct Engine{
 int n;P v[points][13];
 Piece mesh[12];
 vector<array<Box,points>> strips[12];
 unordered_map<Pose,bool,Key> cache;
 vector<Copy> known;
 vector<Choice> option;
 vector<int> row[78],order;
 U demand=0;
 int raw=0;
 long long nodes=0;
 bool straight=false;
 void read(const face::Shape&L){
  n=L.size();assert(n>0&&n<points);
  for(int t=1;t<=n;t++){
   P a{};
   for(int k=0;k<13;k++){
    v[t][k]=a;v[0][k]=v[0][k]+a;
    int x=L[t-1][k];assert(x>=0&&x<=10000);
    a=a+P{x*face::ax[k][0],x*face::ax[k][1]};
   }
   assert(a==P{});
  }
 }
 Pose prod(const Pose&a,const Pose&b)const{
  Pose g;g.r=rprod[a.r][b.r];
  for(int q=0;q<=n;q++)g.t[q]=act(D[a.r],b.t[q])+a.t[q];
  return g;
 }
 Pose back(const Pose&g)const{
  Pose a;a.r=rev[g.r];for(int q=0;q<=n;q++)a.t[q]=mul(-1,act(D[a.r],g.t[q]));return a;
 }
 bool prepare(){
  // A true mesh crossing necessarily repeats an integer vertex along the walk.
  set<P> used;
  long long cells=0;
  for(int l=0;l<13;l++){
   P a=v[0][l],b=v[0][(l+1)%13];
   cells+=a.first*b.second-b.first*a.second;
   P d=b-a;int len=max(abs(d.first),abs(d.second));assert(len>0);
   d={d.first/len,d.second/len};assert(find(begin(dir),end(dir),d)!=end(dir));
   for(;a!=b;a=a+d)if(!used.insert(a).second)return false;
  }
  assert(cells>0);
  for(int r=0;r<12;r++)assert(mesh[r].prepare(D[r],v[0])==cells);
  // Vertex height bands. Identify the side slopes at the sample
  // so they remain available on rays with zero-length sides.
  map<int,int> levels;
  int slope[13];
  for(int i=0;i<13;i++){
   auto [x,y]=v[0][(i+1)%13]-v[0][i];
   slope[i]=y?x/y:2;
   if(y)assert((slope[i]==0||slope[i]==-1)&&y*slope[i]==x);
   levels[v[0][i].second]=i;
  }
  for(auto it=next(levels.begin());it!=levels.end();++it){
   int lo=prev(it)->second,hi=it->second;
   vector<pair<int,int>> which;
   auto on=[&](int q,int l,int h){
    P a=v[q][l],b=v[q][(l+1)%13];int dy=b.second-a.second;
    assert(slope[l]!=2&&b.first-a.first==slope[l]*dy);
    int Y=v[q][h].second;
    assert(min(a.second,b.second)<=Y&&Y<=max(a.second,b.second));
    return P{a.first+(Y-a.second)*slope[l],Y};
   };
   for(int l=0;l<13;l++){
    int a=v[0][l].second,b=v[0][(l+1)%13].second;
    if(min(a,b)<=v[0][lo].second&&max(a,b)>=v[0][hi].second)
     which.emplace_back(on(0,l,lo).first+on(0,l,hi).first,l);
   }
   sort(which.begin(),which.end());assert(which.size()%2==0);
   for(int z=0;z<int(which.size());z+=2){
    int u=which[z].second,h=which[z+1].second;assert(which[z].first<which[z+1].first);
    for(int r=0;r<12;r++){
     array<Box,points>B{};
     for(int q=0;q<=n;q++){
      array<P,4> Q={on(q,u,lo),on(q,h,lo),on(q,h,hi),on(q,u,hi)};
      assert(Q[0].first<=Q[1].first&&Q[3].first<=Q[2].first);
      for(auto&t:Q)t=act(D[r],t);
      B[q].init(Q);
     }
     strips[r].push_back(B);
    }
   }
  }
  return true;
 }
 bool reject(const Pose&g)const{
  if(!g.r){
   // If the translation can vanish, allow aliasing of labels.
   bool apart=false;
   for(int h=0;h<2;h++){
    bool left=true,right=true;
    for(int q=1;q<=n;q++){
     auto [x,y]=g.t[q];int s=h==0?x:y;
     if(s>0)left=false;
     if(s<0)right=false;
    }
    if(left!=right){apart=true;break;}
   }
   if(!apart)return false;
  }
  for(const auto&a:strips[0])for(const auto&b:strips[g.r]){
   if(!a[0].intersect(b[0],g.t[0],1))continue;
   int q=1;
   while(q<=n&&a[q].intersect(b[q],g.t[q],0))++q;
   if(q>n)return true;
  }
  return false;
 }
 bool blocked(const Pose&g){
  auto [it,fresh]=cache.try_emplace(g);
  if(fresh)it->second=reject(g);
  return it->second;
 }
 U sectors(int r,P x)const{
  U m=0;for(int l=0;l<13;l++){
   auto [a,b]=v[0][l]-x;m|=U(mesh[r].fan(a,b))<<(6*l);
  }return m;
 }
 void options(){
  demand=((U(1)<<78)-1)^sectors(0,{});
  for(int r=0;r<12;r++){
   map<P,pair<int,int>> shifts;
   for(int a=0;a<13;a++)for(int b=0;b<13;b++){
    P t=v[0][a]-mesh[r].v[b];shifts[t]={a,b};
   }
   for(auto [t,uv]:shifts){
    auto [x,y]=t;
    if(mesh[0].common(mesh[r],x,y))continue;
    Pose g;g.r=r;
    for(int q=0;q<=n;q++)g.t[q]=v[q][uv.first]-act(D[r],v[q][uv.second]);
    auto h=back(g);U a=sectors(r,t),b=sectors(h.r,h.t[0]);
    assert(a&&b&&!(a&~demand)&&!(b&~demand));
    option.push_back({g,a,b});raw++;
   }
  }
  reverse(option.begin(),option.end());int hand=7;
  for(int r=0;r<6;r++){
   for(int l=0;l<13;l++){
    U h=U(hand)<<(6*l);
    if((h&demand)==h)option.push_back({Pose{-1,{}},h,0});
   }
   hand=((hand*2)&63)|(hand>>5);
  }
  rotate(option.begin(),option.begin()+raw,option.end());
  if(straight){
   auto index=[&](int r){
    return r<0?-1:r<6?r:6+(r-1)%6;
   };
   auto key=[&](const Choice&c){
    int q=index(c.g.r);
    if(q<0)return pair{q,lsb(c.supply)};
    for(int i=0;i<13;i++)for(int j=0;j<13;j++)if(v[0][i]-mesh[c.g.r].v[j]==c.g.t[0])return pair{q,13*i+j};
    abort();
   };
   stable_sort(option.begin(),option.end(),[&](auto&a,auto&b){return key(a)<key(b);});
  }
  for(int l=0;l<int(option.size());l++)
   for(U z=option[l].supply;z;z&=z-1)row[lsb(z)].push_back(l);
  for(U z=demand;z;z&=z-1)order.push_back(lsb(z));
  if(!straight)stable_sort(order.begin(),order.end(),[&](int a,int b){return row[a].size()<row[b].size();});
  known.push_back({Pose{},Pose{},0});
 }
 bool ask(int root,int d){return fill(root,d,demand&~known[root].parent,known.size());}
 bool fill(int root,int d,U rest,int start){
  ++nodes;if(!straight&&nodes==150000)throw 1;
  if(!rest){
   if(d>1)for(int l=start;l<int(known.size());l++){
    int j=straight?l:int(known.size())-1-l+start;
    if(!ask(j,d-1))return false;
   }
   return true;
  }
  int idx=-1,best=1000000;
  for(int col:order)if((rest>>col)&1){
   int nposs=0;
   for(int l:row[col])if(!(option[l].supply&~rest)&&++nposs>=best)break;
   if(!nposs)return false;
   if(nposs<best){idx=col;best=nposs;if(best==1)break;}
  }
  assert(idx!=-1);
  for(int l:row[idx]){
   const Choice&c=option[l];
   if(c.supply&~rest)continue;
   if(c.g.r<0){
    if(fill(root,d,rest&~c.supply,start))return true;
    continue;
   }
   Pose g=prod(known[root].m,c.g),h=back(g);bool valid=true;
   for(int j=0;j<int(known.size());j++)if(j!=root&&blocked(prod(h,known[j].m))){valid=false;break;}
   if(!valid)continue;
   known.push_back({g,h,c.prev});
   bool good=(d==1||ask(known.size()-1,1))&&fill(root,d,rest&~c.supply,start);
   known.pop_back();if(good)return true;
  }
  return false;
 }
};
void init(){
 for(int a=0;a<12;a++){rev[a]=rot(inv(D[a]));for(int b=0;b<12;b++)rprod[a][b]=rot(times(D[a],D[b]));}
}
int solve(const face::Shape&L,int &raw,long long&calls){
 for(bool alternative:{false,true}){
 Engine e{};e.straight=alternative;e.read(L);
 int k=0;
 try{if(e.prepare()){e.options();k=1;while(k<=3&&e.ask(0,k))++k;}}
 catch(int){assert(!alternative);calls+=e.nodes;continue;}
 calls+=e.nodes;raw=e.raw;return k;
 }
 abort();
}
}
