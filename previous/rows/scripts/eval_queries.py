from collections import defaultdict,Counter
from pathlib import Path as P
import json,sys
from evaluate import write
rows=[];totals=[];raw=defaultdict(dict)
partial='partial'in sys.argv
for job in json.load(open('queries.json')):
 p=P(job['name']+'.ans')
 if partial and not p.exists():continue
 ans=[t.split()for t in p.read_text().splitlines() if t.strip()]
 assert len(ans)==24,job['name']
 for task,a in zip(job['tasks'],ans):
  key=task['q'];mode=key[0];ref=task['answer'].split()
  assert a[0]==key and len(a)==len(ref)+1,(a,key,job['name'])
  correct=int(a[1:]==ref)
  raw[(job['page'],key)][job['style']]=correct
  rows.append(dict(name=job['name'],page=job['page'],reader=job['reader'],style=job['style'],mode=mode,q=key,n=task['n'],input=task['input'],ref=' '.join(ref),read=' '.join(a[1:]),ok=correct,located=int(a[1]==task['n'])if mode in 'BC'else '',correct_fields=sum(s==t for s,t in zip(a[1:],ref))))
for s in sorted({d['style']for d in rows}):
 for mode in ['A','B','C','D','all']:
  r=[d for d in rows if d['style']==s and mode in [d['mode'],'all']]
  if not r:continue
  z=dict(style=s,mode=mode,n=len(r),correct=sum(a['ok']for a in r),pct=round(100*sum(a['ok']for a in r)/len(r),2),located=sum(a['located']for a in r if a['located']!='')if mode in 'BC'else '',by_reader=' '.join(str(sum(a['ok']for a in r if a['reader']==i)) for i in range(1,4)),by_page=' '.join(str(sum(a['ok']for a in r if a['page']==i)) for i in range(1,7)))
  totals.append(z);print(*z.values())
if not partial:
 write('q_results.csv',totals);write('q_records.csv',rows)
 winner=next(s for s in set(d['style']for d in rows) if s.startswith('slot'))
 pairtab=[]
 for mode in ['A','B','C','D','all']:
  h=Counter((d['ref6'],d[winner])for (_,key),d in raw.items()if mode in (key[0],'all'))
  pairtab.append(dict(mode=mode,a='ref6',b=winner,both=h[1,1],a_only=h[1,0],b_only=h[0,1],neither=h[0,0]))
 write('q_paired.csv',pairtab)
