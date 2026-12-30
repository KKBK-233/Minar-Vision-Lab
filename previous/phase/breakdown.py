"""事后检查图例切换与读者个体差异，正式主结果始终保留全部回答。"""
from grade import *
from itertools import permutations
cells,rows,words=read_test()
out=[]
for j in load('test'):
 page=j['name']
 z=[r for r in cells if r['file']==page]
 original=sum(t['ok']for t in z)
 swapped=sum({'A':'B','B':'A','C':'C','D':'D'}[t['answer']]==t['truth']for t in z)
 max_ok=original;mp='ABCD'
 for perm in permutations('ABCD'):
  hit=sum(perm['ABCD'.index(t['answer'])]==t['truth']for t in z)
  if hit>max_ok:max_ok=hit;mp=''.join(perm)
 out.append(dict(file=page,reader=j['reader'],page=j['page'],method=j['method'],index=int(page[2:]),position_in_block=(int(page[2:])-1)%8+1,correct=original,A_B_swapped=swapped,oracle=max_ok,oracle_order=mp))
dump('mapping_checks',out)
for t in out:
 if t['oracle']-t['correct']>10:print(t)
sums=[]
for unit,s in [('cell',cells),('row',rows),('word',words)]:
 for reader in range(1,7):
  rec=dict(unit=unit,reader=reader)
  for m in methods:
   z=[t for t in s if t['method']==m and t['reader']==reader]
   rec[m]=round(mean(t['ok']for t in z)*100,2)
  sums.append(rec)
dump('by_reader',sums);print(P('by_reader.csv').read_text())
z=[]
for m in methods:
 for t in 'ABCD':
  counts=Counter(c['answer']for c in cells if c['truth']==t and c['method']==m)
  samples=[w for w in words if w['method']==m and w['state']==t]
  z.append(dict(method=m,truth=t,**{k:counts[k]for k in 'ABCD'},word_n=len(samples),copied=sum(w['ok']for w in samples),chars=sum(w['chars']for w in samples)))
dump('confusions',z);print(P('confusions.csv').read_text())
