# 复测固定 9x15，将三种色值按不同读者轮换
from pathlib import Path
import csv,json
root=Path(__file__).resolve().parent
colors=['000080','0000FF','8080FF']
data={h:{} for h in colors}
for reader in range(1,4):
 key=json.loads((root/f's{reader}.json').read_text())
 resp={int(y[0]):y[1:] for x in (root/f's{reader}.txt').read_text().splitlines() if (y:=x.upper().split())}
 assert len(resp)==len(key)==9
 for i,b in enumerate(key,1):
  assert len(resp[i])==8 and all(len(w)==8 for w in resp[i]),(reader,i)
  for j,(u,v) in enumerate(b['rows']):
   p,q=resp[i][2*j:2*j+2]
   if j%2:u,v,p,q=v,u,q,p
   for k,(s,t,a,c) in enumerate(zip(u,v,p,q)):
    data[b['h']][(i,j,k)]=[s,t,a,c,int(s==a),int(t==c),int(s==a and t==c),int(s!=t and a==t),int(s!=t and c==s)]
for idx in data[colors[0]]:
 assert len({tuple(data[h][idx][:2]) for h in colors})==1
with (root/'paired-colors.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['color','N','black','blue','both','blackReadsBlue','blueReadsBlack','fullBlack','fullBlue','fullBoth'])
 for h,d in data.items():
  v=list(d.values());assert len(v)==288
  z=[sum(t[i] for t in v) for i in range(4,9)]
  full=[sum(all(y[k] for y in v[j:j+8]) for j in range(0,288,8)) for k in [4,5,6]]
  w.writerow([h,len(v),*z,*full])
  print(h,z,full,[round(n/2.88,1) for n in z])
for a,b in [(colors[0],colors[1]),(colors[1],colors[2]),(colors[0],colors[2])]:
 print(a,b,'pairs',[sum(1 for i in data[a] if data[a][i][4:6]==x and data[b][i][4:6]==y) for x,y in [([0,1],[1,0]),([1,0],[0,1]),([1,1],[1,0]),([1,0],[1,1])]])
with (root/'transitions.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['from','to','blackBefore','blueBefore','blackAfter','blueAfter','count'])
 from collections import Counter
 for a,b in [('000080','8080FF'),('000080','0000FF'),('0000FF','8080FF')]:
  c=Counter(tuple(data[a][i][4:6]+data[b][i][4:6]) for i in data[a])
  for bits in __import__('itertools').product([0,1],repeat=4):
   w.writerow([a,b,*bits,c[bits]])
  print(a,b,'by block',[tuple(sum(data[b][idx][k]-data[a][idx][k] for idx in data[a] if idx[0]==j) for k in (4,5,6)) for j in range(1,10)])
