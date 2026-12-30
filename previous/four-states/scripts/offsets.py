from score import *
from position import strong,weak,other,sample
from fields import csvin
from itertools import combinations
group=lambda n:'high'if n in strong else 'low'if n in weak else 'reference'
ask=[int(t)for t in P('ask.txt').read_text().split()]
assert ask==sample
def first():
 z=[]
 for r in csvin('cells'):
  if r['task']!='full':continue
  n=int(r['row'])
  z.append(dict(page=r['page'],row=n,reader=r['reader'],section=group(n)if n in ask else 'other',col=r['col'],dy='main',ok=int(r['ok']),color_ok=int(r['color_ok']),angle_ok=int(r['angle_ok'])))
 return z
def second():
 out=[];byrow=[]
 for i in range(1,4):
  lines=[q.split()for q in P(f'u{i}.ans').read_text().splitlines() if q.strip()]
  assert len(lines)==9 and len(set(q[0]for q in lines))==9
  for q in lines:
   job=next(t for t in load('offset.json') if t['name']==q[0]and t['reader']==i)
   assert len(q)==19 and all(re.fullmatch('[ABCD]{6}',s)for s in q[1:]),(i,q)
   data=load('Y'+str(job['page'])+'.json')['rows']
   assert len(data)==50 and all(set(t['state'])==set(letters)for t in data)
   for n,s in zip(ask,q[1:]):
    t=data[n-1]['state']
    m=dict(file=job['name'],page=job['page'],reader=i,row=n,section=group(n),dy=job['dy'])
    byrow.append(dict(**m,truth=t,answer=s,ok=int(s==t),err=distance(s,t)))
    for col,(a,b)in enumerate(zip(t,s),1):
     err=of(a)^of(b)
     out.append(dict(**m,col=col,truth=a,answer=b,ok=int(a==b),color_ok=int(err<2),angle_ok=int(err%2==0)))
 emit('shift_cells',out);emit('shift_rows',byrow)
 assert len(out)==2916
 return out,byrow
def groupby(z):
 out=[]
 for dy in ['main',0,-2,4]:
  same=[r for r in z if r['dy']==dy]
  for by in ['all','section','row','reader','page']:
   for k in sorted(set(r.get(by,'all')for r in same)):
    s=[r for r in same if r.get(by,'all')==k]
    if by=='all' and dy=='main':s=[r for r in s if r['row']in ask]
    n=len(s);ok=sum(x['ok']for x in s)
    out.append(dict(dy=dy,by=by,key=k,n=n,ok=ok,pct=round(ok*100/n,2),color_pct=round(100*sum(r['color_ok']for r in s)/n,2),angle_pct=round(100*sum(r['angle_ok']for r in s)/n,2)))
 emit('position_summary',out)
 return out
def diffs(data):
 out=[]
 for a,b in combinations([0,-2,4],2):
  for sect in ['all','high','low','reference']:
   z=[r for r in data if sect=='all'or sect==r['section']]
   def arr(shift):return {(r['page'],r['row'],r['col']):r['ok']for r in z if r['dy']==shift}
   x,y=arr(a),arr(b)
   assert x.keys()==y.keys()
   c=Counter((x[k],y[k])for k in x)
   ds=[sum(y[k]-x[k]for k in x if k[0]==i)for i in range(1,10)]
   rng=random.Random(18185)
   spread=sorted(sum(rng.choices(ds,k=9))*100/len(x)for j in range(12000))
   out.append(dict(a=a,b=b,section=sect,n=len(x),a_only=c[1,0],b_only=c[0,1],both_ok=c[1,1],both_wrong=c[0,0],diff_pp=round(100*sum(ds)/len(x),2),low=round(spread[299],2),high=round(spread[11699],2),b_wins=sum(i>0 for i in ds),b_losses=sum(i<0 for i in ds),page_differences=' '.join(map(str,ds))))
 emit('shift_pairs',out)
if __name__=='__main__':
 data,rs=second()
 agg=groupby(first()+data);diffs(data)
 for dy in (0,-2,4):
  s=[x for x in rs if x['dy']==dy];print(dy,sum(x['ok'] for x in s),len(s))
 for level,key in [('all','all')]+[('section',s)for s in ['high','low','reference']]+[('row',n)for n in ask]:
  print(level,key,[x['pct']for x in agg if x['by']==level and x['key']==key])
 print(P('shift_pairs.csv').read_text())
