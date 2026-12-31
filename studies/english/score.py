"""与上游脚本一致，整行两端 trim 后逐字比较。补充指标拆出哈希、时间和说明。"""
from prepare import names,meta,src,p
from PIL import Image
import csv,re,json,math,sys,hashlib
def cost(folder):
    table=[]
    for n in names:
        for image in sorted(folder.glob(n+'.page*.png')):
            with Image.open(image) as im:
                w,h=im.size
            table.append(dict(name=n,file=image.name,width=w,height=h,patch32=math.ceil(w/32)*math.ceil(h/32),patch28=math.ceil(w/28)*math.ceil(h/28)))
    return table
def write(file,rows):
    with (p/file).open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
def distance(a,b):
    if a==b:return 0
    prev=list(range(len(b)+1))
    for ch in a:
        row=[prev[0]+1]
        for k,c in enumerate(b,1):
            row.append(min(row[-1]+1,prev[k]+1,prev[k-1]+(c!=ch)))
        prev=row
    return prev[-1]
def grade(label,qs=None):
    qs=qs or meta['questions']
    detail=[]
    index={}
    if label=='E':
        index=json.loads((p/'out/E/local-index.json').read_text())
        for n,entry in index.items():
            assert entry['sha256']==hashlib.sha256((src/(n+'.txt')).read_bytes()).hexdigest()
    for i in range(3):
        rid=label+str(i+1)
        rows=(p/'answers'/(rid+'.jsonl')).read_text().splitlines()
        assert len(rows)==3,rid
        for k,n in enumerate(names[i:]+names[:i]):
            obj=json.loads(rows[k])
            lines=(src/(n+'.txt')).read_text().splitlines()
            for j in qs[n]:
                truth=lines[j-1].split('|',1)[1].strip()
                answer=str(obj.get(str(j),'')).strip()
                raw=answer
                matched=''
                if n in index:
                    stamp,key=index[n]['rows'][str(j)]
                    matched=int(raw.partition(' ')[0]==stamp)
                    if matched:answer=key+' '+raw
                rec=dict(raw=raw,matched=matched,label=label,reader=i+1,name=n,line=j,exact=int(answer==truth),
                         edits=distance(truth,answer),length=len(truth),hash_ok='',time_ok='',subject_ok='',both_ok='',hash_edits='',truth=truth,answer=answer)
                if n.startswith('commits'):
                    h,t,s=truth.split(' ',2)
                    parts=(answer.split(' ',2)+['',''])[:3]
                    if n in index and not matched:parts=['']+(raw.split(' ',1)+[''])[:2]
                    rec.update(hash_ok=int(h==parts[0]),time_ok=int(t==parts[1]),subject_ok=int(s==parts[2]),
                               both_ok=int((raw if n in index else answer.partition(' ')[2])==t+' '+s),hash_edits=distance(h,parts[0]))
                detail.append(rec)
    return detail
def report(label,qs=None,folder=None):
    if label in ('H','I') and not qs:qs=json.loads((p/'held.json').read_text())
    detail=grade(label,qs)
    values=[]
    for n in names+['all']:
        g=[d for d in detail if n=='all'or d['name']==n]
        r=dict(label=label,name=n,n=len(g),exact=sum(d['exact'] for d in g))
        r['per_reader']=' '.join(str(sum(d['exact']for d in g if d['reader']==i)) for i in (1,2,3))
        for key in ('hash_ok','time_ok','subject_ok','both_ok','hash_edits','length','edits'):
            r[key]=sum(int(d[key] or 0) for d in g)
        r['commits']=sum(d['hash_ok']!=''for d in g)
        r['cer']=round(r['edits']/r['length']*100,3)
        values.append(r)
    sizes=cost(folder or (src if label in ('A','H') else p/'out'/label))
    assert {x['name']for x in sizes}==set(names)
    for s in sizes:s['label']=label
    for r in values:
        z=[x for x in sizes if r['name'] in ('all',x['name'])]
        r['patch32']=sum(x['patch32']for x in z)
        r['image_est']=round(1.2*r['patch32'],1)
    return values,detail,sizes
if __name__=='__main__':
    tmp=[report(tag) for tag in sys.argv[1:]]
    for name,sets in zip(['scores','detail','sizes'],zip(*tmp)):
        write(name+'.csv',sum(sets,[]))
    print((p/'scores.csv').read_text())
