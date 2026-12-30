from pathlib import Path
import csv,json,statistics,itertools
from collections import Counter
root=Path(__file__).resolve().parent
modes=['8×14 叠加','9×15 叠加','9×15 分开']
colors=['000080','0000FF','8080FF']
rows=[]
for agent in [1,2,3]:
 key=json.loads((root/f'g{agent}.json').read_text())
 resp={int(y[0]):y[1:] for x in (root/f'g{agent}.txt').read_text().splitlines() if (y:=x.upper().split())}
 assert len(resp)==len(key)==18
 for i,b in enumerate(key,1):
  for j,(u,v) in enumerate(b['rows']):
   assert len(resp[i])==8 and all(len(a)==8 for a in resp[i]),(agent,i,resp[i])
   p,q=resp[i][2*j:2*j+2]
   if j%2:u,v,p,q=v,u,q,p
   for k,(s,t,a,c) in enumerate(zip(u,v,p,q)):
    rows.append(dict(agent=agent,block=i,row=j+1,pos=k+1,mode=b['m'],color=b['h'],black=s,blue=t,readblack=a,readblue=c,B=int(s==a),C=int(t==c),X=int(s==a and t==c),leakB=int(s!=t and a==t),leakC=int(s!=t and c==s),repeat=int(s!=t and a==c)))
def export(name,data):
 with (root/name).open('w',encoding='utf-8-sig',newline='') as f:
  fcsv=csv.DictWriter(f,fieldnames=data[0].keys());fcsv.writeheader();fcsv.writerows(data)
export('characters.csv',rows)
out=[]
for m in range(3):
 for h in colors+['all']:
  r=[d for d in rows if d['mode']==m and (d['color']==h or h=='all')]
  assert len(r)==(576 if h=='all' else 192)
  z=Counter()
  for t in r:
   for k in ['B','C','X','leakB','leakC','repeat']:z[k]+=t[k]
  n=len(r);eq=sum(t['black']==t['blue'] for t in r)
  whole=[sum(all(y[k] for y in r[j:j+8]) for j in range(0,n,8)) for k in 'BCX']
  data={'mode':modes[m],'color':h,'N':n,'K':z['B'],'blue':z['C'],'both':z['X'],'onlyK':z['B']-z['X'],'onlyBlue':z['C']-z['X'],'neither':n-z['B']-z['C']+z['X'],'different':n-eq,'KreadsBlue':z['leakB'],'blueReadsK':z['leakC'],'sameGuess':z['repeat'],'fullK':whole[0],'fullBlue':whole[1],'fullBoth':whole[2]}
  out.append(data)
  print(m,h, n,*(round(100*z[k]/n,1) for k in 'BCX'),[data[k] for k in ('onlyK','onlyBlue','neither','different','KreadsBlue','blueReadsK','sameGuess')],whole)
export('results.csv',out)
sets=[sorted((r for r in rows if r['mode']==m),key=lambda d:(d['block'],d['row'],d['pos'])) for m in range(3)]
assert all(len({(x['black'],x['blue'],x['color']) for x in v})==1 for v in zip(*sets))
for k in 'BCX':
 diffs=[v[k]-u[k] for u,v in zip(*sets[:2])]
 bs=[sum(diffs[i:i+32]) for i in range(0,576,32)]
 print(k,'net',sum(diffs),'paired',Counter(diffs),'block',Counter((b>0)-(b<0) for b in bs),'95% t approx:', [round(100*(statistics.mean(bs)+s*2.11*statistics.stdev(bs)/18**.5)/32,2) for s in [-1,1]])
for a in [1,2,3]:
 print('agent',a,[[sum(r[k] for r in rows if r['mode']==m and r['agent']==a) for k in 'BCX']for m in range(3)])
