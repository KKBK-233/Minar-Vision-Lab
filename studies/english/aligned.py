"""单层、按记录换行。D 完整渲染，E 只把提交 ID 留给本地索引。"""
from render import *
import hashlib
def shape_row(line,tag):
    idx, body = line.split('|',1)
    prefix=[(c,6,violet,False)for c in idx.rjust(2)+'|']
    if not body:return prefix+[('¶',6,grey,False)]
    h,stamp,description=body.split(' ',2)
    assert re.fullmatch(r'[a-f0-9]{40}',h) and re.fullmatch('[0-9]{10}',stamp)
    values=[]
    if tag=='D':
        values.extend((c,7,navy if (k//4)%2 else black,False)for k,c in enumerate(h))
        values.append((' ',6,black,False))
    values.extend((c,7,violet if k>=5 else navy,False)for k,c in enumerate(stamp))
    values.extend((c,6,black,False)for c in ' '+description)
    return prefix+values+[('¶',6,grey,False)]
def layout(name,tag):
    lines=(src/(name+'.txt')).read_text().splitlines()
    assert all(s.startswith(str(i+1)+'|')for i,s in enumerate(lines))
    log=name.startswith('commits')
    if log:
        rows=[shape_row(s,tag)for s in lines]
    else:
        rows=[[]]
        for s in lines:
            q=chars(s,6,tag)
            assert len(q)<=254
            if len(rows[-1])+len(q)>254:rows.append([])
            rows[-1]+=q
    batch=56
    for start in range(0,len(rows),batch):
        part=rows[start:start+batch]
        high=max(sum(a[1] for a in r)for r in part)
        width=math.ceil((high+6)/32)*32
        ys=[]
        busy=set()
        for i,row in enumerate(part):
            coords={(x,v)for x,v,_,_ in shapes(row)}
            y=4 if log else 11
            if i:
                y=ys[-1]+(12 if log else 10)
                if not log and (y+1)%32 not in {1,12,22}:y+=1
            while any((x,v+y)in busy for x,v in coords):y+=1
            busy.update((x,v+y)for x,v in coords)
            ys.append(y)
        yield width,part,ys
def build(tag):
    folder=p/'out'/tag
    folder.mkdir(exist_ok=True)
    table={}
    for name in names:
        table[name]=[]
        for j,(width,part,ys)in enumerate(layout(name,tag)):
            h=ys[-1]+max(v for _,v,_,_ in shapes(part[-1]))+4
            im=Image.new('RGB',(width,h),'white')
            used=set()
            for row,y in zip(part,ys):
                for x,v,color,stroke in shapes(row):
                    coord=(x+3,v+y)
                    assert 0<=coord[0]<width and 0<=coord[1]<h and coord not in used
                    im.putpixel(coord,color)
                    if stroke:used.add(coord)
            im.save(folder/f'{name}.page{j}.png')
            table[name].append([width,h,len(ys),ys])
    (folder/'layout.json').write_text(json.dumps(table))
    legend={n:(src/(n+'.legend.txt')).read_text()+' Purple line numbers and colored characters are plain text. Changes of color add no spaces.' for n in names}
    assign(tag,folder,legend)
    if tag=='E':
        # 索引只保存原文文件标识、原行号、时间戳和哈希。
        idx={}
        for n in names[1:]:
            text=(src/(n+'.txt')).read_text()
            idx[n]={'sha256':hashlib.sha256(text.encode()).hexdigest(),'rows':{}}
            for line in text.splitlines():
                num,body=line.split('|',1)
                if body:
                    key,stamp,_=body.split(' ',2)
                    idx[n]['rows'][num]=[stamp,key]
        (folder/'local-index.json').write_text(json.dumps(idx,indent=1))
if __name__=='__main__':
    from score import cost
    for tag in ['D','E']:
        build(tag)
        values=cost(p/'out'/tag)
        print(tag,[(d['width'],d['height']) for d in values],sum(d['patch32']for d in values)*1.2)
