// Geometric exclusion for a packing of depth d. No discretization of offsets.
// This test uses local compatibility with a finite set of *known* bodies.
// At an expanded star its new real neighbors are probed independently.
#include <array>
#include <vector>
#include <algorithm>
#include <iostream>
#include <string>
#include <cassert>
#include <cstdint>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using W=__uint128_t;
struct V{int x,y;};
V operator+(V a,V b){return {a.x+b.x,a.y+b.y};}
V operator-(V a,V b){return {a.x-b.x,a.y-b.y};}
V operator*(int a,V b){return {a*b.x,a*b.y};}
const V dir[]={{1,0},{0,1},{-1,1},{-1,0},{0,-1},{1,-1}};
struct G{int r;V t;};
int prod[12][12],inv[12];
V e[12],f[12];
void group(){
 for(int i=0;i<12;i++){
  int a=i<6?1:-1;e[i]=dir[i%6];f[i]=dir[(i+a+6)%6];
  for(int j=0;j<12;j++)prod[i][j]=(i+12+a*(j%6))%6+6*((i<6)!=(j<6));
 }
 for(int i=0;i<12;i++)for(int j=0;j<12;j++)if(prod[i][j]==0)inv[i]=j;
}
inline V linear(int r,V a){return a.x*e[r]+a.y*f[r];}
inline G times(G a,G b){return {prod[a.r][b.r],a.t+linear(a.r,b.t)};}
inline G inverse(G a){int r=inv[a.r];return {r,-1*linear(r,a.t)};}
inline int mod(int x){return (x%3+3)%3;}
int idx(W u){
 assert(u);
 return uint64_t(u)?__builtin_ctzll(uint64_t(u)):64+__builtin_ctzll(uint64_t(u>>64));
}
struct Choice{G g; W hits;};
struct Exterior{V p;W rows;};
struct Frontier{
 bool smart=false;
 static constexpr int R=30,M=2*R+1;
 // In the frame of P, relative placement => -1 for overlap, j+1 for
 // contact, zero otherwise. Off-grid poses are *not* looked up here.
 int16_t tab[12][M][M]{};
 int16_t& slot(int r,V t){
  assert(abs(t.x)<=R && abs(t.y)<=R);
  return tab[r][R+t.x][R+t.y];
 }
 int relation(G g)const{
  if(abs(g.t.x)>R||abs(g.t.y)>R)return 0;
  return tab[g.r][R+g.t.x][R+g.t.y];
 }
 vector<Choice> options;
 vector<int> by[128];int rows=0;
 array<int,128> priority;
 W full=0;
 void setup(const vector<V>& P){
  // Build the fan around each vertex from the scaled-centroid representation.
  int sectors[33][33]{},lookup[97][97]{};
  auto add=[&](int x,int y,int i){
   assert(abs(x)<=14&&abs(y)<=14);
   sectors[x+16][y+16]|=1<<i;
  };
  for(auto c:P){
   int r=mod(c.x);assert(r!=0 && r==mod(c.y));
   int x=(c.x-r)/3,y=(c.y-r)/3,t=r-1;
   add(x+t,y+t,3*t);add(x+1,y,2-t);add(x,y+1,4+t);
  }
  vector<Exterior> H;
  for(int x=-14;x<=14;x++)for(int y=-14;y<=14;y++){
   int b=sectors[x+16][y+16];if(!b||b==63)continue;
   W part[6]{};
   for(int i=0;i<6;i++)if(!(b>>i&1)){
    assert(rows<128);
    W z=W(1)<<rows++;part[i]=z;full|=z;
    V c=3*V{x,y}+dir[i]+dir[(i+1)%6];assert(abs(c.x)<=48&&abs(c.y)<=48);
    int &p=lookup[c.x+48][c.y+48];if(!p){H.push_back({c,0});p=H.size();}
    H[p-1].rows|=z;
   }
   for(int i=0;i<6;i++)if(part[i]&&part[(i+1)%6]&&part[(i+2)%6])
    options.push_back({G{-1,V{x,y}},part[i]|part[(i+1)%6]|part[(i+2)%6]});
  }
  // Difference tables for exact cell intersection and all registered contacts.
  vector<V> pc[3];vector<Exterior> hc[3];
  for(V a:P)pc[mod(a.x)].push_back(a);
  for(auto a:H)hc[mod(a.p.x)].push_back(a);
  for(int r=0;r<12;r++){
   for(V a:P){
    V u=linear(r,a);
    for(V t:pc[mod(u.x)]){
     V v=t-u;slot(r,{v.x/3,v.y/3})=-1;
    }
   }
   for(V a:P){
    V u=linear(r,a);
    for(const auto& t:hc[mod(u.x)]){
     V d=t.p-u,b={d.x/3,d.y/3};auto& v=slot(r,b);
     if(v<0)continue;
     if(!v){
      options.push_back({G{r,b},0});assert(options.size()<32760);v=int(options.size());
     }
     options[v-1].hits|=t.rows;
    }
   }
  }
  for(int i=0;i<int(options.size());i++)
   for(W z=options[i].hits;z;z&=z-1)by[idx(z)].push_back(i);
  for(int i=0;i<rows;i++)priority[i]=i;
  sort(priority.begin(),priority.begin()+rows,[&](int a,int b){return by[a].size()<by[b].size()||(by[a].size()==by[b].size()&&a<b);});
 }
 vector<G> placed,back;
 long long nodes=0,limit=0;
 void push(G g){placed.push_back(g);back.push_back(inverse(g));}
 void pop(){placed.pop_back();back.pop_back();}
 bool probe(int c,int depth){
  W need=full;
  for(int j=0;j<int(placed.size());j++)if(j!=c){
   int p=relation(times(back[c],placed[j]));
   assert(p>=0);
   if(!p)continue;
   W row=options[p-1].hits;assert((row&need)==row);
   need^=row;
  }
  return dfs(c,int(placed.size()),depth,need,0);
 }
 bool dfs(int c,int start,int d,W need,int at){
  if(++nodes>limit&&limit)throw 1;
  if(!need){
   if(d>1)for(int j=start;j<int(placed.size());j++)if(!probe(j,d-1))return false;
   return true;
  }
  if(!smart){
   while(at<rows&&!(need>>priority[at]&1))++at;
   assert(at<rows);
  }else{
   int best=1000000,chosen=-1;
  for(int i=0;i<rows;i++)if(need>>priority[i]&1){
   int n=0;
   for(int col:by[priority[i]]){
    const auto&t=options[col];if(t.hits&~need)continue;
    if(t.g.r>=0){
     G g=times(placed[c],t.g);bool ok=true;
     for(int p=int(placed.size())-1;p>=0;p--)if(p!=c&&relation(times(back[p],g))<0){ok=false;break;}
     if(!ok)continue;
    }
    if(++n>=best)break;
   }
   if(n==0)return false;
   if(n<best){chosen=i;best=n;if(n==1)break;}
  }
  assert(chosen>=0);at=chosen;
  }
  for(int col:by[priority[at]]){
   const auto& t=options[col];
   if(t.hits&~need)continue;
   if(t.g.r<0){
    if(dfs(c,start,d,need^t.hits,smart ? 0 : at+1))return true;
    continue;
   }
   G g=times(placed[c],t.g);
   bool free=true;
   for(int i=int(placed.size())-1;i>=0;i--)if(i!=c&&relation(times(back[i],g))<0){free=false;break;}
   if(!free)continue;
   push(g);
   // Extra pruning. Any new real neighbor needs a compatible first collar
   // even with just the partial set of bodies currently known.
   bool good=(d==1||probe(int(placed.size())-1,1))&&dfs(c,start,d,need^t.hits,smart ? 0 : at+1);
   pop();
   if(good)return true;
  }
  return false;
 }
 bool survives(int depth,long long maxNodes){
  push({0,{0,0}});limit=maxNodes;
  bool result=probe(0,depth);pop();return result;
 }
};
