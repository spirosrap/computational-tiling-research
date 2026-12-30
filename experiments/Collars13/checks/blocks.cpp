// Alternate enumeration by blocks. Use positive circuits and echelon
// reduction on the classes. Use complete circular configurations.
#ifdef NDEBUG
#error Assertions required
#endif
#include <array>
#include <iostream>
#include <set>
#include <map>
#include <bitset>
#include <fstream>
#include <string>
#include <vector>
#include <algorithm>
#include <numeric>
#include <cassert>
using namespace std;
constexpr int N=13;
using Vec=array<long long,N>;
struct Plane{
 // Echelon basis of equations on the lengths of classes
 int rank=0,n=0;
 array<Vec,3> piv{};
 array<int,3> lead{};
 Vec rem(Vec v)const{
  for(int j=0;j<rank;j++){
   long long t=v[lead[j]];if(!t)continue;
   for(int i=0;i<n;i++)v[i]=piv[j][lead[j]]*v[i]-t*piv[j][i];
  }
  return v;
 }
 bool zero(Vec v)const{return rem(v)==Vec{};}
 void push(Vec v){
  v=rem(v);int p=0;
  while(p<n&&!v[p])++p;
  if(p==n)return;
  long long g=0;for(auto a:v)g=gcd(g,a);
  for(auto&x:v)x/=g;
  assert(rank<3);piv[rank]=v;lead[rank++]=p;
 }
 bool possible()const{
  // All but at most three variables are free. Only a constrained
  // variable can vanish or equal another one identically.
  for(int j=0;j<rank;j++){
   int h=lead[j];Vec v{};++v[h];
   if(zero(v))return false;
   for(int i=0;i<n;i++)if(i!=h){
    --v[i];if(zero(v))return false;++v[i];
   }
  }
  return true;
 }
 bool positive(const Vec&x,const Vec&y)const{
  // Every participating vector belongs to a positive circuit of
  // size one, two or three. Conversely add a cover of such circuits.
  int ready=0;
  auto minor=[&](int i,int j){return x[i]*y[j]-x[j]*y[i];};
  for(int i=0;i<n;i++){
   if(!x[i]&&!y[i])ready|=1<<i;
   for(int j=0;j<i;j++){
    auto a=minor(i,j);
    if(!a){if(x[i]*x[j]+y[i]*y[j]<0)ready|=(1<<i)|(1<<j);continue;}
    for(int k=0;k<j;k++)
     if(a*minor(j,k)>0&&a*minor(k,i)>0)ready|=(1<<i)|(1<<j)|(1<<k);
   }
  }
  return ready==(1<<n)-1;
 }
};
#include <map>
constexpr int W=1024;
using Sheet=bitset<W>;
struct Arc{
 int sense;bool flat;
 vector<int> follow;
};
struct Request{string sum;vector<int> incident,check;};
struct Clause{int x,y;vector<Arc> terms;};
struct Model{vector<pair<int,int>>equal;string sum;};
struct Engine{
 vector<Clause> tests;
 vector<Sheet> alive,can_split;
 array<int,13> corner{};
 vector<Request> choices;
 vector<Model> known;
 vector<string> work,residual;
 long long hist[14][9]{};
 string pat=string(13,'A');
 void load(const string&path,const string&table){
  ifstream f(path);int n,r,x;
  assert(f>>n&&n==9125);
  tests.resize(n);alive.resize(n);can_split.resize(n);
  auto get=[&](){int id;assert(f>>id&&id>=0&&id<n);return id;};
  for(auto&j:corner)j=get();
  for(auto&z:tests){
   f>>z.x>>z.y>>r;assert(0<=z.x&&z.x<13&&((0<=z.y&&z.y<13)||z.y==24));
   z.terms.resize(r);
   for(auto&t:z.terms){
    f>>t.sense>>t.flat>>x;assert(-1<=t.sense&&t.sense<=2);
    while(x--)t.follow.push_back(get());
   }
  }
  assert(f>>r&&r>0);choices.resize(r);
  for(auto&t:choices){
   f>>t.sum;for(auto*a:{&t.incident,&t.check}){f>>x;while(x--)a->push_back(get());}
  }
  string line;assert(f&&!(f>>line));
  ifstream in(table);getline(in,line);
  for(int q=0;q<30;q++){
   Model z;assert(getline(in,line));
   auto start=line.find('\t')+1,end=line.find('\t',start);
   for(int i=start;i<end;i++)if(i>start&&line[i]!=' '&&line[i-1]!=' ')
    z.equal.emplace_back(line[i-1]-65,line[i]-65);
   assert(!z.equal.empty());int l=end+1;
   z.sum=line.substr(l,line.find('\t',l)-l);
   assert(z.sum=="-"||z.sum.size()==3);known.push_back(z);
  }
 }
 bool closed(const string&s,Plane&Y){
  int directions[]={5,0,5,0,1,3,2,1,2,3,4,3,4};
  int dx[]={1,0,-1,-1,0,1},dy[]={0,1,1,0,-1,-1};
  Vec u{},v{};
  for(int i=0;i<13;i++){
   int x=s[i]-65;Y.n=max(Y.n,x+1);u[x]+=dx[directions[i]];v[x]+=dy[directions[i]];
  }
  Y.push(u);Y.push(v);return Y.positive(u,v)&&Y.possible();
 }
 Vec sum(const string&k,const string&s){
  Vec y{};for(int i=0;i<3;i++)y[s[k[i]-65]-65]+=i?-1:1;
  return y;
 }
 bool covered(const string&s,const Plane&Y){
  for(auto&m:known){
   bool ok=true;for(auto [i,j]:m.equal)if(s[i]!=s[j]){ok=false;break;}
   if(ok&&(m.sum=="-"||Y.zero(sum(m.sum,s))))return true;
  }
  return false;
 }
 void advance(){
  if(work.empty())return;
  Sheet eq[N][N]{},valid;
  for(int b=0;b<work.size();b++){
   valid.set(b);
   for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(work[b][i]==work[b][j])eq[i][j].set(b);
  }
  for(auto&v:alive)v=valid;
  // Here the flat flags are outputs only. They are never feasibility
  // inputs before the final comparison at the root's unique acute corner.
  bool again;
  do{
   again=false;
   for(int u=0;u<tests.size();u++){
    if(alive[u].none())continue;
    const auto&c=tests[u];Sheet m{},split{};
    for(const auto&t:c.terms){
     Sheet v=valid;
     if(t.sense!=2){
      assert(c.y<13);
      if(t.sense==0)v=eq[c.x][c.y];
      else v&=~eq[c.x][c.y];
     }
     for(int j:t.follow)v&=alive[j];
     m|=v;if(t.flat)split|=v;
    }
    if(m!=alive[u]){assert((m&~alive[u]).none());alive[u]=m;again=true;}
    can_split[u]=split;
   }
  }while(again);
  Sheet ok=valid;for(int root:corner)ok&=alive[root];
  map<string,Sheet> found;Sheet free{};
  if(ok.any())for(auto&c:choices){
   Sheet z=ok;for(int p:c.incident)z&=alive[p];
   if(z.none())continue;
   if(c.sum=="free")free|=z;
   else{
    found[c.sum]|=z;
    for(int p:c.check)free|=z&can_split[p];
   }
  }
  for(int b=0;b<work.size();b++)if(ok[b]){
   auto&s=work[b];
   Plane base;assert(closed(s,base));
   auto&r=hist[base.n];++r[4];vector<string>A;
   if(free[b])A.push_back("free");
   else for(auto&[k,z]:found)if(z[b])A.push_back(k);
   assert(!A.empty());bool used=false;
   for(auto&tag:A){
    ++r[5];Plane L=base;
    if(tag!="free")L.push(sum(tag,s));
    if(!L.possible())continue;
    ++r[6];if(covered(s,L))continue;
    ++r[7];used=true;
    residual.push_back(s+" "+tag+" "+to_string(L.n-L.rank));
   }
   r[8]+=used;
  }
  work.clear();
 }
 void visit(int n){
  auto&r=hist[n];++r[0];bool gate=false;
  for(int j:{0,3,8,9,12})gate|=pat[j]==pat[6];
  // Re-test the G implication independently in the junction calculation.
  // The faster pass does use this disjunction as a prefilter.
  if(gate)++r[1];
  Plane Y;if(!closed(pat,Y))return;assert(Y.n==n);
  if(gate)++r[2];if(covered(pat,Y))return;
  if(gate)++r[3];work.push_back(pat);if(work.size()==W)advance();
 }
 void generate(int mask,int n){
  if(!mask){visit(n);return;}
  int low=mask&-mask,rem=mask-low;
  for(int v=rem;;v=(v-1)&rem){
   for(int a=v+low;a;a&=a-1)pat[__builtin_ctz(a)]=char(65+n);
   generate(rem-v,n+1);
   if(!v)break;
  }
 }
 void check(const string&c,const string&list){
  generate((1<<13)-1,0);advance();
  ifstream f(c),g(list);string s;getline(f,s);
  for(int n=1;n<=13;n++){
   long long i;assert(f>>i&&i==n);
   for(auto r:hist[n]){assert(f>>i);assert(i==r);}
  }
  assert(!(f>>s)&&g);
  vector<string>answers;while(getline(g,s))answers.push_back(s);
  sort(residual.begin(),residual.end());
  assert(residual==answers&&residual.size()==1069);
  cout<<"PASS independent block partitions, full junctions, all 1069 records\n";
 }
};
int main(int argc,char**argv){
 assert(argc==5);
 Engine v;v.load(argv[1],argv[2]);v.check(argv[3],argv[4]);
}
