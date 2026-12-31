"""Display one audited n5 branch, with exact collisions for the overlooked empty menu.
This walks only one path. For a complete proof run verify.py.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import Replay,read,need,verify_all,audited_mesh
from mesh import encoded,read_face,points

def centroid(t): return tuple(map(sum,zip(*points(t))))

def show():
    m=audited_mesh(5,verify_all())
    v=Replay(read('full-n5'),m)
    k='first',3
    W=m.starts[k]
    target='0001'
    _,_,seed,steps=next(c for c in v.e.cases if tuple(c[:2])==k)
    need(W==v.e.group(seed),'bad start')
    print('n5 first f=3. Poses use (rotation,sign,x,y). Faces use sums of vertices.')
    print('start',sorted(map(encoded,W)))
    path=''
    for e in steps:
        if e[0]!=path: continue
        children=v.process(W,path,e)
        print('path',path or '-',len(W),'rods',e[3],end=' ')
        if not children:
            need(path==target and e[3]=='empty','wrong leaf')
            print('no owner')
            break
        path,nextW=next((z,H) for z,H in children if target.startswith(z))
        print('adds',len(nextW-W),'deletes',sum(len(d[1]) for d in e[5]) if len(e)==7 else 0)
        if e[3]=='split':
            print('  chose',path[-1],'new poses',sorted(map(encoded,nextW-W)))
        W=nextW
    else: raise ValueError('did not reach example')
    _,d,p,u,w=e[4][e[-1]]
    g=v.e.poses[p]
    t=read_face(u,w)
    need(centroid(t)==(190,-155) and d==5,'different target')
    print('seed',encoded(g),'d',d,'vacancy',centroid(t),'vertices',points(t))
    guests=dict(m.halo_owners(g))[t]
    pivot=read_face(182,-151)
    cover,=[x for x in W if pivot in m.body(x)]
    need(t not in m.body(cover) and cover not in guests,'bad representative')
    need(set(guests)==set(dict(m.halo_owners(g))[pivot]),'parallel raw lists differ')
    print('same original owners at',centroid(pivot),'currently covered by',encoded(cover))
    for a in sorted(guests,key=encoded):
        need(a not in W and t in m.body(a) and pivot in m.body(a),'bad guest')
        hits=m.body(a)&m.body(cover)
        need(pivot in hits,'collision absent')
        print('  singleton',encoded(a),'conflicts with cover on',len(hits),'triangles including',centroid(pivot))
    print('All',len(guests),'candidates blocked by the same installed rod.')
if __name__=='__main__': show()
