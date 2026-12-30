from score import *
from itertools import combinations
from collections import Counter
import random
out=[]
for stage in ['R','S']:
 r=list(csv.DictReader(open(stage+'-records.csv')))
 styles=['lean18','italic','violet'] if stage=='R' else ['lean18','violet','both']
 for a,b in combinations(styles,2):
  for t in ['all','present','absent']:
   def series(v):
    return {(int(k['page']),k['q']):int(k['ok']) for k in r if k['style']==v and (t=='all'or (k['truth']=='-')==(t=='absent'))}
   x,y=series(a),series(b)
   assert x.keys()==y.keys()
   by_page=[sum(y[k]-x[k]for k in x if k[0]==p)for p in range(1,10)]
   c=Counter((x[k],y[k])for k in x)
   rng=random.Random(2674926)
   delta=sorted(100*sum(rng.choices(by_page,k=9))/len(x)for _ in range(30000))
   out.append(dict(stage=stage,a=a,b=b,task=t,n=len(x),both_ok=c[1,1],a_only=c[1,0],b_only=c[0,1],both_wrong=c[0,0],delta_pp=round(100*sum(by_page)/len(x),2),p025=round(delta[749],2),p975=round(delta[29249],2),b_wins=sum(k>0 for k in by_page),b_loses=sum(k<0 for k in by_page),by_page=' '.join(map(str,by_page))))
write('role_paired.csv',out)
