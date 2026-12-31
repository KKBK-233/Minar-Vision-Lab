from pathlib import Path
import csv,random,hashlib,shutil,os
from collections import Counter
os.chdir(Path(__file__).resolve().parent)
def read(p):
    with open(p,encoding='utf-8')as f:return list(csv.DictReader(f))
def save(p,rows):
    with open(p,'w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def lock(name,paths):
    Path(name).write_text(''.join(sha(p)+'  '+str(p)+'\n'for p in sorted(map(str,paths))))
def deliver(reader,jobs):
    p=Path('blind')/reader;p.mkdir(parents=True,exist_ok=True)
    shutil.copyfile('guide.txt',p/'guide.txt')
    lines=[];result=[]
    for slot,(code,pic,question,arm) in enumerate(jobs,1):
        assert len(question.split())==21
        shutil.copyfile(pic,p/f'{slot}.png')
        lines.append(f'{slot} {question}')
        result.append(dict(reader=reader,slot=slot,code=code,arm=arm,sha256=sha(pic)))
    (p/'q.txt').write_text('\n'.join(lines)+'\n')
    return result
def allocate():
    rng=random.Random(126347)
    groups=[]
    for s in '123':
        e=[s+i for i in '123456'];rng.shuffle(e);groups.append(e)
    rows=[]
    for block in range(2):
        for i in range(3):
            n=block*3+i+1
            jobs=[]
            for t in range(6):
                idx=(t+i+block)%3
                code=groups[idx][(t+2*block)%6]
                q=Path('original',code+'.txt').read_text().strip()
                jobs.append((code,Path('original',code+'.png'),q,'U'))
            rows.extend(deliver(f'x{n:02d}',jobs))
    assert all(len(set(v['slot']for v in rows if v['code']==k))==2 for k in set(v['code']for v in rows))
    assert all(len(set(v['code']for v in rows[b:b+18]))==18 for b in [0,18])
    save('first.csv',rows)
if __name__=='__main__':allocate()
