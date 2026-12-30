"""Vector diagrams derived from the verified affine records. No numeric input to any proof."""
from line import *
from math import sqrt
import html
def emit(W,H):
 return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="#f7f5ef"/>']
def label(out,x,y,s,size=20,color='#123d43',anchor='start',weight='400',font='Helvetica,Arial,sans-serif'):
 out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{font}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{color}">{html.escape(str(s))}</text>')
def line(out,x,y,a,b,col='#cbdad6',width=1):
 out.append(f'<path d="M{x:.2f},{y:.2f}L{a:.2f},{b:.2f}" stroke="{col}" stroke-width="{width}" stroke-linecap="round"/>')
def face(out,V,color,stroke='#133e44',w=1):
 pts=' '.join(f'{x:.2f},{y:.2f}'for x,y in V)
 out.append(f'<polygon points="{pts}" fill="{color}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"/>')
def flat(p):
 x,y=p;return x+y/2,-sqrt(3)*y/2
def position(V,x,y,w,h,limit=1000):
 X,Y=zip(*(flat(p)for p in V))
 s=min(w/(max(X)-min(X)),h/(max(Y)-min(Y)),limit)
 r=x+w/2-s*(min(X)+max(X))/2;b=y+h/2-s*(min(Y)+max(Y))/2
 def use(p):
  f,g=flat(p);return r+s*f,b+s*g
 return use
def outline(case):
 w,m,n=case
 return corners([b*n+weight(t)*m for b,t in zip(base,w)])
def formula(w):
 return ' '.join(('+'if t=='+'else '−')+str(j) for j,t in enumerate(w)if t!='.')
def catalogue(J):
 out=emit(1510,1210)
 label(out,45,54,'20-15     /     REAL LENGTH VARIATIONS',18,'#267476',weight='700')
 label(out,45,109,'The seed and its 19 periodic exceptions',43,weight='700')
 label(out,45,151,'Each signed index changes that side by ±t. Side 0 starts at the marked vertex and runs down and right.',21)
 line(out,1060,96,1110,96,'#c56130',5);label(out,1124,103,'longer',20)
 line(out,1235,96,1285,96,'#7d55a9',5);label(out,1299,103,'shorter',20)
 for i,entry in enumerate([None]+J):
  x=45+(i%5)*286;y=187+(i//5)*243
  if i%5:line(out,x-9,y,x-9,y+232)
  line(out,x,y,x+265,y)
  case=entry['case']if i else ('.'*13,0,1);w,m,n=case
  label(out,x+8,y+31,f'{i:02}',18,'#347579',weight='700')
  label(out,x+254,y+31,'20-15'if not i else formula(w),20,anchor='end',weight='700')
  V=outline(case);fit=position(V,x+18,y+46,226,130,32/n);B=list(map(fit,V))
  face(out,B,'#1d5c64'if not i else '#c3e0db',w=2.3)
  for j,c in enumerate(w):
   if c!='.':line(out,*B[j],*B[(j+1)%13],'#c56130'if m*weight(c)>0 else '#7d55a9',5)
  out.append(f'<circle cx="{B[0][0]:.2f}" cy="{B[0][1]:.2f}" r="4" fill="#0c3139" stroke="#ffffff" stroke-width="1"/>')
  label(out,x+8,y+211,'t = '+str(F(m,n)).replace('-','−'),19)
  label(out,x+256,y+211,'Hc = Hh = 3'if not i else str(len(entry['period']['maps']))+' per period',18,'#326268',anchor='end')
 label(out,45,1182,'All 19 exceptions have verified six-corona disks. Each outline is fitted independently. See exceptions.tsv for exact parameters.',18,'#305c61')
 return '\n'.join(out+['</svg>'])+'\n'
def patches(J):
 out=emit(1650,985)
 label(out,38,52,'TWO OF THE PERIODIC CASES',18,'#27757b',weight='700')
 label(out,38,105,'Six complete coronas',43,weight='700')
 label(out,38,149,'Each disk is reconstructed from the exact placement maps. The dark center is layer zero.',22)
 colors=['#0b333b','#d87a42','#23636e','#4a8d90','#7bb2af','#a6d1cb','#d4e7de']
 for j,i in enumerate([7,19]):
  d=J[i-1];V=outline(d['case']);W=d['strict6'];x=45+j*806
  Q=[([point(g,p)for p in V],k)for k,L in enumerate(W)for g in L]
  fit=position([v for T,k in Q for v in T],x+9,218,739,590)
  line(out,x,182,x+753,182)
  for T,k in Q[::-1]:face(out,list(map(fit,T)),colors[k],stroke='#17464f',w=.84)
  a,b,c=d['case']
  label(out,x+3,866,f'{i:02}     {formula(a)}     t = '+str(F(b,c)).replace('-','−'),24,weight='700')
  label(out,x+3,911,'Layer sizes     '+'   ·   '.join(map(str,map(len,W))),21)
  label(out,x+3,948,f'{len(Q)} copies in the disk, {len(d["period"]["maps"])} representatives per period',19,'#315e63')
 return '\n'.join(out+['</svg>'])+'\n'
if __name__=='__main__':
 J=read('results/period-six.json')
 for f,g in [('exceptions',catalogue),('six',patches)]:
  path=Path('figures/'+f+'.svg')
  if sys.argv[1:] ==['--write']:path.write_text(g(J))
  else:assert path.read_text()==g(J)
