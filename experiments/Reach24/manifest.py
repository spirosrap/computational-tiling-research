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
assert set('checks/parts.py checks/cases.py checks/sanity.py checks/confirm.cpp checks/grow.cpp checks/match.cpp checks/grid.cpp checks/direct.cpp results/orders results/24.ledger.json results/24.cases.gz results/parts/segments.json results/streams24.sha results/table.tsv results/24.sha results/24.per results/24.ext GUIDE.md HALFGRID.md PROOF.md README.md replay.sh'.split())<=items
print('PASS SHA-256',len(items))
