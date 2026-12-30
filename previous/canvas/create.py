"""生成单层测试页及盲读题单。"""
from utils import *
import string
def save(name,data):P(name+'.json').write_text(json.dumps(data,indent=1))
def payload(r,n=36):
 return [dict(n=f'{i+1:03}',state=''.join(r.choices('ABCD',k=6)),words=[''.join(r.choices(string.ascii_letters+string.digits,k=8)) for _ in range(6)]) for i in range(n)]
def blocks(r,n):
 assert n%3==0
 b=[]
 for i in range(n//3):
  a=[0,1,2];r.shuffle(a);b.extend(a)
 return b
def plan(stage,design,seed,dy=None,N=12):
 r=random.Random(seed);jobs=[]
 order=blocks(r,N);yval=r.sample(list(range(22)),N) if dy is None else dy
 missing=list(range(32));r.shuffle(missing)
 for j in range(N):
  src=f'{stage}{j+1:02}';o=49+yval[j]
  rows=payload(r)
  residue=missing[8*(j%4):8*(j%4+1)]
  q=sorted(r.choice([i for i in range(36)if(o+11*i)%32==u])+1 for u in range(32)if u not in residue)
  assert len(q)==24
  save(src,dict(rows=rows,ask=q))
  for i in range(3):
   method,w,h,t,l,edge=design[(order[j]+i)%3]
   height=o+11*len(rows)
   assert 364+l<=w and height+t<=h
   jobs.append(dict(stage=stage,page=j+1,source=src,reader=i+1,name=f'{stage}{i+1}{j+1:02}',method=method,w=w,h=h,top=t,left=l,edge=edge,bh=height,x=[27+k*56 for k in range(6)],y=[o+11*k for k in range(len(rows))]))
 save(stage,jobs)
 for i in range(1,4):
  own=[g for g in jobs if g['reader']==i]
  assert sorted(Counter(g['method']for g in own).values())==[N//3]*3
  P(f'{stage}{i}.txt').write_text(''.join(g['name']+' '+' '.join(f'{u:03}'for u in load(g['source'])['ask'])+'\n' for g in own))
if __name__=='__main__':
 plan('A',[('small',364,481,0,0,'corners'),('ref',364,603,0,0,'corners'),('large',456,754,0,0,'corners')],315203)
# 同一份内容整体移至 (46,40)，仅修改边缘区域填法。
def make_b():
 plan('B',[('white',456,754,40,46,'white'),('marked',456,754,40,46,'corners'),('gray',456,754,40,46,'gray')],393136)
def profile():
 a=getcsv('scan_cells')
 return [mean(int(t['ok'])for t in a if int(t['y32'])==i)for i in range(32)]
def make_c():
 r=random.Random(501226);jobs=[];order=blocks(r,12)
 z=profile()
 scores=[]
 for i in range(50):
  y=49+11*i;delta=z[(y+4)%32]-z[y%32]
  scores.append(dict(row=i+1,y=y,before=z[y%32],after=z[(y+4)%32],d=delta,group='benefit'if delta>=.10 else 'cost' if delta<=-.10 else 'other'))
 dump('prediction',scores)
 for j in range(12):
  src=f'C{j+1:02}';rows=payload(r,50)
  if not j%2:
   own=[]
   for label in ['benefit','cost','other']:
    candidates=[q['row']for q in scores if q['group']==label]
    own+=r.sample(candidates,len(candidates)//2+(int((j//2)%2==0)if label=='benefit'else int((j//2)%2==1)if label=='other'else 0))
   other=sorted(set(range(1,51))-set(own))
  else:own=other
  assert len(own)==25
  save(src,dict(rows=rows,ask=sorted(own)))
  for i in range(3):
   method,h,top=[('origin',603,0),('inside',603,4),('extend',607,4)][(order[j]+i)%3]
   jobs.append(dict(stage='C',page=j+1,source=src,reader=i+1,name=f'C{i+1}{j+1:02}',method=method,w=364,h=h,top=top,left=0,edge='white',bh=599,x=[27+k*56 for k in range(6)],y=[49+11*k for k in range(50)]))
 save('C',jobs)
 for i in range(1,4):
  own=[g for g in jobs if g['reader']==i]
  assert Counter(n for g in own for n in load(g['source'])['ask'])==Counter({i:6 for i in range(1,51)})
  P(f'C{i}.txt').write_text(''.join(g['name']+' '+' '.join(f'{u:03}'for u in load(g['source'])['ask'])+'\n' for g in own))
if __name__=='__main__':make_b();make_c()
