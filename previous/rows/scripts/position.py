from make import payload,head,legend
from schema import template
from pathlib import Path as P
import json
a=[]
for p in range(1,7):
 lines,body=payload('L',p+76)
 for r in range(3):
  k=([2,0,1,0,2,1][p-1]+r)%3
  order=[0,50,10][k]
  shifted=body[order:]+body[:order]
  name=f'P{r+1}{p}'
  P(name+'-key.txt').write_text('\n'.join(body))
  P(name+'-page.txt').write_text('\n'.join(lines[:3]+[s+' | '+t for s,t in zip(shifted[:50],shifted[50:])]))
  a.append(dict(domain='P',source=name,name=name,page=p,reader=r+1,style=['usual','flip','move'][k],origin=order,rows=[7,8,30,31,42,43,64,65,80,81,90,91]))
P('position.json').write_text(json.dumps(a,indent=2))
