import csv,collections,itertools
from pathlib import Path
def load(n):
 with open(n,newline='') as f:return list(csv.DictReader(f))
def write(n,data):
 with open(n,'w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
reports=[]
def compare(ds,features,metric,caseA,caseB):
 def get(case):return {tuple(d[k]for k in features):int(d[metric]) for d in ds if d['case']==case}
 a,b=get(caseA),get(caseB)
 assert a.keys()==b.keys() and len(a)>0
 st=collections.Counter((a[x],b[x])for x in a)
 reports.append(dict(a=caseA,b=caseB,metric=metric,n=len(a),both_correct=st[1,1],a_only=st[1,0],b_only=st[0,1],both_wrong=st[0,0]))
logs=load('logs.csv')
for r in '34567':
 cases=list(dict.fromkeys(d['case']for d in logs if d['trial']==r))
 for a,b in itertools.combinations(cases,2):
  for m in ['id','all_ok','noid_ok']:compare(logs,['page','row'],m,a,b)
for a,b in [('mid','swap'),('base','mid'),('tiny','tint'),('color','tint')]:compare(load('details.csv'),['page','line','column'],'exact',a,b)
write('paired.csv',reports)
if __name__=='__main__':
 for r in reports:
  if r['metric']!='noid_ok':print(*r.values())
