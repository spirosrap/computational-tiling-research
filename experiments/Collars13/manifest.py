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
assert set('README.md PROOF.md LOCAL.md replay.sh RealLengths/SHA256SUMS results/models.json results/table.tsv results/proofs.json results/partitions.tsv results/residual.txt results/identity.json results/geometry.tsv results/ties.json checks/sweep.cpp checks/equations.hpp checks/blocks.cpp checks/ports.py checks/circles.py checks/algebra.py checks/tiles.py checks/reduction.py checks/reverse.py checks/geometric.cpp checks/length.hpp checks/field.hpp checks/cone.hpp checks/motion.hpp checks/mesh.hpp checks/lines.py checks/controls.py checks/query.py'.split())<=items
print('PASS SHA-256',len(items))
