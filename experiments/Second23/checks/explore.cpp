// The diagnostic budget refers undecided cases for further checking.
#include "words.hpp"
#include "engine.hpp"
int main(int argc,char**argv){
 assert(argc==4);int d=atoi(argv[1]),cap=atoi(argv[2]),dyn=atoi(argv[3]);
 assert(d>=1&&d<=4);
 group();Word k;Shape shape;vector<V> P;
 long long cnt[3]{},steps=0,n=0;
 while(fread(&k,8,1,stdin)){
  if(k%3)continue;
  shape.unpack(k/3);shape.body();
  P.clear();
  for(int i=0;i<shape.n;i++){auto [x,y]=shape.points[i];P.push_back({x,y});}
  Frontier a;a.setup(P);a.smart=dyn;
  int result=0;
  try{result=a.survives(d,cap);}catch(int){result=2;}
  if(result)assert(fwrite(&k,8,1,stdout)==1);
  steps+=a.nodes;++cnt[result];
  if((++n)%1000000==0)cerr<<n<<" "<<cnt[1]<<" "<<cnt[2]<<"\n";
 }
 assert(feof(stdin)&&!ferror(stdin)&&!ferror(stdout)&&!fflush(stdout));
 cerr<<n<<" absent "<<cnt[0]<<" local "<<cnt[1]<<" undecided "<<cnt[2]<<" steps "<<steps<<"\n";
}
