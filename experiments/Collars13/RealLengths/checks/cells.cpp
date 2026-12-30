// Independent rational-sample verifier by half-height interval rows.
// Vertex sectors are read off the elementary-triangle occupancy, even at
// flat contacts. The only sampled vertices are the 13 genuine corners.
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
struct Test{U hits;bool overlap;};
struct Fixed{F pose,back;};
struct Token{F g;U covers;bool paper;};
int lsb(U x){assert(x);return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
struct Engine{
 Piece core[12];
 unordered_map<uint64_t,Test> table;
 vector<Fixed> bodies;
 vector<Token> option;
 vector<int> row[78];vector<int> order;
 U demand=0;
 long long nodes=0;
 int net=0;
 Test check(F f){
  int r=rot(f),x=f[4],y=f[5];
  assert(abs(x)<10000&&abs(y)<10000);
  uint64_t key=(r*20000ULL+x+10000)*20000ULL+y+10000;
  auto i=table.find(key);if(i!=table.end())return i->second;
  const Piece&q=core[r],&p=core[0];
  if(p.common(q,x,y))return table[key]={0,true};
  U mask=0;
  for(int j=0;j<13;j++){
   auto [a,b]=p.v[j];int fan=q.fan(a-x,b-y);
   mask|=U(fan)<<(6*j);
  }
  return table[key]={mask,false};
 }
 bool init(const string&w,int t,int den){
  // Constant directions are recovered from the stored base vertices.
  const P seed[]={{0,0},{1,-1},{2,-1},{3,-2},{5,-2},{5,-1},{4,-1},{3,0},{3,1},{2,2},{1,2},{1,1},{0,1}};
  P pos{},v[13];set<P>used;
  assert(w.size()==13&&den>0);
  for(int j=0;j<13;j++){
   v[j]=pos;P a=seed[j],b=seed[(j+1)%13];
   int x=b.first-a.first,y=b.second-a.second,k=max(abs(x),abs(y));
   P d={x/k,y/k};
   assert(find(begin(dir),end(dir),d)!=end(dir));
   int length=den*k+(w[j]=='+'?t:w[j]=='-'?-t:0);assert(length>0);
   for(int n=0;n<length;n++){
    if(!used.insert(pos).second)return false;
    pos=pos+d;
   }
  }
  assert(pos==P{});
  long long size=0;
  for(int j=0;j<13;j++){
   const auto&a=v[j],&b=v[(j+1)%13];
   size+=a.first*b.second-a.second*b.first;
  }
  assert(size>0);
  for(int r=0;r<12;r++){auto z=core[r].prepare(D[r],v);assert(z==size);}
  for(int j=0;j<13;j++){
   auto [x,y]=v[j];
   int sectors=63-core[0].fan(x,y);
   assert(__builtin_popcount(sectors)==2||__builtin_popcount(sectors)==4||__builtin_popcount(sectors)==5);
   demand|=U(sectors)<<(6*j);
  }
  for(int r=0;r<12;r++){
   set<P>translations;
   for(auto [a,b]:v)for(auto [u,z]:core[r].v)
    translations.emplace(a-u,b-z);
   for(auto [x,y]:translations){
    F g=D[r];g[4]=x;g[5]=y;
    auto t=check(g);if(t.overlap)continue;
    assert(t.hits&&!(t.hits&~demand));
    option.push_back({g,t.hits,false});net++;
   }
  }
  reverse(option.begin(),option.end());
  int hand=7;
  for(int i=0;i<6;i++){
   for(int j=0;j<13;j++){
    U z=U(hand)<<(6*j);
    if((z&demand)==z)option.push_back({I,z,true});
   }
   hand=((hand*2)&63)|(hand>>5);
  }
  for(int j=0;j<int(option.size());j++)
   for(U z=option[j].covers;z;z&=z-1)row[lsb(z)].push_back(j);
  for(U f=demand;f;f&=f-1)order.push_back(lsb(f));
  stable_sort(order.begin(),order.end(),[&](int i,int j){return row[i].size()<row[j].size();});
  bodies.push_back({I,I});return true;
 }
 bool support(int root,int k){
  U rest=demand;
  for(int i=0;i<int(bodies.size());i++)if(i!=root){
   auto link=check(times(bodies[root].back,bodies[i].pose));
   assert(!link.overlap&&!(link.hits&~rest));
   rest&=~link.hits;
  }
  return search(root,k,rest,bodies.size(),0);
 }
 bool search(int root,int k,U rest,int base,int pos){
  ++nodes;
  if(!rest){
   if(k>=2)for(int i=int(bodies.size())-1;i>=base;i--)
    if(!support(i,k-1))return false;
   return true;
  }
  int best=100000;pos=-1;
  for(int i=0;i<int(order.size());i++)if((rest>>order[i])&1){
   int count=0;
   for(int j:row[order[i]])if((option[j].covers&~rest)==0&&++count>=best)break;
   if(!count)return false;
   if(count<best){best=count;pos=i;if(count==1)break;}
  }
  assert(pos>=0);
  for(int j:row[order[pos]]){
   const auto&cand=option[j];
   if(cand.covers&~rest)continue;
   if(cand.paper){
    if(search(root,k,rest&~cand.covers,base,pos+1))return true;
   }else{
    F g=times(bodies[root].pose,cand.g);bool ok=true;
    F h=inv(g);
    for(int i=0;i<int(bodies.size());i++)if(i!=root&&check(times(h,bodies[i].pose)).overlap){ok=false;break;}
    if(!ok)continue;
    bodies.push_back({g,h});
    bool ans=(k==1||support(int(bodies.size())-1,1))&&search(root,k,rest&~cand.covers,base,pos+1);
    bodies.pop_back();
    if(ans)return true;
   }
  }
  return false;
 }
};
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int a,b;string word;
 while(cin>>word>>a>>b){
  Engine E;cout<<word<<" "<<a<<" "<<b;
  if(!E.init(word,a,b)){cout<<" non\n";continue;}
  cout<<" "<<E.net;
  for(int k=1;k<=3;k++){E.nodes=0;bool ok=E.support(0,k);cout<<" "<<ok<<"."<<E.nodes;if(!ok)break;}
  cout<<"\n";
 }
 assert(cin.eof());
}
