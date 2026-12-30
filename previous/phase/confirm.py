from scan import *
from collections import Counter
from utils import load
methods=['base','position','inks','combined']
def confirm():
 r=random.Random(614829015)
 row_order=list(range(1,51));r.shuffle(row_order)
 policy=load('policy')
 xbase=[27+56*j for j in range(6)]
 alt=policy.get('adjusted_x',xbase)
 todo=[]
 for page in range(24):
  src=f'T{page+1:02}'
  mode='four' if page>=12 else 'mixed'
  extra=list(abc*(25 if mode=='four' else 75));r.shuffle(extra)
  rows=[]
  for j in range(50):
   colors=list(abc)+extra[2*j:2*j+2] if mode=='four'else extra[6*j:6*j+6]
   r.shuffle(colors);rows.append(dict(n=f'{j+1:03}',words=words(r,6),state=''.join(colors)))
  ask=sorted(row_order[(page*12+j)%50] for j in range(12))
  # 专门抄写另外八个串，每类 2 个，答案无重复。
  pool=[j for j in range(1,51) if j not in ask]
  copy=[]
  for k in abc*2:
   n,c=r.choice([(n,c)for n in pool for c in range(6) if rows[n-1]['state'][c]==k])
   copy.append([n,c+1]);pool.remove(n)
  copy.sort()
  emit(src+'.json',dict(mode=mode,rows=rows,questions=ask,copy=copy))
  for m,method in enumerate(methods):
   who=(page%6+[0,1,3,4][(m+page//6)%4])%6+1
   todo.append(dict(page=page+1,reader=who,mode=mode,source=src,method=method,flat=m>=2,x=alt if m%2 else xbase,y=policy['adjusted' if m%2 else 'base']))
 for i in range(1,7):
  own=[j for j in todo if j['reader']==i]
  # 同一人先后看两套图例，先看哪套交叉轮换。
  r.shuffle(own);own.sort(key=lambda v:v['flat']==(i%2==1))
  assert len(set(j['page']for j in own))==len(own)==16
  assert set(Counter((j['method'],j['mode'])for j in own).values())=={2}
  order=[]
  for k,d in enumerate(own):
   d['name']=f'T{i}{k+1:02}'
   p=load(d['source'])
   order.append(d['name']+'  FULL '+' '.join(f'{n:03}' for n in p['questions'])+'  COPY '+' '.join(f'{n:03}/{c}' for n,c in p['copy']))
  P(f'test{i}.txt').write_text('\n'.join(order)+'\n')
 emit('test.json',todo)
if __name__=='__main__':confirm()
