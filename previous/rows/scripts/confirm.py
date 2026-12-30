import json
from pathlib import Path as P
from make import jobs,issue
from evaluate import parse,select
base=parse('plan')
jobs.clear()
for d in 'RL':
 pick=select(base,d)
 print(d,'candidate',pick)
 for p in range(7,10):
  issue(d,p,['white',pick,'large'],(p+(1 if d=='L' else 0))%3)
P('confirm.json').write_text(json.dumps(jobs,indent=2))
