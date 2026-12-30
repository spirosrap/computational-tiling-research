// Only a real, registered convex corner fits in the remaining 60 or 120 degrees.
// Every required sector denotes a specific exterior elementary triangle.
struct Demand{P cell;vector<Map> choices;};
struct Inward{
 vector<Demand> rows;
 P *A;int n;
 bool freeof(Map g)const{
  for(int i=0;i<n;i++)if(slot(g.cell(A[i])))return false;
  return true;
 }
 void mark(Map g,int x)const{
  for(int i=0;i<n;i++)slot(g.cell(A[i]))=x;
 }
 bool solve(int c){
  while(c<int(rows.size())&&slot(rows[c].cell))++c;
  if(c==int(rows.size()))return true;
  for(const Map&g:rows[c].choices)if(freeof(g)){
   mark(g,2);
   bool ok=solve(c+1);
   mark(g,0);
   if(ok)return true;
  }
  return false;
 }
 int test(P*Q,int m,P*v,int*r,int*digit,int size){
  n=m;A=Q;mark(op[0],1);
  int failure=0;
  for(int width:{1,2})for(int i=0;i<size;i++)if(digit[i]+1==width){
   for(int offset=0;offset<width;offset++){
    int d=mod6(r[i]-width+offset);
    P cell=3*v[i]+D[d]+D[(d+1)%6];assert(!slot(cell));
    bool seen=false;
    for(auto&u:rows)if(u.cell==cell){seen=true;break;}
    if(seen)continue;
    Demand row{cell,{}};
    for(int j=0;j<size;j++){
     int angle=5-digit[j];
     if(angle>width)continue;
     int ray=r[i]-width+(angle==1?offset:0);
     for(int s:{1,-1}){
      Map g=pin(v[j],r[j],v[i],ray+(s<0?angle:0),s);
      if(freeof(g))row.choices.push_back(g);
     }
    }
    if(row.choices.empty()){failure=1;break;}
    rows.push_back(std::move(row));
   }
   if(failure)break;
  }
  if(!failure){
   stable_sort(rows.begin(),rows.end(),[](auto&a,auto&b){return a.choices.size()<b.choices.size();});
   if(!solve(0))failure=2;
  }
  mark(op[0],0);
  return failure;
 }
};
