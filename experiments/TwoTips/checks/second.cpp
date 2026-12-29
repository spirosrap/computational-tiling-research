// Independent verification by perimeter traversal, half-height strip fill,
// and tip demands reconstructed by counting occupied sectors. The second
// count uses sorted physical cell footprints, no slot-owner marking tree.
#include <array>
#include <vector>
#include <algorithm>
#include <string>
#include <iostream>
#include <fstream>
#include <utility>
#include <cassert>
#include <cstdint>
#ifdef NDEBUG
#error Enable assertions
#endif
using namespace std;
using Point=pair<int,int>;
using Cell=array<int,3>;
Point operator+(Point a,Point b){return {a.first+b.first,a.second+b.second};}
Point operator-(Point a,Point b){return {a.first-b.first,a.second-b.second};}
Point operator*(int s,Point a){return {s*a.first,s*a.second};}
const Point D[6]={{1,0},{0,1},{-1,1},{-1,0},{0,-1},{1,-1}};
struct Map{
 Point o,x,y;
 Point at(Point z)const{return o+z.first*x+z.second*y;}
 Map after(Map r)const{return {at(r.o),at(r.x)-o,at(r.y)-o};}
};
const Map I{{0,0},{1,0},{0,1}};
constexpr int B=44,side=2*B+1;
int id(int x,int y,int b){
 assert(abs(x)<=B&&abs(y)<=B);
 return 2*((x+B)*side+y+B)+b;
}
int mapped(Map m,Cell c){
 auto [x,y,k]=c;
 auto u=m.at({x+1,y}),v=m.at({x,y+1}),w=m.at({x+k,y+k});
 int i=min({u.first,v.first,w.first}),j=min({u.second,v.second,w.second});
 Point p{i,j};return id(i,j,u!=p&&v!=p&&w!=p);
}
using Foot=vector<int>;
vector<Cell> poly;
Foot image(Map m){
 Foot a;a.reserve(poly.size());
 for(auto c:poly)a.push_back(mapped(m,c));
 sort(a.begin(),a.end());return a;
}
bool comp(const Foot& a,const Foot& b){
 auto i=a.begin(),j=b.begin();
 while(i!=a.end()&&j!=b.end()){
  if(*i==*j)return a==b;
  if(*i<*j)i++;else j++;
 }
 return true;
}
struct Option{Map m;Foot f;};
using Choices=vector<Option>;
vector<Choices> lists;
vector<const Foot*> placed;
vector<Map> first;
bool test(int p,int until){
 if(p==until)return true;
 int n=lists.size();
 for(const auto& opt:lists[p%n]){
  Map g=opt.m;
  Foot q;
  if(p>=n){g=first[(p-n)/n].after(g);q=image(g);}
  const Foot& a=p<n?opt.f:q;
  bool valid=true;
  for(const Foot *b:placed)if(!comp(a,*b)){valid=false;break;}
  if(!valid)continue;
  if(p<n)first.push_back(g);
  placed.push_back(&a);
  bool win=test(p+1,until);
  placed.pop_back();
  if(p<n)first.pop_back();
  if(win)return true;
 }
 return false;
}
int occupied[side*side*2]{};
int when=0;
Point v[52];
int d[50],z[50];
string word;
ofstream failures;
long long sofar[10][3]{},countAll=0;
vector<Point> scaled;
int lo[3],hi[3];
// At the half-integer height y+1/2, the horizontal intersection of each
// included elementary face is a half-long interval. Its doubled left
// endpoint has parity equal to that face's orientation.
void fill(int n){
 ++when;poly.clear();
 int ym=0,yM=0;
 for(int i=0;i<n;i++){ym=min(ym,v[i].second);yM=max(yM,v[i].second);}
 for(int y=ym;y<yM;y++){
  int x[48],m=0;
  for(int i=0;i<n;i++)if((v[i].second>y)!=(v[i+1].second>y))x[m++]=v[i].first+v[i+1].first;
  sort(x,x+m);assert(!(m%2));
  for(int i=0;i<m;i+=2)for(int u=x[i];u<x[i+1];u++){
   int t=(u+100)%2,a=(u-t)/2;
   poly.push_back({a,y,t});occupied[id(a,y,t)]=when;
  }
 }
 assert(!poly.empty()&&poly.size()<=60);
}
using Wedge=pair<Point,int>;
int demand(int n,int f){
 if(f==0)return 0;
 vector<Wedge> offer,want;
 for(int i=0;i<n;i++){
  auto [x,y]=v[i];
  int ids[6]={id(x,y,0),id(x-1,y,1),id(x-1,y,0),id(x-1,y-1,1),id(x,y-1,0),id(x,y-1,1)};
  int l=-1,r=-1,k=0;
  for(int j=0;j<6;j++){if(occupied[ids[j]]==when){k++;l=j;}else r=j;}
  if(k==1)offer.push_back({v[i],l});
  if(k==5)want.push_back({v[i],r});
 }
 assert(offer.size()==2&&int(want.size())==f);
 Foot root=image(I);lists.clear();
 for(auto [p,t]:want){
  Choices L;
  for(auto [u,s]:offer){
   // Generate the two maps from their action on the ray pair.
   for(int sign:{1,-1})for(int r=0;r<6;r++){
    Map g{{0,0},D[r],D[(r+sign+6)%6]};
    Point a=g.at(D[s]),b=g.at(D[(s+1)%6]);
    if(sign<0)swap(a,b);
    if(a!=D[t]||b!=D[(t+1)%6])continue;
    g.o=p-g.at(u);auto dest=image(g);
    if(comp(root,dest))L.push_back({g,std::move(dest)});
   }
  }
  if(L.empty())return 1;
  lists.push_back(std::move(L));
 }
 placed.clear();placed.push_back(&root);
 int m=lists.size();
 if(!test(0,m))return 1;
 if(!test(0,m+m*m))return 2;
 return 0;
}
bool normal(int n,int second){
 // Compare the normalized word at both tips in both traversal orders.
 for(int i:{0,second})for(int sign:{-1,1}){
  if(i==0&&sign==1)continue;
  for(int j=1;j<n;j++){
   int w=z[(i+j*sign+n)%n];
   if(w<z[j])return false;
   if(w>z[j])break;
  }
 }
 return true;
}
void finish(int n,int second){
 if(!normal(n,second))return;
 word.clear();int f=0;
 for(int i=1;i<n;i++){word.push_back(char('2'+z[i]));f+=z[i]==-2;}
 assert(f<10);fill(n);
 int status=demand(n,f);sofar[f][status]++;countAll++;
 if(status){failures<<"T "<<word<<" "<<status<<'\n';return;}
 int m[3]{100,100,100},M[3]{-100,-100,-100};
 scaled.clear();
 for(auto [x,y,t]:poly){
  int a=x*3+1+t,b=y*3+1+t,h[3]={a,b,a+b};scaled.emplace_back(a,b);
  for(int k=0;k<3;k++){m[k]=min(m[k],h[k]);M[k]=max(M[k],h[k]);}
 }
 int s[3];for(int i=0;i<3;i++)s[i]=M[i]-m[i]+1;
 sort(s,s+3);assert(s[0]+s[1]<=29);
 sort(scaled.begin(),scaled.end());
 cout<<"T "<<word<<' '<<scaled.size()<<' '<<s[0]+s[1];
 for(auto [x,y]:scaled)cout<<" "<<x<<" "<<y;
 cout<<"\n";
}
// Track the running supports of the inside triangles of the oriented edges.
// Along a unit segment the third corner is the +60 degree neighbor of
// the initial vertex. Each center projection is the sum on its three vertices.
struct Range{
 int i=1,j=1,k=1,l=1,m=2,r=2;
 bool add(Point p,Point q,int d){
  Point u=p+D[(d+1)%6];
  int x=p.first+q.first+u.first,y=p.second+q.second+u.second;
  i=min(i,x);j=max(j,x);k=min(k,y);l=max(l,y);m=min(m,x+y);r=max(r,x+y);
  return j-i+l-k<=27||j-i+r-m<=27||l-k+r-m<=27;
 }
};
bool used[51][51];
long long nodes=0;
void step(int n,int turns,int second,Range b){
 ++nodes;
 for(int t=-2;t<=2-(second!=0);t++){
  int dir=(d[n-1]+t+6)%6;
  auto p=v[n],q=p+D[dir];
  Range next=b;
  if(!next.add(p,q,dir))continue;
  int x=q.first+25,y=q.second+25;
  assert(n<47&&min(x,y)>=0&&max(x,y)<=50);
  if(used[x][y])continue;
  v[n+1]=q;d[n]=dir;z[n]=t;
  int at=t==2?n:second;
  if(q==Point{0,0}){
   if(at&&dir==4&&turns+t==6)finish(n+1,at);
   continue;
  }
  // The last step must be (0,1) to (0,0). Reserve its starting vertex.
  if(p==Point{0,1})continue;
  used[x][y]=true;step(n+1,turns+t,at,next);used[x][y]=false;
 }
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);
 assert(argc==2);
 failures.open(argv[1]);assert(failures);
 v[0]={0,0};v[1]={1,0};d[0]=0;z[0]=2;
 used[26][25]=true;
 step(1,2,0,Range{});
 cout.flush();failures.flush();assert(cout&&failures);
 cerr<<nodes<<" nodes, "<<countAll<<" free shapes\n";
 for(int f=0;f<10;f++)for(int k=0;k<=2;k++)if(sofar[f][k])cerr<<f<<" "<<k<<" "<<sofar[f][k]<<"\n";
}
