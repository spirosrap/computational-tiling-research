// Reconstruct the full population of simple nontilers that passed
// the mandatory inward test. The upstream tiling records are fixed inputs.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
#ifdef NDEBUG
#error Require assertions
#endif
using Word=uint64_t;
Word getword(FILE*f){
 Word x=0;
 size_t z=fread(&x,1,8,f);
 if(!z){assert(feof(f)&&!ferror(f));return 0;}
 assert(z==8&&x>=3);return x;
}
vector<Word>load(const string& path){
 FILE*f=fopen(path.c_str(),"rb");assert(f);
 vector<Word>a;
 while(Word k=getword(f))a.push_back(k);
 assert(!ferror(f)&&fclose(f)==0);return a;
}
void writeword(Word k){assert(fwrite(&k,1,8,stdout)==8);}
struct Sequel{
 FILE*f;
 Word k=0;
 explicit Sequel(string path){f=fopen(path.c_str(),"rb");assert(f);advance();}
 void advance(){k=getword(f);assert(!(k%3));}
 void next(){
  int m=fgetc(f);assert(1<=m&&m<=12);
  for(int i=0;i<2+3*(m-1);i++)assert(fgetc(f)!=EOF);
  advance();
 }
 void close(){assert(!k&&fclose(f)==0);}
};
int main(int argc,char**argv){
 assert(argc==4);int n=stoi(argv[1]);assert(n>=20&&n<=24);
 string prefix=argv[2],folder=argv[3];
 if(n==20){
  // Older discovery used grown cell sets, with a different order.
  // Compare the complete lists as exact sets after sorting.
  vector<Word> stream;
  while(Word k=getword(stdin))stream.push_back(k);
  assert(stream.size()==18237564);sort(stream.begin(),stream.end());
  auto base=load(prefix+"/20.base"),periods=load(folder+"/period20");
  assert(base.size()==8516332&&periods.size()==665401);
  base.insert(base.end(),periods.begin(),periods.end());
  sort(base.begin(),base.end());size_t i=0;
  Word last=0;
  for(Word k:stream){
   assert(k/3>last);last=k/3;
   if(k%3==0)assert(i<base.size()&&k==base[i++]);
   writeword(k);
  }
  assert(i==base.size());
 }else{
  string p=prefix+"/up"+to_string(n);
  Sequel early(p+".per"),late(p+".ext"),joint(p+".high");
  vector<Word> tail;
  while(Word k=getword(stdin)){
   if(k%3)continue;
   bool a=k==early.k,b=k==late.k,c=k==joint.k;
   assert(a+b+c<=1);
   if(a)early.next();
   else if(b)late.next();
   else if(c){tail.push_back(k);joint.advance();}
   else writeword(k);
  }
  early.close();late.close();joint.close();
  for(Word k:tail)writeword(k);
 }
 assert(fflush(stdout)==0&&!ferror(stdout));
}
