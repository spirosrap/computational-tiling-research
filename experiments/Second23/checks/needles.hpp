// Auxiliary disproof by gaps of one or two sectors. Instead of a list
// of all candidate bodies use a board of occupied unit triangles.
// All transformations are generated from triangle images and incidences.
#include "words.hpp"
namespace smallgaps {
constexpr int S=256,B=2*S,M=B*128+2*128;
const int offset[]={0,-1,-2,-1-B,-B,1-B};
unsigned char occupied[2*S*S];
struct Demand{int start,width;};
Demand narrow[64];
void init(){
 for(int t=1;t<64;t++){
  Demand current={0,0};
  for(int j=0;j<6;j++){
   if((t>>j&1)||!(t>>((j+5)%6)&1))continue;
   int k=1;while(!(t>>((j+k)%6)&1))++k;
   if(k<=2&&(!current.width||k<current.width))current={j,k};
  }
  narrow[t]=current;
 }
}
struct Copy{int orientation,shift;};
struct Menu{int n=0;Copy choice[52];};
int index(int x,int y){return x*B+2*y;}
int signature(const unsigned char*t){
 int r=0;for(int j=0;j<6;j++)r+=t[offset[j]]<<j;return r;
}
struct Test {
 int area,V,boundary;
 int tile[12][24],vert[12][26];
 Menu option[6][3];
 bool smart=false;
 long long nodes,limit;
 Copy active[267];
 int n;
 void setup(const Shape&q){
  area=q.n;boundary=q.p;
  for(auto& row:option)for(auto& z:row)z.n=0;
  V=0;
  for(int r=0;r<12;r++){
   // Reflect in x=y before a sequence of rotations. Transform
   // centroid numerators directly and recover the new orientation.
   int entries[72],count=0;
   auto take=[&](int a,int b){int id=index(a,b);entries[count++]=id;};
   for(int i=0;i<area;i++){
    auto [u,v]=q.points[i];
    if(r>=6)swap(u,v);
    for(int k=0;k<r%6;k++){int w=u;u=-v;v+=w;}
    int t=(u%3+3)%3;assert(t&&(v-t)%3==0);
    int a=(u-t)/3,b=(v-t)/3,d=t-1;
    assert(abs(a)<=14&&abs(b)<=14);
    tile[r][i]=index(a,b)+d;
    if(!r){take(a+d,b+d);take(a+1,b);take(a,b+1);}
   }
   if(!r){
    sort(entries,entries+count);
    int order[27];int j=0;
    while(j<count){
     int i=j++;while(j<count&&entries[j]==entries[i])++j;
     if(j-i==6)continue;
     assert(V<26);
     int k=V;
     while(k&&order[k-1]<j-i){order[k]=order[k-1];vert[0][k]=vert[0][k-1];--k;}
     order[k]=j-i;vert[0][k]=entries[i];V++;
    }
    assert(V==boundary);
   }else for(int j=0;j<V;j++){
    int u=(vert[0][j]+M)/B-128,v=(vert[0][j]+M)%B/2-128;
    if(r>=6)swap(u,v);
    for(int k=0;k<r%6;k++){int w=u;u=-v;v+=w;}
    vert[r][j]=index(u,v);
   }
   for(int i=1;i<area;i++)swap(tile[r][i],tile[r][(i*17)%area]);
  }
  for(int r=0;r<12;r++){
   mark({r,M});
   for(int i=0;i<V;i++){
    int a=vert[r][i],u=signature(occupied+M+a),w=__builtin_popcount(u);
    assert(w>=1&&w<=5);
    if(w>2)continue;
    int lead=u&~(((u<<1)&63)|(u>>5));assert(lead&&!(lead&(lead-1)));
    int j=__builtin_ctz(lead);
    for(int z=w;z<=2;z++){
     Menu&t=option[j][z];assert(t.n<52);
     t.choice[t.n++]={r,-a};
    }
   }
   mark({r,M});
  }
 }
 void mark(Copy g){
  auto*p=occupied+g.shift;
  for(int i=0;i<area;i++)p[tile[g.orientation][i]]^=1;
 }
 bool fits(Copy g)const{
  auto*p=occupied+g.shift;
  for(int i=0;i<area;i++)if(p[tile[g.orientation][i]])return false;
  return true;
 }
 // Only insist on a connected empty gap of fewer than three sectors.
 // Nothing else at a vertex is inferred. This may admit false positives.
 bool search(int i,int d,int base){
  if(++nodes>limit&&limit)return true;
  int least=100,at=0;Menu*row=nullptr;
  auto g=active[i];
  for(int k=0;k<V;k++){
   int v=g.shift+vert[g.orientation][k];
   auto h=narrow[signature(occupied+v)];
   if(!h.width)continue;
   int cost=h.width;
   if(smart){
    auto&r=option[h.start][h.width];cost=0;
    for(int j=0;j<r.n;j++){
     auto t=r.choice[j];t.shift+=v;if(fits(t)&&++cost>=least)break;
    }
    if(!cost)return false;
   }
   if(cost<least){
    at=v;row=&option[h.start][h.width];least=cost;
    if(least==1)break;
   }
  }
  if(!row){
   if(d>1)for(int k=base;k<n;k++)if(!search(k,d-1,n))return false;
   return true;
  }
  for(int j=0;j<row->n;j++){
   auto h=row->choice[j];h.shift+=at;
   if(!fits(h))continue;
   mark(h);assert(n<267);active[n++]=h;
   bool ok=(d==1||search(n-1,1,n))&&search(i,d,base);
   mark(h);--n;if(ok||(limit&&nodes>limit))return true;
  }
  return false;
 }
 bool blocked(int d,int cap){
  assert(1<=d&&d<=3&&cap>=0);
  nodes=0;limit=cap;
  n=1;active[0]={0,M};mark(active[0]);bool possible=search(0,d,1);mark(active[0]);
  assert(n==1);return !possible&&(!cap||nodes<=cap);
 }
};
}
