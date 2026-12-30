from data import *
def plan():
 jobs=[]
 for p in range(1,10):
  src='J'+str(p)
  r=random.Random(98530031+p)
  lines,vals=payload('L',145362+p)
  rows=[v.split()for v in vals]
  assert len({(v[1],v[2])for v in rows})==len({v[4]for v in rows})==100
  # 页面两侧都取样，抽查存在、按上下文定位、比较耗时再回取。
  for _ in range(500):
   ids=r.sample(range(100),32)
   if all(rows[ids[i]][6]!=rows[ids[i+1]][6]for i in range(16,32,2)):break
  blank=set(r.sample(sorted(set(range(100))-set(ids)),10)+r.sample(ids[:8],r.randint(3,5)))
  for i in blank:rows[i][4]='--------'
  compact=[' '.join(t) for t in rows]
  P(src+'-rows.txt').write_text('\n'.join(compact))
  tasks=[]
  for i,k in enumerate(ids[:8]):
   n,time,host,path,code,status,ms,size=rows[k]
   tasks.append(dict(q=f'A{i+1}',ask=n,answer=('N'if k in blank else'Y')+' '+status))
  for i,k in enumerate(ids[8:16]):
   n,time,host,path,code,status,ms,size=rows[k]
   tasks.append(dict(q=f'B{i+1}',ask=time+' '+host,answer=n))
  for i in range(8):
   x,y=ids[16+2*i:18+2*i]
   chosen=max([x,y],key=lambda k:int(rows[k][6]))
   tasks.append(dict(q=f'C{i+1}',ask=rows[x][0]+' '+rows[y][0],answer=rows[chosen][0]))
  P(src+'-ask.txt').write_text(''.join(d['q']+' '+d['ask']+'\n' for d in tasks))
  P(src+'-key.json').write_text(json.dumps(tasks,indent=2))
  P(src+'-page.txt').write_text('\n'.join(lines[:3]+[a+' | '+b for a,b in zip(compact[:50],compact[50:])]))
  for j in range(3):
   which=([0,2,1,0,1,2,1,0,2][p-1]+j)%3
   jobs.append(dict(stage='J',page=p,reader=j+1,source=src,name='J'+str(j+1)+str(p),style=['upright','prefix','flag'][which]))
 P('J.json').write_text(json.dumps(jobs))
if __name__=='__main__':plan()
