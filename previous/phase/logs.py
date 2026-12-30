"""新日志仅用于最后测试。事件状态由 ID 所用的墨色及字样表示。"""
from scan import emit,words,abc
from utils import *
def generate():
 rng=random.Random(26001413)
 off=load('policy')
 variants=['base','combined','text']
 jobs=[];queries=[[],[],[]]
 for p in range(1,13):
  src=f'L{p:02}';rows=[];payload=[];q=[]
  states=list(abc*12)+rng.sample(abc,2);rng.shuffle(states)
  for i in range(50):
   ri=rng.randint;choice=rng.choice
   time=f'{ri(0,23):02}:{ri(0,59):02}:{ri(0,59):02}'
   host=choice('fra tok sea syd ams lon chi lax'.split())+f'-r{ri(1,96):03}'
   route='/'+choice('auth send sync load blob push cart save ping list post edit'.split())+f'/{ri(10,99)}'
   key=words(rng,1)[0];st=choice([200,201,204,301,304,400,401,403,404,409,429,502,503,504])
   dur=ri(1000,9999)
   word=[time,host,route,key,f'{st}/{dur}',f'{ri(10000,99999)}KiB']
   assert all(len(t)==8 for t in word)
   row=dict(n=f'{i+1:03}',words=word,state='AAA'+states[i]+'AA')
   rows.append(row)
   payload.append(' '.join([row['n'],*word[:3],states[i],*word[3:]]))
  assert len({tuple(row['words'][:2])for row in rows})==len({row['words'][3]for row in rows})==50
  # 每种任务采用不同行。抄写题奠定四种状态各一个。
  pool=list(range(50));copy=[]
  for state in abc:
   k=rng.choice([i for i in pool if states[i]==state])
   pool.remove(k);copy.append(k)
  rng.shuffle(copy)
  for _ in range(200):
   s=rng.sample(pool,24)
   if all(rows[s[j]]['words'][4][4:]!=rows[s[j+1]]['words'][4][4:]for j in range(12,24,2)):break
  for k in s[:6]:
   row=rows[k];q.append(dict(task='A',ask=row['n'],answer=states[k]+row['words'][4][:3]))
  for k in s[6:12]:
   row=rows[k];q.append(dict(task='B',ask=' '.join(row['words'][:2]),answer=row['n']))
  for j in range(12,24,2):
   i,k=s[j:j+2]
   ans=max((i,k),key=lambda u:int(rows[u]['words'][4][4:]))
   q.append(dict(task='C',ask=rows[i]['n']+' '+rows[k]['n'],answer=rows[ans]['n']))
  for k in copy:q.append(dict(task='D',ask=rows[k]['n'],answer=rows[k]['words'][3]))
  text='A OK  B RETRY  C CACHE  D ALERT\nn time host path event id code/ms size\n'+'\n'.join(payload)
  emit(src+'.json',dict(rows=rows,questions=q))
  P(src+'-ask.txt').write_text('\n'.join(t['task']+' '+t['ask']for t in q)+'\n')
  for r in range(3):
   m=(r+[0,2,1,1,0,2,2,1,0,2,0,1][p-1])%3
   name=f'L{r+1}{p:02}';job=dict(page=p,reader=r+1,method=variants[m],source=src,name=name,logs=True,flat=m==1,x=[27+56*j for j in range(6)],y=off['adjusted' if m==1 else 'base'])
   if m==2:P(name+'.txt').write_text(text)
   jobs.append(job)
   queries[r].append(name+('.txt'if m==2 else '.png')+' '+src+'-ask.txt')
 for i,q in enumerate(queries):P(f'logs{i+1}.txt').write_text('\n'.join(q)+'\n')
 emit('logs.json',jobs)
 emit('logimg.json',[j for j in jobs if j['method']!='text'])
if __name__=='__main__':generate()
