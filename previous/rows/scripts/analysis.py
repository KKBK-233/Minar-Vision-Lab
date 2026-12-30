from evaluate import parse,summary,paired,write
from pathlib import Path as P
from collections import Counter,defaultdict
import json,sys
partial='partial' in sys.argv
positions=[]
log=[];counts=[]
for phase in ['plan','confirm','position','bonus','validation']:
 rows=parse(phase,partial)
 for r in rows:
  if r['domain']=='R':continue
  origin={'flip':50,'move':10}.get(r['style'],0)
  k=(r['line']-origin-1)%100
  col='left'if k<50 else 'right'
  pos=k%50+1
  matches=r['pattern']
  if r['shift'] or r['target_score']<3:positions.append([r['name'],r['line'],r['closest'],r['target_score'],r['closest_score']])
  log.append(dict(phase=phase,style=r['style'],name=r['name'],n=r['line'],column=col,physical_row=pos,exact=r['all_ok'],target=r['target_score'],other=r['other_ok'],id_exact=r['exact_strings'],shift=r['shift'],to=r['shift_to'],closest=r['closest'],closest_score=r['closest_score']))
 for d in summary(rows,['domain','style']):
  rr=[r for r in rows if r['domain']==d['domain']and r['style']==d['style']]
  if not rr:continue
  for parity in [0,1]:
   group=[r for r in rr if r['line']%2==parity]
   counts.append(dict(phase=phase,domain=d['domain'],style=d['style'],parity=['even','odd'][parity],n=len(group),shift=sum(x['shift']for x in group),good_rows=sum(x['all_ok']for x in group),good_fields=sum(x['exact_strings']for x in group),n_fields=sum(x['n_strings']for x in group)))
if not partial:
 write('positions.csv',log);write('parity.csv',counts)
print(positions)
