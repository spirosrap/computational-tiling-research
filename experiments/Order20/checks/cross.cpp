// Compare every decision, and reconstruct the cell locations used in the
// contact tests directly from the claimed unit boundary.
#include <algorithm>
#include <cassert>
#include <vector>
#include <cstdio>
#include <cstdint>
#include <string>
#include <iostream>
#include <utility>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
int num(const char*&s){
 while(*s==' ')++s;int h=1,x=0;
 if(*s=='-'){h=-1;++s;}
 assert(*s>='0'&&*s<='9');
 do{x=x*10+*s-'0';s++;}while(*s>='0'&&*s<='9');
 return x*h;
}
uint64_t header(const char*&s){
 assert(*s=='P'&&s[1]==' ');s+=2;
 uint64_t k=1;int n=0;
 while(*s!=' '){assert(*s>='0'&&*s<='4'&&n<22);n++;k=5*k+*s-'0';s++;}
 assert(n>=3);return k;
}
const int dx[]={1,0,-1,-1,0,1},dy[]={0,1,1,0,-1,-1};
void verify(const char*w,const char*&s){
 int n=num(s),span=num(s);assert(n>=1&&n<=20);
 // For every edge and its reverse put the adjacent face on the appropriate
 // side of the occupied set. Then test the total perimeter of that set.
 int16_t grid[65][65]={};
 pair<int,int> T[20];
 int lo[3]={100,100,100},hi[3]={-100,-100,-100};
 for(int j=0;j<n;j++){
  int a=num(s),b=num(s);
  int r=(a%3+3)%3;
  assert(r&&(b%3+3)%3==r);
  int i=(a-r)/3,k=(b-r)/3;
  assert(abs(i)<=12&&abs(k)<=12&&abs(i+k)<=12);
  T[j]={a,b};assert(j==0||T[j-1]<T[j]);
  grid[i+32][k+32]|=r;
  int u=0;for(int q:{a,b,a+b}){lo[u]=min(lo[u],q);hi[u]=max(hi[u],q);++u;}
 }
 assert(*s=='\n');
 int spanA=hi[0]-lo[0],spanB=hi[1]-lo[1],spanC=hi[2]-lo[2];
 assert(span==2+min({spanA+spanB,spanA+spanC,spanB+spanC}));
 int x=0,y=0,d=0,turns=0,area=0;
 const char*z=w;
 for(;*z!=' ';z++){
  if(z!=w)d=(d+4+*z-'0')%6;
  turns+=*z-'2';
  assert(abs(x)<=12&&abs(y)<=12);
  auto has=[&](int r){
   int i=min({0,dx[r],dx[(r+1)%6]}),j=min({0,dy[r],dy[(r+1)%6]});
   return bool(grid[x+32+i][y+32+j]&(1+r%2));
  };
  assert(has(d)&&!has((d+5)%6));
  area+=x*dy[d]-y*dx[d];x+=dx[d];y+=dy[d];
 }
 assert(!x&&!y&&area==n&&turns==6);
 int edges=0;
 for(int j=0;j<n;j++){
  auto [a,b]=T[j];int r=(a%3+3)%3;
  int x=(a-r)/3+32,y=(b-r)/3+32,u=2*r-3;
  for(int i=0;i<3;i++)edges+=!(grid[x+u*(i==1)][y+u*(i==2)]&(3-r));
 }
 assert(edges==z-w);
}
int main(int argc,char**argv){
 assert(argc==4);
 vector<uint64_t>K;K.reserve(18300000);long long ct[3]{};
 for(int f=1;f<=2;f++){
  FILE*src=fopen(argv[f],"r");assert(src);char b[1024];
  while(fgets(b,sizeof(b),src)){
   const char*s=b;uint64_t a=header(s);int step=0;
   if(f==1){step=num(s);assert((step==1||step==2)&&*s=='\n');}
   else verify(b+2,s);
   K.push_back(3*a+step);++ct[step];
  }
  assert(feof(src));fclose(src);
 }
 sort(K.begin(),K.end());FILE*src=fopen(argv[3],"rb");assert(src);
 for(auto key:K){
  uint64_t x;assert(fread(&x,sizeof(x),1,src)==1&&x==key);
 }
 assert(fgetc(src)==EOF&&feof(src));fclose(src);
 cout<<"PASS independent enumeration "<<K.size()<<" words, first rejections "<<ct[1]<<" "<<ct[2]<<" and complete physical data for "<<ct[0]<<" cases\n";
}
