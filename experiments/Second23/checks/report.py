"""Build compact tables and link each reported improvement to exact poses."""
from indexed import *
import csv
def tables(target):
 chart=[['group','after_inward_and_periods','early_rejections','referrals','listed_hh2_or_higher','listed_1_2','listed_2_2','listed_hh3_or_higher','outside_empty_K2','outside_positive_K2','outside_K2_stars','outside_mixed_stars','outside_mixed_shapes','additional_Hh2','negative_controls']]
 extra=[['n','key','K2','first_id','one_outer_witness_sizes','all_midpoint_completions','min_shifted','max_shifted','min_point_only_shifted','common_shifted_maps','forced_point_sites_doubled']]
 for n in orders:
  z=read(OUT/f'{n}.details.json');s=z['stats']
  d=settings['base_lengths'][str(n)];m=s['referrals']
  c1=s.get('catalogue 1/2',0);c2=s.get('catalogue 2/2',0)
  hh=s['catalogue']-c1-c2
  assert hh>=0
  chart.append([n,d,d-m,m,s['catalogue'],c1,c2,hh,s['no K2'],s['outside keys'],s['states'],s.get('shifted first',0),s.get('with shifted first',0),len(z['positive']),s['controls']])
  assert len(z['positive'])==s.get('new shapes',0)
  for shape in z['positive']:
   for u in shape['answers']:
    o=u['options'];h=o['histogram']
    assert all(v>=1 and a>=b>=p>=0 for (a,b,p),v in h)
    assert sum(v for x,v in h)==o['total']
    assert min(x[1]for x,v in h)>=1
    assert list(map(len,u['witness']))==u['sizes']
    extra.append([shape['n'],shape['key'],shape['k2'],u['root'],','.join(map(str,u['sizes'])),o['total'],min(x[1]for x,v in h),max(x[1]for x,v in h),min(x[2]for x,v in h),len(o['required_maps']),json.dumps(o['fixed_points'],separators=(',',':'))])
 for label,X in [('table.tsv',chart),('additional.tsv',extra)]:
  with (target/label).open('w',newline='')as f:
   csv.writer(f,delimiter='\t',lineterminator='\n').writerows(X)
  print((target/label).read_text(),end='')
if __name__=='__main__':tables(Path(sys.argv[1]))

