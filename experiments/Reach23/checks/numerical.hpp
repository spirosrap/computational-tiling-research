// A different test for the compulsory inward sectors. No angle or donor
// matching table: align each possible face of each orientation directly.
#include <vector>
using packed=uint64_t;
struct Fit{
 int x,y,down;
 int index()const{
  assert(-14<=x&&x<=14&&-14<=y&&y<=14&&0<=down&&down<2);
  return x*256+2*y+down;
 }
 Fit rotate()const{return {-y-1,x+y+down,1-down};}
 Fit reflect()const{return {y,x,down};}
};
struct Candidate{int r,shift;};
struct List{int key,n;Candidate option[288];};
constexpr int base=16384;
bool filled[2*base+1];
struct Check{
 int n,count,B[12][24];List R[52];
 bool clear(int k,int t)const{
  for(int j=0;j<n;j++)if(filled[base+B[k][j]+t])return false;
  return true;
 }
 void assign(int k,int t,bool val)const{
  for(int j=0;j<n;j++)filled[base+B[k][j]+t]=val;
 }
 bool cover(int i){
  while(i<count&&filled[base+R[i].key])++i;
  if(i==count)return true;
  auto &r=R[i];
  for(int j=0;j<r.n;j++){
   auto [k,t]=r.option[j];
   if(!clear(k,t))continue;
   assign(k,t,true);
   bool success=cover(i+1);
   assign(k,t,false);
   if(success)return true;
  }
  return false;
 }
 void add(Fit t){
  assert(n<24);
  for(int k=0;k<6;k++){
   B[k][n]=t.index();B[k+6][n]=t.reflect().index();t=t.rotate();
  }
  ++n;
 }
 void body(int m,int area){
  n=0;
  int row[34][28],sz[34]={};int smallest=14,biggest=-14;
  for(int i=0;i<m;i++){
   int p=vertex[i],q=vertex[i+1];
   int a=ycoord(p),b=ycoord(q);if(a==b)continue;
   int y=min(a,b);assert(-14<=y&&y<=14);
   row[y+16][sz[y+16]++]=xcoord(p)+xcoord(q);
   smallest=min(smallest,y);biggest=max(biggest,y);
  }
  for(int y=smallest;y<=biggest;y++){
   int *p=row[y+16],z=sz[y+16];assert(z%2==0);
   sort(p,p+z);
   for(int i=0;i<z;i+=2)for(int a=p[i];a<p[i+1];a++){
    int d=a%2;if(d<0)d+=2;
    add({(a-d)/2,y,d});
   }
  }
  assert(n==area);
 }
 int test(int m,int area){
  int r=0;count=0;
  for(int i=1;i<m;i++){
   r=(r+4+digits[i])%6;
   if(digits[i]>=2)continue;
   for(int a=1;a<=digits[i]+1;a++){
    int f=vertex[i]+offset[(r+6-a)%6];
    int key=Fit{xcoord(f%4096),ycoord(f%4096),f/4096}.index();
    int j=0;while(j<count&&R[j].key!=key)++j;
    if(j==count){assert(count<52);R[count++].key=key;}
   }
  }
  if(!count)return 0;
  body(m,area);
  assign(0,0,true);int result=0;
  for(int i=0;i<count;i++){
   auto&row=R[i];row.n=0;int t=row.key;assert(!filled[base+t]);
   for(int k=0;k<12;k++)for(int j=0;j<n;j++){
    int delta=t-B[k][j];
    if(!(delta&1)&&clear(k,delta))row.option[row.n++]={k,delta};
   }
   if(!row.n){result=1;break;}
  }
  if(!result){
   for(int i=0;i<count;i++)for(int j=i+1;j<count;j++)if(R[i].n>R[j].n){
    // Exchange two initialized prefixes explicitly.
    int a=R[i].n,b=R[j].n;
    for(int p=0;p<b;p++)swap(R[i].option[p],R[j].option[p]);
    for(int p=b;p<a;p++)R[j].option[p]=R[i].option[p];
    swap(R[i].key,R[j].key);swap(R[i].n,R[j].n);
   }
   if(!cover(0))result=2;
  }
  assign(0,0,false);return result;
 }
};

long long stage[25][3];
void score(int m,int area){
 packed key=1;
 for(int i=0;i<m;i++)key=key*5+digits[i];
 Check engine;
 int d=engine.test(m,area);
 ++stage[area][d];key=3*key+d;assert(fwrite(&key,sizeof(key),1,stdout)==1);
}
