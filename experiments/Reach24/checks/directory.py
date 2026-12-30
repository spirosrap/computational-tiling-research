"""Readable exceptional-case index. Every field follows from the verified ledger."""
from pathlib import Path
import sys,json,csv
r=Path(__file__).resolve().parent.parent/'results'
def export(p):
 z=json.loads((r/'24.ledger.json').read_text())
 assert z['order']==24 and z['total']==len(z['ledger'])
 with p.open('w',newline='')as g:
  out=csv.writer(g,delimiter='\t',lineterminator='\n')
  out.writerow(['record_1based','key','source_line_label','K2','mixed_K2','K3','K4','answer_at_three','witness_sizes','unit_map_to_source','verification'])
  for i,(k,tag,L,m,ans,sizes,M,cuts)in enumerate(z['ledger'],1):
   assert L and L[-1]==0 and 1<=len(L)<=3 and (L[0] or len(L)==1) and L[0]>=m
   assert ans in (None,[2,3],[3,3])
   assert bool(sizes)==bool(ans)
   f=lambda a:','.join(map(str,a))if a else '-'
   out.writerow([i,k,tag or '-',L[0],m,L[1]if len(L)>=2 else '-',L[2] if len(L)>2 else '-',f(ans)if ans else 'below 3',f(sizes),f(M),f(sorted(cuts))if cuts else f'K{len(L)+1} empty'])
if __name__=='__main__':export(Path(sys.argv[1])/'cases.tsv')
