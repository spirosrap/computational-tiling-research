#pragma once
#ifdef NDEBUG
#error Enable assertions
#endif
// Exact homogeneous closure. Columns give values at integer basis vectors.
// Every candidate here is a necessary condition only.
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
#include <set>
#include <map>
#include <string>
#include <algorithm>
#include <numeric>
#include <fstream>
#include <cstdint>
using namespace std;
using Row=array<int,13>;
using Space=array<Row,13>;
constexpr Row dx={1,1,1,1,0,-1,-1,0,-1,-1,0,-1,0},dy={-1,0,-1,0,1,0,1,1,1,0,-1,0,-1};
struct Shape{
 int n,rank;
 Row cls{},x{},y{};
 Space col{};
 bool valid(const string&k){
  assert(k.size()==13);
  n=0;int a=-1,b=-1;
  for(int i=0;i<13;i++){
   int j=k[i]-'A';assert(0<=j&&j<=n);cls[i]=j;
   n=max(n,j+1);x[j]+=dx[i];y[j]+=dy[i];
  }
  // Build a basis for the length subspace, require a positive vector.
  auto det=[&](int i,int j){return x[i]*y[j]-x[j]*y[i];};
  for(int i=0;i<n;i++)if(x[i]||y[i]){
   if(a<0)a=i;
   if(det(a,i)){b=i;break;}
  }
  rank=(a>=0)+(b>=0);
  if(b>=0){
   for(int i=0;i<n;i++)if(x[i]||y[i]){
    int z=0;
    for(int j=0;j<n;j++){int r=det(i,j);z|=(r>0?1:r<0?2:0);}
    if(z!=3)return false;
   }
   for(int j=0;j<n;j++)if(j!=a&&j!=b){
    col[j][j]=det(a,b);col[a][j]=-det(j,b);col[b][j]=-det(a,j);
   }
  }else if(a>=0){
   auto &t=x[a]?x:y;
   bool mix=false;
   for(int j=0;j<n;j++)if(j!=a){
    mix|=t[j]*t[a]<0;col[j][j]=t[a];col[a][j]=-t[j];
   }
   if(!mix)return false;
  }else for(int i=0;i<n;i++)col[i][i]=1;
  for(int i=0;i<n;i++)for(int j=0;j<i;j++)if(col[i]==col[j])return false;
  return true;
 }
 bool forces(int i,int j,int k)const{
  for(int a=0;a<n;a++)if(col[cls[i]][a]!=col[cls[j]][a]+col[cls[k]][a])return false;
  return true;
 }
};
struct Known{
 vector<pair<int,int>> same; int kind=0,x=0,y=0,z=0;
 bool covers(const Shape&t)const{
  for(auto [a,b]:same)if(t.cls[a]!=t.cls[b])return false;
  switch(kind){
   case 0:return true;
   
   case 2:return t.forces(x,y,z);
   default:abort();
  }
 }
};
vector<Known> models(const char*file){
 ifstream f(file);assert(f);
 string a,b;vector<Known>r;
 while(f>>a>>b){assert(a.size()%2==0);
  Known h;
  for(int j=0;j<a.size();j+=2)h.same.emplace_back(a[j]-65,a[j+1]-65);
  if(b.size()==3){h.kind=2;h.x=b[0]-65;h.y=b[1]-65;h.z=b[2]-65;}
  
  else assert(b=="-");
  r.push_back(h);
 }
 assert(f.eof()&&r.size()==30);return r;
}
// Impose the chosen side sum by solving in one free coordinate.
bool demand(Shape&q,string s){
 if(s.size()!=3)return true;
 int i=q.cls[s[0]-65],j=q.cls[s[1]-65],k=q.cls[s[2]-65];if(i==j||i==k)return false;
 Row v{};int p=-1;
 for(int a=0;a<q.n;a++){
  v[a]=q.col[i][a]-q.col[j][a]-q.col[k][a];
  if(v[a])p=a;
 }
 if(p<0)return true;
 ++q.rank;
 for(int a=0;a<q.n;a++){
  int x=q.col[a][p];
  for(int b=0;b<q.n;b++)q.col[a][b]=v[p]*q.col[a][b]-x*v[b];
  if(q.col[a]==Row{})return false;
  for(int j=0;j<a;j++)if(q.col[a]==q.col[j])return false;
 }
 return true;
}
