// An independent simple-polygon enumeration. Each turn fixes all six
// sectors at the current vertex. Unknown interior faces are determined
// only when the simple walk has closed.
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <string>
#include <array>
#include <iostream>
#include <cstdio>
#include <cstdlib>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
constexpr int stride=64,O=32*stride+32;
const int dir[]={1,stride,stride-1,-1,-stride,1-stride};
const int offset[]={0,-1+4096,-1,-stride-1+4096,-stride,-stride+4096};
int xcoord(int v){return v%stride-32;}
int ycoord(int v){return v/stride-32;}
int dist(int v,int w){
 int x=xcoord(v)-xcoord(w),y=ycoord(v)-ycoord(w);
 return max({abs(x),abs(y),abs(x+y)});
}
int cross(int a,int b){return xcoord(a)*ycoord(b)-ycoord(a)*xcoord(b);}
int cover[8192],visited[4096];
int minA,lm,target,last;
long long total[21],nodes[2],done;
int digits[32],vertex[32];
bool small(int n){
 int h=digits[0];
 for(int i=0;i<n;i++)if(digits[i]==h){
  for(int j=1;j<n;j++){
   int a=digits[(i+n-j)%n],b=digits[j];
   if(a!=b){if(a<b)return false;break;}
  }
  if(!i)continue;
  for(int j=1;j<n;j++){
   int a=digits[(i+j)%n],b=digits[j];
   if(a!=b){if(a<b)return false;break;}
  }
 }
 return true;
}
bool prefix(int m){
 int h=digits[0];
 // Check the new suffix and its reversal about each further starting corner.
 for(int i=1;i<=m;i++)if(digits[i]==h){
  bool tied=true;
  for(int j=1;i+j<=m;j++)if(digits[i+j]!=digits[j]){
   if(digits[i+j]<digits[j])return false;
   tied=false;break;
  }
  if(tied&&i==m){
   for(int j=1;j<=m;j++)if(digits[m-j]!=digits[j]){
    if(digits[m-j]<digits[j])return false;
    break;
   }
  }
 }
 return true;
}
#include "numerical.hpp"
void finish(int m,int count,int area){
 assert(area>=count && area>=m-2&&(area-m)%2==0);
 if(area>lm||!small(m))return;
 ++total[area];++done;score(m,area);
}
int changes[128];
void trace(int m,int d,int used,int winding,int area,int tp){
 ++nodes[minA-1];
 int v=vertex[m];
 if(v==O){
  if(d==last&&winding==6)finish(m,used,area);
  return;
 }
 int remaining=lm+2-m;
 if(!remaining||visited[v]||dist(v,target)+1>remaining||winding+remaining*(3-minA)<6||winding-2*remaining>6)return;
 if(v==target&&m<2)return;
 visited[v]=1;
 int occupied=0,vacant=0;
 for(int a=1;a<=6;a++){
  int c=cover[v+offset[(d+9-a)%6]];
  if(c>0)occupied=a;
  if(c<0&&!vacant)vacant=a;
 }
 assert(occupied&&vacant&&vacant<=6);
 for(int a=max(minA,occupied);a<vacant;a++){
  int e=(d+9-a)%6,p=v+dir[e];
  if(v==target&&p!=O)continue;
  if(p!=O&&visited[p])continue;
  digits[m]=5-a;
  if(!prefix(m))continue;
  int s=tp,cnt=used;
  for(int j=1;j<=6;j++){
   int t=v+offset[(d+9-j)%6];
   if(!cover[t]){
    cover[t]=(j<=a?1:-1);cnt+=j<=a;changes[s++]=t;
   }
  }
  if(cnt<=lm){
   vertex[m+1]=p;trace(m+1,e,cnt,winding+3-a,area+cross(v,p),s);
  }
  while(s>tp)cover[changes[--s]]=0;
 }
 visited[v]=0;
}
int main(int argc,char**argv){
 assert(argc==2);lm=atoi(argv[1]);assert(1<=lm&&lm<=20);
 for(minA=1;minA<=2;minA++){
  last=3+minA;target=O-dir[last];
  digits[0]=5-minA;vertex[0]=O;vertex[1]=O+1;
  for(int j=0;j<6;j++)cover[O+offset[j]]=j<minA?1:-1;
  trace(1,0,minA,3-minA,0,0);
  cerr<<minA<<" nodes "<<nodes[minA-1]<<" combined "<<done<<"\n";
 }
 for(int n=1;n<=lm;n++)cerr<<n<<" "<<total[n]<<" "<<stage[n][1]<<" "<<stage[n][2]<<" "<<stage[n][0]<<"\n";
 sort(keys.begin(),keys.end());
 for(size_t j=1;j<keys.size();j++)assert(keys[j-1]/3!=keys[j]/3);
 assert(fwrite(keys.data(),sizeof(packed),keys.size(),stdout)==keys.size());
 fflush(stdout);assert(!ferror(stdout));
}
