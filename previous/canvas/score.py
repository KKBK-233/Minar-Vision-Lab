"""盲答判分与按页配对分析。"""
from utils import *
from create import profile
import numpy as np,sys
groups={'A':['small','ref','large'],'B':['white','marked','gray'],'C':['origin','inside','extend']}
def score(k):
 n=25 if k=='C'else 24
 forecasts={int(q['row']):q['group']for q in getcsv('prediction')}
 ans={}
 for i in [1,2,3]:
  part=collect(f'{k}{i}.ans','ABCD',n,6)
  assert len(part)==12 and all(v[:2]==k+str(i)for v in part)
  ans.update(part)
 data=[];rows=[];jobs=load(k);assert set(ans)==set(x['name']for x in jobs)
 for g in jobs:
  raw=load(g['source'])
  for number,pred in zip(raw['ask'],ans[g['name']]):
   target=raw['rows'][number-1]['state']
   y=g['y'][number-1]+g['top']
   case={t:g[t]for t in ['stage','method','w','h','reader','page','name','top','left','edge']}
   case.update(row=number,y=y,mod=y%32,local_y=y-g['top'],group=forecasts[number] if k=='C'else 'all')
   rows.append(dict(**case,truth=target,answer=pred,ok=int(pred==target)))
   for j,(t,b)in enumerate(zip(target,pred)):
    data.append(dict(**case,col=j+1,**classify(t,b)))
 assert len(data)==n*6*36
 for p in range(1,13):
  z=[v for v in jobs if v['page']==p]
  assert len(z)==len({v['reader']for v in z})==len({v['method']for v in z})==3
 dump(k+'_cells',data);dump(k+'_rows',rows)
 for keys in ['method','method reader','method mod','method page','method group','method truth']:
  t=agg(data,keys,['ok','group_ok','sub_ok'])
  if keys=='method':print(k,t)
  dump(k+'_'+keys.replace(' ','_'),t)
 dump(k+'_rowstats',agg(rows,'method'))
 return data,rows
def interval(value,sizes):
 rng=np.random.default_rng(35029)
 ix=rng.integers(0,len(value),size=(20000,len(value)))
 return np.round(np.percentile(value[ix].sum(axis=1)/sizes[ix].sum(axis=1),[2.5,97.5]),3)
def effects(k,data,rows):
 out=[]
 a,b,c=groups[k]
 for label,d in [('cell',data),('row',rows)]:
  for g in (['all','benefit','cost','other'] if k=='C'else ['all']):
   part=[x for x in d if g=='all'or x['group']==g]
   for before,after in [(a,b),(a,c),(b,c)]:
    def get(m):return {(x['page'],x['row'],x.get('col',0)):x['ok']for x in part if x['method']==m}
    x,y=get(before),get(after);assert x.keys()==y.keys()
    N=np.array([sum(key[0]==p for key in x) for p in range(1,13)])
    diff=np.array([sum(y[key]-x[key]for key in x if key[0]==p)for p in range(1,13)])
    lo,hi=interval(diff*100,N)
    out.append(dict(unit=label,group=g,before=before,after=after,n=len(x),a=sum(x.values()),b=sum(y.values()),diff_pp=round(100*sum(diff)/len(x),3),low=lo,high=hi,wins=int(sum(diff>0)),losses=int(sum(diff<0)),page_delta=' '.join(map(str,diff))))
 dump(k+'_effects',out)
def analysis(k,data):
 # 以旧实验 32 个纵向组的正确率为外部模板，不用这批答卷挑相位。
 hist=np.array(profile())
 peaks=[];sweep=[];shifts=[];preds=[]
 for m in groups[k]:
  obs=[r for r in data if r['method']==m]
  y=np.array([r['y'] for r in obs]).reshape(12,-1)
  z=np.array([r['ok'] for r in obs],float).reshape(y.shape)
  h=obs[0]['h'];local=y-obs[0]['top'];ratio=h/603
  def center(t):return t-t.mean(axis=1,keepdims=True)
  z=center(z)
  def corr(x):return round(float(np.corrcoef(z.ravel(),center(x).ravel())[0,1]),5)
  def cv(T):
   # 单一来源页留出，两对正余弦，预测该页中心化正确率。
   vals=[center(f(2*np.pi*y*n/T))for n in (1,2)for f in (np.sin,np.cos)]
   X=np.stack(vals,axis=-1)
   XtX=np.einsum('pij,pik->pjk',X,X)
   Xty=np.einsum('pij,pi->pj',X,z)
   coef=np.array([np.linalg.solve(XtX.sum(axis=0)-u,Xty.sum(axis=0)-v)for u,v in zip(XtX,Xty)])
   fit=np.einsum('pij,pj->pi',X,coef)
   return 100*(z*z-(z-fit)**2).mean(axis=1)
  for d in range(32):
   shifts.append(dict(method=m,add=d,corr=corr(hist[(y+d)%32])))
  # 频谱连续扫 10 到 45 像素，并列明两个假设的精确频率。
  def strength(T):
   c=(z*np.exp(2j*np.pi*y/T)).mean()
   return round(2*abs(c)*100,4)
  for t in np.arange(200,901)/20:
   sweep.append(dict(method=m,period=t,amplitude=round(strength(t),4)))
  def best(a,b):
   return max((v for v in sweep if v['method']==m and a<=v['period']<=b),key=lambda x:x['amplitude'])['period']
  def align():
   return max([x for x in shifts if x['method']==m],key=lambda v:v['corr'])['add']
  fixed=cv(32);prop=cv(32*ratio)
  base=hist[y%32];rel=hist[local%32]
  # 单元均方误差的百分点差，正数表示固定像素或按画布原点的预测更好。
  gain=(100*((z-center(rel))**2-(z-center(base))**2)).mean(axis=1)
  delta=fixed-prop
  L,U=interval(delta,np.ones(12))
  LL,UU=interval(gain,np.ones(12))
  old=np.array([mean(x['ok']for x in obs if x['mod']==q)for q in range(32)])
  p=dict(method=m,w=obs[0]['w'],h=h,top=obs[0]['top'],n=len(obs),peak_short=best(10,22),peak_long=best(23,45),at16=strength(16),at32=strength(32),scaled16=round(16*ratio,3),scaled32=round(32*ratio,3),atScaled16=strength(16*ratio),atScaled32=strength(32*ratio),phase_add=align(),corr_abs=corr(base),corr_local=corr(rel),profile_abs=round(float(np.corrcoef(hist,old)[0,1]),3),profile_local=round(float(np.corrcoef(hist[(np.arange(32)-obs[0]['top'])%32],old)[0,1]),3),cv_fixed=round(fixed.mean(),3),cv_scaled=round(prop.mean(),3),diff=round(delta.mean(),3),lo=L,hi=U,origin_adv=round(gain.mean(),3),lower=LL,upper=UU)
  print(p);peaks.append(p)
  for j in range(12):preds.append(dict(method=m,page=j+1,fixed=fixed[j],scaled=prop[j],origin_adv=gain[j]))
 dump(k+'_signals',peaks);dump(k+'_periods',sweep);dump(k+'_shifts',shifts);dump(k+'_cv',preds)
if __name__=='__main__':
 for k in sys.argv[1:]or list(groups):
  data,rows=score(k)
  effects(k,data,rows)
  analysis(k,data)
