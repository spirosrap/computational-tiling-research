#pragma once
#include "field.hpp"
struct Placed{G p,h;U supplied;};
struct ZoneSearch{
 const Zone& z;const Root&r;Pt p;
 vector<Bound>B[12];
 unordered_map<G,bool,Hash>known;
 vector<Placed>W;
 LL nodes=0;
 ZoneSearch(const Zone&cell,const Root&table):z(cell),r(table),p(z.centre()){
  for(int j=0;j<12;j++)for(auto&t:r.P[j].pieces)B[j].emplace_back(t,p);
  W.push_back({G{},G{},0});
 }
 bool inspect(G g)const{
  Pair u=at(g.t,p);
  if(!g.r&&u==Pair{})return {};
  for(int i=0;i<int(B[0].size());i++)for(int j=0;j<int(B[g.r].size());j++){
   if(!B[0][i].overlaps(B[g.r][j],u))continue;
   // If identical physical maps are possible anywhere, a true packing
   // might use a previously seen tile again. Do not reject that option.
   if(!g.r){
    int a=z.sign(g.t.x),b=z.sign(g.t.y);
    if(a%2==0&&b%2==0){
     assert(a==2||b==2);return false;
    }
   }
   if(!z.dim())return true;
   auto&a=r.P[0].pieces[i].f;auto&b=r.P[g.r].pieces[j].f;
   int q=0;bool strict=true;
   for(H delta:{g.t.x,g.t.y,g.t.x+g.t.y}){
    H u=a[q+1]-b[q]-delta,v=b[q+1]+delta-a[q];
    if(z.sign(u)!=1){strict=false;break;}
    if(z.sign(v)!=1){strict=false;break;}
    q+=2;
   }
   if(strict)return true;
  }
  return false;
 }
 bool check(G g){
  auto [it,ok]=known.try_emplace(g);
  if(ok)it->second=inspect(g);
  return it->second;
 }
 bool cover(int k,int start,int d,U need){
  ++nodes;
  if(!need){
   if(d>1)for(int j=start;j<int(W.size());j++)if(!probe(j,d-1))return false;
   return true;
  }
  int best=1000000,index=-1;
  for(U h=need;h;h&=h-1){
   int i=low(h),n=0;
   for(int j:r.row[i])if(!(r.opts[j].hit&~need)&&++n>=best)break;
   if(!n)return false;
   if(n<best){best=n;index=i;if(best==1)break;}
  }
  assert(index>=0);
  for(int j:r.row[index]){
   const auto &t=r.opts[j];if(t.hit&~need)continue;
   if(t.g.r<0){if(cover(k,start,d,need^t.hit))return true;continue;}
   G g=W[k].p.times(t.g);
   bool free=true;
   for(int i=int(W.size())-1;i>=0;i--)if(i!=k){
    if(check(W[i].h.times(g))){free=false;break;}
   }
   if(!free)continue;
   W.push_back({g,g.back(),t.back});
   bool ok=(d==1||probe(W.size()-1,1))&&cover(k,start,d,need^t.hit);
   W.pop_back();if(ok)return true;
  }
  return false;
 }
 bool probe(int k,int depth){
  return cover(k,W.size(),depth,r.need^W[k].supplied);
 }
};
