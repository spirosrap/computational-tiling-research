from pathlib import Path
from hashlib import sha256
if not __debug__:raise RuntimeError("Enable assertions")
root=Path(__file__).resolve().parent
seen=set()
for line in (root/'SHA256SUMS').read_text().splitlines():
 digest,name=line.split('  ',1)
 path=root/name
 assert name==path.name and name not in seen and not path.is_symlink()
 assert sha256(path.read_bytes()).hexdigest()==digest,name
 seen.add(name)
assert seen==set('README.md manifest.py inspect.html build.py app.js view.js exact.js page.in evidence.json test.cjs'.split())
print("PASS",len(seen),"SHA-256 records")
