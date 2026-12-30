#include "fan.hpp"
int main(int argc,char**argv){
 assert(argc==4);int d=atoi(argv[1]),cap=atoi(argv[2]),mode=atoi(argv[3]);
 fans::init();Word k;Shape shape;fans::Test a;
 long long cnt[3]{},steps=0,n=0;
 while(fread(&k,8,1,stdin)){
  if(k%3)continue;
  shape.unpack(k/3);shape.body();a.setup(shape);
  int result=a.assess(d,cap,mode);
  if(result)assert(fwrite(&k,8,1,stdout)==1);
  steps+=a.nodes;++cnt[result];
  if((++n)%1000000==0)cerr<<n<<" "<<cnt[1]<<" "<<cnt[2]<<"\n";
 }
 assert(feof(stdin)&&!ferror(stdin)&&!ferror(stdout)&&!fflush(stdout));
 cerr<<n<<" absent "<<cnt[0]<<" local "<<cnt[1]<<" undecided "<<cnt[2]<<" steps "<<steps<<"\n";
}
