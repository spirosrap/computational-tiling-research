"""Audit the disjoint threshold counts from the extracted replay kits.
Rebuild each public shape key and join it to the actual evidence by geometry.
This check does not replace the geometric proofs in the individual replays.
"""
import csv, gzip, hashlib, json, sys
from collections import Counter
from pathlib import Path
if not __debug__:
    raise RuntimeError('Assertions must be enabled')
B = Path(__file__).resolve().parent/'experiments'
V = [(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]


def word(faces):
    """Read the CCW unit boundary by cancelling opposite edges."""
    boundary = set()
    assert len(set(map(tuple,faces))) == len(faces)
    for x,y,t in faces:
        assert t in (0,1)
        a,b = (x+1,y),(x,y+1)
        z = [(x,y),a,b] if not t else [(x+1,y+1),b,a]
        for i,j in zip(z,z[1:]+z[:1]):
            if (j,i) in boundary:
                boundary.remove((j,i))
            else:
                assert (i,j) not in boundary
                boundary.add((i,j))
    nxt = dict(boundary)
    assert len(nxt) == len(boundary)
    p = start = min(nxt)
    angles = []
    while p in nxt:
        q = nxt.pop(p)
        angles.append(V.index((q[0]-p[0],q[1]-p[1])))
        p = q
    assert p == start and not nxt
    digits = ''.join(str((a-angles[i-1]+2)%6) for i,a in enumerate(angles))
    assert max(digits) in '34' and sum(int(d)-2 for d in digits)==6
    return 'P_'+min(w[k:]+w[:k] for w in (digits,digits[::-1])
                    for k,d in enumerate(w) if d==max(digits))


def decode(s,n):
    data = list(map(int,s.split()))
    assert len(data)==2*n
    faces=[]
    for a,b in zip(data[::2],data[1::2],strict=True):
        assert a%3==b%3
        faces.append((a//3,b//3,a%3))
    return word(faces)


def load(name):
    return json.loads((B/name).read_text())


def table(name):
    with (B/name/'results/table.tsv').open() as stream:
        return list(csv.DictReader(stream,delimiter='\t'))


def groups(top):
    out={}
    for row in table('Order20')[:-1]:
        n=int(row['n'])
        out[n]=tuple(int(row[k]) for k in
            ('free','holes','simple','periodic','nontiler_disks','Hc3+','Hh3+','Hc4+','Hh4+'))
    for t in (23,24):
        if t>top:continue
        for row in table(f'Reach{t}'):
            n=int(row['n'])
            assert n not in out
            v=[int(row[k]) for k in
               ('free','perforated','simple','periodic','nontilers','strict3','outer3_only')]
            v[-1]+=v[-2]
            out[n]=(*v,0,0)
    assert sorted(out)==list(range(1,top+1))
    return out


def audit(top):
    sizes=groups(top)
    counted=load('DepthTwo/results/counts.json')
    raw={}
    lines={}
    printed={}
    for n in range(1,top+1):
        if n not in (7,*range(9,25)): continue
        name=f'{n:02d}iamond_{0 if n<=12 else 2}up.txt'
        source=(B/'DepthTwo/source'/name).read_bytes()
        assert source==(B/f'Second{23 if n<24 else 24}/source'/name).read_bytes()
        if n>=21:
            assert source==(B/f'Reach{23 if n<24 else 24}/source'/name).read_bytes()
        else:
            assert hashlib.sha256(source).hexdigest()==load('Order20/results/catalog.json')['files'][name][1]
        rows=source.decode().splitlines()
        assert len(rows)==2*counted[str(n)][0]
        for j in range(0,len(rows),2):
            hc,eq,c,hh,eq2,h=rows[j+1].split()
            assert (hc,eq,hh,eq2)==('Hc','=','Hh','=')
            if int(h)<2: continue
            k=decode(rows[j],n)
            tag=f'{n}-{j+1}'
            assert k not in printed and tag not in raw
            raw[tag]=rows[j]
            lines[k]=tag
            printed[k]=(int(c),int(h))
    good=printed.copy()
    high=load('Order20/results/catalog.json')['records']
    for k,(tag,c,h,row) in high.items():
        assert (lines[k],printed[k],raw[tag].strip())==(tag,(c,h),row.strip())
    high=set(high)
    for n in range(21,top+1):
        book=load(f'Reach{23 if n<24 else 24}/results/{n}.ledger.json')
        for k,tag,_,_,pair,*rest in book['ledger']:
            if pair:
                assert tag==lines[k] and printed[k]==tuple(pair) and k not in high
                high.add(k)
    assert high=={k for k,(c,h) in printed.items() if h>=3}

    gains=set()
    for tag in load('GapCases/results/doors.json'):
        if int(tag.split('-')[0])>top:continue
        info=load('GapCases/results/'+tag+'.json')
        k=word(info['P'])
        assert k==info['word'] and tag==lines[k] and raw[tag]==info['source'][0]
        assert printed[k]==(1,2) and k not in gains
        good[k]=(2,2)
        gains.add(k)
    resolved=set()
    with gzip.open(B/'DepthTwo/results/resolved.gz','rt') as stream:
        for d in json.load(stream):
            if int(d['tag'].split('-')[0])>top:continue
            k='P_'+d['row'].split()[1]
            assert k not in resolved and lines[k]==d['tag'] and d['raw']==raw[d['tag']]
            resolved.add(k)
    assert not gains&resolved and gains|resolved=={k for k,v in printed.items() if v==(1,2)}
    listed22=set()
    additional={}
    for topkit in (23,24):
        if topkit>top:continue
        kit=f'Second{topkit}'
        for row in table(kit):
            g=int(row['group'])
            pub=load(f'{kit}/results/{g}.published.json')
            assert not set(pub)&listed22 and len(pub)==int(row['listed_2_2'])
            listed22.update(pub)
            report=load(f'{kit}/results/{g}.details.json')
            assert len(report['positive'])==int(row['additional_Hh2'])
            assert sum(max(20,int(tag.split('-')[0]))==g for tag in lines.values())==int(row['listed_hh2_or_higher'])
            for d in report['positive']:
                k=word(d['faces'])
                assert k==d['key'] and k not in good and d['answers']
                assert d['n']==len(d['faces']) and g==max(20,d['n'])
                good[k]=(1,2)
                additional[k]=d['n']
    assert listed22=={k for k,v in printed.items() if v==(2,2)}
    orders={k:int(tag.split('-')[0]) for k,tag in lines.items()}
    orders.update(additional)
    assert set(orders)==set(good)
    pairs=((1,2),(2,2),(2,3),(3,3),(3,4),(4,4))
    assert set(good.values())==set(pairs)
    rows=[]
    for n,info in sorted(sizes.items()):
        free,holes,simple,per,neg,c3,h3,c4,h4=info
        assert free==holes+simple and per+neg==simple
        counts=Counter(v for k,v in good.items() if orders[k]==n)
        for bound,side,expected in [(3,0,c3),(3,1,h3),(4,0,c4),(4,1,h4)]:
            assert sum(a for v,a in counts.items() if v[side]>=bound)==expected
        listed=sum(i==n for k,i in orders.items() if k in lines)
        extra=sum(i==n for i in additional.values())
        moved=sum(orders[k]==n for k in gains)
        assert listed+extra==sum(counts.values())<=neg
        if str(n) in counted:
            assert counted[str(n)][1:]==[counts[1,2]-extra+moved,moved]
        rows.append([free,holes,simple,per,neg,neg-listed-extra,listed,extra,moved,
                     *(counts[v] for v in pairs),c3,h3,c4,h4])
    print('order','free','perforated','simple','periodic_strict6','simple_nontilers',
          'Hh_lt2','listed_Hh_ge2','additional_Hh2','strict_gains',
          *(f'{c}_{h}' for c,h in pairs),'Hc_ge3','Hh_ge3','Hc_ge4','Hh_ge4',sep='\t')
    for n,items in enumerate(rows,1):print(n,*items,sep='\t')
    print('all',*map(sum,zip(*rows,strict=True)),sep='\t')


def corruptions():
    """Change only in-memory copies of the inputs."""
    import io, contextlib
    from unittest.mock import patch
    original=load
    def trial(name,change):
        def inject(filename):
            data=original(filename)
            if name==filename:
                change(data)
            return data
        try:
            with patch.dict(globals(),{'load':inject}),contextlib.redirect_stdout(io.StringIO()):
                audit(24)
        except (AssertionError,KeyError):
            print('PASS rejected altered input',name)
            return
        raise ValueError('Undetected alteration in '+name)
    with contextlib.redirect_stdout(io.StringIO()):
        audit(24)
    trial('Reach24/results/24.ledger.json',lambda d:d['ledger'][0].__setitem__(1,'24-19'))
    trial('GapCases/results/24-129.json',lambda d:d['P'].pop())
    trial('Second23/results/21.details.json',lambda d:d['positive'].clear())
    trial('Second24/results/24.published.json',lambda d:d.popitem())
    trial('Order20/results/catalog.json',lambda d:d['records'].popitem())
    print('PASS joined data and five corruption controls')


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--through-23'],['--controls'])
    if sys.argv[1:]==['--controls']:
        corruptions()
    else:
        audit(23 if sys.argv[1:] else 24)
