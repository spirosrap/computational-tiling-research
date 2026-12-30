#include "words.hpp"
int main(int argc,char**argv){
 assert(argc==2);
 Word k;Shape t;bool raw=atoi(argv[1]);long long count=0;
 while(fread(&k,8,1,stdin)){
  if(raw){if(k%3)continue;k/=3;}
  t.unpack(k);t.body();t.print();count++;
 }
 assert(feof(stdin)&&!ferror(stdin)&&!ferror(stdout)&&fflush(stdout)==0);
 cerr<<count<<" unpacked\n";
}
