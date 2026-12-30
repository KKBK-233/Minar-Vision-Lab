from pathlib import Path as P
import json,csv,sys,math
from collections import Counter
from itertools import combinations
def read(fn):
 return P(fn).read_text()
def load(fn):return json.loads(read(fn))
def write(fn,seq):
 if not seq:return
 with open(fn,'w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(seq[0]))
  w.writeheader();w.writerows(seq)
def get(jobs,partial=False):
 results=[]
 for j in jobs:
  p=j['source'];n=j['name']
  if not P(n+'.ans').exists()and partial:continue
  resp=[r.split() for r in read(n+'.ans').splitlines() if r.strip()]
  key=load(p+'-key.json')
  if partial and (len(resp)!=32 or [r[0]for r in resp]!=[k['q']for k in key]):continue
  assert len(resp)==len(key)==32,(n,len(resp))
  body=[s.split()for s in read(p+'-rows.txt').splitlines()]
  ids={row[0]:row[4]for row in body if row[4]!='--------'}
  for pred,truth in zip(resp,key):
   q=truth['q'];m=q[0];answer=truth['answer'];idx=truth['n']
   assert pred[0]==q,(n,pred)
   ans=' '.join(pred[1:])
   rec=dict(name=n,stage=j['stage'],reader=j['reader'],page=j['page'],style=j['style'],q=q,mode=m,ask=truth['ask'],row=idx,expected=answer,read=ans,correct=int(ans==answer),found='',chars='',folded='',near2='',matched='',lookup='',approx='')
   if m in 'BD':
    row=pred[1] if len(pred)>1 else ''
    rec.update(found=int(row==idx))
    if m=='D':rec.update(lookup=int(ids.get(row)==ids[idx]))
   if m=='A':
    rec.update(chars=sum(x==y for x,y in zip(ans,answer)),folded=int(ans.lower()==answer.lower()))
    cand=sorted((sum(a!=b for a,b in zip(ans,val)),num)for num,val in ids.items())if len(ans)==8 else [(9,''),(9,'')]
    sel=cand[0][1] if cand[0][0]<=2 and cand[1][0]>cand[0][0] else ''
    rec.update(near2=int(rec['chars']>=6 and len(ans)==8),matched=sel,approx=int(sel==idx))
   results.append(rec)
 return results
def group(rows,extra=''):
 keys=['stage','style']+([extra] if extra else [])
 for case in sorted(set(tuple(r[k]for k in keys)for r in rows)):
  d=dict(zip(keys,case));s=[r for r in rows if all(r[k]==v for k,v in d.items())]
  for m in 'ABCD':
   z=[r for r in s if r['mode']==m];d[m]=sum(r['correct'] for r in z)
   if m=='A':
    d['denom']=len(z)
    for k in ['chars','folded','approx']:d[k]=sum(r[k]for r in z)
    d['unresolved']=sum(not r['matched'] for r in z)
    d['false_match']=sum(bool(r['matched'])and not r['approx']for r in z)
   if m=='B':d['b_found']=sum(r['found']for r in z)
   if m=='C':
    d['false_positive']=sum(r['read']=='Y'and r['expected']=='N'for r in z)
    d['false_negative']=sum(r['read']=='N'and r['expected']=='Y'for r in z)
   if m=='D':d['D_exact_id']=sum(r['lookup']for r in z)
  yield d
def paired(rows):
 for stage in sorted(set(r['stage']for r in rows)):
  a=[r for r in rows if r['stage']==stage]
  styles=list(dict.fromkeys(r['style']for r in a))
  styles.sort(key=lambda s:s not in ['upright','padded'])
  for x,y in combinations(styles,2):
   for m in 'ABCD':
    def data(t):return {(r['page'],r['q']):r['correct']for r in a if r['mode']==m and r['style']==t}
    b,c=data(x),data(y);assert b.keys()==c.keys()
    z=Counter((b[k],c[k])for k in b);pp=Counter()
    for k in b:pp[k[0]]+=c[k]-b[k]
    yield dict(stage=stage,a=x,b=y,task=m,both=z[1,1],a_only=z[1,0],b_only=z[0,1],neither=z[0,0],diff=sum(c.values())-sum(b.values()),by_page=' '.join(str(pp[i])for i in sorted(pp)),b_wins=sum(v>0 for v in pp.values()),b_loses=sum(v<0 for v in pp.values()))
if __name__=='__main__':
 partial='partial'in sys.argv
 jobs=sum((load(t+'.json')for t in 'HIT'),[])
 rows=get(jobs,partial)
 for v in group(rows):print(v['stage'],v['style'],'n',v['denom'],'A-D',*(v[k]for k in 'ABCD'),'char_pct',round(100*v['chars']/(8*v['denom']),2),'Bfind',v['b_found'],'fuzzy',v['approx'],v['false_match'])
 if not partial:
  write('details.csv',rows);write('totals.csv',list(group(rows)));write('readers.csv',list(group(rows,'reader')));write('pages.csv',list(group(rows,'page')));write('paired.csv',list(paired(rows)))
