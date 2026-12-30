#pragma once
#include "cone.hpp"
using U=__uint128_t;
int low(U w){assert(w);return (uint64_t)w?__builtin_ctzll(uint64_t(w)):64+__builtin_ctzll((uint64_t)(w>>64));}
struct Pair{LL x=0,y=0;};
Pair operator+(Pair a,Pair b){return {a.x+b.x,a.y+b.y};}
Pair operator-(Pair a,Pair b){return {a.x-b.x,a.y-b.y};}
bool operator==(Pair a,Pair b){return a.x==b.x&&a.y==b.y;}
bool operator<(Pair a,Pair b){return tie(a.x,a.y)<tie(b.x,b.y);}
LL cross(Pair a,Pair b){return a.x*b.y-a.y*b.x;}
LL sign(LL x){return (x>0)-(x<0);}
bool on(Pair p,Pair a,Pair b){
 return cross(p-a,b-a)==0&&min(a.x,b.x)<=p.x&&p.x<=max(a.x,b.x)
 &&min(a.y,b.y)<=p.y&&p.y<=max(a.y,b.y);
}
bool crossing(Pair a,Pair b,Pair c,Pair d){
 if(on(a,c,d)||on(b,c,d)||on(c,a,b)||on(d,a,b))return true;
 return sign(cross(b-a,c-a))*sign(cross(b-a,d-a))<0&&sign(cross(d-c,a-c))*sign(cross(d-c,b-c))<0;
}
Pair at(Aff v,Pt p){return {v.x.at(p),v.y.at(p)};}
struct G{
 int r=0;Aff t;
 int det()const{return r<6?1:-1;}
 int direction(int u)const{return (r+6+det()*u)%6;}
 Aff lin(Aff v)const{
  int i=r%6,j=direction(1);
  return {dx[i]*v.x+dx[j]*v.y,dy[i]*v.x+dy[j]*v.y};
 }
 G times(const G&b)const{return {direction(b.r%6)+6*(det()!=b.det()),t+lin(b.t)};}
 G back()const{G g{r>=6?r:(6-r)%6,{}};g.t=-g.lin(t);return g;}
 bool operator==(const G&g)const{return r==g.r&&t==g.t;}
};
struct Hash{
 size_t operator()(const G&g)const{
  uint64_t s=g.r;
  for(H u:{g.t.x,g.t.y})s=(s*77+u.a+38)*289+(u.b+8)*17;
  return (s^(s>>17))*0x9e3779b185ebca87ULL;
 }
};
struct Box{
 array<H,6>f;
 array<LL,6>nums(Pt p)const{
  array<LL,6>v;for(int i=0;i<6;i++)v[i]=f[i].at(p);return v;
 }
 template<class Range>
 void form(G g,const Range&B,Pt p){
  bool init=true;
  for(Aff a:B){
   auto [x,y]=g.lin(a);int i=0;
   for(H z:{x,y,x+y}){
    if(init||z.at(p)<f[i].at(p))f[i]=z;
    if(init||z.at(p)>f[i+1].at(p))f[i+1]=z;
    i+=2;
   }
   init=false;
  }
 }
};
struct Bound{
 LL a,b,c,d,e,f;
 explicit Bound(const Box&box,Pt p){
  auto [i,j,k,l,m,n]=box.nums(p);a=i;b=j;c=k;d=l;e=m;f=n;
 }
 bool overlaps(const Bound&w,Pair v)const{
  return a<w.b+v.x&&b>w.a+v.x&&c<w.d+v.y&&d>w.c+v.y&&e<w.f+v.x+v.y&&f>w.e+v.x+v.y;
 }
};
struct RegionShape{
 Pair v[N];int ray[N];vector<Box> pieces;
 vector<Bound> fixed;
 int fan(Pair p)const{
  for(int j=0;j<N;j++)if(v[j]==p){
   int n=0,stop=(ray[(j+N-1)%N]+3)%6;
   for(int x=ray[j];x!=stop;x=(x+1)%6)n|=1<<x;
   return n;
  }
  for(int j=0;j<N;j++)if(on(p,v[j],v[(j+1)%N])){
   int r=ray[j];return (1<<r)|(1<<((r+1)%6))|(1<<((r+2)%6));
  }
  return 0;
 }
};
struct Option{G g;U hit,back;};
struct Root{
 const Family&f;RegionShape P[12];vector<Option>opts;
 vector<int>row[66];U need=0;
 explicit Root(const Family&F):f(F){}
 U hit(G g,Pt p)const{
  Pair r=at(g.t,p);U mask=0;
  for(int i=0;i<N;i++)mask|=U(P[g.r].fan(P[0].v[i]-r))<<(6*i);
  return mask;
 }
 bool setup(Pt z){
  vector<array<Aff,4>>parts;
  for(int r=0;r<12;r++){
   G g{r,{}};auto&q=P[r];
   for(int i=0;i<N;i++){
    int a=(N+g.det()*i)%N;
    q.v[i]=at(g.lin(f.V[a]),z);
    int b=g.det()==1?f.dir[a]:(f.dir[(a+N-1)%N]+3)%6;
    q.ray[i]=g.direction(b);
   }
  }

  Pair*v=P[0].v;vector<H>heights;
  for(int i=0;i<N;i++){
   heights.push_back(f.V[i].y);
   for(int j=i+1;j<N;j++)if(j!=i+1&&!(i==0&&j==N-1)
    &&crossing(v[i],v[(i+1)%N],v[j],v[(j+1)%N]))return false;
  }
  sort(heights.begin(),heights.end(),[&](H a,H b){return a.at(z)<b.at(z);});
  for(int m=1;m<N;m++){
   H h=heights[m-1],k=heights[m];if(h.at(z)==k.at(z))continue;
   vector<pair<H,H>> intervals;
   for(int i=0;i<N;i++){
    Aff p=f.V[i],q=f.V[(i+1)%N];
    if(p.y.at(z)>q.y.at(z))swap(p,q);
    if(p.y.at(z)<=h.at(z)&&q.y.at(z)>=k.at(z)){
     int sx=f.dir[i]%3==1?0:-1;
     assert((q.x-p.x)==sx*(q.y-p.y));
     intervals.emplace_back(p.x+sx*(h-p.y),p.x+sx*(k-p.y));
    }
   }
   sort(intervals.begin(),intervals.end(),[&](auto&a,auto&b){return (a.first+a.second).at(z)<(b.first+b.second).at(z);});
   assert(!(intervals.size()&1));
   for(int j=0;j<int(intervals.size());j+=2){
    auto [a,b]=intervals[j];auto [c,d]=intervals[j+1];
    assert(a.at(z)<=c.at(z)&&b.at(z)<=d.at(z)&&(a+b).at(z)<(c+d).at(z));
    parts.push_back({Aff{a,h},Aff{b,k},Aff{c,h},Aff{d,k}});
   }
  }
  for(int r=0;r<12;r++){
   for(auto&B:parts){Box b;b.form(G{r,{}},B,z);P[r].pieces.push_back(b);P[r].fixed.emplace_back(b,z);}
  }
  for(int i=0;i<N;i++){
   int h=63^P[0].fan(v[i]);need|=U(h)<<(6*i);
   for(int k=0;k<6;k++){
    int w=(1<<k)|(1<<((k+1)%6))|(1<<((k+2)%6));
    if((w&h)==w)opts.push_back({G{-1,{}},U(w)<<(6*i),0});
   }
  }
  for(int r=0;r<12;r++){
   G g{r,{}};set<Pair>seen;
   for(Aff p:f.V)for(Aff q:f.V){
    g.t=p-g.lin(q);Pair o=at(g.t,z);
    if(!seen.insert(o).second)continue;
    bool blocked=false;
    for(auto &a:P[0].fixed){
     for(auto &b:P[r].fixed)if(a.overlaps(b,o)){blocked=true;break;}
     if(blocked)break;
    }
    if(!blocked){
     U a=hit(g,z),b=hit(g.back(),z);
     assert(a&&b&&!(a&~need)&&!(b&~need));opts.push_back({g,a,b});
    }
   }
  }
  for(int j=0;j<int(opts.size());j++)for(U x=opts[j].hit;x;x&=x-1)row[low(x)].push_back(j);
  return true;
 }
};
