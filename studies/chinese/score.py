"""按页、条件、类别重算中文盲读。默认核对已发布的 CSV。"""
from pathlib import Path
import json, csv, math, sys, io, hashlib

base=Path(__file__).resolve().parent
def load(f):
    return json.loads((base/f).read_text(encoding='utf-8'))

def distance(a,b):
    if a==b:
        return 0
    ds=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1):
            nxt.append(min(ds[j]+1,nxt[-1]+1,ds[j-1]+int(x!=y)))
        ds=nxt
    return ds[-1]

def save(name,rows):
    buf=io.StringIO()
    out=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    data=buf.getvalue()
    dest=base/name
    if '--write' in sys.argv:
        dest.write_text(data,encoding='utf-8')
    else:
        assert data==dest.read_text(encoding='utf-8'),name

def han(s):
    return ''.join(c for c in s if '\u4e00'<=c<='\u9fff')

def calc():
    samples=load('samples.json')
    meta=load('layout.json')
    raw=load('answers.json')
    tokens=sum(p['all'] for p in load('text-tokens.json'))
    assert set(raw)=={m['file'] for m in meta}
    for m in meta:
        png=(base/m['file']).read_bytes()
        assert hashlib.sha256(png).hexdigest()==m['sha256'],m['file']
        assert int.from_bytes(png[16:20],'big')==m['w']
        assert int.from_bytes(png[20:24],'big')==m['h']
    for r in range(1,7):
        block=[m for m in meta if m['reader']==r]
        for key in ['size','order','page']:
            assert len({m[key] for m in block})==3
    scored=[];summary=[]
    for size in (7,8,9,11,13):
        panels=[m for m in meta if m['size']==size]
        repeat=2 if size==9 else 1
        assert len({m['pixelHash'] for m in panels})==3
        assert all(len({m['sha256'] for m in panels if m['page']==p})==1 for p in [1,2,3])
        for col in ['page','order']:
            assert all(sum(m[col]==v for m in panels)==repeat for v in [1,2,3])
        cost=sum(math.ceil(m['w']/32)*math.ceil(m['h']/32) for m in panels)*1.2/repeat
        for m in panels:
            answers={}
            for line in raw[m['file']]:
                k,sep,read=line.partition('|')
                assert sep and k.isdigit() and int(k) not in answers
                answers[int(k)]=read
            assert set(answers)==set(range(1,11))
            for item in samples[m['page']-1]:
                s=item['body'];v=answers[item['id']]
                scored.append(dict(size=size,reader=m['reader'],page=m['page'],row=item['id'],
                    kind=item['type'],exact=int(s==v),chars=len(s),edits=distance(s,v),
                    han=len(han(s)),han_edits=distance(han(s),han(v)),original=s,answer=v))
        for group in ['all','zh','mixed']:
            rows=[x for x in scored if x['size']==size and (group=='all' or x['kind']==group)]
            def total(k):
                return sum(x[k] for x in rows)
            stats=dict(size=size,step=size+1,group=group,lines=len(rows),exact=total('exact'),
                chars=total('chars'),edits=total('edits'),accuracy_pct=round(100-100*total('edits')/total('chars'),3),
                han=total('han'),han_edits=total('han_edits'),
                image_est=round(cost,1) if group=='all' else '',
                savings_pct=round(100-100*cost/tokens,2) if group=='all' else '')
            summary.append(stats)
    save('summary.csv',summary)
    save('errors.csv',[r for r in scored if not r['exact']])
    print((base/'summary.csv').read_text(encoding='utf-8'))

def retrieval():
    inputs=load('retrieval.json')
    for key,digest in [('key','6ea61bcaf6f3845b6bc41bd96ced97ff4d9047ff64329f92e82f0c7da336ebbc'),
                       ('questions','40188e98c9732d7b4017c5e76ba4b9f8b6ea1f19e363247259ae0c42f79f556b')]:
        assert hashlib.sha256(('\n'.join(inputs[key])+'\n').encode()).hexdigest()==digest
    samples=load('samples.json')
    options={f"{p}/{r['id']:02d}":r['body'] for p,doc in enumerate(samples,1) for r in doc}
    assert len(options)==len(set(options.values()))==30
    options['NONE']=None
    for which,resp in inputs['picks'].items():
        assert len(resp)==len(inputs['key'])==14
        for flag in [False,True]:
            group=[(i,k) for i,k in enumerate(inputs['key']) if (k=='NONE')==flag]
            hits=sum(options.get(resp[i],'')==options[k] for i,k in group)
            print(which,'NONE' if flag else 'located',hits,'/',len(group))

if __name__=='__main__':
    calc()
    retrieval()
