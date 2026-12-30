#pragma once
#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
#include <array>
#include <string>
#include <cassert>
#include <set>
#include <map>
#include <cstdint>
#include <unordered_map>
#include <cmath>
#include <bitset>
#ifdef NDEBUG
#error Enable assertions
#endif
using namespace std;
using LL=long long;
#include <tuple>

// A scalar linear form is stored by its values on the two generating
// length vectors. The sample is the sum, or the sole generator for a point.
#include "length.hpp"
using Pt=int;
struct H{
 int a=0,b=0;
 LL at(Pt i)const{return i==2?a+b:(i==0?a:b);}
 bool operator==(H h)const{return a==h.a&&b==h.b;}
 bool operator<(H h)const{return tie(a,b)<tie(h.a,h.b);}
};
inline H operator-(H f){return {-f.a,-f.b};}
inline H operator+(H f,H g){return {f.a+g.a,f.b+g.b};}
inline H operator-(H f,H g){return f+(-g);}
inline H operator*(int n,H h){return {n*h.a,n*h.b};}
struct Zone{
 int length;
 Pt centre()const{return length==2?2:0;}
 int dim()const{return length-1;}
 int sign(H f)const{
  if(length==1)return (f.a>0)-(f.a<0);
  if(min(f.a,f.b)<0&&max(f.a,f.b)>0)return 2;
  if(min(f.a,f.b)<0)return -1;
  return int(max(f.a,f.b)>0);
 }
};
struct Aff{
 H x,y;
 bool operator==(const Aff&u)const{return x==u.x&&y==u.y;}
 bool operator<(const Aff&u)const{return x==u.x?y<u.y:x<u.x;}
};
inline Aff operator+(Aff u,Aff v){return {u.x+v.x,u.y+v.y};}
inline Aff operator-(Aff u,Aff v){return {u.x-v.x,u.y-v.y};}
inline Aff operator-(Aff v){return {-v.x,-v.y};}
const int dx[]={1,0,-1,-1,0,1},dy[]={0,1,1,0,-1,-1};
const int W[]={5,0,5,0,1,3,2,1,2,3,4,3,4};
const int N=13;


struct Family{
 int dir[N];Aff V[N];
 explicit Family(const face::Shape&L){
  assert(L.size()==1||L.size()==2);
  Aff p{};
  for(int i=0;i<N;i++){
   dir[i]=W[i];V[i]=p;
   H l{L.front()[i],L.back()[i]};
   assert(l.a>=0&&l.b>=0&&l.a+l.b>0);
   p.x=p.x+dx[dir[i]]*l;p.y=p.y+dy[dir[i]]*l;
  }
  assert((p==Aff{}));
 }
};
