from data import *
from schema import restore
from collections import Counter
def setup(stage,labels,npage=9):
 jobs=[]
 for p in range(1,npage+1):
  pre=stage+str(p)
  g=ord(stage)*10000+p
  lines,values=payload('L',g)
  rows=[s.split() for s in values]
  assert len(set(t[4]for t in rows))==len(set((t[1],t[2])for t in rows))==100
  r=random.Random(1100711+g)
  left=r.sample(range(0,50),16);right=r.sample(range(50,100),16)
  used=set(left+right)
  specs=[];qs=[];missing=set(r.sample(sorted(set(range(100))-used),10))
  for j,mode in enumerate('ABCD'):
   ids=left[j*4:j*4+4]+right[j*4:j*4+4];r.shuffle(ids)
   if mode=='C':missing.update(r.sample(ids,r.randint(3,5)))
   for z,k in enumerate(ids):
    idx,t,host,path,code,st,ms,sz=rows[k]
    req,ans={'A':(idx,code),'B':(code,idx+' '+st),'C':(idx,'N'if k in missing else'Y'),'D':(t+' '+host,idx)}[mode]
    key=f'{mode}{z+1}'
    specs.append(dict(q=key,n=idx,ask=req,answer=ans))
    qs.append(key+' '+req)
  for k in missing:rows[k][4]='--------'
  compact=[' '.join(row)for row in rows]
  page=lines[:3]+[a+' | '+b for a,b in zip(compact[:50],compact[50:])]
  P(pre+'-page.txt').write_text('\n'.join(page))
  P(pre+'-rows.txt').write_text('\n'.join(compact))
  P(pre+'-ask.txt').write_text('\n'.join(qs)+'\n')
  P(pre+'-key.json').write_text(json.dumps(specs,indent=2))
  for j in range(3):
   shift=([0,1,2,1,0,2,0,2,1][p-1]+ord(stage))%3
   jobs.append(dict(stage=stage,source=pre,name=f'{stage}{j+1}{p}',reader=j+1,page=p,style=labels[(shift+j)%3]))
 P(stage+'.json').write_text(json.dumps(jobs,indent=2))
if __name__=='__main__':setup('H',['upright','lean10','lean18'])
if __name__=='__main__':
 setup('I',['upright','lean10','italic'])
 setup('T',['padded','ccw','cw'],6)
