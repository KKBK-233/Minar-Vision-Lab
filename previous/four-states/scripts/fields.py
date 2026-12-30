"""从锁定答卷派生的类别召回与定位，不声称直接做过额外问答。"""
from score import *
def csvin(s):
 with open(s+'.csv')as f:return list(csv.DictReader(f))
def summarize():
 rows=csvin('rows');cells=csvin('cells');votes=csvin('votes')
 out=[]
 for allowed in ['A','B','C','D','BD','CD']:
  y=[x for x in cells if x['task']=='full']
  tp=sum(x['truth']in allowed and x['answer']in allowed for x in y)
  fp=sum(x['truth']not in allowed and x['answer']in allowed for x in y)
  fn=sum(x['truth']in allowed and x['answer']not in allowed for x in y)
  def mask(t):return tuple(i for i,v in enumerate(t)if v in allowed)
  pos=[x for x in rows if mask(x['truth'])]
  absent=[x for x in rows if not mask(x['truth'])]
  loc=sum(mask(x['truth'])==mask(x['answer'])for x in pos)
  wrong=sum(bool(mask(x['answer']))for x in absent)
  out.append(dict(states=allowed,tp=tp,fp=fp,fn=fn,recall=round(100*tp/(tp+fn),2),precision=round(100*tp/(tp+fp),2),positive_rows=len(pos),exact_set=loc,negative_rows=len(absent),false_rows=wrong))
 emit('location',out)
 res=[]
 for task in ['full','one']:
  z=[x for x in votes if x['task']==task]
  counts=Counter(int(x['n_ok'])for x in z)
  res.append(dict(task=task,slots=len(z),**{'correct'+str(i):counts[i]for i in range(4)},wrong_agree=sum(int(x['all_same_wrong'])for x in z),tie=sum(int(x['no_majority'])for x in z),majority_bits=sum(int(x['ok'])for x in z)))
 emit('agreement',res)
 # 检查每个问法的指定格、三人组合及多数表决后的整行
 g=defaultdict(dict)
 for x in votes:
  if x['task']=='full':g[x['page'],x['row']][int(x['col'])]=x
 assert len(g)==288 and all(len(v)==6 for v in g.values())
 a=[dict(page=p,row=n,truth=''.join(v[k]['truth']for k in range(1,7)),majority=''.join(v[k]['majority']for k in range(1,7)),exact=int(all(int(v[k]['ok'])for k in v))) for (p,n),v in sorted(g.items())]
 emit('vote_rows',a)
 print('Vote rows',sum(v['exact']for v in a),len(a))
 print(P('location.csv').read_text(),P('agreement.csv').read_text())
 groups=defaultdict(list)
 for x in cells:
  if int(x['target']):groups[x['page'],x['row'],x['col']].append(x)
 assert len(groups)==288
 for k,v in groups.items():
  assert len(set(x['reader']for x in v))==len(v)==6
  assert sum(x['task']=='one'for x in v)==3
 assert set(Counter(x['truth']for x in cells if x['task']=='one').values())=={216}
if __name__=='__main__':summarize()
