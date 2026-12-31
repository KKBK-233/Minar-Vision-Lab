"""从两份输入提取英文短句，保持原始拼写，使用相同的换行和抽题。"""
from prepare import *
from render import F,violet,grey,black
from PIL import Image
import re,math,random,hashlib
from score import write,distance
variants={'J':(6,11),'K':(5,11),'L':(5,9),'M':(4,8)}
dest=p/'sentences'
def materials():
    m={}
    for n in names[1:]:
        for i,row in enumerate((src/(n+'.txt')).read_text().splitlines(),1):
            if ': ' not in row:continue
            s=row.split(' ',2)[2].split(': ',1)[1]
            if re.fullmatch(r"[A-Za-z ,.'?-]+",s):m.setdefault(s,(n,i))
    assert len(m)==107
    return [dict(id=i,name=n,line=j,text=s) for i,(s,(n,j))in enumerate(m.items(),1)]
def targets():
    return sorted(random.Random(200517).sample(range(1,len(materials())+1),18))
def lines():
    rows=[[]]
    for item in materials():
        line=[(c,violet)for c in str(item['id'])+'|']+[(c,black)for c in item['text']]+[('¶',grey)]
        if len(rows[-1])+len(line)>210:rows.append([])
        rows[-1]+=line
    return rows
def image(w,h):
    rows=lines()
    def glyph(c,ink):
        # 6 px 字模的覆盖度投影到同一字符格内，竖线与标点也按相同比例映射。
        values={}
        for x,y,l in F[6][c]:
            for i in range(x*w//6,math.ceil((x+1)*w/6)):
                for j in range(y*h//11,math.ceil((y+1)*h/11)):
                    dx=min((x+1)*w,6*(i+1))-max(x*w,i*6)
                    dy=min((y+1)*h,11*(j+1))-max(y*h,j*11)
                    values[i,j]=values.get((i,j),0)+dx*dy*l
        return [(i,j,tuple(255-round((255-a)*v/198) for a in ink))for (i,j),v in values.items()]
    mapping={pair:glyph(*pair) for row in rows for pair in row}
    width=max(map(len,rows))*w+8
    pixels={}
    ys=[]
    for row in rows:
        start=4 if not ys else ys[-1]+h
        cells=[(4+k*w+u,v,col)for k,item in enumerate(row)for u,v,col in mapping[item]]
        while any((x,v+start) in pixels for x,v,_ in cells):start+=1
        ys.append(start)
        for x,v,col in cells:
            assert (x,v+start) not in pixels
            pixels[x,v+start]=col
    height=max(y for x,y in pixels)+5
    im=Image.new('RGB',(width,height),'white')
    for pos,col in pixels.items():im.putpixel(pos,col)
    return im,ys
def render():
    dest.mkdir(exist_ok=True)
    write('sentences/source.csv',materials())
    (dest/'targets.json').write_text(json.dumps(targets()))
    metrics=[]
    for tag,(w,h) in variants.items():
        im,ys=image(w,h)
        im.save(dest/(tag+'.png'))
        print(tag,im.size,len(ys),sorted(set(b-a for a,b in zip(ys,ys[1:]))))
        metrics.append(dict(label=tag,w=w,h=h,width=im.width,height=im.height,rows=len(ys),est=round(1.2*math.ceil(im.width/32)*math.ceil(im.height/32),1),rgb=hashlib.sha256(im.tobytes()).hexdigest()))
        for i in range(1,4):
            d=p/'blind'/(tag+str(i))
            d.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(dest/(tag+'.png'),d/'1-0.png')
            question='Task 1: 1-0.png\nEvery entry starts with a purple number and a bar and ends with a grey ¶. There may be multiple entries in one row. Copy the following entries exactly as printed, excluding the numbers, bars and ¶ marks. Preserve case, spaces and punctuation. Return a single JSON object mapping each requested number to its text. Do not use any tool. Requested entries: '+', '.join(map(str,targets()))+'.'
            (d/'questions.txt').write_text(question)
    write('sentences/sizes.csv',metrics)
def normalized(raw):
    # 单道任务的答卷有时嵌套在任务号下。保留原文件，仅解开唯一的任务层。
    wrapper=int(list(raw)==['1'] and isinstance(raw['1'],dict))
    obj=raw['1'] if wrapper else raw
    assert all(isinstance(v,str) for v in obj.values())
    return obj,wrapper
def score():
    import csv
    allrows,summary=[],[]
    lines=materials()
    for r in csv.DictReader((dest/'sizes.csv').open()):
        tag=r['label']
        responses=[]
        for i in range(1,4):
            o=json.loads((p/'answers'/(tag+str(i)+'.jsonl')).read_text())
            o,wrapper=normalized(o)
            for j in targets():
                s=lines[j-1]['text']
                raw=str(o.get(str(j),'')).strip()
                responses.append(dict(label=tag,reader=i,id=j,wrapper=wrapper,strict=int(raw==s and not wrapper),exact=int(raw==s),edits=distance(s,raw),truth=s,raw=raw))
        allrows+=responses
        total=sum(d['exact']for d in responses)
        n3=sum(all(d['exact']for d in responses if d['id']==j)for j in targets())
        per=' '.join(str(sum(d['exact']for d in responses if d['reader']==i))for i in (1,2,3))
        summary.append(dict(**r,n=len(responses),strict=sum(d['strict']for d in responses),exact=total,per_reader=per,total_groups=n3,edits=sum(d['edits']for d in responses),length=sum(len(d['truth'])for d in responses)))
    write('sentences/results.csv',summary)
    write('sentences/detail.csv',allrows)
    return summary,allrows
if __name__=='__main__':
    import sys
    if '--score' in sys.argv:
        print(score()[0])
    else: render()
