from data import *
from collections import Counter
def pairs():
 jobs=[]
 for p in range(1,10):
  src=f'K{p}'
  r=random.Random(7463892+p);lines,values=payload('L',91000+p)
  rows=[row.split()for row in values]
  slots=list(range(100));r.shuffle(slots)
  pairs=['O0','Il','1l','8B','5S','Kk','Vv','mn']
  blanks=slots[32:46]
  for i in blanks:rows[i][4]='--------'
  tasks=[]
  for j in range(8):
   k=slots[j];answer=rows[k]
   tasks.append(dict(kind='plain',ask=answer[4],row=answer[0],answer=' '.join([answer[0],answer[5]]),decoy='',pos='',pair=''))
  for j in range(16):
   k=slots[8+j];target=rows[k]
   false=rows[slots[24+j]]if j<8 else target
   pair=pairs[j%8]
   one,two=r.sample(pair,2)
   pos=(3*j+p-1)%8
   base=target[4]
   asked=base[:pos]+one+base[pos+1:]
   wrong=base[:pos]+two+base[pos+1:]
   if j<8:target[4]=asked
   false[4]=wrong
   tasks.append(dict(kind='twin'if j<8 else 'absent',ask=asked,row=target[0]if j<8 else'',answer=' '.join([target[0],target[5]])if j<8 else 'NA',decoy=false[0],pos=pos+1,pair=pair))
  r.shuffle(tasks)
  ids={t[4]for t in rows if t[4]!='--------'}
  assert len(ids)==86
  for j,d in enumerate(tasks):
   d['q']=f'{j+1:02}'
   distances=Counter(sum(a!=b for a,b in zip(d['ask'],v)) for v in ids)
   assert distances[0]==(d['kind']!='absent')and distances[1]==(d['kind']!='plain')
  compact=[' '.join(t)for t in rows]
  data=lines[:3]+[a+' | '+b for a,b in zip(compact[:50],compact[50:])]
  P(src+'-rows.txt').write_text('\n'.join(compact))
  P(src+'-page.txt').write_text('\n'.join(data))
  P(src+'-ask.txt').write_text(''.join(t['q']+' '+t['ask']+'\n'for t in tasks))
  P(src+'-key.json').write_text(json.dumps(tasks,indent=2))
  for j in range(3):
   sty=['upright','lean10','italic'][([1,2,0,1,0,2,0,2,1][p-1]+j)%3]
   jobs.append(dict(stage='K',page=p,reader=j+1,source=src,name='K'+str(j+1)+str(p),style=sty))
 P('K.json').write_text(json.dumps(jobs))
if __name__=='__main__':
 from collections import Counter
 pairs()
