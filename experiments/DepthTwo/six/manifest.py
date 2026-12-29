"""Reject alteration of any listed input, script or proof."""
from pathlib import Path
import hashlib,sys
if not __debug__:raise RuntimeError('Unoptimized Python required')
if sys.version_info<(3,10):raise RuntimeError('Use Python 3.10+')
base=Path(__file__).resolve().parent
items=set()
for s in (base/'SHA256SUMS').read_text().splitlines():
 h,n=s.split('  ',1)
 p=base/n
 assert n not in items and p.is_file()and not p.is_symlink()and p.resolve().is_relative_to(base)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('Wrong digest '+n)
 items.add(n)
assert set('README.md PROOF.md replay.sh checks/doors.py checks/controls.py checks/halves.cpp checks/six.py checks/edges.py results/minimal.json results/doors.json HALFGRID.md REAL.md'.split())<=items
print('PASS SHA-256',len(items))
