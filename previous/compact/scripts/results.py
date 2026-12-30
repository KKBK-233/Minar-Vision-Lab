from pathlib import Path as P
import sys,json,csv
from collections import Counter,defaultdict
from math import ceil
from schema import *
from statistics import mean

def save(name,data):
 if not data:return
 with open(name,'w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def load(name):return P(name).read_text()
index=json.loads(load('index.json'))
# Read the archived token counts and dimensions. No tokenizer is needed to score.
serial=[];neighbors=[]
with open('cost.csv',newline='') as f:
 cost=list(csv.DictReader(f))
for entry in cost:
 for key in ('trial','cols','rows','text','short_text','guide','img_with_guide'):
  entry[key]=int(entry[key])
assert len(cost)==len(index)
for d,entry in zip(index,cost):
 r=d['trial'];p=d['page'];nm=d['name'];case=d['case']
 assert (entry['name'],entry['case'],entry['trial'])==(nm,case,r)
 if r>=3:
  raw=load(f'raw{r}{p}.txt')
  base=[extract(s) for s in raw.splitlines()]
  assert '\n'.join(map(restore,base))==raw
 else:
  raw=load(d['src']).split('\n',1)[1]
  base=raw.splitlines()
 assert len(raw)==int(entry['body_chars'])
 if not P(nm+'.txt').exists():
  if 'partial' in sys.argv:continue
  raise FileNotFoundError(nm)
 results=[line.split() for line in load(nm+'.txt').splitlines() if line.strip()]
 assert [int(x[0]) for x in results]==d['rows'],nm
 for idx,read in zip(d['rows'],results):
  ref=base[idx-1].split()
  if r<3:
   assert len(read)==7 and all(len(x)==8 for x in read[1:]),(nm,read)
   a=''.join(read[1:])
   pos=max((sum(u==v for u,v in zip(a,''.join(s.split()[1:]))),k+1) for k,s in enumerate(base))
   neighbors.append(dict(name=nm,case=case,page=p,reader=d['reader'],row=idx,best_row=pos[1],best_correct=pos[0],is_adjacent=int(abs(idx-pos[1])==1),given_correct=sum(u==v for u,v in zip(a,''.join(ref[1:])))))
  else:
   assert len(read)==8,(nm,read)
   vals=[int(x==y) for x,y in zip(read,ref)]
   near=[base[idx-2].split(),base[idx].split()]
   neighbor=max(sum(x==y for x,y in zip(v[1:],read[1:]))for v in near)
   serial.append(dict(name=nm,trial=r,case=case,reader=d['reader'],page=p,row=idx,ref=' '.join(ref),read=' '.join(read),**dict(zip(fields,vals)),all_ok=min(vals),noid_ok=min(vals[:4]+vals[5:]),adjacent_match=int(neighbor>=5 and neighbor>sum(vals[1:])),id_pos=sum(a==b for a,b in zip(read[4],ref[4]))))
save('adjacency.csv',neighbors);save('logs.csv',serial)
stats=[]
for c in dict.fromkeys(d['case'] for d in cost):
 result=[d for d in serial if d['case']==c]
 costs=[d for d in cost if d['case']==c]
 q=costs[0]
 avg=mean(a['text']for a in costs)
 sd=dict(case=c,dim=f"{q['cols']}x{q['rows']}",avg_tokens=round(avg,2),packed_tokens=round(mean(a['short_text'] for a in costs),2),estimate=q['img_with_guide'],savings=round(100*(1-q['img_with_guide']/avg),2))
 if q['trial']<3:
  print(c,sd['estimate'],sd['savings'],'neighbor rows',sum(a['is_adjacent'] for a in neighbors if a['case']==c))
  continue
 if not result:continue
 sd['total']=len(result)
 for k in fields[1:]+['all_ok','noid_ok','adjacent_match','id_pos']:sd[k]=sum(a[k]for a in result)
 sd['by_page']=' '.join(str(sum(a['all_ok'] for a in result if a['page']==i))for i in range(1,4))
 sd['by_reader']=' '.join(str(sum(a['all_ok'] for a in result if a['reader']==i))for i in range(1,4))
 stats.append(sd);print(*sd.values())
save('log_summary.csv',stats)
