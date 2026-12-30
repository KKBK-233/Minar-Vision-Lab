from make import payload
from schema import restore,template
from evaluate import parse,summary
from pathlib import Path as P
import json,random
variants=summary(parse('bonus'),['style'])
best=max((s for s in variants if s['style']!='ref6'),key=lambda d:(d['all_ok'],d['other_ok'],d['style']=='slot7'))['style']
jobs=[]
for p in range(1,7):
 lines,vals=payload('L',p+126)
 rows=[r.split()for r in vals]
 assert all(len(set(t[k]for t in rows))==100 for k in (0,4))
 assert len(set((t[1],t[2]) for t in rows))==100
 rng=random.Random(61023+p)
 left=rng.sample(range(0,50),12);right=rng.sample(range(50,100),12)
 pairs=[];ask=[];truth=[]
 for i,mode in enumerate(['A','B','C','D']):
  ids=left[3*i:3*i+3]+right[3*i:3*i+3]
  rng.shuffle(ids)
  for j,x in enumerate(ids):
   n,t,host,path,code,status,ms,sz=rows[x]
   key=mode+str(j+1)
   qa={'A':(n,code),'B':(code,' '.join([n,status,ms])),'C':(t+' '+host,' '.join([n,status,ms])),'D':(n,' '.join([status,ms,sz]))}
   a,b=qa[mode]
   ask.append(key+' '+a);truth.append(key+' '+b)
   pairs.append(dict(q=key,n=n,input=a,answer=b))
 P(f'Q{p}-page.txt').write_text('\n'.join(lines))
 P(f'Q{p}-key.txt').write_text('\n'.join(truth))
 P(f'Q{p}-body.txt').write_text('\n'.join(vals))
 P(f'Q{p}-questions.txt').write_text('\n'.join(ask))
 P(f'Q{p}-raw.txt').write_text('\n'.join(map(restore,vals)))
 for r in range(3):
  k=([0,1,2,0,2,1][p-1]+r)%3
  sty=['ref6',best,'text'][k]
  name=f'Q{r+1}{p}'
  fn=name+('.txt' if sty=='text' else '.png')
  if sty=='text':P(fn).write_text(template+'\n'+'\n'.join(vals))
  jobs.append(dict(name=name,style=sty,page=p,reader=r+1,source=fn,tasks=pairs))
P('queries.json').write_text(json.dumps(jobs,indent=2))
print('Q selected',best)
