"""先按主试验选位置，再用全新的 9 页作配对复测。"""
import json,random,string
from pathlib import Path as P
r=random.Random(7890061104)
strong=[11,14,17,23,26,29]
weak=[19,25,28,32,35,37]
other=[4,9,15,22,40,48]
sample=sorted(strong+weak+other)
if __name__=='__main__':
 jobs=[]
 for p in range(1,10):
  extra=list('ABCD'*25);r.shuffle(extra)
  rows=[]
  for n in range(1,51):
   a=list('ABCD')+extra[2*n-2:2*n];r.shuffle(a)
   words=[''.join(r.choices(string.ascii_letters+string.digits,k=8)) for j in range(6)]
   rows.append(dict(n=f'{n:03}',words=words,state=''.join(a)))
  P(f'Y{p}.json').write_text(json.dumps(dict(rows=rows),indent=1))
  shift=[0,1,2,2,0,1,1,2,0][p-1]
  for k in range(3):
   jobs.append(dict(page=p,reader=k+1,name='V'+str(k+1)+str(p),dy=[0,-2,4][(k+shift)%3]))
 P('offset.json').write_text(json.dumps(jobs,indent=1))
 P('ask.txt').write_text(' '.join(f'{n:03}'for n in sample)+'\n')
