"""运行 python score.py 05 output.txt 或 python score.py pilot。"""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
def distance(s,t):
    v=list(range(len(t)+1))
    for x in s:
        w=[v[0]+1]
        for j,y in enumerate(t):
            w.append(min(w[-1]+1,v[j+1]+1,v[j]+(x!=y)))
        v=w
    return v[-1]
def score(key,obs,cols):
    n=len(key)
    for j in cols:
        print(f'第{j+1}列 整串 {sum(x[j]==y[j] for x,y in zip(key,obs))}/{n}，编辑距离合计 {sum(distance(x[j],y[j]) for x,y in zip(key,obs))}')
        if len(key[0][j])<=6:
            print('同位置颜色正确',sum(a==b for x,y in zip(key,obs) for a,b in zip(x[j],y[j])),'/',n*len(key[0][j]))
    print('联合全对',sum(all(x[j]==y[j] for j in cols) for x,y in zip(key,obs)),'/',n)
if sys.argv[1]=='pilot':
    for i,groups in enumerate([[[0],[1],[2]],[[0],[1],[2,3],[4,5]],[[0],[1,4],[2],[3,5]],[[0],[1,3],[2,4]]],1):
        print('试读',i)
        key=json.loads((root/f'pilot/truth{i}.json').read_text())
        obs=[r.split() for r in (root/f'pilot/read{i}.txt').read_text().splitlines()]
        for cols in groups:score(key,obs,cols)
else:
    id=str(int(sys.argv[1])).zfill(2)
    key=json.loads((root/f'answers/{id}.json').read_text())
    obs=[['']*len(row) for row in key]
    seen=set()
    for s in Path(sys.argv[2]).read_text(encoding='utf-8-sig').splitlines():
        if not s.strip():continue
        index,*values=s.split()
        i=int(index)-1
        if i in seen or i<0 or i>=len(key) or len(values)!=len(key[i]):raise ValueError(s)
        seen.add(i)
        obs[i]=values
    score(key,obs,range(len(key[0])))
