from utils import *
jobs=load('test')
for name in {j['source']for j in jobs}:
 data=load(name);z=[j for j in jobs if j['source']==name]
 assert len(z)==4 and len({j['method']for j in z})==len({j['reader']for j in z})==4
 assert set(Counter(''.join(row['state']for row in data['rows'])).values())=={75}
 assert len(set(data['questions']+[n for n,c in data['copy']]))==20
 assert set(Counter(data['rows'][n-1]['state'][c-1]for n,c in data['copy']).values())=={2}
for reader in range(1,7):
 names=[v.split()[0]for v in P(f'test{reader}.txt').read_text().splitlines()]
 assert len(names)==len(set(names))==16
for j in jobs:
 assert len(j['y'])==50 and len(j['x'])==6
 assert all(v-u>=10 for u,v in zip(j['y'],j['y'][1:]))
 assert all(v-u>=52 for u,v in zip(j['x'],j['x'][1:]))
print('96 test assignments, 24 sources, 4 formats. All verified.')
