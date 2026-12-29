// Rooted enumeration with a monotonically exposed list. Coordinates are
// numerators of centroids in denominator three. No area or span heuristic.
#include <iostream>
#include <fstream>
#include <cassert>
#include <algorithm>
#include <array>
#include <string>
#include <vector>
#include <map>
#include <cstdint>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using P=pair<int,int>;
P operator+(P a,P b){return {a.first+b.first,a.second+b.second};}
P operator-(P a,P b){return {a.first-b.first,a.second-b.second};}
P operator*(int n,P p){return {n*p.first,n*p.second};}
int mod(int k){return (k%3+3)%3;}
int mod6(int k){return (k%6+6)%6;}
const P D[]={{1,0},{0,1},{-1,1},{-1,0},{0,-1},{1,-1}};
const P step[]={{1,1},{-2,1},{1,-2}};
struct Map{
 P x,y,t;
 P lin(P p)const{return p.first*x+p.second*y;}
 P cell(P p)const{return lin(p)+3*t;}
 Map after(const Map&h)const{return {lin(h.x),lin(h.y),lin(h.t)+t};}
};
Map op[12];
Map pin(P a,int r,P b,int s,int hand){
 int k=mod6(s-hand*r);
 Map M{D[k],D[mod6(k+hand)],{}};M.t=b-M.lin(a);return M;
}
int axis(int a,int b){return !b?0:!a?1:2;}
int wx[12],wy[12];
constexpr int maxN=20;
int bound=maxN;
struct Ranges{
 int x,y,s,X,Y,S;
 Ranges add(P t)const{
  auto [i,j]=t;
  return {min(x,i),min(y,j),min(s,i+j),max(X,i),max(Y,j),max(S,i+j)};
 }
};
struct Count{
 int64_t fixed=0,free=0,sum=0,hole=0,first=0,second=0,remain=0;
} C[maxN+1];
ofstream reject;
int mask[49][49];
int& fan(P v){auto[x,y]=v;assert(abs(x)<=24&&abs(y)<=24);return mask[x+24][y+24];}
int lead[64],bits[64];
int owner[385][385];
int&slot(P p){assert(abs(p.first)<=192&&abs(p.second)<=192);return owner[p.first+192][p.second+192];}
struct Node{Map f;int d;};
#include "inward.hpp"
P active[maxN+1],frontier[96];
bool used[97][97];
bool &known(P p){auto [x,y]=p;assert(abs(x)<=48&&abs(y)<=48);return used[x+48][y+48];}
void examine(int n,int span,int sym){
 Count&out=C[n];++out.free;assert(sym>0&&12%sym==0);out.sum+=12/sym;
 P V[3*maxN];int size=0;
 auto add=[&](P v,int j){
  int&m=fan(v);
  if(!m)V[size++]=v;
  assert(!(m>>j&1));m|=1<<j;
 };
 for(int i=0;i<n;i++){
  auto [a,b]=active[i];int r=mod(a),u=r-1;
  int x=(a-r)/3,y=(b-r)/3;
  add({x+u,y+u},3*u);add({x+1,y},2-u);add({x,y+1},4+u);
 }
 int per=0;P start{};bool pinch=false;
 for(int i=0;i<size;i++){
  int t=fan(V[i]);if(t==63)continue;
  if(lead[t]<0)pinch=true;
  start=V[i];
  per+=bits[t&~(((t<<1)&63)|(t>>5))];
 }
 int edges=(3*n+per)/2;assert(2*edges==3*n+per);
 int h=1-size+edges-n;assert(h>=0&&(!pinch||h>0));
 if(h){out.hole++;for(int i=0;i<size;i++)fan(V[i])=0;return;}
 assert(per<=n+2&&per>0);
 int ray[maxN+2],z[maxN+2];P verts[maxN+2],p=start;
 for(int i=0;i<per;i++){
  int t=fan(p);ray[i]=lead[t];z[i]=5-bits[t];assert(ray[i]>=0&&z[i]>=0);
  verts[i]=p;p=p+D[ray[i]];assert(i+1==per||p!=start);
 }
 assert(p==start);
 for(int i=0;i<size;i++)fan(V[i])=0;
 // Highest turn first, then least lexicographic turn sequence over both senses.
 int apex=*max_element(z,z+per);int best=-1,sign=1;
 for(int i=0;i<per;i++)if(z[i]==apex)for(int a:{1,-1}){
  bool smaller=best<0;
  if(!smaller)for(int j=1;j<per;j++){
   int u=z[(i+per+a*j)%per],v=z[(best+per+sign*j)%per];
   if(u!=v){smaller=u<v;break;}
  }
  if(smaller){best=i;sign=a;}
 }
 string key;
 for(int j=0;j<per;j++)key+=char('0'+z[(best+per+sign*j)%per]);
 int fail=*min_element(z,z+per)<2?Inward{}.test(active,n,verts,ray,z,per):0;
 if(fail){
  (fail==1?out.first:out.second)++;
  reject<<"P "<<key<<" "<<fail<<"\n";
 }else{
  out.remain++;
  Map g=pin(verts[best],sign>0?ray[best]:ray[(best+per-1)%per]+3,{0,0},0,sign);
  P B[maxN];for(int i=0;i<n;i++)B[i]=g.cell(active[i]);sort(B,B+n);
  cout<<"P "<<key<<" "<<n<<" "<<span;
  for(int i=0;i<n;i++)cout<<" "<<B[i].first<<" "<<B[i].second;
  cout<<'\n';
 }
}
void visit(int n,const Ranges&r){
 ++C[n].fixed;
 int s[3]={r.X-r.x,r.Y-r.y,r.S-r.s};
 if(s[0]>s[1]||s[1]>s[2])return;
 P original[maxN],other[maxN];
 copy_n(active,n,original);sort(original,original+n);
 int sym=1;
 for(int k=1;k<12;k++)if(s[wx[k]]==s[0]&&s[wy[k]]==s[1]){
  for(int j=0;j<n;j++)other[j]=op[k].lin(active[j]);
  P v=*min_element(other,other+n);
  int t=mod(v.first);assert(t==1||t==2);
  if(t<active[0].first)return;
  if(t>active[0].first)continue;
  for(int j=0;j<n;j++)other[j]=other[j]-v+P{t,t};
  sort(other,other+n);
  int u=0;while(u<n&&other[u]==original[u])u++;
  if(u==n)sym++;
  else if(other[u]<original[u])return;
 }
 examine(n,s[0]+s[1]+2,sym);
}
void grow(int n,int head,int tail,Ranges box){
 visit(n,box);if(n==bound)return;
 P a=active[n-1];int sign=mod(a.first)==1?1:-1,old=tail;
 for(P b:step){
  P p=a+sign*b;
  if(p<active[0]||known(p))continue;
  assert(tail<96);frontier[tail++]=p;known(p)=true;
 }
 for(int i=head;i<tail;i++){
  active[n]=frontier[i];grow(n+1,i+1,tail,box.add(active[n]));
 }
 for(int i=old;i<tail;i++)known(frontier[i])=false;
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);assert(argc==3);
 bound=stoi(argv[1]);assert(1<=bound&&bound<=maxN);
 reject.open(argv[2]);assert(reject);
 for(int i=0;i<12;i++){
  op[i]={D[i%6],D[mod6(i+(i<6?1:-1))],{0,0}};
  wx[i]=axis(op[i].x.first,op[i].y.first);wy[i]=axis(op[i].x.second,op[i].y.second);
 }
 for(int m=0;m<64;m++){
  lead[m]=-1;bits[m]=__builtin_popcount(m);
  int starts=m&~(((m<<1)&63)|(m>>5));
  if(__builtin_popcount(starts)==1)lead[m]=__builtin_ctz(starts);
 }
 for(int a:{1,2}){
  active[0]={a,a};known(active[0])=true;grow(1,0,0,{a,a,2*a,a,a,2*a});known(active[0])=false;
  cerr<<"completed anchor "<<a<<"\n";
 }
 cerr<<"n fixed free orbits holes forced1 forced2 pending\n";
 for(int i=1;i<=bound;i++){
  const auto&t=C[i];
  cerr<<i<<" "<<t.fixed<<" "<<t.free<<" "<<t.sum<<" "<<t.hole<<" "<<t.first<<" "<<t.second<<" "<<t.remain<<"\n";
  assert(t.sum==t.fixed&&t.free==t.hole+t.first+t.second+t.remain);
 }
 reject.flush();cout.flush();assert(reject&&cout);
}
