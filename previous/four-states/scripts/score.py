"""按字符位置计分，读错颜色与读错倾斜分开统计。"""
import json, csv, random, math, re
from collections import Counter, defaultdict
from pathlib import Path as P
letters='ABCD'
def emit(name,data):
 with open(name+'.csv','w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]))
  w.writeheader();w.writerows(data)
def load(f):return json.loads(P(f).read_text())
def of(x):return letters.index(x)
def distance(a,b):return sum(x!=y for x,y in zip(a,b))
def read_ans(i):
 plan={};answers={}
 for line in P(f'reader{i}.txt').read_text().splitlines():
  t=line.split(); name=t[0]
  assert len(t)==27 and t[1]=='FULL'and t[14]=='ONE',t
  plan[name]=(t[2:14],[v.split('/') for v in t[15:]])
 for line in P(f'r{i}.ans').read_text().splitlines():
  if not line.strip():continue
  t=line.split()
  assert len(t)==14 and all(re.fullmatch('[ABCD]{6}',x)for x in t[1:13])and re.fullmatch('[ABCD]{12}',t[13]),(i,t)
  assert t[0] not in answers
  answers[t[0]]=t[1:]
 assert len(answers)==12 and answers.keys()==plan.keys(),i
 return plan,answers
def score():
 cells=[];rows=[]
 for i in range(1,7):
  plan,answers=read_ans(i)
  for page in sorted(plan):
   data=load(page+'.json');truth=data['rows'];mode=data['mode']
   states={v['n']:v['state'] for v in truth}
   target={q['n']:q['col']for q in data['queries']}
   f,s=plan[page];a=answers[page]
   assert len(target)==24 and set(f+[q for q,col in s])==target.keys()
   def add(q,col,b,task):
    k=col-1;t=states[q][k];word=truth[int(q)-1]['words'][k]
    err=of(b)^of(t)
    cells.append(dict(page=page,layout=mode,reader=i,row=q,col=col,task=task,target=int(col==target[q]),word=word,accent=sum(c in '01' for c in word),truth=t,answer=b,ok=int(t==b),color_ok=int(err<2),angle_ok=int(err%2==0),error=['correct','angle','color','both'][err]))
   for q,b in zip(f,a[:12]):
    ref=states[q];err=distance(ref,b)
    near=[n for n,t in states.items()if n!=q and b==t]
    # 只有与相邻行六格都相同且与本行至少差三格才标为疑似，仍可能巧合。
    adj=[n for n in near if abs(int(n)-int(q))==1]
    rows.append(dict(page=page,layout=mode,reader=i,row=q,truth=ref,answer=b,ok=int(not err),errors=err,possible_adjacent=int(bool(adj)and err>=3),matched_rows=' '.join(near)))
    for k,c in enumerate(b):add(q,k+1,c,'full')
   for (q,col),b in zip(s,a[12]):
    assert int(col)==target[q]
    add(q,int(col),b,'one')
 return cells,rows
def stats(z):
 n=len(z)
 a={k:sum(r[k]for r in z)for k in ['ok','color_ok','angle_ok']}
 c=Counter(r['error']for r in z)
 return dict(n=n,**a,pct=round(a['ok']*100/n,3),color_pct=round(a['color_ok']*100/n,3),angle_pct=round(a['angle_ok']*100/n,3),angle_only=c['angle'],color_only=c['color'],both=c['both'])
def summary(cells,rows):
 z=[]
 for task,s in [('full',[x for x in cells if x['task']=='full']),('matched',[x for x in cells if x['task']=='full'and x['target']]),('one',[x for x in cells if x['task']=='one'])]:
  for key in ('all','truth','reader','layout','col','page','accent'):
   for v in sorted(set(x.get(key,'all')for x in s)):
    data=[x for x in s if x.get(key,'all')==v]
    z.append(dict(task=task,by=key,level=v,**stats(data)))
 emit('summary',z)
 m=[]
 for task in ['full','one']:
  for a in letters:
   c=Counter(x['answer']for x in cells if x['truth']==a and x['task']==task)
   m.append(dict(task=task,truth=a,**{b:c[b]for b in letters},n=c.total(),pct=round(c[a]*100/c.total(),2)))
 emit('confusion',m)
 p=[]
 for mode in ['all','four','mixed']:
  sub=[x for x in rows if mode=='all' or x['layout']==mode]
  c=Counter(x['errors']for x in sub)
  p.append(dict(layout=mode,n=len(sub),exact=c[0],pct=round(c[0]*100/len(sub),3),adjacent=sum(x['possible_adjacent'] for x in sub),**{'err'+str(i):c[i] for i in range(7)}))
 emit('row_summary',p)
 return z
def votes(cells):
 g=defaultdict(list)
 for r in cells:g[r['task'],r['page'],r['row'],r['col']].append(r)
 out=[]
 for (task,p,n,c),v in sorted(g.items()):
  assert len(set(x['reader'] for x in v))==len(v)==3
  assert len(set(x['truth']for x in v))==1
  t=v[0]['truth'];a=''.join(x['answer']for x in v)
  color=sum(of(x)//2 for x in a)>=2;angle=sum(of(x)%2 for x in a)>=2
  b=letters[2*color+angle]
  out.append(dict(task=task,page=p,row=n,col=c,target=v[0]['target'],truth=t,answers=a,n_ok=a.count(t),majority=b,ok=int(b==t),all_agree=int(len(set(a))==1),all_same_wrong=int(len(set(a))==1 and a[0]!=t),no_majority=int(len(set(a))==3)))
 emit('votes',out)
 return out
def bootstrap(cells,rows,vs):
 # 按页面为单位重抽样，给出固定读者下的描述性区间。
 aggregate=[]
 for page in sorted({x['page']for x in cells}):
  full=[x for x in cells if x['page']==page and x['task']=='full']
  single=[x for x in cells if x['page']==page and x['task']=='one']
  same=[x for x in full if x['target']]
  row=[x for x in rows if x['page']==page]
  vote=[x for x in vs if x['page']==page and x['task']=='full']
  assert [len(z)for z in [full,single,same,row,vote]]==[432,72,72,72,144]
  def frac(z,key='ok'):return 100*sum(r[key]for r in z)/len(z)
  aggregate.append(dict(page=page,full=frac(full),color=frac(full,'color_ok'),angle=frac(full,'angle_ok'),row=frac(row),one=frac(single),matched=frac(same),one_minus_matched=frac(single)-frac(same),vote=frac(vote),vote_minus_single_read=frac(vote)-frac(full)))
 emit('pages',aggregate)
 rng=random.Random(61309185);samples=[rng.choices(range(12),k=12) for _ in range(20000)]
 result=[]
 for field in list(aggregate[0])[1:]:
  y=[z[field]for z in aggregate]
  series=sorted(sum(y[i]for i in s)/12 for s in samples)
  result.append(dict(metric=field,estimate=round(sum(y)/12,3),low=round(series[499],3),high=round(series[19499],3)))
 emit('intervals',result)
if __name__=='__main__':
 cells,rows=score()
 assert (len(cells),len(rows))==(6048,864)
 emit('cells',cells);emit('rows',rows)
 z=summary(cells,rows);vs=votes(cells);bootstrap(cells,rows,vs)
 assert len(vs)==2016
 for u in z:
  if u['by'] in ['all','layout']or(u['by']=='reader'and u['task']=='full'):print(u['task'],u['level'],u['n'],u['ok'],u['pct'],u['color_pct'],u['angle_pct'])
 for name in ('confusion','row_summary','intervals'):print(P(name+'.csv').read_text())
 for k in ['full','one']:
  sub=[x for x in vs if x['task']==k]
  print(k,len(sub),Counter(x['n_ok']for x in sub),{z:sum(x[z]for x in sub) for z in ['ok','all_same_wrong','no_majority']})
