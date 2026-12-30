import json,csv,random,math,collections,re
from pathlib import Path as P
from statistics import mean
from collections import Counter,defaultdict
def load(name): return json.loads(P(name+'.json').read_text())
def getcsv(name):
 with open(name+'.csv')as f:return list(csv.DictReader(f))
def dump(name,L):
 with open(name+'.csv','w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(L[0]));w.writeheader();w.writerows(L)
def collect(f,letters,ns,gw):
 out={}
 for line in P(f).read_text().splitlines():
  if not line.strip():continue
  name,*a=line.split()
  assert name not in out and len(a)==ns and all(re.fullmatch(f'[{letters}]{{{gw}}}',s) for s in a),(f,name,a)
  out[name]=a
 return out
def classify(t,p):
 delta='ABCD'.index(t)^'ABCD'.index(p)
 return dict(truth=t,answer=p,ok=int(not delta),group_ok=int(delta<2),sub_ok=int(delta%2==0))
def agg(s,by,fields=['ok']):
 by=by.split();g=defaultdict(list)
 for x in s:g[tuple(x[k]for k in by)].append(x)
 out=[]
 for k,v in sorted(g.items()):
  r=dict(zip(by,k));r['n']=len(v)
  for f in fields:
   vals=[int(u[f])for u in v]
   r[f]=sum(vals);r[f+'_pct']=round(100*mean(vals),3)
  out.append(r)
 return out
