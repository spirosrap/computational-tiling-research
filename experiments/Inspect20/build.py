"""Rebuild the self-contained HTML without reading the archive or the network."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError("Enable checks")
root=Path(__file__).resolve().parent
s=(root/'page.in').read_text()
for k,file in zip(['DATA','EXACT','VIEW','APP'],['evidence.json','exact.js','view.js','app.js']):
 t=(root/file).read_text()
 assert '</script' not in t.lower() and s.count('@@'+k+'@@')==1
 s=s.replace('@@'+k+'@@',t.rstrip())
assert '@@' not in s
if len(sys.argv)==1:(root/'inspect.html').write_text(s)
else:assert sys.argv==[sys.argv[0],'--check']and (root/'inspect.html').read_text()==s
print('PASS standalone inspector',len(s.encode()),'bytes')
