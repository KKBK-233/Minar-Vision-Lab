"""单层排版。所有布局先处理整份输入，位置不依赖抽题。"""
import csv,json,re,math
from pathlib import Path
from PIL import Image
from prepare import src, p, assign, names
fonts=p/'fonts'
F={w:json.loads((fonts/f'Cascadia-{w}.json').read_text()) for w in (6,7,8)}
for w in F:
    # 行尾灰色段落标志
    a=['011111','111010','111010','011010','001010','001010','001010','001010']
    F[w]['¶']=[(x,y+1+(w-6),3)for y,r in enumerate(a)for x,c in enumerate(r)if c=='1']
black=(0,0,0)
grey=(133,133,133)
navy=(0,52,160)
violet=(105,0,157)
red=(203,0,27)
green=(0,104,53)
def chars(line,w,mode):
    index,body=line.rstrip().split('|',1)
    out=[(c,w,violet,False)for c in index+'|']
    islog=bool(re.match(r'[a-f0-9]{40} [0-9]{10} ',body))
    for m in re.finditer(r' {3,}|.',body):
        word=m[0]
        if len(word)>=3:
            out.extend((c,w,green,True)for c in str(len(word)))
            continue
        i=m.start()
        cw=w
        ink=black
        if mode=='C' and islog and i<51:
            cw=8
            ink=navy if (i//4)%2 and i<40 else black
            if i>=41:ink=violet
        elif word=='0':ink=red
        elif word=='1':ink=navy
        out.append((word,cw,ink,False))
    out.append(('¶',w,grey,False))
    return out

def shapes(line):
    x=0
    for c,w,ink,count in line:
        if count:
            for j in range(0,10 if w==6 else 11):
                for k in range(w): yield x+k,j,(215,225,220),False
        for u,v,l in F[w][c]:
            yield x+u,v,tuple(255-round((255-a)*l/3)for a in ink),True
        x+=w

def pack(name,mode):
    log=name.startswith('commits')
    w=6 if mode=='B' or log else 7
    lines=(src/(name+'.txt')).read_text().splitlines()
    assert all(line.isascii() and line.startswith(str(i+1)+'|') for i,line in enumerate(lines))
    pages=[]
    if log and mode=='C':
        rows=[chars(s,w,mode) for s in lines]
        # 记录起点对齐，每条记录一行。分两页以控制最长边。
        for start in range(0,len(rows),50):
            part=rows[start:start+50]
            width=math.ceil((max(sum(v[1] for v in r) for r in part)+8)/32)*32
            pages.append((width,part,[4+j*14 for j in range(len(part))]))
        return pages
    W={6:1248,7:1376}[w]
    columns=(W-8)//w
    items=[a for line in lines for a in chars(line,w,mode)]
    rows=[items[i:i+columns]for i in range(0,len(items),columns)]
    for start in range(0,len(rows),60 if w==6 else 54):
        part=rows[start:start+(60 if w==6 else 54)]
        ys=[]
        busy=set()
        for i,row in enumerate(part):
            # 从上轮的 32 像素余数 1、12、22 开始，遇到真实笔画冲突时顺延一像素。
            y=11 if w==6 else 6
            if i and w==6:
                y=ys[-1]+10
                while (y+1)%32 not in {1,12,22}:y+=1
                if y-ys[-1]>12:y=ys[-1]+11
            if i and w==7:y=ys[-1]+12
            coords={(x,v)for x,v,_,_ in shapes(row)}
            while any((x,v+y)in busy for x,v in coords):y+=1
            busy.update((x,v+y) for x,v in coords)
            ys.append(y)
        pages.append((W,part,ys))
    return pages

def draw(name,mode,folder):
    table=[]
    for j,(width,rows,ys) in enumerate(pack(name,mode)):
        h=ys[-1]+max(v for _,v,_,_ in shapes(rows[-1]))+4
        im=Image.new('RGB',(width,h),'white')
        used=set()
        for row,y in zip(rows,ys):
            for x,v,color,stroke in shapes(row):
                coord=x+4,v+y
                assert coord not in used
                assert 0<=coord[0]<width and 0<=coord[1]<h
                im.putpixel(coord,color)
                if stroke:used.add(coord)
        dst=folder/f'{name}.page{j}.png'
        im.save(dst)
        table.append([width,h,len(rows),ys])
    return table
def run(mode):
    folder=p/'out'/mode
    folder.mkdir(exist_ok=True,parents=True)
    results={name:draw(name,mode,folder)for name in names}
    print(mode,{k:[i[:3] for i in v]for k,v in results.items()})
    (folder/'layout.json').write_text(json.dumps(results))
    legend={n:(src/(n+'.legend.txt')).read_text()+' Purple line numbers and colored characters are plain text. Changes of color add no spaces.' for n in names}
    assign(mode,folder,legend)
if __name__=='__main__':
    for variant in ['B','C']:run(variant)
