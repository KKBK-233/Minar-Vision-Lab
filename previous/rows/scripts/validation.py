from make import payload
from pathlib import Path as P
import json,random
a=[]
for p in range(1,7):
 lines,body=payload('L',p+320)
 name=f'V{p}'
 P(name+'-key.txt').write_text('\n'.join(body))
 P(name+'-page.txt').write_text('\n'.join(lines))
 rng=random.Random(71+p)
 rows=[]
 for col in [0,50]:
  for start in [2,18,34]:
   first=start+col+rng.randrange(14)
   rows.extend([first,first+1])
 P(name+'-request.txt').write_text(' '.join(f'{v:03}'for v in rows))
 for r in range(3):
  k=([0,2,1,0,1,2][p-1]+r)%3
  a.append(dict(domain='V',source=name,name=f'V{r+1}{p}',reader=r+1,page=p,style=['large','slot7','stripe7'][k],rows=rows))
P('validation.json').write_text(json.dumps(a,indent=2))
