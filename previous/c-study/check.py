from metric import *
for fn in root.glob('?[123][123].json'):
 if not fn.with_suffix('.txt').exists():continue
 key=json.loads(fn.read_text())
 import re
 ans=fn.with_suffix('.txt').read_text().strip().splitlines()
 assert len(ans)==len(key)
 assert all(re.fullmatch('[A-Z0-9?]{8}',s.upper()) for y in ans for s in y.split()[1:])
a=read('L')
for w in group(a,'step').values():
 print('wave',w[0]['step'])
 printscore(w,'cond')
 for k,g in group(w,'cond').items():
  assert len(set(r['reader'] for r in g))==1
print('question mark rate per agent')
for k,g in group(a,'reader').items(): print(k,sum(r['guessRed'].count('?')+r['guessBlue'].count('?') for r in g))
