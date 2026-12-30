from score import *
def assess(phase,partial=False):
 out=[]
 for d in load(phase+'.json'):
  pre=d['source'];name=d['name'];vals=[s.split() for s in read(pre+'-rows.txt').splitlines()]
  answer=P(name+'.ans')
  if not answer.exists()and partial:continue
  rows=[s.split()for s in answer.read_text().splitlines() if s.strip()]
  truth=load(pre+'-key.json')
  assert len(rows)==len(truth)==24,(name,len(rows))
  real={x[0]:x[4]for x in vals}
  for pred,target in zip(rows,truth):
   q=target['q'];assert pred[0]==q,(name,q,pred)
   p=' '.join(pred[1:]);ref=target['answer'];type_=target['kind'] if phase=='K' else q[0]
   fields=dict(name=name,stage=phase,page=d['page'],reader=d['reader'],style=d['style'],task=type_,q=q,input=target['ask'],answer=ref,read=p,ok=int(ref==p))
   lead=pred[1] if len(pred)>1 else ''
   if phase=='K':
    fields.update(decoy=target['decoy'],pair=target['pair'],position=target['pos'],found=int(lead==target['row'])if target['row'] else '',picked_decoy=int(lead==target['decoy'])if target['decoy']else '',said_NA=int(p=='NA'),false_accept=int(type_=='absent' and p!='NA'))
   else:
    if type_=='A':
     fields.update(flag=int(lead==ref.split()[0]),status=int(len(pred)==3 and pred[2]==ref.split()[1]),exact_id='',index_return='')
    else:
     expected=real[ref];got=real.get(p,'')
     assert expected!='--------'
     fields.update(flag='',status='',exact_id=int(got==expected),index_return=got)
   out.append(fields)
 return out
def summarize(data,sub=''):
 keys=['stage','style','task']+([sub]if sub else [])
 stats=[]
 for group in sorted(set(tuple(row[x] for x in keys)for row in data)):
  spec=dict(zip(keys,group))
  rows=[r for r in data if all(r[k]==v for k,v in spec.items())]
  spec['n']=len(rows);spec['ok']=sum(r['ok']for r in rows)
  for metric in ['found','picked_decoy','said_NA','false_accept','flag','status','exact_id']:
   valid=[row[metric] for row in rows if row.get(metric,'')!='']
   spec[metric]=sum(valid)if valid else ''
  stats.append(spec)
 return stats
def compare(rows):
 for phase in sorted(set(r['stage'] for r in rows)):
  pool=[r for r in rows if r['stage']==phase]
  styles=['upright','lean10','italic']if phase=='K'else['upright','prefix','flag']
  for a,b in combinations(styles,2):
   for mode in sorted(set(r['task']for r in pool)):
    data=lambda v:{(r['page'],r['q']):r['ok']for r in pool if r['style']==v and r['task']==mode}
    x,y=data(a),data(b)
    assert x.keys()==y.keys()
    c=Counter((x[t],y[t]) for t in x)
    diff=Counter()
    for p in x:diff[p[0]]+=y[p]-x[p]
    yield dict(stage=phase,task=mode,a=a,b=b,both=c[1,1],a_only=c[1,0],b_only=c[0,1],neither=c[0,0],by_page=' '.join(map(str,diff.values())))
if __name__=='__main__':
 partial='partial'in sys.argv
 rows=[]
 for s in ['K','J']:
  z=assess(s,partial);rows+=z
  if not partial:write(s+'-records.csv',z)
 for d in summarize(rows):
  print(' '.join(str(x) for x in d.values() if x!=''))
 if not partial:
  write('extra.csv',summarize(rows));write('extra_by_reader.csv',summarize(rows,'reader'));write('extra_by_page.csv',summarize(rows,'page'));write('extra_paired.csv',list(compare(rows)))
