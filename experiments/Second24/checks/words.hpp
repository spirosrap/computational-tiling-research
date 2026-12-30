// Single boundary walk in the canonical frame, used for text interchange.
#include <cstdio>
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <array>
#include <vector>
#include <string>
#include <iostream>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
using Word=uint64_t;
struct Ax{
 int x,y;
 Ax operator+(Ax b)const{return{x+b.x,y+b.y};}
 Ax operator-(Ax b)const{return{x-b.x,y-b.y};}
 int det(Ax b)const{return x*b.y-y*b.x;}
 int norm()const{return max({abs(x),abs(y),abs(x+y)});}
};
const Ax step6[]={{1,0},{0,1},{-1,1},{-1,0},{0,-1},{1,-1}};
struct Shape{
 static constexpr int maxn=24,maxp=maxn+2;
 int p,n,d[maxp],r[maxp];
 Ax v[maxp+1];
 pair<int,int> points[maxn]; // centroid numerators in units of 1/3
 Word word;
 void unpack(Word k){
  word=k;p=0;
  while(k>1){
   assert(p<maxp);d[p++]=int(k%5);k/=5;
  }
  assert(k==1&&p>=3);reverse(d,d+p);
  int turn=0;n=0;v[0]={0,0};r[0]=0;
  for(int i=0;i<p;i++){
   turn+=d[i]-2;
   if(i)r[i]=(r[i-1]+d[i]+4)%6;
   v[i+1]=v[i]+step6[r[i]];
   assert(v[i].norm()<=p/2);
   n+=v[i].det(v[i+1]);
  }
  assert(!v[p].x&&!v[p].y&&turn==6&&n<=maxn&&n>=1&&p<=n+2&&(n-p)%2==0);
 }
 string name()const{string s;for(int i=0;i<p;i++)s+=char('0'+d[i]);return s;}
 void body(){
  // Across a vertical half-row, each integer doubled-y interval between
  // successive crossings of the polygon belongs to one triangular face.
  int row[33][maxp],size[33]{};
  for(int i=0;i<p;i++){
   auto a=v[i],b=v[i+1];
   if(a.x==b.x)continue;
   int j=min(a.x,b.x)+16;assert(j>=0&&j<33&&size[j]<maxp);
   row[j][size[j]++]=a.y+b.y;
  }
  int count=0;
  for(int j=0;j<33;j++)if(size[j]){
   int l=size[j];assert(!(l%2));sort(row[j],row[j]+l);
   for(int i=0;i<l;i+=2){
    assert(row[j][i]<row[j][i+1]);
    for(int t=row[j][i];t<row[j][i+1];t++){
     int k=(t%2+2)%2;
     assert(count<n);
     points[count++]={3*(j-16)+1+k,3*((t-k)/2)+1+k};
    }
   }
  }
  assert(count==n);sort(points,points+n);
 }
 int span()const{
  int a[3]={999,999,999},b[3]={-999,-999,-999};
  for(int i=0;i<n;i++){auto [x,y]=points[i];int v[3]={x,y,x+y};
   for(int j=0;j<3;j++){a[j]=min(a[j],v[j]);b[j]=max(b[j],v[j]);}
  }
  for(int j=0;j<3;j++)b[j]-=a[j];
  sort(b,b+3);return 2+b[0]+b[1];
 }
 void print(FILE*out=stdout)const{
  fprintf(out,"P %s %d %d",name().c_str(),n,span());
  for(int i=0;i<n;i++)fprintf(out," %d %d",points[i].first,points[i].second);
  fputc('\n',out);
 }
};
