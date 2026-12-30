import json,csv,sys
from pathlib import Path as P
from collections import Counter,defaultdict
from statistics import mean
from math import ceil
rows=[];answers=defaultdict(list)
def savecsv(name,records):
 with open(name,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
def inspect(item):
 name=item['name']
 p=P(name+'.txt')
 if not p.exists():
  if not 'partial' in sys.argv:raise FileNotFoundError(p)
  return
 data=P(item['src']).read_text().splitlines()[1:]
 a=[s.split()for s in p.read_text().splitlines() if s.strip()]
 assert [int(l[0]) for l in a]==item['rows'],(name,a)
 for idx,b in zip(item['rows'],a):
  value=data[idx-1].split()
  assert len(b)==len(value)==7 and all(len(s)==8 for s in b[1:]),(name,idx,b)
  for j,(ref,read)in enumerate(zip(value[1:],b[1:])):
   correct=sum(x==y for x,y in zip(ref,read))
   rows.append(dict(name=name,case=item['case'],page=item['page'],reader=item['reader'],line=idx,column=j+1,ref=ref,read=read,chars=correct,exact=int(ref==read),adjacent=int(ref!=read and read in [data[idx-2].split()[j+1],data[idx].split()[j+1]])))
for item in json.load(open('index.json')):
 if item['trial']<3:inspect(item)
savecsv('details.csv',rows)
def summarize(s):
 pairs=Counter((x,y)for row in s for x,y in zip(row['ref'],row['read']))
 total=len(s)*8
 diff=Counter({(a,b):n for (a,b),n in pairs.items() if a!=b})
 errors=sum(diff.values())
 badlines=len({(r['name'],r['line'])for r in s if not r['exact']})
 return dict(n=total,correct=total-errors,char_pct=round(100*(total-errors)/total,2),fields=len(s),fields_ok=sum(x['exact']for x in s),lines=len(s)//6,lines_ok=len(s)//6-badlines,target_n=sum(n for (a,b),n in pairs.items()if a in '01l'),target_errors=sum(n for (a,b),n in diff.items() if a in '01l'),family_n=sum(n for (a,b),n in pairs.items() if a in '0Oo1Il'),family_errors=sum(n for (a,b),n in diff.items()if a in '0Oo1Il'),case_errors=sum(n for (a,b),n in diff.items()if a.lower()==b.lower()),neighbor_copy=sum(r['adjacent']for r in s),frequent=' '.join(f'{a}>{b}({n})'for (a,b),n in diff.most_common(7)))
summary=[]
for name in dict.fromkeys(r['case']for r in rows):
 s=[r for r in rows if r['case']==name]
 d=summarize(s);summary.append(dict(case=name,**d))
 print(name, *d.values())
savecsv('summary.csv',summary)
for name in sorted({r['name']for r in rows}):
 s=[r for r in rows if r['name']==name];print(name,s[0]['case'], *list(summarize(s).values())[:9])
