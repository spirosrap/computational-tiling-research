// Compute the actual vertex-contact graph of the periodic packing and
// test every prefix of a radius-six ball. This is an extra positive check.
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <array>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
struct T{int x,y,s;};
struct Tile{
 int r,x,y;
 bool operator==(const Tile&b)const{return r==b.r&&x==b.x&&y==b.y;}
};
constexpr int W=256, K=W*W, O=W/2;
int marked[2*K],used[2*K],entered[K],epoch, fan[K];
int site(int x,int y){
 assert(abs(x)<O-1&&abs(y)<O-1);
 return (x+O)*W+y+O;
}
int m,n,w,b,h;
T P[12][20];
Tile owner[240];
vector<Tile> links[12];
int residue(T a){
 int v=(a.y%h+h)%h,d=(a.y-v)/h;
 int u=((a.x-b*d)%w+w)%w;
 return 2*(h*u+v)+a.s;
}
void setup(){
 assert(1<=m&&m<=12&&1<=n&&n<=20);
 assert(w>0&&h>0&&b>=0&&b<w&&m*n==2*w*h);
 for(int i=0;i<m*n;i++)owner[i].r=-1;
 for(int i=0;i<m;i++){
  links[i].clear();
  for(int j=0;j<n;j++){
   auto &p=P[i][j];cin>>p.x>>p.y>>p.s;
   assert(cin&&(p.s==0||p.s==1));
   auto&t=owner[residue(p)];assert(t.r<0);t={i,p.x,p.y};
  }
 }
 for(int i=0;i<m;i++){
  auto include=[&](T p){
   auto [j,a,c]=owner[residue(p)];
   assert(j>=0);
   Tile u{j,p.x-a,p.y-c};
   if(u==Tile{i,0,0})return;
   if(find(links[i].begin(),links[i].end(),u)==links[i].end())links[i].push_back(u);
  };
  auto point=[&](int x,int y){
   include({x,y,0});include({x-1,y-1,1});
   for(int t=0;t<2;t++){include({x-1,y,t});include({x,y-1,t});}
  };
  for(int j=0;j<n;j++){
   auto [x,y,s]=P[i][j];point(x+s,y+s);point(x+1,y);point(x,y+1);
  }
 }
}
struct Disk{
 int vertices=0,boundary=0,cells=0,broken=0;
 int split(int z){return __builtin_popcount(z^((z>>1)|((z&1)<<5)))>2;}
 void wedge(int v,int a){
  if(entered[v]!=epoch){entered[v]=epoch;fan[v]=0;vertices++;}
  int &u=fan[v];
  assert(!(u&(1<<a)));
  broken-=split(u);u|=1<<a;broken+=split(u);
 }
 void add(T p,int u,int v){
  auto [x,y,s]=p;int i=site(x+u,y+v);
  assert(used[2*i+s]!=epoch);used[2*i+s]=epoch;
  int k=2*i+1-s,shift=2*(2*s-1);
  cells++;boundary+=3-2*((used[k]==epoch)+(used[k+shift]==epoch)+(used[k+W*shift]==epoch));
  wedge(i+(W+1)*s,3*s);wedge(i+W,2-s);wedge(i+1,4+s);
 }
 bool pass(){return broken==0 && 2*vertices==2+cells+boundary;}
};
int ball(int r,array<int,7>& sizes){
 ++epoch;Disk d;vector<Tile> todo;
 auto push=[&](Tile t){
  T p=P[t.r][0];int id=2*site(p.x+t.x,p.y+t.y)+p.s;
  if(marked[id]!=epoch){marked[id]=epoch;todo.push_back(t);}
 };
 push({r,-P[r][0].x,-P[r][0].y});
 int a=0;
 for(int depth=0;depth<=6;depth++){
  int end=int(todo.size());sizes[depth]=end-a;assert(end>a);
  for(int j=a;j<end;j++){
   auto [i,x,y]=todo[j];
   for(int p=0;p<n;p++)d.add(P[i][p],x,y);
   if(depth<6)for(auto t:links[i])push({t.r,t.x+x,t.y+y});
  }
  if(!d.pass())return depth;
  a=end;
 }
 return 7;
}
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 string k;int count=0,unknown=0,calls=0;long long cells=0;
 while(cin>>k>>n>>w>>b>>h>>m){
  setup();count++;
  array<int,7> sizes{};
  int r=0;
  for(;r<m;r++){calls++;if(ball(r,sizes)==7)break;}
  if(r==m){cout<<k<<" -1\n";unknown++;continue;}
  cout<<k<<' '<<r;for(int a:sizes){cout<<' '<<a;cells+=a*n;}cout<<'\n';
 }
 assert(cin.eof()&&count>0);
 cerr<<"periods "<<count<<" root tests "<<calls<<" strict six "<<(count-unknown)<<" cells "<<cells<<" unresolved "<<unknown<<"\n";
 return unknown?2:0;
}
