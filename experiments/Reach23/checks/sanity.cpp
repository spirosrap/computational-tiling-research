// Exercise the two adaptive criteria on genuine positive and negative inputs.
// Values 0,1,2 mean rejected, locally feasible, referred. No timeout is a proof.
#include "fan.hpp"
#include "engine.hpp"
int main(){
 fans::init();group();fans::Test a;Shape q;
 Word value;size_t n;
 while((n=fread(&value,1,8,stdin))){
  assert(n==8&&value%3==0);
  q.unpack(value/3);q.body();a.setup(q);
  auto adaptive=a.assess(3,20000,true);
  auto route=a.assess(3,1,false);
  vector<V>X;
  for(int j=0;j<q.n;j++)X.push_back({q.points[j].first,q.points[j].second});
  Frontier u;u.setup(X);u.smart=true;
  int angular=0;
  try{angular=u.survives(3,100000);}catch(int){angular=2;}
  cout<<value<<" "<<adaptive<<" "<<route<<" "<<angular<<"\n";
 }
 assert(feof(stdin)&&!ferror(stdin)&&fflush(stdout)==0);
}
