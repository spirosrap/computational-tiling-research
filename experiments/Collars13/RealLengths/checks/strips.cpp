// Real edge length family. Simultaneous registration is not assumed.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <set>
#include <map>
#include <unordered_map>
#include <cassert>
#include <cstdint>
#include <string>
#include <cmath>
using namespace std;
#ifdef NDEBUG
#error enable asserts
#endif
using U=__uint128_t;
int low(U u){assert(u);return uint64_t(u)?__builtin_ctzll(uint64_t(u)):64+__builtin_ctzll(uint64_t(u>>64));}
struct V {
 int a=0,b=0;
 bool operator==(V v)const{return a==v.a&&b==v.b;}
 bool operator<(V v)const{return a==v.a?b<v.b:a<v.a;}
};
V operator+(V u,V v){return {u.a+v.a,u.b+v.b};}
V operator-(V u,V v){return {u.a-v.a,u.b-v.b};}
V operator*(int t,V u){return {t*u.a,t*u.b};}
int cross(V u,V v){return u.a*v.b-u.b*v.a;}
const V D[]={{1,0},{0,1},{-1,1},{-1,0},{0,-1},{1,-1}};
bool on(V p,V a,V b){return !cross(p-a,b-a)&&(a.a-p.a)*(b.a-p.a)<=0&&(a.b-p.b)*(b.b-p.b)<=0;}
bool same(int a,int b){return (a<0&&b<0)||(a>0&&b>0);}
bool intersects(V a,V b,V c,V d){
 if(on(a,c,d)||on(b,c,d)||on(c,a,b)||on(d,a,b))return true;
 return cross(c-a,b-a)*1LL*cross(d-a,b-a)<0&&cross(a-c,d-c)*1LL*cross(b-c,d-c)<0;
}
const int bends[]={5,0,5,0,1,3,2,1,2,3,4,3,4};
constexpr int N=13;
struct G{
 int r=0;V t;
 bool operator==(const G&g)const{return r==g.r&&t==g.t;}
 bool operator<(const G&g)const{return r==g.r?t<g.t:r<g.r;}
 int sigma()const{return r<6?1:-1;}
 V linear(V p)const{return p.a*D[r%6]+p.b*D[(r+6+sigma())%6];}
 V at(V p)const{return linear(p)+t;}
 G combine(G g)const{return {(r+12+sigma()*(g.r%6))%6+6*((r<6)!=(g.r<6)),at(g.t)};}
 G back()const{
  G h{r>=6?r:(6-r)%6,{}};
  h.t=h.linear(-1*t);
  return h;
 }
};
struct GH{
 size_t operator()(G g)const{
  uint64_t z=(g.r*10001ULL+g.t.a+5000)*10001ULL+g.t.b+5000;
  z^=z>>15;z*=0x9e3779b185ebca87ULL;return z^(z>>29);
 }
};
struct Box{
 int a=999999,b=-999999,c=999999,d=-999999,e=999999,f=-999999;
 void add(V v){
  a=min(a,v.a);b=max(b,v.a);c=min(c,v.b);d=max(d,v.b);
  e=min(e,v.a+v.b);f=max(f,v.a+v.b);
 }
 bool clash(const Box& B,V t)const{
  return a<B.b+t.a&&b>B.a+t.a&&c<B.d+t.b&&d>B.c+t.b&&e<B.f+t.a+t.b&&f>B.e+t.a+t.b;
 }
 bool apart(const Box&B,V t)const{
  return a>B.b+t.a||b<B.a+t.a||c>B.d+t.b||d<B.c+t.b||e>B.f+t.a+t.b||f<B.e+t.a+t.b;
 }
};
struct Polar{
 array<V,N> v;
 array<int,N>dir,h;
 vector<Box> parts;
 Box hull;
 int at(V p)const{
  for(int i=0;i<N;i++)if(p==v[i])return h[i];
  for(int i=0;i<N;i++)if(on(p,v[i],v[(i+1)%N])){
   int x=dir[i];return (1<<x)|(1<<((x+1)%6))|(1<<((x+2)%6));
  }
  return 0;
 }
};
struct Column{G g;U hits;};
struct Relation{bool overlap;U hits;};
struct Known{G p,f;};
struct Problem{
 Polar T[12];vector<Column>L;vector<int>by[78];
 vector<Known> A;U required=0;
 unordered_map<G,Relation,GH> memory;
 unsigned long long nodes=0;
 int raw=0;
 bool build(string word,int m,int n){
  assert(word.size()==13&&n>0);
  V v{};
  for(int i=0;i<N;i++){
   T[0].v[i]=v;
   int s=(1+(i==3))*n+(word[i]=='+'?m:word[i]=='-'?-m:0);
   if(s<=0)return false;
   v=v+s*D[bends[i]];
  }
  assert((v==V{}));
  auto B=T[0].v;
  for(int i=0;i<N;i++)for(int j=i+1;j<N;j++){
   if(j==i+1||(i==0&&j==N-1))continue;
   if(intersects(B[i],B[(i+1)%N],B[j],B[(j+1)%N]))return false;
  }
  set<int> rows;
  for(auto p:B)rows.insert(p.b);
  // Decompose into full dimensional convex strips or triangles with
  // normals x,y,x+y. Vertex heights are integral in the sample frame.
  vector<array<V,4>>parts;int last=*rows.begin();
  for(int y:rows){
   int u=last;last=y;if(u==y)continue;
   vector<pair<int,int>>X;
   for(int j=0;j<N;j++){
    V p=B[j],q=B[(j+1)%N];if(p.b>q.b)swap(p,q);
    if(p.b<=u&&q.b>=y){
     int s=(q.a-p.a)/(q.b-p.b);
     X.push_back({p.a+s*(u-p.b),p.a+s*(y-p.b)});
    }
   }
   sort(X.begin(),X.end());assert(X.size()%2==0);
   for(int j=0;j<int(X.size());j+=2){
    auto [x1,x2]=X[j];auto [x3,x4]=X[j+1];
    assert(x1<=x3&&x2<=x4&&x1+x2<x3+x4);
    parts.push_back({V{x1,u},V{x2,y},V{x3,u},V{x4,y}});
   }
  }
  for(int r=0;r<12;r++){
   G g{r,{}};auto& q=T[r];
   for(int i=0;i<N;i++){
    q.v[i]=g.linear(B[(i*g.sigma()+N)%N]);q.hull.add(q.v[i]);
   }
   for(int i=0;i<N;i++){
    V d=q.v[(i+1)%N]-q.v[i];
    int j=0;
    while(j<6&&!(d==max(abs(d.a),abs(d.b))*D[j]))++j;
    assert(j<6);q.dir[i]=j;
   }
   for(int i=0;i<N;i++){
    int h=0;
    for(int j=q.dir[i];j!=(q.dir[(i+N-1)%N]+3)%6;j=(j+1)%6)h|=1<<j;
    q.h[i]=h;
   }
   for(auto piece:parts){
    Box v;
    for(auto p:piece)v.add(g.linear(p));q.parts.push_back(v);
   }
  }
  for(int i=0;i<N;i++){
   int h=63^T[0].h[i];required|=U(h)<<(6*i);
   for(int j=0;j<6;j++){
    int q=(1<<j)|(1<<((j+1)%6))|(1<<((j+2)%6));
    if((q&h)==q)L.push_back({G{-1,{}},U(q)<<(6*i)});
   }
  }
  set<G>all;
  for(int r=0;r<12;r++)for(V p:T[0].v)for(V q:T[r].v)all.insert(G{r,p-q});
  for(G g:all){
   auto s=relation(g);
   if(!s.overlap){
    assert(s.hits&&!(s.hits&~required));
    L.push_back({g,s.hits});raw++;
   }
  }
  for(int j=0;j<int(L.size());j++)for(U w=L[j].hits;w;w&=w-1)by[low(w)].push_back(j);
  return true;
 }
 Relation relation(G g){
  auto jt=memory.find(g);if(jt!=memory.end())return jt->second;
  const Polar &a=T[0],&b=T[g.r];V v=g.t;
  if(a.hull.apart(b.hull,v))return {false,0};
  if(a.hull.clash(b.hull,v)){
   for(auto &u:a.parts)for(auto &t:b.parts)if(u.clash(t,v))return memory[g]={true,0};
  }
  U z=0;
  for(int i=0;i<N;i++)z|=U(b.at(a.v[i]-v))<<(6*i);
  return memory[g]={false,z};
 }
 bool probe(int k,int depth){
  U need=required;
  for(int j=0;j<int(A.size());j++)if(k!=j){
   Relation r=relation(A[k].f.combine(A[j].p));assert(!r.overlap&&!(r.hits&~need));
   need^=r.hits;
  }
  return dfs(k,A.size(),depth,need);
 }
 bool dfs(int k,int start,int depth,U need){
  ++nodes;
  if(!need){
   if(depth>1)for(int j=start;j<int(A.size());j++)if(!probe(j,depth-1))return false;
   return true;
  }
  int x=-1,cost=100000;
  for(U w=need;w;w&=w-1){
   int i=low(w),count=0;
   for(int v:by[i])if(!(L[v].hits&~need))++count;
   if(!count)return false;
   if(count<cost){x=i;cost=count;if(cost==1)break;}
  }
  for(int j:by[x]){
   const auto &p=L[j];if(p.hits&~need)continue;
   if(p.g.r<0){if(dfs(k,start,depth,need^p.hits))return true;continue;}
   G g=A[k].p.combine(p.g);bool free=true;
   for(int i=int(A.size())-1;i>=0;i--)if(i!=k&&relation(A[i].f.combine(g)).overlap){free=false;break;}
   if(!free)continue;
   A.push_back({g,g.back()});
   bool works=(depth==1||probe(int(A.size())-1,1))&&dfs(k,start,depth,need^p.hits);
   A.pop_back();if(works)return true;
  }
  return false;
 }
 void run(){
  A.push_back({G{},G{}});
  cout<<" "<<raw;
  for(int d=1;d<=3;d++){
   nodes=0;bool result;
   result=probe(0,d);
   cout<<" "<<(result?1:0)<<"."<<nodes;
   if(!result)break;
  }
  cout<<endl;
 }
};
int main(){
 string word;int m,n;
 while(cin>>word>>m>>n){
  Problem p;cout<<word<<" "<<m<<" "<<n;
  if(p.build(word,m,n))p.run();
  else cout<<" non"<<endl;
 }
 assert(cin.eof());
 return 0;
}
