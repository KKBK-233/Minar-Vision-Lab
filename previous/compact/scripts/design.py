import random,json,string
from pathlib import Path as P
cases={'base':[8,14,0,0],'mid':[7,12,0,0],'swap':[7,12,1,0],'color':[7,12,1,1],'tiny':[6,11,1,0],'tint':[6,11,1,1]}
legend="0 O Q o  1 I l i  2 Z  5 S  8 B  6 G  9 g  U V  c C  rn"
def blocks(r):
 rng=random.Random(10331+r)
 for i in range(3):
  def cell():
   return ''.join(rng.choices(string.ascii_letters+string.digits,k=8))
  yield ['%02d '%j+' '.join(cell()for _ in range(6)) for j in range(1,36)]
index=[]
for r,cond in enumerate([['base','mid','swap'],['color','tiny','tint']]):
 for i,page in enumerate(blocks(r)):
  src=f'page{r+1}{i+1}.txt'
  P(src).write_text('\n'.join([legend]+page))
  for j in range(3):
   k=(j+i)%3
   index.append(dict(name=f'{chr(65+r)}{j+1}{i+1}',reader=j+1,page=i+1,trial=r+1,case=cond[k],style=cases[cond[k]],src=src,rows=[3,4,9,10,17,18,24,25,32,33]))
P('index.json').write_text(json.dumps(index))
# 每页两列日志。左列 01–50，右列 51–100，行号按列排列。
def logs(r,i):
 rng=random.Random(815031+r*180+i)
 ri=rng.randint
 pick=rng.choice
 def log(k):
  code=''.join(rng.choices(string.ascii_letters+string.digits,k=8))
  region=pick(('tok','sea','lax','chi','fra','ams','syd','lon'))
  path=pick(['auth','recv','blob','sync','list','send','ping','push','read','save','info','post','cart','load','item','data'])
  result=pick([200,201,204,301,304,400,401,403,404,409,429,502,503,504])
  return f'{k:03} {ri(0,23):02}:{ri(0,59):02}:{ri(0,59):02} host={region}-{ri(1,89):02} GET /v{ri(1,5)}/{path}/{ri(11,99)} id={code} code={result} t={ri(100,999)}ms size={ri(1000,9999)}'
 return [log(k)for k in range(1,101)]
for r,conditions in enumerate([
 [('plain7',[7,12,0,0]),('color7',[7,12,0,1]),('class7',[7,12,0,2])],
 [('log8',[8,13,0,1]),('log7',[7,12,0,1]),('log6',[6,11,0,1])]
],start=3):
 for i in range(3):
  data=logs(r,i)
  src=f'page{r}{i+1}.txt'
  P(f'raw{r}{i+1}.txt').write_text('\n'.join(data))
  P(src).write_text('\n'.join([legend+'     ABCDEFGHIJKLMNOPQRSTUVWXYZ  abcdefghijklmnopqrstuvwxyz  0123456789  / . : - =  |  # _']+[a+'  |  '+b for a,b in zip(data[:50],data[50:])]))
  for j in range(3):
   k=(j+i+1)%3
   label,style=conditions[k]
   index.append(dict(name=f'{chr(64+r)}{j+1}{i+1}',reader=j+1,page=i+1,trial=r,case=label,style=style,src=src,rows=[7,8,23,24,42,43,64,65,80,81,95,96]))
P('index.json').write_text(json.dumps(index))
from schema import extract,restore,template,fields
for i in range(3):
 data=logs(5,i)
 compact=list(map(extract,data))
 assert list(map(restore,compact))==data
 P(f'raw5{i+1}.txt').write_text('\n'.join(data))
 P(f'short5{i+1}.txt').write_text('\n'.join([template]+compact))
 P(f'full5{i+1}.txt').write_text('\n'.join([legend+'     ABCDEFGHIJKLMNOPQRSTUVWXYZ  abcdefghijklmnopqrstuvwxyz  0123456789  / . : - =  |  # _']+[a+'  |  '+b for a,b in zip(data[:50],data[50:])]))
 head='n   time     host   path        id       code ms size'
 assert len(head)==len(compact[0]),(len(head),len(compact[0]))
 P(f'pack5{i+1}.txt').write_text('\n'.join([template,legend,head+' | '+head]+[a+' | '+b for a,b in zip(compact[:50],compact[50:])]))
 for j in range(3):
  k=(j+i+2)%3
  label,style,form=[('raw8',[8,13,0,1],'full'),('pack8',[8,13,0,1],'pack'),('pack7',[7,12,0,1],'pack')][k]
  index.append(dict(name=f'E{j+1}{i+1}',reader=j+1,page=i+1,trial=5,case=label,style=style,src=f'{form}5{i+1}.txt',rows=[7,8,23,24,42,43,64,65,80,81,95,96]))
P('index.json').write_text(json.dumps(index))
for i in range(3):
 data=logs(6,i)
 compact=list(map(extract,data))
 assert list(map(restore,compact))==data
 P(f'raw6{i+1}.txt').write_text('\n'.join(data))
 P(f'pack6{i+1}.txt').write_text('\n'.join([template,legend,head+' | '+head]+[a+' | '+b for a,b in zip(compact[:50],compact[50:])]))
 smaller=[];ids=[]
 for row in compact:
  parts=row.split()
  ids.append(parts[0]+' '+parts.pop(4))
  smaller.append(' '.join(parts))
 assert all(len(s)==44 for s in smaller)
 smhead='n   time     host   path        code ms size'
 assert len(smhead)==44
 def triple(i):return '  '.join(smaller[k] for k in range(i,100,34))
 P(f'split6{i+1}.txt').write_text('\n'.join([template+'   '+legend,'  '.join([smhead]*3)]+[triple(j)for j in range(34)]+ids))
 for j in range(3):
  k=(j+i)%3
  label,style,form=[('table7',[7,12,0,1],'pack'),('idC',[6,11,0,1,'Cascadia'],'split'),('idJ',[6,11,0,1,'JetBrains'],'split')][k]
  index.append(dict(name=f'F{j+1}{i+1}',reader=j+1,page=i+1,trial=6,case=label,style=style,src=f'{form}6{i+1}.txt',rows=[7,8,23,24,42,43,64,65,80,81,95,96]))
P('index.json').write_text(json.dumps(index))
for i in range(3):
 data=logs(7,i)
 compact=list(map(extract,data))
 assert list(map(restore,compact))==data
 P(f'raw7{i+1}.txt').write_text('\n'.join(data))
 P(f'pack7{i+1}.txt').write_text('\n'.join([template,legend,head+' | '+head]+[a+' | '+b for a,b in zip(compact[:50],compact[50:])]))
 for j in range(3):
  k=(j+i+1)%3
  label,style=[('trim7',[7,12,0,1,'edge']),('trim6',[6,11,0,1,'edge']),('inline',[6,13,0,1,'inline'])][k]
  index.append(dict(name=f'G{j+1}{i+1}',reader=j+1,page=i+1,trial=7,case=label,style=style,src=f'pack7{i+1}.txt',rows=[7,8,23,24,42,43,64,65,80,81,95,96]))
P('index.json').write_text(json.dumps(index))
