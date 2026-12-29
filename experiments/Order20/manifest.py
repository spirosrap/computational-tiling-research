"""Verify a manifest against a specified folder. No external files."""
from pathlib import Path
import hashlib,sys
if not __debug__:raise RuntimeError('Enable assertions')
def verify(src,loc):
 seen=set()
 for line in src.read_text().splitlines():
  expected,name=line.split('  ',1)
  assert len(expected)==64 and name not in seen and name and '..'not in Path(name).parts and not Path(name).is_absolute()
  seen.add(name)
  p=loc/name
  assert not p.is_symlink() and p.resolve().is_relative_to(loc.resolve()) and p.is_file()
  h=hashlib.sha256()
  with p.open('rb')as f:
   while chunk:=f.read(1024*1024):h.update(chunk)
  if h.hexdigest()!=expected:raise ValueError('Digest mismatch for '+name)
 if src.name=='SHA256SUMS':
  assert {'README.md','PROOF.md','HALFGRID.md','ENUMERATION.md','checks/verify.py','checks/special.py','results/periods.jsonl.gz','results/fourth.json','replay.sh'}<=seen
 assert seen
 print('PASS',src.name,len(seen),'SHA-256 records')
if __name__=='__main__':
 assert len(sys.argv)==3
 verify(*map(Path,sys.argv[1:]))

