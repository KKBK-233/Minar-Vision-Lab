from pathlib import Path as P
import random,json,string
abc='ABCD'
def words(r,k):
 return [''.join(r.choices(string.ascii_letters+string.digits,k=8)) for _ in range(k)]
def emit(p,x):P(p).write_text(json.dumps(x,indent=1))
def scan():
 r=random.Random(2249071);jobs=[]
 # 每个来源的三张图不同起点，整组扫描覆盖 0 到 31。每页各读者只见一个版本。
 x0=list(range(16));r.shuffle(x0); y0=list(range(16));r.shuffle(y0)
 for i in range(16):
  p=i+1
  q=sorted(r.sample(range(1,48),20))
  a=list('ABCD'*59);r.shuffle(a)
  rows=[dict(n=f'{j+1:03}',words=words(r,5),state=''.join(a[j*5:j*5+5])) for j in range(47)]
  emit(f'S{p:02}.json',dict(rows=rows,questions=q))
  start=(i%3);change=(i//3)%2
  for k in range(3):
   dx=[x0[i],x0[i]+16,(x0[i]+7)%16+16*(i%2)][(k+start)%3]
   dy=[y0[i],y0[i]+16,(y0[i]+9)%16+16*((i//2)%2)][(k*2+start+change)%3]
   jobs.append(dict(page=p,reader=k+1,name=f'S{k+1}{p:02}',dx=dx,dy=dy,x=[27+dx+j*56 for j in range(5)],y=[49+dy+j*11 for j in range(47)],source=f'S{p:02}'))
 for axis in ['dx','dy']:
  assert set(d[axis]for d in jobs)==set(range(32))
 for i in range(1,4):
  lines=[]
  for d in jobs:
   if d['reader']==i:
    qs=json.loads(P(d['source']+'.json').read_text())['questions']
    lines.append(d['name']+' '+' '.join(f'{q:03}' for q in qs))
  P(f'scan{i}.txt').write_text('\n'.join(lines)+'\n')
 emit('scan.json',jobs)
if __name__=='__main__':scan()
