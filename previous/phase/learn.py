from utils import *
import numpy as np
def scan_score():
 raw={}
 for i in range(1,4):
  ans=collect(f's{i}.ans','ABCD',20,5)
  assert len(ans)==16;raw.update(ans)
 cells=[]
 jobs=load('scan')
 assert set(raw)=={j['name']for j in jobs}
 for j in jobs:
  p=load(j['source'])
  for n,pred in zip(p['questions'],raw[j['name']]):
   item=p['rows'][n-1]
   assert item['n']==f'{n:03}'
   for i,(t,b) in enumerate(zip(item['state'],pred)):
    x,y=j['x'][i],j['y'][n-1]
    cells.append(dict(page=j['page'],reader=j['reader'],file=j['name'],row=n,col=i+1,x=x,y=y,x32=x%32,y32=y%32,x16=x%16,y16=y%16,dx=j['dx'],dy=j['dy'],**classify(t,b)))
 assert len(cells)==4800
 dump('scan_cells',cells)
 for k in ['x16','y16','x32','y32','reader','dy','dx','truth']:
  s=agg(cells,k,['ok','group_ok','sub_ok'])
  dump('scan_'+k,s);print(k,' '.join(str(round(t['ok_pct'],1)) for t in s))
 return cells
def check_period(rows,axis):
 # 配对去除相同字符串本身的难度，再按来源页打乱三份答卷与偏移的对应关系。
 Z=np.array([x['ok']for x in rows],float).reshape(16,3,100)
 X=np.array([x[axis]for x in rows]).reshape(Z.shape)
 Z-=Z.mean(axis=1,keepdims=True)
 ps=np.arange(5,65)
 val=np.exp(2j*np.pi*X[...,None]/ps)
 proj=np.einsum('ilk,ijkp->iljp',Z,val)
 base=np.abs(np.einsum('ijjp->p',proj))/Z.size
 rng=np.random.default_rng(45018);nboot=4000
 sim=np.zeros((nboot,len(ps)),complex)
 for i in range(16):
  ix=np.argsort(rng.random((nboot,3)),axis=1)
  sim+=proj[i,np.arange(3),ix].sum(axis=1)
 sim=np.abs(sim)/Z.size
 data=[dict(period=int(p),strength_bp=round(10000*base[k],3),p_raw=round((1+(sim[:,k]>=base[k]).sum())/(nboot+1),5),p_max=round((1+(sim.max(axis=1)>=base[k]).sum())/(nboot+1),5))for k,p in enumerate(ps)]
 dump(axis+'_periods',data)
 print(axis,sorted(data,key=lambda z:-z['strength_bp'])[:4])
def learn(cells):
 # 只有位置扫描和此前四态样本进入调参。新的对照题库尚未生成。
 prev=getcsv('history')
 fit=[]
 for i in range(32):
  def neighborhood(z):
   def sample(j):return [int(r['ok']) for r in z if int(r['y'])%32==j%32]
   a=sample(i);b=sample(i-1)+sample(i+1)
   return (mean(a)*.68+mean(b)*.32) if a else mean(b)
  s=neighborhood(cells);h=neighborhood(prev)
  fit.append(dict(y32=i,scan=s,history=h,utility=s*.70+h*.30))
 dump('fit',fit)
 f=[d['utility'] for d in fit]
 # 所有行使用相同的位置表，不能根据测试字串和答案改布局。
 def dp(pen,disp,maxdisp,mingap,maxgap):
  states={0:(0,[])}
  for i in range(50):
   new={}
   for d in range(-maxdisp,maxdisp+1):
    y=49+11*i+d
    if y<47 or y>592:continue
    options=[]
    for prev,(v,path) in states.items():
     gap=y-prev if path else 11
     if mingap<=gap<=maxgap:
      options.append((v+f[y%32]-pen*(gap==10)-disp*abs(d),path+[y]))
    if options:new[y]=max(options)
   states=new
  return max(states.values())[1]
 base=[49+11*i for i in range(50)]
 bench={'baseline':base}
 for d in range(-2,5):bench['offset'+str(d)]=[y+d for y in base]
 for pen in [0,.01,.025,.05,.08]:
  bench['pen'+str(pen)]=dp(pen,.001,6,10,13)
 for k,y in bench.items():
  print(k,round(mean(f[u%32]for u in y)*100,2),Counter(np.diff(y)),y[:8])
 # 预先给 10px 的行距 2.5 个百分点惩罚，留意局部笔画紧贴的风险。
 plan=bench['pen0.025']
 print('y',plan)
 P('policy.json').write_text(json.dumps(dict(base=base,adjusted=plan,proposals=bench),indent=1))
if __name__=='__main__':
 cells=scan_score()
 for axis in 'yx':check_period(cells,axis)
 learn(cells)
