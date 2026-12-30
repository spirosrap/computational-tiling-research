from line import *
from copy import deepcopy
def reject(name,f):
 try:f()
 except (AssertionError,ValueError,KeyError):bad.append(name);return
 raise AssertionError('accepted '+name)
bad=[]
def main():
 J=read('results/period-six.json')
 entry=deepcopy(J[6]);w,m,n=entry['case'];assert (m,n)==(-1,2)
 assert any(l==h==q==F(-1,2)for l,h,q in cases(w))
 k=(w,F(m,n))
 assert positive(entry,k)==(64,2,[1,6,12,18,24,30,36])
 def change(label,f):
  D=deepcopy(entry);f(D)
  reject(label,lambda:positive(D,k))
 change('false parameter',lambda d:d['case'].__setitem__(1,1))
 change('bad lattice',lambda d:d['period']['hnf'].__setitem__(0,100))
 change('missing period tile',lambda d:d['period']['maps'].pop())
 change('overlap in period',lambda d:d['period']['maps'].__setitem__(1,list(I)))
 change('removed sixth member',lambda d:d['strict6'][6].pop())
 change('overlap between layers',lambda d:d['strict6'][5].append(d['strict6'][4][0]))
 change('wrong motion',lambda d:d['strict6'][3][0].__setitem__(2,2))
 change('noninteger vertex',lambda d:d['strict6'][2][1].__setitem__(4,0.5))
 reject('dropped edge',lambda:corners(base[:-1]))
 reject('open perimeter',lambda:corners([1]*13))
 reject('zero side',lambda:construct(w,F(-1)))
 reject('self contact',lambda:construct('.+...+.......',F(2)))
 reject('truncated search',lambda:parse(ticket(w,F(1))+' 200 1.10 ?',w,F(1)))
 reject('reordered input',lambda:parse(ticket(w,F(1))+' 200 0.10',w,F(2)))
 reject('bad depth',lambda:parse(ticket(w,F(1))+' 200 0.10 0.8',w,F(1)))
 # The seed passes this weak corner-only test. Its genuine fourth is excluded
 # by the full geometric calculation. A live state cannot certify a height.
 with gzip.open('results/cells.txt.gz','rt')as f:
  seeds=[s for s in f if s.split()[1]=='0']
 assert len(seeds)==102 and all(s.split()[3]=='324'and label(parse(s,s.split()[0],F(0))[0])=='passes'for s in seeds)
 print('PASS',len(bad),'corruptions rejected. All 102 origins pass the weak test as expected.')
if __name__=='__main__':main()
