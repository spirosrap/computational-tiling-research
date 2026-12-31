"""Black-box adversarial tests. Never import checker, generator, or package modules."""
from pathlib import Path
import hashlib
import re
import subprocess
import sys
import tempfile

tests = Path(__file__).resolve().parent
root = tests.parent
checker = root/'check.py'

def need(test, why):
    if not test:
        raise ValueError(why)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def line(parts):
    return b' '.join(parts)+b'\n'

def arity(node):
    return int(node.split(maxsplit=6)[5])

def end_of_subtree(rows, start):
    pending = 1
    while pending:
        pending += arity(rows[start])-1
        start += 1
    return start

def check_structure(data):
    """Independent grammar/arity sanity check for the topology-preserving mutations."""
    hdr,*rows,end = data.splitlines()
    need(hdr==b'ROD1 5 6' and end==b'END %d'%len(rows),'framing')
    pending = 1
    for i,row in enumerate(rows):
        a = row.split()
        size = int(a[5])
        need(pending>0 and a[:2]==[b'N',str(i).encode()] and size>=0 and len(a)==6+6*size,'shape')
        pending += size-1
    need(pending==0,'unfinished tree')

def splice(rows, i, copy):
    """Remove the last child and entire subtree, or duplicate it. Repair all lengths."""
    a = rows[i].split()
    n = int(a[5])
    need(n>=2,'branch')
    start=i+1
    for _ in range(n-1):
        start=end_of_subtree(rows,start)
    end=end_of_subtree(rows,start)
    a[5]=str(n+(1 if copy else -1)).encode()
    a=a+a[-6:] if copy else a[:-6]
    tail=rows[start:end]*2+rows[end:] if copy else rows[end:]
    out=[b'ROD1 5 6\n',*rows[:i],line(a),*rows[i+1:start]]
    for k,r in enumerate(tail,start):
        out.append(b'N %d '%k+r.split(b' ',2)[2])
    out.append(b'END %d\n'%(len(out)-1))
    data=b''.join(out)
    check_structure(data)
    return data

def exercise(work):
    proof=(root/'proof56.txt').read_bytes()
    check_structure(proof)
    hdr,*rows,end = proof.splitlines(keepends=True)
    need(end==b'END 372337\n','wrong source')
    print('checker',sha(checker.read_bytes()),'proof',sha(proof))
    print('optimized interpreter',sys.executable,sys.version.split()[0])
    expected={
        'invalid decimal':'malformed node',
        'extra field':'anchor or arity',
        'serial repeats':'wrong serial or short node',
        'bad center':'anchor or arity',
        'distant non-halo face':'face outside halo',
        'already occupied halo face':'already covered',
        'impostor identity owner':'incomplete or spurious branches',
        'duplicate replaces sibling':'duplicate branch',
        'duplicate subtree with repaired lengths':'duplicate branch',
        'missing subtree with repaired lengths':'incomplete or spurious branches',
        'incomplete child stream':'truncated or overlong record',
        'false closed root':'incomplete or spurious branches',
        'false open root':'missing layer',
        'wrong depth':'wrong header',
        'premature opening one tile short':'unfilled halo',
        'depth-five opening passed off as six':'missing layer',
        'trailing node after open footer':'footer or trailing data',
        'late missing subtree with repaired lengths':'incomplete or spurious branches'
    }
    count=0
    def test(label, data, node, extra=(), expect=1):
        nonlocal count
        case=work/'case.txt'
        case.write_bytes(data)
        cmd=[sys.executable,'-IBO',str(checker),str(case),*extra]
        p=subprocess.run(cmd,cwd=work,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                         encoding='utf-8',timeout=180)
        msg=p.stdout.strip()
        print(label,'sha256',sha(data),'exit',p.returncode,'output',msg[-220:],flush=True)
        need(p.returncode==expect and 'Traceback' not in msg,label+' status')
        if expect==1:
            reject=re.search(r'(?m)^REJECT node (-?\d+): (.+)$',msg)
            need(reject and reject.group(2)==expected[label] and (node is None or int(reject.group(1))==node),label+' wrong diagnostic')
        else:
            need(expect==2 and re.search(r'(?m)^OPEN\b',msg),label+' open marker')
        count+=1

    prefix = hdr+rows[0]
    a=rows[1].split()
    need(arity(rows[1])==2,'expected early binary branch')
    tail=proof[len(prefix)+len(rows[1]):]
    def replace(b):
        return prefix+line(b)+tail
    test('invalid decimal',replace([*a[:3],b'0.0',*a[4:]]),1)
    test('extra field',replace(a+[b'0']),1)
    test('serial repeats',replace([a[0],b'0',*a[2:]]),1)
    test('bad center',replace([*a[:2],b'99',*a[3:]]),1)
    test('distant non-halo face',replace([*a[:3],b'601',b'601',*a[5:]]),1)
    test('already occupied halo face',replace([*a[:3],*rows[0].split()[3:5],*a[5:]]),1)
    test('impostor identity owner',replace([*a[:6],*b'1 0 0 1 0 0'.split(),*a[12:]]),1)
    test('duplicate replaces sibling',replace(a[:12]+a[6:12]),1)
    test('duplicate subtree with repaired lengths',splice(rows,1,True),1)
    test('missing subtree with repaired lengths',splice(rows,1,False),1)
    test('incomplete child stream',prefix+rows[1]+rows[2],3)
    test('false closed root',hdr+line(rows[0].split()[:5]+[b'0'])+b'END 1\n',0)
    test('false open root',hdr+b'OPEN 0\nEND 1\n',0)
    short=(root/'open55.txt').read_bytes()
    test('wrong depth',short,None)
    test('depth-five opening passed off as six',hdr+short.split(b'\n',1)[1],5720)
    cut=b'\nN 5719 '
    need(short.count(cut)==1 and short.endswith(b'\nOPEN 5720\nEND 5721\n'),'wrong open trace')
    test('premature opening one tile short',short.split(cut)[0]+b'\nOPEN 5719\nEND 5720\n',5719,('5','5'))
    test('genuine open n5 depth five',short,None,('5','5'),2)
    test('trailing node after open footer',short+b'N 5721 0 -29 55 0\n',None,('5','5'))
    i=max(k for k,row in enumerate(rows) if arity(row)>1)
    need(i>=len(rows)-10000,'branch too early')
    test('late missing subtree with repaired lengths',splice(rows,i,False),i)
    print('PASS',count,'cases, last semantic mutation at node',i)

if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=tests) as d:
        exercise(Path(d))
