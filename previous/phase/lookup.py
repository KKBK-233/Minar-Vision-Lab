"""新样本，检验以事件类别为条件的行定位。"""
from scan import emit,words,abc
from utils import *
def newdata():
 rng=random.Random(3905471); ri=rng.randint; pick=rng.choice
 out=[]; y=load('policy')
 tags=['OK','RETRY','CACHE','ALERT']
 variants=['base','combined','prefix']
 for page in range(1,13):
  source=f'Q{page:02}'; rows=[];question=[]
  for j in range(10):
   # 每组至少两种事件只出现一次，去掉只靠找出唯一稀有类就能解题的组。
   while True:
    states=rng.choices(abc,k=5)
    singles=[s for s in abc if states.count(s)==1]
    if len(singles)>=2:break
   correct=pick(singles)
   for tag in states:
    fields=[f'{ri(0,23):02}:{ri(0,59):02}:{ri(0,59):02}',pick('fra tok sea syd ams lon chi lax'.split())+f'-r{ri(1,96):03}','/'+pick('auth send sync load blob push cart save ping list post edit'.split())+f'/{ri(10,99)}',words(rng,1)[0],str(pick([200,201,204,301,304,400,401,403,404,409,429,502,503,504]))+f'/{ri(1000,9999)}',f'{ri(10000,99999)}KiB']
    assert all(len(t)==8 for t in fields)
    rows.append(dict(n=f'{len(rows)+1:03}',state='AAA'+tag+'AA',words=fields))
   row=rows[j*5+states.index(correct)]
   question.append(dict(ask=f'{5*j+1:02}-{5*j+5:02}='+tags[abc.index(correct)],n=row['n'][1:],code=row['words'][4][:3],key=row['words'][3],tag=correct))
  assert len(set(x['words'][3] for x in rows))==50
  emit(source+'.json',dict(rows=rows,questions=question))
  for i in range(3):
   m=(i+[1,0,2,2,0,1,0,1,2,1,2,0][page-1])%3
   job=dict(page=page,name=f'Q{i+1}{page:02}',reader=i+1,source=source,method=variants[m],flat=m!=0,prefix=m==2,logs=True,x=[27+56*j for j in range(6)],y=y['base'if m==0 else 'adjusted'])
   out.append(job)
 for i in range(1,4):
  data=[x for x in out if x['reader']==i]
  assert Counter(x['method']for x in data)=={m:4 for m in variants}
  P(f'find{i}.txt').write_text(''.join(d['name']+' '+' '.join(q['ask']for q in load(d['source'])['questions'])+'\n' for d in data))
 emit('lookup.json',out)
if __name__=='__main__':newdata()
