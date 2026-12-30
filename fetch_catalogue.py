"""Restore intentionally unbundled public catalogue inputs after verifying pinned digests.
No network on --local DIR; no overwrite of a mismatched existing file.
"""
from pathlib import Path
from urllib.request import urlopen
import argparse, hashlib
ROOT=Path(__file__).resolve().parent
UPSTREAM='https://cs.uwaterloo.ca/~csk/heesch/iamond/'
p=argparse.ArgumentParser();p.add_argument('--local',type=Path);a=p.parse_args()
cache={}
for packet in ['DepthTwo','GapCases','Reach23','Reach24','Second23','Second24']:
    for m in sorted((ROOT/'experiments'/packet).rglob('SHA256SUMS')):
        for line in m.read_text().splitlines():
            h,n=line.split(None,1);n=n.lstrip('*').strip()
            path=Path(n)
            if path.parent!=Path('source') or not path.name.endswith('.txt'):continue
            dest=m.parent/path
            if dest.exists():
                assert hashlib.sha256(dest.read_bytes()).hexdigest()==h, f'existing file differs: {dest}'
                continue
            if path.name not in cache:
                if a.local:
                    cache[path.name]=(a.local/path.name).read_bytes()
                else:
                    with urlopen(UPSTREAM+path.name,timeout=30) as r:
                        cache[path.name]=r.read()
            data=cache[path.name]
            assert hashlib.sha256(data).hexdigest()==h, f'source digest mismatch: {path.name}'
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(data)
            print('verified',dest.relative_to(ROOT))
