"""Portable, read-only-by-default full replay of the curated packet.
Mutators create temporary copies; run in an extracted directory.
"""
from pathlib import Path
from hashlib import sha256
import sys,subprocess
BASE=Path(__file__).resolve().parent
def need(ok,reason):
    if not ok:raise RuntimeError(reason)
def integrity():
    p=BASE/'SHA256SUMS';seen=set()
    for line in p.read_text(encoding='ascii').splitlines():
        digest,name=line.split('  ',1)
        f=Path(name)
        need(not f.is_absolute() and '..' not in f.parts and name not in seen,'manifest path')
        seen.add(name)
        need(sha256((BASE/f).read_bytes()).hexdigest()==digest,'changed input '+name)
    print('Verified manifest',len(seen),'files',flush=True)
def run(folder,script,args=(),status=0,markers=(),golden=None):
    cwd=BASE/folder
    cmd=[sys.executable,'-I','-B',script,*args]
    result=subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=600)
    if result.returncode!=status:
        sys.stdout.buffer.write(result.stdout);sys.stdout.flush()
        raise RuntimeError('failed '+folder+'/'+script+' status '+str(result.returncode))
    if golden:
        need(result.stdout==(cwd/golden).read_bytes(),'reference log mismatch '+folder+'/'+script)
    out=result.stdout.decode('utf-8')
    for marker in markers:need(marker in out,'missing verdict '+marker)
    print('PASS',folder+'/'+script,*args,'status',status,flush=True)
    for l in out.splitlines():
        if l.startswith(('registration ','witness ','trace replay ','rows ','ACCEPT ','OPEN verified patch','PASS ','REJECTED 108','Both finite','Verified four','verified four')):
            print('  '+l,flush=True)
def main():
    need(sys.argv[1:] in ([],['--core']),'usage: replay.py [--core]')
    core=bool(sys.argv[1:])
    integrity()
    run('.','verify_geometry.py',markers=('registration 4','registration 5','clean/dirty covers 2495 0','clean/dirty covers 4164 0','PASS half-grid rhombus'))
    run('n3','audit.py',markers=('trace replay nodes/dead/option tests/peak/root subtrees (710, 103, 15926, 91','PASS independent geometry'))
    run('n4','validators/all88_replay.py',markers=('rows 7916 exact menus tested against 696608','Verified no registered six'))
    run('n5','check.py',('proof56.txt','5','6'),markers=('ACCEPT grid refutation n 5 K 6 nodes 372337 branches 372336 leaves 79418',))
    for path,n,k,count in [('open55.txt','5','5',222),('open66.txt','6','6',203),('atlas66.txt','6','6',171)]:
        run('n5','check.py',(path,n,k),status=2,markers=(f'OPEN verified patch {count} poses',))
    run('paired','verify.py',golden='logs/full.txt',markers=('Both finite traces closed at K=6.',))
    run('paired','controls/verify.py',golden='controls/replay.log',markers=('verified four controls and ten corruptions',))
    run('paired','verify.py',('--paths',),golden='logs/paths.txt',markers=('Verified four positive paths.',))
    if not core:
        run('n5','tests/mutate.py',markers=('PASS 19 cases',))
        run('paired','local/mutations.py',golden='local/mutations.log')
        run('paired','mutations.py',golden='logs/mutations.txt',markers=('REJECTED 108 global corruptions',))
    integrity()
    print('ALL FINITE CHECKS PASSED ('+('core' if core else 'full')+'); mathematical interface remains conditional.',flush=True)
if __name__=='__main__':main()
