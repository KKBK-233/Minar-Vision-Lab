from pathlib import Path
from collections import Counter
import itertools,json,csv
base=Path(__file__).resolve().parent
key=json.loads((base/'key.json').read_text())
reads=[]
for number in range(1,4):
    a={int(line.split()[0])-1:line.upper().split()[1:] for line in (base/f'b{number}.txt').read_text().splitlines() if line.strip()}
    assert len(a)==18
    for i in range(18):
        assert len(a[i])==8 and all(len(y)==8 for y in a[i]),(number,i,a[i])
    reads.append(a)
z=[]
for m in range(3):
    group=[]
    for i,entry in enumerate(key):
        reader=(m-entry['start'])%3
        for j,(first,second) in enumerate(entry['rows']):
            a,b=reads[reader][i][2*j:2*j+2]
            if j%2:first,second,a,b=second,first,b,a
            for k,(s,t,u,v) in enumerate(zip(first,second,a,b)):
                A=int(s==u);B=int(t==v)
                group.append(dict(mode='ABC'[m],block=i+1,reader=reader+1,row=j+1,pos=k+1,ink=s,navy=t,guess1=u,guess2=v,first=A,blue=B,both=A*B,only1=A*(1-B),only2=B*(1-A),none=(1-A)*(1-B),leak1=int(t==u and t!=s),leak2=int(s==v and t!=s)))
    z.append(group)
def save(file,rows):
    with (base/file).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
save('details.csv',list(itertools.chain(*z)))
def summary(g):
    return dict(mode=g[0]['mode'],n=len(g),**{k:sum(t[k] for t in g) for k in ['first','blue','both','only1','only2','none','leak1','leak2']},**{'full_'+k:sum(all(y[k] for y in g[j:j+8]) for j in range(0,len(g),8)) for k in ('first','blue','both')})
scores=[summary(g) for g in z]
save('summary.csv',scores)
for r in scores:
    print(r)
    print([round(100*r[k]/576,1) for k in ('first','blue','both')])
for m,n in [(0,1),(1,2),(0,2)]:
    for k in ['first','blue','both']:
        diffs=[t[k]-s[k] for s,t in zip(z[m],z[n])]
        d=[sum(diffs[i:i+32]) for i in range(0,576,32)]
        print(m,n,k,'paired',Counter(diffs),'blocks',Counter((x>0)-(x<0) for x in d))
    print('reader joint totals',[[sum(t['both'] for t in z[q] if t['reader']==r) for r in [1,2,3]] for q in [m,n]])
