"""Independent, streaming ROD1 checker. Standard library only. No producer imports."""
import sys, re
from collections import defaultdict, Counter
from functools import lru_cache
from itertools import combinations

D = [(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]
I = (1,0,0,1)
def require(ok, why):
    if not ok: raise ValueError(why)

def fan(x,y):
    for (a,b),(c,d) in zip(D,D[1:]+D[:1]):
        yield ((x,y),(x+a,y+b),(x+c,y+d))

def shapes(n):
    # Definition 3. Actual triangles, reflected into the trace frame only at the end.
    T = []
    for i in range(n):
        x,y = 2*i,-4*i
        for p,q,r in fan(x,y):
            T.extend([(p,q,r),(q,r,(q[0]+r[0]-x,q[1]+r[1]-y))])
        T.extend(fan(x+2,y))
        T.extend(f for f in fan(x+2,y-2) if i<n-1 or min(v for u,v in f)>=y-2)
    # A cell is the lower axial corner of its unit box plus which half is used.
    def cell(t):
        x=min(p[0] for p in t); y=min(p[1] for p in t)
        require(all((a-c,b-d) in D for (a,b),(c,d) in combinations(t,2)), 'non-unit face')
        return (x,y,0 if (x,y) in t else 1)
    T = [[(x+y-2,4-y) for x,y in f] for f in T]
    V,F,H = {},{},{}
    for a,c in D:
        for b,d in D:
            if (a-b,c-d) not in D: continue
            m = a,b,c,d
            G = [[(a*x+b*y,c*x+d*y) for x,y in f] for f in T]
            V[m] = set().union(*G)
            F[m] = set(map(cell,G))
            require(len(F[m])==len(T)==24*n-3,'area')
            H[m] = {cell(t) for p in V[m] for t in fan(*p)} - F[m]
    require(len(F)==12,'orientations')
    return V,F,H

def check(stream,n,K):
    require(stream.readline(64)==f'ROD1 {n} {K}\n'.encode(),'wrong header')
    V,F,H = shapes(n)
    @lru_cache(None)
    def contacts(m):
        # Common vertex is necessary even for point contacts. Enumerate absolute
        # orientations B and ALL shifts of B touching the untranslated m tile.
        out = defaultdict(list)
        touches = hits = 0
        for B in F:
            shifts = {(x-a,y-b) for x,y in V[m] for a,b in V[B]}
            for u,v in shifts:
                parts = {(x+u,y+v,k) for x,y,k in F[B]}
                if not parts.isdisjoint(F[m]):
                    hits += 1
                    continue
                touches += 1
                shared = H[m] & parts
                require(shared,'invisible contact')
                for x,y,k in shared:
                    out[3*x+1+k,3*y+1+k].append((B,u,v))
        require(len(out)==len(H[m]),'halo without any owner')
        if m==I: print('GEOMETRY',len(F[m]),'faces',len(H[m]),'halo',touches,'contacts',hits,'overlaps')
        return out

    # Intern exact (x,y,half) tuples. No limits on the spatial extent of the board.
    ids = {}
    @lru_cache(65536)
    def body(m,u,v):
        return tuple(ids.setdefault((x+u,y+v,k),len(ids)) for x,y,k in F[m])
    path = [(I,0,0,0)]
    occupied = set(body(I,0,0))
    widths = Counter()
    def open_leaf():
        # Verify actual predecessor incidence, no layer skips and full enclosure,
        # even at point contacts and on inner boundaries. No disk requirement.
        require({d for m,u,v,d in path}==set(range(K+1)),'missing layer')
        vertices = [{(x+u,y+v) for x,y in V[m]} for m,u,v,d in path]
        for i,(m,u,v,d) in enumerate(path):
            levels = [p[3] for j,p in enumerate(path) if i!=j and not vertices[i].isdisjoint(vertices[j])]
            require(d==0 or d-1 in levels,'orphan')
            require(all(abs(e-d)<=1 for e in levels),'skipped layer')
            if d<K:
                require(all(ids.get((x+u,y+v,k)) in occupied for x,y,k in H[m]),'unfilled halo')
        return True

    def visit():
        global serial
        nonlocal peak
        serial += 1
        require(serial<3000000 and len(path)<=500,'resource guard')
        peak=max(peak,len(path))
        line=stream.readline(131073)
        require(len(line)<=131072 and line.endswith(b'\n'),'truncated or overlong record')
        if line==f'OPEN {serial}\n'.encode(): return open_leaf()
        require(re.fullmatch(rb'N(?: (?:0|-?[1-9][0-9]{0,8}))+\n',line),'malformed node')
        data=list(map(int,line[2:].split()))
        require(len(data)>=5 and data[0]==serial,'wrong serial or short node')
        _,i,X,Y,w=data[:5]
        require(0<=i<len(path) and w>=0 and len(data)==5+6*w,'anchor or arity')
        m,u,v,d=path[i]
        require(d<K,'anchor at depth limit')
        local=(X-3*u,Y-3*v)
        index=contacts(m)
        require(local in index,'face outside halo')
        target=(X//3,Y//3,X%3-1)
        require(ids.get(target) not in occupied,'already covered')
        sent=[tuple(data[j:j+6]) for j in range(5,len(data),6)]
        require(len(set(sent))==w,'duplicate branch')
        actual=set()
        for B,a,b in index[local]:
            x,y=u+a,v+b
            if occupied.isdisjoint(body(B,x,y)):
                actual.add((*B,x,y))
        require(set(sent)==actual,'incomplete or spurious branches')
        widths[w]+=1
        for p in sent:
            B=p[:4]; x,y=p[4:]
            placed=body(B,x,y)
            require(occupied.isdisjoint(placed) and ids[target] in placed,'invalid installation')
            occupied.update(placed)
            path.append((B,x,y,d+1))
            if visit(): return True
            path.pop()
            occupied.difference_update(placed)
        return False

    peak=0
    opened=visit()
    count=serial+1
    require(stream.readline(64)==f'END {count}\n'.encode() and stream.read(1)==b'','footer or trailing data')
    if opened:
        print('OPEN verified patch',len(path),'poses',count,'nodes read','n',n,'K',K)
        return 2
    edges=sum(w*t for w,t in widths.items())
    require(edges+1==count and path==[(I,0,0,0)] and occupied==set(body(I,0,0)),'unwinding')
    print('WIDTHS',sorted(widths.items()))
    print('ACCEPT grid refutation n',n,'K',K,'nodes',count,'branches',edges,'leaves',widths[0],'peak',peak)
    return 0

if __name__=='__main__':
    serial=-1
    try:
        require(len(sys.argv) in (2,4),'usage: check.py FILE [n K]')
        n,K=map(int,sys.argv[2:]) if len(sys.argv)==4 else (5,6)
        require((n,K) in ((5,6),(5,5),(6,6)),'unsupported instance')
        with open(sys.argv[1],'rb') as stream: status=check(stream,n,K)
    except (ValueError,OSError,RecursionError) as err:
        print('REJECT node',str(serial)+':',err,file=sys.stderr)
        sys.exit(1)
    sys.exit(status)
