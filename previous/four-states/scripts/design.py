"""固定种子，12 页，题目与真值分开。"""
from pathlib import Path as P
import collections,json,random,string,itertools
r=random.Random(18261176)
abc='ABCD'
jobs={str(i):[] for i in range(1,7)}
for page in range(1,13):
 mixed=page in (1,4,5,8,10,11)
 label=f'P{page:02}'
 # 每页每种状态 75 次。一半页面每行都出现四种，另一半只控制全页总数。
 if mixed:
  s=list(abc*75);r.shuffle(s)
  states=[''.join(s[i:i+6]) for i in range(0,300,6)]
 else:
  s=list(abc*25);r.shuffle(s);states=[]
  for i in range(0,100,2):
   v=list(abc)+s[i:i+2];r.shuffle(v);states.append(''.join(v))
 assert collections.Counter(''.join(states))==collections.Counter(abc*75)
 assert mixed or all(len(set(x))==4 for x in states)
 rows=[dict(n=f'{i+1:03}',words=[''.join(r.choices(string.ascii_letters+string.digits,k=8)) for j in range(6)],state=x) for i,x in enumerate(states)]
 # 抽取 24 行，每 12 题中每列 2 次、每状态 3 次，按页交叉轮换读者
 for attempt in range(100):
  pool=set(range(50));asks=[]
  for g in (0,1):
   target=list(abc*3);cols=list(range(6))*2;r.shuffle(target);r.shuffle(cols)
   for col,c in zip(cols,target):
    candidates=sorted(i for i in pool if states[i][col]==c)
    if not candidates:break
    idx=r.choice(candidates);pool.remove(idx);asks.append(dict(n=f'{idx+1:03}',col=col+1,group=g))
  if len(asks)==24:break
 assert len(asks)==24
 readers=[(0,1,2),(1,3,5),(0,3,4),(2,4,5),(0,2,5),(1,3,4)]
 full0=readers[(page-1)%6]
 data=dict(name=label,mode='mixed' if mixed else 'four',rows=rows,queries=sorted(asks,key=lambda q:q['n']))
 P(label+'.json').write_text(json.dumps(data,indent=1))
 for h in range(6):
  full=[];single=[]
  for q in data['queries']:
   if q['group']==int(h not in full0):full.append(q['n'])
   else:single.append(q['n']+'/'+str(q['col']))
  jobs[str(h+1)].append(f"{label}   FULL {' '.join(full)}   ONE {' '.join(single)}")
for idx,v in jobs.items():
 offset=(int(idx)-1)*2
 v=v[offset:]+v[:offset]
 P('reader'+idx+'.txt').write_text('\n'.join(v)+'\n')
