// Independent checker using only occupied microtriangles in a single world
// coordinate system and rigid whole copies. No sector tokens, no overlap
// classification by relative poses, no use of a previous expansion table.
#include <algorithm>
#include <array>
#include <vector>
#include <iostream>
#include <fstream>
#include <cstdio>
#include <cassert>
#include <cstdint>
#include <string>
#include <unordered_set>
using namespace std;
#ifdef NDEBUG
#error Require assertions
#endif
struct Point{int a,b;};
struct Face{
 int a,b,d;
 int index()const{return 1024*a+2*b+d;}
};
constexpr int bias=1024*256;
int address(int a,int b){return 1024*a+2*b;}
Point act(int r,int a,int b){
 if(r>=6)swap(a,b);
 switch(r%6){
  case 0:return {a,b};
  case 1:return {-b,a+b};
  case 2:return {-a-b,a};
  case 3:return {-a,-b};
  case 4:return {b,-a-b};
  default:return {a+b,-a};
 }
}
Face moveby(int r,Face f){
 int a=f.a,b=f.b,d=f.d;
 Point u=act(r,a+d,b+d),v=act(r,a+1,b),w=act(r,a,b+1);
 int x=min({u.a,v.a,w.a}),y=min({u.b,v.b,w.b});
 return {x,y,int(x!=u.a||y!=u.b)*int(x!=v.a||y!=v.b)*int(x!=w.a||y!=w.b)};
}
int mul[12][12];
void prepare(){
 for(int i=0;i<12;i++)for(int j=0;j<12;j++){
  int count=0;
  for(int k=0;k<12;k++){
   auto ok=[&](int a,int b){
    Point p=act(j,a,b),q=act(i,p.a,p.b),z=act(k,a,b);
    return q.a==z.a&&q.b==z.b;
   };
   if(ok(1,0)&&ok(0,1)){mul[i][j]=k;count++;}
  }
  assert(count==1);
 }
}
template<class Function>void incident(Face f,Function apply){
 auto vertex=[&](int a,int b){
  apply(Face{a,b,0});apply(Face{a-1,b-1,1});
  for(int d=0;d<2;d++){apply(Face{a-1,b,d});apply(Face{a,b-1,d});}
 };
 vertex(f.a+f.d,f.b+f.d);vertex(f.a+1,f.b);vertex(f.a,f.b+1);
}
struct Pose{int r,a,b;};
struct Column{int r,a,b;};
struct Row{
 Face c;int cost;
 vector<Column> choices;
 bool built;
};
int signTable[12][128][128],stamp;
int vacant[2*bias];
unsigned char board[2*bias];
struct Grid{
 int len,n;
 Face forms[12][80];int point[12][80],halo[12][128];
 Row rows[128];
 vector<Pose>stack;
 long long nodes;
 int seen(int p)const{return board[bias+p];}
 bool fits(int r,int t)const{
  auto B=board+bias+t;
  for(int i=0;i<len;i++)if(B[point[r][i]])return false;
  return true;
 }
 void cover(int r,int t,bool v){
  auto B=board+bias+t;
  for(int i=0;i<len;i++)B[point[r][i]]=v;
 }
 void push(Pose p){
  assert(abs(p.a)<150&&abs(p.b)<150);
  stack.push_back(p);cover(p.r,address(p.a,p.b),true);
 }
 void pop(){
  auto p=stack.back();stack.pop_back();cover(p.r,address(p.a,p.b),false);
 }
 void setup(const vector<Face>&poly){
  ++stamp;assert(stamp>0);
  len=0;
  for(auto [x,y,s]:poly){
   auto split=[&](Face f){
    for(int r=0;r<12;r++){
     Face q=moveby(r,f);assert(abs(q.a)<=24&&abs(q.b)<=24);
     forms[r][len]=q;point[r][len]=q.index();
    }
    len++;
   };
   split({2*x+1,2*y,s});split({2*x,2*y+1,s});
   for(int t=0;t<2;t++)split({2*x+s,2*y+s,t});
  }
  // Avoid repeatedly testing eight adjacent cells before the rest of the body.
  for(int r=0;r<12;r++)for(int i=1;i<len;i++)swap(point[r][i],point[r][(i*37)%len]);
  assert(stack.empty());push({0,0,0});n=0;
  auto add=[&](Face f){
   int p=f.index();int &v=vacant[bias+p];
   if(seen(p)||v==stamp)return;
   v=stamp;assert(n<128);auto &q=rows[n++];q.c=f;q.built=false;q.cost=0;
   incident(f,[&](Face g){q.cost+=seen(g.index());});
  };
  for(int i=0;i<len;i++)incident(forms[0][i],add);
  sort(rows,rows+n,[](const Row&a,const Row&b){
   return a.cost>b.cost||(a.cost==b.cost&&a.c.index()<b.c.index());
  });
  for(int r=0;r<12;r++)for(int i=0;i<n;i++)halo[r][i]=moveby(r,rows[i].c).index();
 }
 int known(int r,int a,int b){
  assert(abs(a)<64&&abs(b)<64);
  int &u=signTable[r][a+64][b+64];
  if(abs(u)==stamp)return u>0;
  int t=address(a,b);
  // Test against the initial root with a dedicated membership field.
  for(int j=0;j<len;j++)if(vacant[bias+point[r][j]+t]==-stamp){u=-stamp;return false;}
  u=stamp;return true;
 }
 void generate(int i){
  auto &q=rows[i];if(q.built)return;
  q.built=true;q.choices.clear();
  Face c=q.c;
  for(int r=0;r<12;r++)for(int j=0;j<len;j++){
   Face f=forms[r][j];if(f.d!=c.d)continue;
   int a=c.a-f.a,b=c.b-f.b;
   if(known(r,a,b))q.choices.push_back({r,a,b});
  }
 }
 Pose product(Pose p,Column c){
  auto q=act(p.r,c.a,c.b);
  assert(abs(p.a+q.a)<150&&abs(p.b+q.b)<150);
  return {mul[p.r][c.r],p.a+q.a,p.b+q.b};
 }
 bool search(Pose focus,int d,int first,int from){
  ++nodes;
  auto const*marked=board+bias+address(focus.a,focus.b);
  int cur=from;
  while(cur<n&&marked[halo[focus.r][cur]])cur++;
  if(cur==n){
   if(d>1)for(int j=first;j<int(stack.size());j++){
    Pose v=stack[j];if((v.a|v.b)&1)continue;
    if(!search(v,d-1,stack.size(),0))return false;
   }
   return true;
  }
  int best=10000,at=cur;
  for(int i=cur;i<n;i++){
   if(marked[halo[focus.r][i]])continue;
   generate(i);
   int count=0;
   for(auto c:rows[i].choices){
    Pose p=product(focus,c);
    if(fits(p.r,address(p.a,p.b))&&++count>=best)break;
   }
   if(!count)return false;
   if(count<best){best=count;at=i;if(count==1)break;}
  }
  int later=cur+(at==cur);cur=at;

  for(auto c:rows[cur].choices){
   Pose p=product(focus,c);
   if(!fits(p.r,address(p.a,p.b)))continue;
   push(p);
   bool good=(d==1||((p.a|p.b)&1)||search(p,1,stack.size(),0))&&search(focus,d,first,later);
   pop();
   if(good)return true;
  }
  return false;
 }
 bool test(int depth){
  nodes=0;
  for(int j=0;j<len;j++)vacant[bias+point[0][j]]=-stamp;
  bool r=search(stack.front(),depth,1,0);
  assert(stack.size()==1);
  while(!stack.empty())pop();
  return r;
 }
};
static Grid G;
uint64_t enc(const string&v){
 uint64_t u=1;assert(v.size()<=22);
 for(char c:v){assert(c>='0'&&c<='4');u=u*5+c-'0';}
 return u;
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);prepare();assert(argc==2);
 bool sample=string(argv[1])=="sample";
 unordered_set<uint64_t> positive;
 if(!sample){
  ifstream f(argv[1]);string key;char kind;
  while(f>>kind>>key){
   assert(kind=='P'||kind=='H');bool added=positive.insert(enc(key)).second;assert(added);
  }
  assert(f.eof()&&!positive.empty());
 }
 string a,k;int n,span;
 long long cases=0,tested=0,nodes=0,worst=0;
 while(cin>>a>>k>>n>>span){
  ++cases;assert(n>0&&n<=20&&a=="P");
  vector<Face>P;
  for(int i=0;i<n;i++){
   int x,y;cin>>x>>y;assert(cin);int h=(x%3+3)%3;assert((h==1||h==2)&&h==(y%3+3)%3);
   P.push_back({(x-h)/3,(y-h)/3,h-1});
  }
  uint64_t label=enc(k);if(positive.erase(label))continue;
  G.setup(P);
  bool r=G.test(3);
  if(r&&!sample){cerr<<"unexpected surviving body "<<k<<endl;return 2;}
  cout<<label<<" "<<n<<" "<<int(r)<<" "<<G.nodes<<"\n";
  nodes+=G.nodes;worst=max(worst,G.nodes);
  if(++tested%250000==0)cerr<<tested<<" tested, "<<nodes<<" total nodes, max "<<worst<<"\n";
 }
 assert(cin.eof()&&positive.empty()&&tested>0);
 cout.flush();assert(cout);
 cerr<<"PASS "<<cases<<" inputs "<<tested<<" tests "<<nodes<<" nodes "<<worst<<" max\n";
}
