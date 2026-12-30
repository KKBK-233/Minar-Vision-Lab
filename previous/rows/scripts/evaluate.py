import json,sys,csv,statistics
from pathlib import Path as P
from collections import Counter, defaultdict
from itertools import combinations
def write(path,rows):
 if not rows:return
 with open(path,'w',newline='')as f:
  cw=csv.DictWriter(f,fieldnames=rows[0])
  cw.writeheader();cw.writerows(rows)
def parse(phase='plan',partial=False):
 jobs=json.loads(P(phase+'.json').read_text())
 records=[]
 for d in jobs:
  n=d['name']
  file=P(n+'.txt')
  if not file.exists() and partial:continue
  answers=[r.split()for r in file.read_text().splitlines()if r.strip()]
  assert [int(row[0])for row in answers]==d['rows'],n
  src=[row.split()[1:] for row in P(d['source']+'-key.txt').read_text().splitlines()]
  for a in answers:
   j=int(a[0]);pred=a[1:];ref=src[j-1];random=d['domain']=='R'
   assert len(pred)==len(ref),(n,j,a)
   assert all(len(s)==8 for s in (pred if random else pred[3:4])),(n,j,pred)
   def exact(row):return sum(x==y for x,y in zip(pred,row))
   def match(row):
    if random:return sum(x==y for s,t in zip(pred,row) for x,y in zip(s,t))
    return exact(row)
   sims=[match(row) for row in src]
   target=sims[j-1];mx=max(sims);best=j if target==mx else sims.index(mx)+1
   near=max(sims[j-2],sims[j]);cutoff=24 if random else 5
   shift=int(near>target and near>=cutoff)
   hit=(j-1 if sims[j-2]>=sims[j] else j+1) if shift else 0
   adjacent=sum(int(val!=ref[k]and(val==src[j-2][k] or val==src[j][k])) for k,val in enumerate(pred))
   fields=exact(ref)
   other_ok=int(all(x==y for k,(x,y) in enumerate(zip(ref,pred)) if k!=3)) if not random else 0
   s=''.join(ref)if random else ref[3]
   t=''.join(pred)if random else pred[3]
   chars=sum(x==y for x,y in zip(s,t))
   row=dict(phase=phase,domain=d['domain'],style=d['style'],page=d['page'],reader=d['reader'],name=n,line=j,ref=' '.join(ref),read=' '.join(pred),all_ok=int(ref==pred),other_ok=other_ok,exact_strings=fields if random else int(s==t),n_strings=6 if random else 1,correct_chars=chars,n_chars=len(s),shift=shift,shift_to=hit,closest=best,closest_score=mx,target_score=target,adjacent_fields=adjacent,closest_is_neighbor=int(abs(j-best)==1),case_err=sum(x!=y and x.lower()==y.lower()for x,y in zip(s,t)),zeroO=sum(x+y in ['0O','O0']for x,y in zip(s,t)),fields=fields,pattern=''.join(str(int(x==y)) for x,y in zip(ref,pred)))
   records.append(row)
 return records
def summary(rows,by):
 groups=defaultdict(list)
 for r in rows:groups[tuple(r[k]for k in by)].append(r)
 out=[]
 for key,s in sorted(groups.items()):
  d=dict(zip(by,key));d['n_rows']=len(s)
  for col in ['all_ok','other_ok','shift','closest_is_neighbor','adjacent_fields','exact_strings','n_strings','correct_chars','n_chars','case_err','zeroO']:
   d[col]=sum(r[col]for r in s)
  d['string_pct']=round(100*d['exact_strings']/d['n_strings'],2)
  d['char_pct']=round(100*d['correct_chars']/d['n_chars'],2)
  d['all_pct']=round(100*d['all_ok']/len(s),2)
  d['char_errors_on_shifted_rows']=sum(r['n_chars']-r['correct_chars']for r in s if r['shift'])
  d['char_errors_else']=d['n_chars']-d['correct_chars']-d['char_errors_on_shifted_rows']
  out.append(d)
 return out
def paired(rows):
 out=[]
 for phase in set(d['phase']for d in rows):
  for dom in 'RLPMV':
   pool=[d for d in rows if d['domain']==dom and d['phase']==phase]
   styles=[c for c in ['white','gray','tint','large','usual','flip','move','ref6','slot7','slot9','stripe7'] if any(r['style']==c for r in pool)]
   for v,w in combinations(styles,2):
    def view(c):return {(d['page'],d['line']):d for d in pool if d['style']==c}
    a,b=view(v),view(w)
    assert a.keys()==b.keys()
    for metric in ['shift','all_ok','strings','chars']:
     ds=Counter();pages=Counter()
     for k in a:
      def seq(t):
       if metric=='strings':return [int(x)for x in (t['pattern'] if dom=='R' else t['pattern'][3])]
       if metric=='chars':
        extract=(lambda field:t[field].replace(' ','')) if dom=='R' else (lambda field:t[field].split()[3])
        return [int(x==y)for x,y in zip(extract('ref'),extract('read'))]
       return [t[metric]]
      ds.update(zip(seq(a[k]),seq(b[k])))
      pages[k[0]]+=sum(seq(b[k]))-sum(seq(a[k]))
     out.append(dict(phase=phase,domain=dom,a=v,b=w,metric=metric,both=ds[1,1],a_only=ds[1,0],b_only=ds[0,1],neither=ds[0,0],page_deltas=' '.join(str(x)for x in pages.values()),b_higher=sum(v>0 for v in pages.values()),equal=sum(v==0 for v in pages.values()),b_lower=sum(v<0 for v in pages.values())))
 return sorted(out,key=lambda r:(r['phase'],r['domain'],r['a'],r['b'],r['metric']))
def select(rows,domain):
 stats=summary([r for r in rows if r['domain']==domain and r['style']in ['tint','gray']],['style'])
 return max(stats,key=lambda d:(d['exact_strings'if domain=='R'else'all_ok'],-d['shift'],d['style']=='tint'))['style']
if __name__=='__main__':
 partial='partial'in sys.argv
 rows=parse('plan',partial)
 if P('confirm.json').exists():rows+=parse('confirm',partial)
 for phase in ('position','bonus','validation'):
  if P(phase+'.json').exists(): rows+=parse(phase,partial)
 if not partial:
  write('records.csv',rows)
  for field in [[],['page'],['reader']]:
   write(('by_'+field[0]if field else 'results')+'.csv',summary(rows,['phase','domain','style']+field))
  write('paired.csv',paired(rows))
 for d in summary(rows,['phase','domain','style']):
  print(d['phase'],d['domain'],d['style'],'n',d['n_rows'],'shift',d['shift'],'closest',d['closest_is_neighbor'],'adj',d['adjacent_fields'],'whole',d['all_ok'],'nonID',d['other_ok'],'strings',d['exact_strings'],'chars%',d['char_pct'],'miscerr',d['char_errors_else'])
