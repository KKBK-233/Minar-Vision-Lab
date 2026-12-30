from utils import *
import numpy as np
data=getcsv('C_cells')
out=[]
for x in getcsv('prediction'):
 row=int(x['row'])
 res=dict(row=row,group=x['group'],predict_pp=100*float(x['d']))
 for k in ('origin','inside','extend'):
  z=[int(t['ok'])for t in data if int(t['row'])==row and t['method']==k]
  assert len(z)==36
  res[k]=sum(z)
  if k!='origin':res[k+'_pp']=100*(res[k]-res['origin'])/36
 out.append(res)
dump('C_profile',out)
for b in ['inside_pp','extend_pp']:
 print(b,np.corrcoef([x['predict_pp']for x in out],[x[b]for x in out])[0,1])
 for g in ['benefit','cost']:
  z=[q for q in out if q['group']==g]
  print(g,[(q['row'],q['origin'],q[b[:-3]]) for q in z])
