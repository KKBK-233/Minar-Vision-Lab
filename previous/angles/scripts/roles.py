from data import *
def plan():
 jobs=[]
 for p in range(1,10):
  rs=random.Random(8434741+p)
  def code():return ''.join(rs.choices(string.ascii_letters+string.digits,k=8))
  # 每列 3 道命中题，另留 6 道全无标记题。非抽查行独立。
  labels=list("ABCDEF"*3+"------")
  rs.shuffle(labels)
  ask=rs.sample(range(1,51),24)
  rows=[]
  for i in range(1,51):
   ans=labels[ask.index(i)] if i in ask else rs.choice("ABCDEF--")
   rows.append(dict(n=f'{i:03}',words=[code()for j in range(6)],tag=ans))
  examples=[dict(n='EX'+tag,words=[code()for j in range(6)],tag=tag)for tag in ['B','E','-']]
  src='R'+str(p)
  P(src+'-key.json').write_text(json.dumps(dict(examples=examples,rows=rows),indent=1))
  P(src+'-ask.txt').write_text(''.join(f'{k+1:02} {i:03}\n'for k,i in enumerate(ask)))
  for j in range(3):
   sty=['lean18','italic','violet'][([0,1,2,1,2,0,2,0,1][p-1]+j)%3]
   jobs.append(dict(stage='R',page=p,reader=j+1,source=src,name='R'+str(j+1)+str(p),style=sty))
 P('R.json').write_text(json.dumps(jobs,indent=2))
if __name__=='__main__':plan()
