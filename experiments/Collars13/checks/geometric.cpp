#include "motion.hpp"
#include "mesh.hpp"
using Matrix=array<long long,6>;
using Info=tuple<Matrix,U,U>;
int main(){
 mesh::init();int id,n,serial=0;
 while(cin>>id>>n){
  assert(id==serial++&&(n==1||n==2));
  face::Shape z(n);
  for(auto&a:z)for(int&x:a)assert(cin>>x&&x>=0&&x<=10000);
  Zone region{n};Family f(z);Root t(f);
  mesh::Engine e{};e.read(z);
  int first=0,second=0,r=0;long long work=0,extra=0;
  bool ok=t.setup(region.centre());
  assert(ok==e.prepare());
  if(ok){
   e.options();
   // Compare every real anchored map, both masks, and every formal half-plane.
   vector<Info>A,B;
   for(auto&v:t.opts){
    Matrix M{};
    if(v.g.r>=0){
     auto p=at(v.g.t,region.centre());int i=v.g.r%6,j=v.g.direction(1);
     M={dx[i],dx[j],dy[i],dy[j],p.x,p.y};++r;
    }
    A.emplace_back(M,v.hit,v.back);
   }
   for(auto&v:e.option){
    Matrix M{};
    if(v.g.r>=0){
     auto [a,b,c,d,x,y]=mesh::D[v.g.r];auto [u,w]=v.g.t[0];
     M={a,b,c,d,u,w};
    }
    B.emplace_back(M,v.supply,v.prev);
   }
   sort(A.begin(),A.end());sort(B.begin(),B.end());
   assert(A==B&&r==e.raw&&t.need==e.demand);
   ZoneSearch s(region,t);first=1;
   while(first<=3&&s.probe(0,first))++first;
   work=s.nodes;
   int raw=0;second=mesh::solve(z,raw,extra);assert(raw==r&&first==second);
  }
  cout<<id<<" "<<n<<" "<<first<<" "<<r<<" "<<work<<" "<<extra<<"\n";
 }
 assert(cin.eof()&&serial>0);cout.flush();assert(cout);
}
