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
assert set('README.md PROOF.md HALFGRID.md GUIDE.md replay.sh checks/direct.cpp checks/grow.cpp checks/match.cpp checks/grid.cpp checks/confirm.cpp checks/cases.py checks/streams.py checks/halves.cpp checks/branch.py results/table.tsv results/21.cases.gz results/22.cases.gz results/23.cases.gz'.split())<=items
print('PASS SHA-256',len(items))
