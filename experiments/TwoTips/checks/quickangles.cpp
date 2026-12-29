// Independent angular checker. Input lines = boundary code, run lengths, area,
// span, then that many scaled centroid pairs.
// We query the first-star CSP on demand for each participating neighbor,
// before retaining any second-stage states.
#include <iostream>
#include <map>
#include <set>
#include <algorithm>
#include <array>
#include <unordered_map>
#include <vector>
#include <string>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <utility>
#include <sstream>
#ifdef NDEBUG
#error Keep assertions enabled
#endif
using namespace std;
using V=pair<int,int>;
using Cell=array<int,3>;using Poly=vector<Cell>;
using G=array<int,6>;
using Star=vector<int>;
constexpr int M=1024;
using Mask=bitset<M>;
using Fields=__uint128_t;
int low(Fields w){assert(w);return uint64_t(w)?__builtin_ctzll(uint64_t(w)):64+__builtin_ctzll(uint64_t(w>>64));}
array<V,3> vtx(Cell t){
 auto [x,y,c]=t;return {V{x+1,y},V{x,y+1},V{x+c,y+c}};
}
int mod3(int x){return (x%3+3)%3;}
Cell cell(int x,int y){
 int t=mod3(x);assert(t==mod3(y)&&t!=0);
 return {(x-t)/3,(y-t)/3,t-1};
}
V step(G g,V p){
 auto [a,b,c,d,x,y]=g;
 return {a*p.first+b*p.second+x,c*p.first+d*p.second+y};
}
G inverse(G g){
 auto [a,b,c,d,x,y]=g;int s=a*d-b*c;assert(abs(s)==1);
 return {s*d,-s*b,-s*c,s*a,s*(b*y-d*x),s*(c*x-a*y)};
}
Cell image(G g,Cell t){
 auto V=vtx(t);int x=100000,y=100000;
 for(auto &p:V){p=step(g,p);x=min(x,p.first);y=min(y,p.second);}
 return {x,y,int(find(V.begin(),V.end(),make_pair(x,y))==V.end())};
}
Poly moveby(G g,const Poly& P){
 Poly D;D.reserve(P.size());
 for(auto p:P)D.push_back(image(g,p));
 sort(D.begin(),D.end());return D;
}
set<V> verts(const Poly& P){
 set<V> A;for(auto p:P)for(auto v:vtx(p))A.insert(v);return A;
}
vector<G> makegroup(){
 vector<G> U;
 for(int j:{1,-1}){
  G g=j==1?G{1,0,0,1,0,0}:G{0,1,1,0,0,0};
  for(int i=0;i<6;i++){
   U.push_back(g);
   auto [a,b,c,d,x,y]=g;g=G{-c,-d,a+c,b+d,0,0};
  }
 }
 return U;
}
const vector<G> group=makegroup();
struct Row{Mask possible;vector<int> entries;};
struct Work{
 Poly P;
 vector<Poly> Q;
 vector<G> from;
 map<Poly,int> idx;
 map<Cell,Mask> occ;
 vector<Row> rows;
 vector<Fields> hit;
 vector<Mask> bad;
 Mask universe;
 Fields all=0;
 int n=0;
 vector<Star> S;
 long long count=0,plain=0;
 unordered_map<int,Mask> cond;
 explicit Work(Poly p):P(p){
  auto A=verts(P);set<Cell> base(P.begin(),P.end());
  for(auto g:group){
   Poly D=moveby(g,P);auto U=verts(D);
   set<V> shift;
   for(auto [x,y]:A)for(auto [a,b]:U)shift.emplace(x-a,y-b);
   for(auto [x,y]:shift){
    bool disj=true;
    for(auto [a,b,t]:D)if(base.count({a+x,b+y,t})){disj=false;break;}
    if(!disj)continue;
    Poly R;R.reserve(D.size());
    for(auto [a,b,t]:D)R.push_back({a+x,b+y,t});
    g[4]=x;g[5]=y;
    if(idx.emplace(R,n).second){
     assert(n<M);
     Q.push_back(R);from.push_back(inverse(g));
     for(auto t:R)occ[t].set(n);n++;
    }
   }
  }
  // Each row is a (root vertex, incident exterior triangle) pair.
  hit.resize(n);bad.resize(n);
  for(auto [x,y]:A){
   // Counterclockwise triangles around the lattice vertex.
   Cell around[6]={{x,y,0},{x-1,y,1},{x-1,y,0},{x-1,y-1,1},{x,y-1,0},{x,y-1,1}};
   int r[6];
   for(int i=0;i<6;i++){
    Cell c=around[i];r[i]=-1;
    if(base.count(c))continue;
    r[i]=int(rows.size());assert(r[i]<128);
    rows.push_back({occ[c],{}});
   }
   for(int i=0;i<6;i++){
    if(r[i]<0||r[(i+1)%6]<0||r[(i+2)%6]<0)continue;
    int z=int(hit.size());assert(z<M);
    hit.push_back(0);bad.emplace_back();
    for(int t=0;t<3;t++)rows[r[(i+t)%6]].possible.set(z);
   }
  }
  for(int i=0;i<int(hit.size());i++)universe.set(i);
  for(int i=0;i<int(rows.size());i++){
   auto &r=rows[i];Fields b=Fields(1)<<i;all|=b;
   for(int j=0;j<int(hit.size());j++)if(r.possible[j]){
    r.entries.push_back(j);hit[j]|=b;bad[j]|=r.possible;
   }
  }
  for(int i=0;i<n;i++)for(auto t:Q[i])bad[i]|=occ[t];
  for(int i=0;i<int(hit.size());i++)assert(hit[i]!=0&&bad[i].test(i));
 }
 int select(Fields need,const Mask& avail){
  int cost=M+1,id=-1;
  while(need){
   int j=low(need);need&=need-1;
   int d=(rows[j].possible&avail).count();
   if(!d)return -1;
   if(d<cost){cost=d;id=j;if(cost==1)break;}
  }
  return id;
 }
 bool exists(Fields need,const Mask& avail){
  if(!need)return true;
  int j=select(need,avail);if(j<0)return false;
  for(int k:rows[j].entries)if(avail[k]&&exists(need^hit[k],avail&~bad[k]))return true;
  return false;
 }
 // Allowed choices at Q[q] in the presence of the physical placement P (p=n)
 // or Q[p]. A touching real copy is compulsory, via its disjoint incidence rows.
 const Mask& restriction(int q,int p){
  int z=q*(n+1)+p;auto it=cond.find(z);if(it!=cond.end())return it->second;
  Poly T=moveby(from[q],p==n?P:Q[p]);
  Mask m=universe;
  auto jt=idx.find(T);
  if(jt!=idx.end()){
   int k=jt->second;m&=~bad[k];m.set(k);
  }else{
   for(auto t:T){auto c=occ.find(t);if(c!=occ.end())m&=~c->second;}
  }
  return cond.emplace(z,m).first->second;
 }
 bool pairOK(const Star& s,const vector<Star>* prev){
  for(int q:s){
   if(q>=n)continue;
   Mask allowed=restriction(q,n);
   for(int p:s)if(p<n && p!=q)allowed&=restriction(q,p);
   if(!prev){
    if(!exists(all,allowed))return false;
   }else{
    bool ok=false;
    for(auto& t:*prev){
     if(all_of(t.begin(),t.end(),[&](int j){return allowed[j];})){ok=true;break;}
    }
    if(!ok)return false;
   }
  }
  return true;
 }
 // Enumerate F2 directly. Pair support is downward closed under removing
 // real bodies on the root side. Test every partial set of real columns.
 // Any actual two-deep star passes this before and after the last selection.
 void liststars(Fields need,const Mask& avail,Star &s,bool flag){
  if(!need){
   count++;plain+=!flag;
   S.push_back(s);
   return;
  }
  int j=select(need,avail);if(j<0)return;
  for(int k:rows[j].entries)if(avail[k]){
   s.push_back(k);
   if(k>=n || pairOK(s,nullptr))liststars(need^hit[k],avail&~bad[k],s,flag||k>=n);
   s.pop_back();
  }
 }
 void emit(int depth){
  for(const auto& s:S){
   cerr<<depth;
   for(int j:s){
    if(j>=n)cerr<<" *";
    else{auto f=inverse(from[j]);for(int c:f)cerr<<" "<<c;}
   }
   cerr<<"\n";
  }
 }
 vector<long long> solve(bool dump){
  Star s;liststars(all,universe,s,false);
  vector<long long> sizes{count};
  if(dump)emit(2);
  for(int d=3;d<=5&&!S.empty();d++){
   vector<Star>T;for(auto& t:S)if(pairOK(t,&S))T.push_back(t);
   sizes.push_back(T.size());
   bool stable=T.size()==S.size();
   S.swap(T);if(dump)emit(d);
   if(stable)break;
  }
  return sizes;
 }
};
int main(int argc,char**argv){
 bool dump=argc==2 && string(argv[1])=="--emit";
 assert(dump||argc==1);
 ios::sync_with_stdio(false);string a,b;int n,span;
 while(cin>>a>>b>>n>>span){
  Poly P;
  for(int i=0,x,y;i<n;i++){cin>>x>>y;assert(cin);P.push_back(cell(x,y));}
  sort(P.begin(),P.end());assert(n>0&&adjacent_find(P.begin(),P.end())==P.end());
  Work w(P);
  vector<long long>L=w.solve(dump);
  cout<<a<<"_"<<b<<" "<<w.n<<" "<<w.plain; for(auto z:L)cout<<" "<<z;cout<<endl;
 }
 assert(cin.eof());
}
