"""探索性切分，判读偏差与栏目位置、局部颜色的关系。"""
from score import *
def collect(cells):
 meta={name.stem:load(name)for name in P('.').glob('P??.json')}
 s=[r.copy()for r in cells if r['task']=='full']
 for r in s:
  row=meta[r['page']]['rows'][int(r['row'])-1]['state'];idx=int(r['col'])-1
  near=[row[k]for k in [idx-1,idx+1]if 0<=k<6]
  r.update(special='yes'if int(r['accent'])>0 else 'no',contains0=int('0'in r['word']),contains1=int('1'in r['word']),edge='first'if idx==0 else 'last'if idx==5 else 'inner',violet_neighbor='all'if all(c in 'CD'for c in near)else 'none'if not any(c in 'CD'for c in near)else 'some',wave=1 if int(r['reader'])<=3 else 2)
 result=[]
 for key in ('wave','reader','col','special','contains0','contains1','edge','violet_neighbor','layout'):
  for value in sorted({r[key]for r in s}):
   z=[r for r in s if r[key]==value]
   c=Counter((r['truth'],r['answer'])for r in z)
   n=Counter(r['truth']for r in z)
   result.append(dict(by=key,level=value,**stats(z),**{'n_'+a:n[a]for a in letters},**{a+'_'+b:c[a,b]for a in letters for b in letters},B_as_D=round(100*c['B','D']/n['B'],2),D_as_B=round(100*c['D','B']/n['D'],2)))
 return result
if __name__=='__main__':
 cells,rows=score();z=collect(cells);emit('patterns',z)
 for r in z:print(r['by'],r['level'],r['pct'],r['n_B'],r['B_D'],r['B_as_D'],'reverse',r['n_D'],r['D_B'],r['D_as_B'])
