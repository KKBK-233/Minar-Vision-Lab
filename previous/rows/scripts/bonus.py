from make import payload,head,legend
from schema import template
from pathlib import Path as P
import json
a=[]
for p in range(1,7):
 lines,body=payload('L',p+53)
 P(f'M{p}-key.txt').write_text('\n'.join(body))
 P(f'M{p}-page.txt').write_text('\n'.join(lines))
 for r in range(3):
  k=([1,2,0,1,0,2][p-1]+r)%3
  a.append(dict(domain='M',source=f'M{p}',name=f'M{r+1}{p}',page=p,reader=r+1,style=['ref6','slot7','slot9'][k],rows=[7,8,23,24,42,43,64,65,80,81,95,96]))
P('bonus.json').write_text(json.dumps(a))
