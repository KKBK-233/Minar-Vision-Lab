from utils import *
from grade import effect
def grading():
 data=[];answers={}
 for i in range(1,4):
  lines=[s.split()for s in P(f'l{i}.ans').read_text().splitlines()if s.strip()]
  assert len(lines)==12
  for name,*a in lines:
   assert name.startswith(f'L{i}')and name not in answers and len(a)==22,(name,a)
   answers[name]=a
 for job in load('logs'):
  p=load(job['source']);name=job['name']
  for idx,(a,target)in enumerate(zip(answers[name],p['questions'])):
   t=target['answer'];task=target['task']
   record=dict(page=job['page'],reader=job['reader'],method=job['method'],file=name,row=idx+1,task=task,ask=target['ask'],truth=t,read=a,ok=int(a==t),event='',code='',chars='',indexed_ID='')
   if task=='A':record.update(event=int(t[0]==a[:1]),code=int(t[1:]==a[1:]))
   elif task=='D':record.update(chars=sum(u==v for u,v in zip(a,t)))
   else:
    real={r['n']:r['words'][3]for r in p['rows']}
    record.update(indexed_ID=int(real.get(a)==real[t]))
   data.append(record)
 assert len(data)==792
 dump('log_details',data)
 sums=[]
 for m in ['base','combined','text']:
  sub=[u for u in data if u['method']==m];rec=dict(method=m,total=len(sub),ok=sum(d['ok']for d in sub))
  for t in 'ABCD':
   z=[u for u in sub if u['task']==t]
   rec[t+'_total']=len(z);rec[t]=sum(u['ok']for u in z)
  for fld in ['event','code','chars','indexed_ID']:rec[fld]=sum(x[fld]for x in sub if x[fld]!='')
  sums.append(rec)
 dump('log_results',sums)
 dump('log_by_reader',agg(data,'method reader task'))
 dif=[]
 for label in ['all','read','A','B','C','D']:
  z=[v for v in data if label=='all' or v['task']==label or label=='read' and v['task']!='D']
  # 仅将原图与新图进行配对比较。
  dif+=effect(label,z,[('base','combined')])
 dump('log_effects',dif)
 for f in ['log_results','log_effects']:print(P(f+'.csv').read_text())
if __name__=='__main__':grading()
