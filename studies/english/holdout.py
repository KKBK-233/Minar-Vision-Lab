"""固定追加的抽样规则，排除原题和两份提交记录中相互重复的记录。"""
from prepare import *
from collections import Counter
import random,hashlib
def choose():
    rng=random.Random(421077)
    source={n:(src/(n+'.txt')).read_text().splitlines() for n in names}
    counts=Counter(row.partition('|')[2][:40] for n,t in source.items() if n.startswith('commits') for row in t)
    picked={}
    for n,rows in source.items():
        valid=[j for j,row in enumerate(rows,1) if j not in meta['questions'][n] and len(row.partition('|')[2].strip())>=24 and
               (n.startswith('code') or counts[row.partition('|')[2][:40]]==1)]
        picked[n]=sorted(rng.sample(valid,6))
    return picked
if __name__=='__main__':
    sel=choose()
    (p/'held.json').write_text(json.dumps(sel,indent=2))
    print(hashlib.sha256((p/'held.json').read_bytes()).hexdigest())
    assign('H',qs=sel)
