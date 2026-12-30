"""用上一轮独立校准表在相隔 16 px 的位置做事前方向预测，检验 32 px 是否带来额外信息。"""
from score import *
def predict(k):
 hist=np.array(profile())
 folded=(hist+np.roll(hist,16))/2
 better=hist>folded
 out=[]
 for m in groups[k]:
  s=[r for r in getcsv(k+'_cells') if r['method']==m]
  idx=np.array([int(t['y'])%32 for t in s]).reshape(12,-1)
  z=np.array([int(t['ok'])for t in s]).reshape(idx.shape)
  acc=(z-hist[idx])**2
  acc16=(z-folded[idx])**2
  adv=(acc16-acc).mean(axis=1)*100
  lo,hi=interval(adv,np.ones(12))
  pos=better[idx];neg=~pos
  v1=(pos*z).sum(axis=1);v2=(neg*z).sum(axis=1)
  rng=np.random.default_rng(429301)
  ix=rng.integers(0,12,(20000,12))
  def diff(ind):return 100*(v1[ind].sum(axis=-1)/pos.sum(axis=1)[ind].sum(axis=-1)-v2[ind].sum(axis=-1)/neg.sum(axis=1)[ind].sum(axis=-1))
  a,b=np.percentile(diff(ix),[2.5,97.5])
  count=None
  if k!='C':
   q=np.array([np.mean(z[idx==v])for v in range(32)])
   count=sum((q[:16]-q[16:])*(hist[:16]-hist[16:])>0)+.5*sum(q[:16]==q[16:])
   assert pos.sum()==neg.sum()
  out.append(dict(method=m,n_high=pos.sum(),n_low=neg.sum(),high_ok=v1.sum(),low_ok=v2.sum(),advantage=round(diff(np.arange(12)),3),lower=round(a,3),upper=round(b,3),pair_wins=count,mse_adv=round(adv.mean(),4),mse_lo=lo,mse_hi=hi))
 dump(k+'_split',out)
if __name__=='__main__':
 for k in sys.argv[1:]or list(groups):predict(k)
