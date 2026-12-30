from score import *
rows=[]
for job in load('S.json'):
 src=job['source'];data=load(src+'-key.json')['rows']
 questions=read(src+'-ask.txt').splitlines()
 name=job['name']
 a=read(name+'.ans').strip().splitlines()
 assert len(a)==len(questions)==24
 for q,y in zip(questions,a):
  num,n=q.split();num2,pred=y.split()
  assert num==num2 and pred in list('ABCDEF-'),(name,num,num2,pred)
  ref=data[int(n)-1]['tag']
  rows.append(dict(name=name,reader=job['reader'],page=job['page'],style=job['style'],q=num,n=n,truth=ref,read=pred,ok=int(ref==pred),miss=int(ref!='-' and pred=='-'),false_flag=int(ref=='-' and pred!='-'),wrong_col=int(ref!='-' and pred!='-' and ref!=pred)))
def stats(rows,extra=''):
 keys=['style']+([extra]if extra else[])
 for values in sorted(set(tuple(r[k]for k in keys)for r in rows)):
  z=[r for r in rows if all(r[k]==v for k,v in zip(keys,values))]
  yield dict(**dict(zip(keys,values)),n=len(z),correct=sum(r['ok']for r in z),yes=sum(r['truth']!='-' for r in z),right_slot=sum(r['ok']for r in z if r['truth']!='-'),miss=sum(r['miss']for r in z),wrong_col=sum(r['wrong_col']for r in z),no=sum(r['truth']=='-'for r in z),false_flag=sum(r['false_flag']for r in z))
write('S-records.csv',rows)
write('dense_summary.csv',list(stats(rows)))
for key in ('page','reader'):write('dense_'+key+'.csv',list(stats(rows,key)))
print(read('dense_summary.csv'))
