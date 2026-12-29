// Exactly two acute vertices. Generate oriented unit boundary walks and enforce
// the entire tree of acute tips required by the 300-degree corners.
#include <iostream>
#include <fstream>
#include <array>
#include <vector>
#include <string>
#include <set>
#include <algorithm>
#include <cassert>
#ifdef NDEBUG
#error Enable assertions
#endif
using namespace std;
using Point=pair<int,int>;
Point operator+(Point p,Point q){return {p.first+q.first,p.second+q.second};}
Point operator*(int s,Point p){return {s*p.first,s*p.second};}
Point dir[6]={{1,0},{0,1},{-1,1},{-1,0},{0,-1},{1,-1}};
struct Isom{
 Point x,y,p;
 Point lin(Point r)const{return r.first*x+r.second*y;}
 Point cell(Point r)const{return lin(r)+3*p;}
 Isom times(const Isom &g)const{return {lin(g.x),lin(g.y),p+lin(g.p)};}
};
using Cells=vector<Point>;
using Port=array<Isom,4>;
using Hull=vector<Port>;
struct Box{
 int x0=1,x1=1,y0=1,y1=1,s0=2,s1=2;
 int span()const{return 2+min({x1-x0+y1-y0,s1-s0+x1-x0,s1-s0+y1-y0});}
 void add(Point p){
  auto [x,y]=p;
  x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y);s0=min(s0,x+y);s1=max(s1,x+y);
 }
};
struct Node{Isom f;int depth;};
const Isom I{{1,0},{0,1},{0,0}};
long long nodes[3]{},countby[41][7]{};
int owner[641][641];
int &slot(Point t){int x=320+t.first,y=320+t.second;assert(x>=0&&x<=640&&y>=0&&y<=640);return owner[x][y];}
// row owner = zero for vacant or 1-based index of its complete physical body
struct Tree{
 const Cells &C; const Hull &arms;
 vector<Node> todo;
 bool solve(int i,int k,int depth){
  if(i==int(todo.size())||todo[i].depth>=depth)return true;
  if(k==int(arms.size()))return solve(i+1,0,depth);
  Node w=todo[i];
  for(const auto& h:arms[k]){
   Isom g=w.f.times(h);
   int a=slot(g.cell(C[0]));bool ok=true;
   for(Point t:C)if(slot(g.cell(t))!=a){ok=false;break;}
   if(!ok)continue;
   if(!a){
    todo.push_back({g,w.depth+1});int id=todo.size();
    for(Point t:C)slot(g.cell(t))=id;
   }
   bool result=solve(i,k+1,depth);
   if(!a){
    for(Point t:C)slot(g.cell(t))=0;
    todo.pop_back();
   }
   if(result)return true;
  }
  return false;
 }
 int failure(){
  int depth=0;todo.push_back({I,0});for(Point t:C)slot(t)=1;
  for(int d=1;d<=2;d++)if(!solve(0,0,d)){depth=d;break;}
  for(Point t:C)slot(t)=0;
  return depth;
 }
};
bool used[63][63];
int first;
ofstream failures;
int directions[64];Point path[65];char turns[64];
bool canonical(const string& word){
 if(string(word.rbegin(),word.rend())<word)return false;
 
 string cyclic="4"+word;
 for(size_t i=1;i<cyclic.size();i++)if(cyclic[i]=='4'){
  string s=cyclic.substr(i+1)+cyclic.substr(0,i);
  if(s<word||string(s.rbegin(),s.rend())<word)return false;
 }
 return true;
}
void accept(int n,int holes,const Box &box){
 string word(turns+1,turns+n);
 if(!canonical(word))return;
 int other=1+word.find('4');assert(other>0 && other<n);
 Hull arms;
 for(int i=1;i<n;i++)if(turns[i]=='0'){
  int t=(directions[i-1]+3)%6;
  Port q;int j=0;
  for(int a:{0,other})for(int sign:{1,-1}){
   int k=(t+(sign<0)-sign*directions[a]+6)%6;
   Isom f{dir[k],dir[(k+6+sign)%6],{0,0}};
   f.p=path[i]+(-1)*f.lin(path[a]);q[j++]=f;
  }
  arms.push_back(q);
 }
 assert(int(arms.size())==holes);
 Cells C;
 int area=0;
 for(int i=0;i<n;i++)area+=path[i].first*path[i+1].second-path[i].second*path[i+1].first;
 assert(area>0);
 for(int y=box.y0;y<=box.y1;y++){
  if(y%3==0)continue;
  int row[64],m=0;
  for(int i=0;i<n;i++){
   auto [a,b]=path[i];auto [c,d]=path[i+1];
   if((3*b<y)!=(3*d<y))row[m++]=3*a+(y-3*b)*(c-a)/(d-b);
  }
  sort(row,row+m);assert(m%2==0);
  for(int x=box.x0;x<=box.x1;x++)if((x-y)%3==0&&((lower_bound(row,row+m,x)-row)&1))C.emplace_back(x,y);
 }
 assert(area==int(C.size()));
 int d=holes?Tree{C,arms,{}}.failure():0;
 countby[holes][d]++;
 char cat='T';
 if(d){
  failures<<cat<<' '<<word<<' '<<d<<'\n';
 }else{
  sort(C.begin(),C.end());cout<<cat<<' '<<word<<' '<<area<<' '<<box.span();
  for(auto [x,y]:C)cout<<' '<<x<<' '<<y;
  cout<<'\n';
 }
}
void walk(int n,int winding,int holes,int extra,Box b){
 nodes[first]++;
 int d=directions[n-1];Point v=path[n];
 if(v==Point(0,0)){
  if(d==4&&winding==6&&extra==1)accept(n,holes,b);
  return;
 }
 auto [x,y]=v;x+=31;y+=31;
 assert(x>=0&&y>=0&&x<63&&y<63&&n<63);
 if(used[x][y])return;
 used[x][y]=true;
 for(int z=-2;z<=2-extra;z++){
  int j=(d+z+6)%6;
  Box next=b;next.add(3*v+dir[j]+dir[(j+1)%6]);
  if(next.span()>29)continue;
  directions[n]=j;turns[n]=char('2'+z);path[n+1]=v+dir[j];
  walk(n+1,winding+z,holes+(z==-2),extra+(z==2),next);
 }
 used[x][y]=false;
}
int main(int argc,char**argv){
 assert(argc==2);failures.open(argv[1]);assert(failures);
 ios::sync_with_stdio(false);
 for(first=2;first<=2;first++){
  directions[0]=0;path[1]=dir[0];
  walk(1,first,0,0,Box());
  cerr<<"first turn "<<first<<" nodes "<<nodes[first]<<endl;
 }
 for(int i=0;i<41;i++)for(int d=0;d<=6;d++)if(countby[i][d])cerr<<i<<" notches, "<<(d==6?"no tip (depth 1)":("stage "+to_string(d)))<<" count "<<countby[i][d]<<'\n';
 failures.flush();cout.flush();assert(failures&&cout);
}
