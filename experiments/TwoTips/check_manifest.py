"""Verify every named SHA-256 digest. Reject malformed paths and duplicate names."""
from pathlib import Path
import hashlib
if not __debug__:raise RuntimeError("Assertions must be active")
def main():
 names=set()
 for entry in Path('SHA256SUMS').read_text().splitlines():
  expected,name=entry.split('  ',1)
  f=Path(name)
  if f.is_absolute() or '..'in f.parts or f.is_symlink() or name in names or not f.is_file():raise ValueError(name)
  names.add(name)
  digest=hashlib.sha256()
  with f.open('rb') as src:
   for b in iter(lambda:src.read(1<<20),b''):digest.update(b)
  if digest.hexdigest()!=expected:raise ValueError('Digest mismatch at '+name)
 assert {"replay.sh","checks/verify.py","checks/snap.py","results/fourth.json","results/third.jsonl.gz","HALFGRID.md","ENUMERATION.md","README.md"}<=names
 print('PASS',len(names),'SHA-256 records')
if __name__=='__main__':main()
