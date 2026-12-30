// A registered tile is stored by all the elementary angular sectors of all its vertices.
// Any unoccupied component with size different from three forces a true corner.
#include "words.hpp"
namespace fans {
constexpr int stride=320,mid=160*stride+160;
int address(Ax p){return p.x*stride+p.y;}
Ax move(int o,Ax p){
 auto x=step6[o%6],y=step6[(o+(o<6?1:5))%6];
 return {x.x*p.x+y.x*p.y,x.y*p.x+y.y*p.y};
}
int cyc(int k){return (k%6+6)%6;}
int bitmap(int r,int w){
 int z=((1<<w)-1)<<cyc(r);return (z&63)|(z>>6);
}
struct Gap{int first,len;};
struct Frame{int r,x;};
struct Sector{int pos;unsigned bits;};
struct Row{int count;Frame option[104];};
Gap gaps[64];unsigned char board[stride*stride];
void init(){
 for(int m=1;m<=63;m++){
  int smallest=9;
  for(int j=0;j<6;j++)if(!(m>>j&1)&&(m>>((j+5)%6)&1)){
   int q=1;while(!(m>>((j+q)%6)&1))++q;
   if(q!=3&&q<smallest){gaps[m]={j,q};smallest=q;}
  }
 }
}
struct Test{
 int p,nv;
 Sector tile[12][27];
 int rank[26];
 Row bank[6][6];
 bool fits(Frame g)const{
  const auto*t=tile[g.r];const auto*B=board+g.x;
  for(int j=0;j<nv;j++)if(B[t[j].pos]&t[j].bits)return false;
  return true;
 }
 void toggle(Frame g){
  const auto*t=tile[g.r];auto*B=board+g.x;
  for(int j=0;j<nv;j++)B[t[j].pos]^=t[j].bits;
 }
 void setup(const Shape& A){
  p=A.p;int all=(A.n+p)/2+1;
  assert(p>=3&&p<=26&&all<=26);nv=0;
  auto vertex=[&](Ax u,int r,int a){
   assert(u.norm()<=13&&nv<all);
   for(int o=0;o<12;o++){
    Ax z=move(o,u);assert(z.norm()<=13);
    int start=o<6?o+r:o-r-a;
    tile[o][nv]={address(z),unsigned(bitmap(start,a))};
   }
   ++nv;
  };
  for(int i=0;i<p;i++){
   vertex(A.v[i],A.r[i],5-A.d[i]);
   // Static ordering for equally sized gaps, beginning with tight notches.
   int l=i;
   while(l&&A.d[rank[l-1]]>A.d[i]){rank[l]=rank[l-1];--l;}
   rank[l]=i;
  }
  if(all>p){
   unsigned char adj[33][33]{};
   for(int i=0;i<A.n;i++){
    auto [x,y]=A.points[i];int z=(x%3+3)%3;int a=(x-z)/3+16,b=(y-z)/3+16;
    ++adj[a+z-1][b+z-1];++adj[a+1][b];++adj[a][b+1];
   }
   for(int a=3;a<30;a++)for(int b=3;b<30;b++)if(adj[a][b]==6)vertex({a-16,b-16},0,6);
  }
  assert(nv==all);
  for(int r=0;r<6;r++)for(int w:{1,2,4,5}){
   auto&z=bank[r][w];z.count=0;
   auto put=[&](int j,int b,int a){
    for(int o:{cyc(b-A.r[j]),6+cyc(b+A.r[j]+a)}){
     int h=tile[o][j].pos;
     assert(tile[o][j].bits==unsigned(bitmap(b,a))&&z.count<104);
     z.option[z.count++]={o,-h};
    }
   };
   for(int j=0;j<p;j++){
    int a=5-A.d[j];if(a==3||a>w)continue;
    put(j,r,a);if(a<=w-3)put(j,r+w-a,a);
   }
  }
 }
 // Positions chosen from placed true corners. The fixed board is shared by all expansions.
 Frame W[430];
 int nw;
 long long nodes,limit;
 bool smart;
 bool visit(int i,int base,int d){
  if(++nodes>limit&&limit)return true;
  auto c=W[i];
  int best=1000,u=0;Row* row=nullptr;
  for(int k=0;k<p;k++){
   int j=rank[k];
   int z=c.x+tile[c.r][j].pos;
   const auto h=gaps[board[z]];
   if(!h.len)continue;
   Row*a=&bank[h.first][h.len];
   int cost=h.len;
   if(smart){
    cost=0;
    for(int b=0;b<a->count;b++){
     auto g=a->option[b];g.x+=z;
     if(fits(g)&&++cost>=best)break;
    }
    if(!cost)return false;
   }
   if(cost<best){row=a;u=z;best=cost;if(cost==1)break;}
  }
  if(!row){
   if(d>1)for(int j=base;j<nw;j++)if(!visit(j,nw,d-1))return false;
   return true;
  }
  for(int b=0;b<row->count;b++){
   auto g=row->option[b];g.x+=u;
   if(!fits(g))continue;
   assert(nw<430);W[nw++]=g;toggle(g);
   bool ok=(d==1||visit(nw-1,nw,1))&&visit(i,base,d);
   --nw;toggle(g);
   if(ok||(limit&&nodes>limit))return true;
  }
  return false;
 }
 int assess(int d,long long cap,bool mr){
  assert(d>=1&&d<=5&&cap>=0);
  nodes=0;limit=cap;smart=mr;
  W[0]={0,mid};nw=1;
  toggle(W[0]);bool ok=visit(0,1,d);toggle(W[0]);
  assert(nw==1);
  return limit&&nodes>limit?2:int(ok);
 }
};
}
