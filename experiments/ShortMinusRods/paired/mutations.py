"""Semantic fault injection, in memory only. No manifest or trace-hash shortcut."""
from copy import deepcopy
import json,sys
from itertools import combinations
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import Replay,read,need,Invalid,ROOT,verify_all,audited_mesh
from mesh import read_face,encoded

total=0
def reject(label,fn,why):
    global total
    try: fn()
    except Invalid as ex:
        need(why in str(ex),'unexpected rejection for '+label+' / '+str(ex))
        print('REJECT',label,'/',ex,flush=True)
        total+=1
        return
    raise RuntimeError('accepted mutation '+label)

def load_contexts(engine):
    """Reach actual steps by checking every predecessor on their DFS traversal.
    Retain at most one representative context per fault type."""
    out={}
    for case in engine.e.cases:
        a,j,start,events=case
        seed=engine.m.starts[a,j]
        need(seed==engine.e.group(start),'bad start in mutation reference')
        stack=[('',seed)]
        for e in events:
            path,W=stack.pop()
            children=engine.process(W,path,e)
            stack.extend(reversed(children))
            out.setdefault(e[3],(W,path,e))
            if len(e)==7:
                for ref in e[4]:
                    if len(ref)==5: out.setdefault('d'+str(ref[1]),(W,path,e))
            if ('overlap' in out and 'empty' in out) or 'target' in out:
                return out
    raise Invalid('no sample')

def exercise(n,m):
    raw=read('full-n'+str(n))
    E=Replay(raw,m)
    ev=E.e
    def entire(label,change,why):
        data=deepcopy(raw)
        change(data)
        reject(label,lambda:Replay(data,m).check(),why)
    entire('n mismatched',lambda t:t.__setitem__(1,7),'wrong header')
    entire('K lowered',lambda t:t.__setitem__(2,5),'wrong header')
    entire('positive mode in negative',lambda t:t.__setitem__(3,'path'),'wrong header')
    entire('omit last start',lambda t:t[7].pop(),'starting case')
    entire('repeat root case',lambda t:t[7].__setitem__(1,t[7][0]),'duplicate or invalid start')
    entire('change plug index',lambda t:t[7][0].__setitem__(1,1),'wrong six starting poses')
    entire('omit starting mate',lambda t:t[7][0][2].pop(),'wrong six starting poses')
    entire('truncate proof',lambda t:t[7][0][3].pop(),'open branch')
    entire('extra event',lambda t:t[7][0][3].append(t[7][0][3][-1]),'after closed tree')
    entire('alias pose',lambda t:t[4].append(t[4][0]),'duplicate pose ID')
    entire('Boolean ID',lambda t:t[5][0].__setitem__(0,True),'illegal scalar')
    entire('off lattice',lambda t:t[4][0].__setitem__(2,1),'off-lattice')
    entire('negative index',lambda t:t[5][0].__setitem__(0,-1),'invalid reference')
    entire('duplicate option member',lambda t:t[5][0].__setitem__(1,t[5][0][0]),'repeated pose')
    def omit_choice(t):
        # Avoid duplicating an existing menu, to exercise equality, not parsing.
        existing={frozenset(c) for c in t[6]}
        for ref in t[7][0][3][0][4]:
            c=t[6][ref[0]]
            if len(c)>1 and frozenset(c[:-1]) not in existing:
                c.pop()
                return
        raise Invalid('no omission example')
    entire('remove a legal owner',omit_choice,'incomplete or spurious menu')
    def clash(t):
        for i,j in combinations(range(80),2):
            if not m.body(ev.poses[i]).isdisjoint(m.body(ev.poses[j])):
                t[5][0]=[i,j]
                return
        raise Invalid('no clashing rods')
    entire('overlap inside option',clash,'internal overlap')
    def skip_subtree(t):
        c=next(c for c in t[7] if any(e[3]=='split' for e in c[3]))
        c[3][:]=[e for e in c[3] if not e[0].startswith('1')]
    entire('skip entire right subtree',skip_subtree,'open branch')
    ctx=load_contexts(E)
    def fault(label,kind,change,why):
        W,path,original=ctx[kind]
        e=deepcopy(original)
        change(e)
        need(e!=original,'unchanged test '+label)
        reject(label,lambda:E.process(W,path,e),why)
    def ref(e,arity,d=None):
        return next(z for z in e[4] if len(z)==arity and (d is None or z[1]==d))
    fault('omit row demand','unit',lambda e:e[4].remove(ref(e,3)),'missing residual menu')
    fault('omit face demand','unit',lambda e:e[4].remove(ref(e,5)),'missing residual menu')
    fault('change row distance','unit',lambda e:ref(e,3).__setitem__(1,5),'row at incorrect distance')
    for d in [3,4,5]:
        fault('change requester depth '+str(d),'d'+str(d),lambda e:ref(e,5,d).__setitem__(1,d+1),
              'face at incorrect distance')
    fault('wrong BFS depth','unit',lambda e:e.__setitem__(2,'6'+e[2][1:]),'wrong shortest distances')
    fault('bad mate source depth','mate',lambda e:e[4][0].__setitem__(0,6),'inexact required mates')
    fault('omit required mate','mate',lambda e:e[4].pop(),'inexact required mates')
    fault('reuse source as mate','mate',lambda e:e[4][0].__setitem__(2,e[4][0][1]),'inexact required mates')
    def outer(e):
        W=ctx['d5'][0]
        d=m.distances(W)
        g=next(p for p in W if d[p]==6)
        e[3:]=['mate',[[6,ev.poses.index(g),0]]]
    fault('demand exposed mate','d5',outer,'unnecessary mate')
    def outer_row(e):
        W=ctx['d5'][0]
        d=m.distances(W)
        p=next(p for p in W if d[p]<6 and d[m.mate(p)]==6)
        e[4][0]=[e[4][0][0],6,ev.poses.index(p)]
    fault('row with one outer member','d5',outer_row,'row at incorrect distance')
    fault('omit singleton force','unit',lambda e:e[6].pop(),'wrong forced set')
    fault('omit common force','common',lambda e:e[6].pop(),'wrong forced set')
    fault('reinsert an installed pose','common',
          lambda e:e[6].append(ev.poses.index(next(iter(ctx['common'][0])))),'wrong forced set')
    fault('delete same option against itself','common',
          lambda e:e[5].insert(0,[0,[ev.menus[e[4][0][0]][0]]]),'compatible support exists')
    def reused(e):
        # Distinct bundles with at least one shared rod, yet no distinct collisions.
        for ci,ref0 in enumerate(e[4]):
            for i in ev.menus[ref0[0]]:
                for other in e[4]:
                    for j in ev.menus[other[0]]:
                        a,b=ev.options[i],ev.options[j]
                        if i!=j and a&b and not m.clash(a,b):
                            e[5].insert(0,[ci,[j]])
                            return
        raise Invalid('missing reuse sample')
    fault('mistake a shared pose for conflict','common',reused,'compatible support exists')
    fault('repeat erasure','common',lambda e:e[5].insert(1,e[5][0]),'dead or foreign')
    fault('omit final erasure batch','common',lambda e:e[5].pop(),'support not at fixed point')
    fault('drop all support evidence','unsupported',lambda e:e[5].clear(),'requires exhausted menu')
    fault('misidentify unsupported clause','unsupported',lambda e:e.__setitem__(6,
          next(i for i,r in enumerate(e[4]) if set(ev.menus[r[0]])-{a for _,A in e[5] for a in A})),
          'requires exhausted menu')
    fault('incomplete split menu','split',lambda e:e[6][1].pop(),'split alternatives incomplete')
    fault('duplicate split option','split',lambda e:e[6][1].__setitem__(1,e[6][1][0]),'duplicate branch option')
    fault('omit child','split',lambda e:e[6][2].pop(),'missing or extra child')
    fault('repeat child','split',lambda e:e[6][2].__setitem__(1,0),'missing or extra child')
    fault('false open exit','split',lambda e:e.__setitem__(3,'open'),'stalled or open')
    fault('target as refutation','split',lambda e:e.__setitem__(3,'target'),'open or target')
    fault('claim a nonempty menu is empty','unit',lambda e:e.__setitem__(slice(3,None),['empty',e[4],[],0]),
          'requires a real empty')
    fault('hide a real empty menu','empty',lambda e:e[4].pop(e[6]),'missing residual menu')
    fault('overlap with itself','overlap',lambda e:e.__setitem__(5,e[4]),'no distinct installed collision')
    fault('wrong collision location','overlap',lambda e:e.__setitem__(6,e[6]+300),'no distinct installed collision')
    fault('ignore a forced overlap','overlap',lambda e:e.__setitem__(3,'open'),'unreported overlap')

    v=json.loads((ROOT/'controls'/'witnesses.json').read_text())['n'+str(n)]
    path=read('path-n'+str(n))
    target=frozenset(map(tuple,v['poses']))
    pos=Replay(path,m,5,target)
    W,word,last=load_contexts(pos)['target']
    need(W==target,'bad positive target')
    reject('path submitted as exclusion',lambda:Replay(path,m),'wrong header')
    reject('real completed patch labelled empty',
           lambda:pos.process(W,word,last[:3]+['empty',[],[],0]),'open or target')
    reject('real completed patch labelled unsupported',
           lambda:pos.process(W,word,last[:3]+['unsupported',[],[],0]),'open or target')
    negstep=Replay(path,m,5,target)
    negstep.witness=None # direct semantic test, bypass the header guard
    reject('actual no-demand state in negative mode',
           lambda:negstep.process(W,word,last),'open or target')
    e=path[-1][0][-1][-1]
    e[2]='0'*len(W)
    reject('invalid final witness distances',lambda:Replay(path,m,5,target).check(),'wrong shortest distances')

if __name__=='__main__':
    local=verify_all()
    for n in (4,5):
        print('Testing',n,flush=True)
        exercise(n,audited_mesh(n,local))
    print('REJECTED',total,'global corruptions')
