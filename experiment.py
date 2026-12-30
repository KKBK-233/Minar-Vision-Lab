"""生成 12 组配对图像。不要把含真值或答卷的目录交给盲读者。"""
import csv
import hashlib
import random
import string
from pathlib import Path
from layout import ROOT,PLANS,draw,png

SEED=12295203
BUILD=ROOT/'build'
def make(seed=SEED,plans=PLANS,rounds=2,prefix="R"):
    rng=random.Random(seed)
    pages=[]
    perms=[]
    for _ in range(rounds):
        order=list(range(len(plans)))
        rng.shuffle(order)
        perms+=order
    cycle=list(range(1,51))
    rng.shuffle(cycle)
    for p in range(len(perms)):
        rows=[(''.join(rng.choices('ABCD',k=6)),
               [''.join(rng.choices(string.ascii_letters+string.digits,k=8))for _ in range(6)])
              for _ in range(68)]
        shared=sorted(cycle[(16*p+j)%50]for j in range(16))
        pool=sorted(set(range(1,51))-set(shared))
        copies=[]
        for tag in 'ABCDABCD':
            i,j=rng.choice([(i,j) for i in pool for j in range(1,7) if rows[i-1][0][j-1]==tag])
            pool.remove(i)
            copies.append((i,j))
        copies.sort()
        extra={50:sorted(rng.sample(pool,2)),52:[51,52],60:sorted(rng.sample(range(51,61),2)),68:sorted(rng.sample(range(51,69),2))}
        for reader in range(1,len(plans)+1):
            name=f'{prefix}{reader}{p+1:02}'
            plan=list(plans)[(reader-1+perms[p])%len(plans)]
            n=len(plans[plan])
            pages.append(dict(name=name,reader=reader,page=p+1,plan=plan,rows=rows[:n],
                              shared=shared,copies=copies,extra=extra[n],ask=sorted(shared+extra[n])))
    return pages

def question(a):
    queries=' '.join(f'{n:03}' for n in a['ask'])
    copies=' '.join(f'{n:03}/{c}'for n,c in a['copies'])
    return f"{a['name']} FULL {queries} COPY {copies}\n"

def write_csv(path,data):
    with path.open('w',newline='',encoding='utf8') as stream:
        w=csv.DictWriter(stream,fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)

def generate(pages=None,folder=BUILD):
    if pages is None:
        pages=make()
    summary=[]
    for reader in sorted({x['reader']for x in pages}):
        directory=folder/(pages[0]['name'][0]+str(reader))
        directory.mkdir(parents=True,exist_ok=True)
        group=[a for a in pages if a['reader']==reader]
        (directory/'questions.txt').write_text(''.join(map(question,group)),encoding='utf8')
        for page in group:
            rgb,hits=draw(page['rows'],page['plan'])
            (directory/(page['name']+'.png')).write_bytes(png(rgb))
            summary.append(dict(name=page['name'],page=page['page'],plan=page['plan'],rows=len(hits),
                                conflicts=sum(hits),rgb_sha256=hashlib.sha256(rgb).hexdigest()))
    write_csv(folder/'manifest.csv',summary)
    print(len(summary),'images')

if __name__=='__main__':
    generate()
