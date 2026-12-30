from utils import *
from grade import effect
answers={};results=[]
for i in range(1,4):
 a=collect('q'+str(i)+'.ans','0-9',10,5)
 assert len(a)==12 and all(n.startswith('Q'+str(i))for n in a);answers.update(a)
for job in load('lookup'):
 p=load(job['source'])
 for j,(q,a) in enumerate(zip(p['questions'],answers[job['name']])):
  record={k:job[k]for k in ['page','reader','method','name']}
  rowkey={r['n'][-2:]:r['words'][3] for r in p['rows']}
  recover=rowkey.get(a[:2])==q['key']
  assert recover==(a[:2]==q['n'])
  row=p["rows"][int(a[:2])-1]if 1<=int(a[:2])<=len(p["rows"])else None
  code_check=int(bool(row)and row["words"][4][:3]==a[2:])
  event_check=int(bool(row)and row["state"][3]==q["tag"])
  range_check=int(5*j+1<=int(a[:2])<=5*j+5)
  results.append(dict(**record,code_check=code_check,event_check=event_check,range_check=range_check,row=j+1,ask=q['ask'],expected=q['n']+q['code'],answer=a,found=int(recover),exact=int(a==q['n']+q['code']),code=int(a[2:]==q['code']),tag=q['tag']))
assert len(results)==360
dump('lookup_details',results)
checks=[]
for key in ['code_check','event_check','both']:
 z=[x for x in results if x['range_check'] and (x['event_check']and x['code_check'] if key=='both' else x[key])]
 checks.append(dict(check=key,accepted=len(z),rejected=len(results)-len(z),incorrect_ID=sum(1-t['found']for t in z),incorrect_pair=sum(1-t['exact']for t in z)))
dump('lookup_checks',checks)
for key in ['method','method reader','method tag']:
 s=agg(results,key,['found','exact','code'])
 dump('lookup_'+key.replace(' ','_'),s)
vals=[]
for metric in ['found','exact']:
 vals+=effect(metric,[dict(**j,ok=j[metric])for j in results],[('base','combined'),('base','prefix'),('combined','prefix')])
dump('lookup_effects',vals)
print(P('lookup_method.csv').read_text(),P('lookup_effects.csv').read_text())
