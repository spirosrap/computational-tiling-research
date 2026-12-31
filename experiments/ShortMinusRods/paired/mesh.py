"""Independent verifier geometry. Axial-coordinate integer vertices and unit simplex keys.
No imports from emit, prior audits, witness code, or catalogue files.
"""
from collections import defaultdict,deque
from functools import lru_cache
from itertools import combinations,product

class Invalid(ValueError):
    pass

def need(test, message):
    if not test: raise Invalid(message)

def apply(g,p):
    a,b,c,d,u,v=g
    x,y=p
    return (a*x+b*y+u,c*x+d*y+v)

def mul(g,h):
    a,b,c,d,u,v=g
    e,f,k,l,s,t=h
    return (a*e+b*k,a*f+b*l,c*e+d*k,c*f+d*l,a*s+b*t+u,c*s+d*t+v)

def shift(x,y): return (1,0,0,1,x,y)

I=shift(0,0)
ROT=(0,-1,1,1,0,0)
MIR=(1,1,0,-1,0,0)
def dihedral():
    p=I
    for i in range(6):
        yield p[:4],(i,1)
        yield mul(p,MIR)[:4],(i,-1)
        p=mul(ROT,p)
    need(p==I,'rotation order')
CODE=dict(dihedral())
LINEAR={v:k for k,v in CODE.items()}
def encoded(g): return (*CODE[g[:4]],*g[4:])
def decode(row):
    need(len(row)==4 and tuple(row[:2]) in LINEAR,'pose code')
    return LINEAR[tuple(row[:2])]+tuple(row[2:])

def coarse(x,y):
    # Coefficients of (2,-4) and (2,2) must be integers.
    return (x-y)%6==0 and (2*x+y)%6==0

def points(t):
    x,y,o=t
    return ((x+o,y+o),(x+1,y),(x,y+1))

def face(tri):
    x=min(p[0] for p in tri)
    y=min(p[1] for p in tri)
    t=(x,y,int((x,y) not in tri))
    need(set(points(t))==set(tri),'non-unit triangle')
    return t

def read_face(a,b):
    x,r=divmod(a,3); y,s=divmod(b,3)
    need(r==s and r in (1,2),'invalid centroid')
    return (x,y,r-1)

def around(v):
    # The six faces incident to v are in the four adjacent unit rhombi.
    x,y=v
    for a,b,o in product((x-1,x),(y-1,y),(0,1)):
        t=(a,b,o)
        if v in points(t): yield t

def shape(n):
    pieces=[]
    for j in range(n):
        x,y=2*j,-4*j
        for t in around((x,y)):
            pieces.append(t)
            # Reflect the centre across the opposite side of this equilateral face.
            (r,s),(u,v)=set(points(t))-{(x,y)}
            pieces.append(face(((r,s),(u,v),(r+u-x,s+v-y))))
        pieces.extend(around((x+2,y)))
        for t in around((x+2,y-2)):
            if j+1<n or min(p[1] for p in points(t))>=y-2:
                pieces.append(t)
    need(len(pieces)==len(set(pieces))==24*n-3,'Definition 3 area')
    return frozenset(pieces)

def vertices(F): return frozenset(p for t in F for p in points(t))
def halo(V,F): return frozenset(t for p in V for t in around(p))-F

def bounds(V):
    return tuple((min(z),max(z)) for z in zip(*V))

class Mesh:
    def __init__(self,n):
        self.n=n
        T=shape(n)
        self.F={m:frozenset(face(tuple(apply(m+(0,0),p) for p in points(t))) for t in T)
                for m in CODE}
        self.V={m:vertices(f) for m,f in self.F.items()}
        self.H={m:halo(self.V[m],f) for m,f in self.F.items()}
        norm=set()
        for m,body in self.F.items():
            (x,_),(y,_)=bounds(self.V[m])
            norm.add(frozenset((u-x,v-y,o) for u,v,o in body))
            for vec in [(2,-4),(2,2)]:
                need(coarse(*apply(m+(0,0),vec)),'D6 does not preserve L')
        need(len(norm)==12,'pose duplication by symmetry')
        h=2-4*n
        self.J=(1,1,0,-1,-h,2*h)
        self.right=shift(-2,-2)
        self.left=shift(-4,2)
        # Instance-local bounded caches. All shapes and poses are immutable.
        self.body=lru_cache(maxsize=12000)(self.body)
        self.corners=lru_cache(maxsize=5000)(self.corners)
        self.mate=lru_cache(maxsize=50000)(self.mate)
        self.rows=lru_cache(maxsize=20000)(self.rows)
        self.halo_owners=lru_cache(maxsize=2200)(self.halo_owners)
        need(self.mate(self.J)==I and self.rows(self.J)==self.rows(I),'mate/row symmetry')
        need(self.corners(self.J)&self.corners(I),'detached mate')
        for r in self.rows(I):
            need(self.disjoint(self.pair(I)|r) and len(r|self.pair(I))==4,'row interior')
        self.guests=self.enumerate_L()
        self.live=self.sieve()
        self.by_linear={}
        for m in self.F:
            table={t:[] for t in self.H[m]}
            for h0 in self.live:
                g=mul(m+(0,0),h0)
                for t in self.H[m]&self.body(g):
                    table[t].append(g)
            need(all(table.values()),'halo without live owner')
            self.by_linear[m]=tuple(table.items())
        self.starts=self.plugs()

    def body(self,g):
        u,v=g[4:]
        return frozenset((x+u,y+v,o) for x,y,o in self.F[g[:4]])
    def corners(self,g):
        u,v=g[4:]
        return frozenset((x+u,y+v) for x,y in self.V[g[:4]])
    def mate(self,g): return mul(g,self.J)
    def pair(self,g): return frozenset((g,self.mate(g)))
    def rows(self,g): return frozenset(self.pair(mul(g,t)) for t in (self.right,self.left))
    def disjoint(self,W):
        return len(set().union(*(self.body(p) for p in W)))==len(W)*(24*self.n-3)
    def clash(self,A,B):
        # Exact pose reuse, including between a row bundle and a singleton.
        for p in A:
            for q in B:
                if p!=q and not self.body(p).isdisjoint(self.body(q)): return True
        return False

    def enumerate_L(self):
        F,V=self.body(I),self.corners(I)
        guests=set()
        for m,pts in self.V.items():
            # Include bounding-box equality. No reliance on a guest list or a radius.
            ranges=[range(lo-b,hi-a+1) for (lo,hi),(a,b) in zip(bounds(V),bounds(pts))]
            for x,y in product(*ranges):
                if not coarse(x,y): continue
                g=m+(x,y)
                if not V.isdisjoint(self.corners(g)) and F.isdisjoint(self.body(g)): guests.add(g)
        return frozenset(guests)
    def sieve(self):
        # A second filter AFTER the angular argument gives L. Test one candidate at
        # a time against all face owners, with simultaneous elimination by rounds.
        live=set(self.guests)
        while True:
            C=[{g for g in live if f in self.body(g)} for f in self.H[I[:4]]]
            need(all(C),'coarse sieve empty')
            keep=set()
            for g in live:
                ok={p for p in live if p==g or self.body(p).isdisjoint(self.body(g))}
                if all(c&ok for c in C): keep.add(g)
            if live==keep: return frozenset(keep)
            live=keep

    def halo_owners(self,g):
        u,v=g[4:]
        translated={p:(*p[:4],p[4]+u,p[5]+v) for p in {p for f,ps in self.by_linear[g[:4]] for p in ps}}
        return tuple(((x+u,y+v,o),tuple(translated[p] for p in ps))
                     for (x,y,o),ps in self.by_linear[g[:4]])

    def distances(self,W):
        need(I in W,'missing centre')
        inc=defaultdict(list)
        for p in W:
            for v in self.corners(p): inc[v].append(p)
        d={I:0}; q=deque([I])
        while q:
            p=q.popleft()
            for v in self.corners(p):
                for h in inc.pop(v,()):
                    if h not in d:
                        d[h]=d[p]+1
                        q.append(h)
        need(len(d)==len(W),'disconnected partial packing')
        return d

    def plugs(self):
        # Both choices in root coordinates, even if both rows can occur.
        S=self.pair(I)|self.pair(self.right)
        need(frozenset(mul(self.J,g) for g in self.pair(self.right))==self.pair(self.left),'row swap')
        faces=set(around((-2,0)))&self.H[I[:4]]
        need(len(faces)==4 and not any(faces&self.body(g) for g in S),'plug faces')
        cases={}
        for side,t in [('first',I),('last',self.J)]:
            W=frozenset(mul(t,g) for g in S)
            d=self.distances(W)
            need(len(W)==4 and max(d.values())<=2 and self.disjoint(W),'initial row')
            wanted={}
            for j in range(2*self.n):
                p=mul(t,(1,1,-1,0,-4+2*j,2+2*j))
                pair=self.pair(p)
                wanted[j]=pair
                six=W|pair
                need(len(six)==6 and self.disjoint(six) and max(self.distances(six).values())<=3,
                     'initial plug geometry')
                cases[side,j]=six
            # Redo in the actual root frame, over all coarse contacts of t, including
            # candidates subsequently removed by the sieve.
            for f in faces:
                target=face(tuple(apply(t,v) for v in points(f)))
                offered=set()
                for h in self.guests:
                    p=mul(t,h)
                    if target in self.body(p) and self.disjoint(W|self.pair(p)):
                        need(not W&self.pair(p),'unexpected reuse at plug')
                        offered.add(self.pair(p))
                need(offered==set(wanted.values()),'initial paired-owner menu incomplete')
        need(len(set(cases.values()))==4*self.n,'duplicate starts')
        return cases
