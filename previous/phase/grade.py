from utils import *
from confirm import methods
def read_test():
 answers={}
 for i in range(1,7):
  lines=[s.split()for s in P(f't{i}.ans').read_text().splitlines() if s.strip()]
  assert len(lines)==16
  for r in lines:
   assert r[0].startswith(f'T{i}') and r[0]not in answers and len(r)==21 and all(re.fullmatch('[ABCD]{6}',w)for w in r[1:13]),(i,r)
   answers[r[0]]=r[1:]
 out=[];rows=[];words=[]
 for j in load('test'):
  name=j['name'];p=load(j['source']);a=answers[name]
  key=dict(page=j['page'],reader=j['reader'],file=name,method=j['method'],mode=j['mode'])
  for n,b in zip(p['questions'],a[:12]):
   t=p['rows'][n-1]['state']
   rows.append(dict(**key,row=n,ok=int(t==b),truth=t,response=b))
   for k,(x,y)in enumerate(zip(t,b)):
    out.append(dict(**key,row=n,col=k+1,raw_y=49+(n-1)*11,y=j['y'][n-1],**classify(x,y)))
  for (n,c),b in zip(p['copy'],a[12:]):
   row=p['rows'][n-1];t=row['words'][c-1]
   match=sum(u==v for u,v in zip(t,b))
   words.append(dict(**key,row=n,col=c,state=row['state'][c-1],truth=t,answer=b,ok=int(t==b),folded=int(t.lower()==b.lower()),chars=match,adjacent=int(any(p['rows'][o-1]['words'][c-1]==b for o in [n-1,n+1]if o in range(1,51)))))
 assert (len(out),len(rows),len(words))==(6912,1152,768)
 return out,rows,words
def effect(unit,series,pairs=None):
 # 每一项在每种版式下为同样的 24 页，各页同样多的查询，不把重复读者和同页格子当成独立实验。
 import numpy as np
 ans=[]
 for a,b in pairs or [("base","position"),('base','inks'),('base','combined'),('position','combined'),('inks','combined')]:
  def keyed(j):return {(r['page'],r['row'],r.get('col',0)):int(r['ok']) for r in series if r['method']==j}
  x,y=keyed(a),keyed(b);assert set(x)==set(y)
  c=Counter((x[k],y[k])for k in x)
  pages=sorted({k[0]for k in x})
  bypage=np.array([sum(y[k]-x[k]for k in x if k[0]==p)for p in pages])
  rng=np.random.default_rng(784913)
  vals=np.sum(rng.choice(bypage,size=(20000,len(pages))),axis=1)*100/len(x)
  lo,hi=np.percentile(vals,[2.5,97.5])
  ans.append(dict(task=unit,a=a,b=b,n=len(x),a_correct=sum(x.values()),b_correct=sum(y.values()),a_only=c[1,0],b_only=c[0,1],diff=round(100*bypage.sum()/len(x),2),low=round(lo,2),high=round(hi,2),b_wins=int(sum(bypage>0)),b_losses=int(sum(bypage<0)),by_page=' '.join(map(str,bypage))))
 return ans
if __name__=='__main__':
 cells,rows,words=read_test()
 data=[('cell',cells),('row',rows),('word',words)]
 report=[]
 for label,arr in data:
  dump('test_'+label+'s',arr)
  for k in ['method','method reader','method mode','method page']+(['method truth']if label=='cell'else ['method state'] if label=='word'else []):
   dump('test_'+label+'_'+k.replace(' ','_'),agg(arr,k))
  report.extend(effect(label,arr))
 dump('effects',report)
 sums=[]
 for m in methods:
  record=dict(method=m)
  for lbl,z in data:
   s=[r for r in z if r['method']==m];record[lbl+'_n']=len(s);record[lbl]=sum(r['ok']for r in s)
   record[lbl+'_pct']=round(100*record[lbl]/len(s),2)
   if lbl=='word':
    record.update(casefolded=sum(r['folded']for r in s),char_n=8*len(s),chars=sum(r['chars']for r in s),char_pct=round(100*mean(r['chars']for r in s)/8,2),exact_neighbor=sum(r['adjacent']for r in s))
  sums.append(record)
 dump('results',sums)
 print(P('results.csv').read_text(),P('effects.csv').read_text())
