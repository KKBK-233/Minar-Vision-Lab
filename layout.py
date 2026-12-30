"""单层、整数像素的文字排版与 PNG 输出。仅依赖 Python 标准库。"""
import argparse
import csv
import binascii
import json
import math
from pathlib import Path
import struct
import zlib

W,H=364,603
ROOT=Path(__file__).resolve().parent
FONT=json.loads((ROOT/'data/font.json').read_text())
DYNAMIC=[51,64,75,86,97,108,118,129,140,150,161,172,182,193,204,214,225,
         236,246,257,268,278,289,300,310,321,332,342,353,364,374,386,399,
         412,424,435,448,459,470,481,492,502,513,524,534,545,556,566,578,591]

def repeat(top,gaps):
    result=[]
    while top+11<=H:
        result.append(top)
        top+=gaps[(len(result)-1)%len(gaps)]
    return result

PLANS={
    'fixed':repeat(49,[11]),
    'dynamic':DYNAMIC,
    'offset':repeat(47,[11,10,11]),
    'three':repeat(48,[11,10,11]),
    'seven':repeat(51,[9,9,9,9,9,10,9]),
    'four':repeat(52,[8]),
}
assert [len(x) for x in PLANS.values()]==[50,50,52,52,60,68]

def optimized():
    """沿用历史平滑曲线，搜索 52 行在原高内的起点。"""
    with (ROOT/'data/smoothed.csv').open(encoding='utf8') as f:
        utility=[float(r['utility']) for r in csv.DictReader(f)]
    states={0:(0,[])}
    for i in range(52):
        ideal=48+544*i/51
        next_states={}
        for y in range(max(47,int(ideal)-6),min(592,int(ideal)+6)+1):
            options=[(s+utility[y%32]-.025*(y-u==10)-.001*abs(y-ideal),path+[y])
                     for u,(s,path) in states.items() if not u or 10<=y-u<=13]
            if options:
                next_states[y]=max(options)
        states=next_states
    return max(states.values())[1]


ALL_PLANS={**PLANS,'fit52':optimized()}


def draw(rows,plan):
    starts=ALL_PLANS[plan]
    if len(rows)>len(starts):
        raise ValueError(f'{plan} 最多容纳 {len(starts)} 行')
    buf=bytearray(b'\xff'*(3*W*H))
    alpha=bytearray(W*H)
    hits=[0]*len(rows)
    def put(s,left,top,tag='A',idx=None):
        for c in s:
            base=(215,0,30) if c=='0' else (0,63,224) if c=='1' else (148,0,194) if tag in 'CD' else (0,0,0)
            for u,v,level in FONT[c]:
                d=round((5.5-v)*math.tan(math.pi/10)) if tag in 'BD' else 0
                x,y=left+u+d,top+v-1
                assert 0<=x<W and 0<=y<H
                p=W*y+x
                if alpha[p]:
                    # 不挪动、不裁剪、不混色。覆盖率高者保留，相同则保留较早写入的笔画。
                    assert idx is not None
                    hits[idx]+=1
                    if alpha[p]>=level:
                        continue
                alpha[p]=level
                for k,channel in enumerate(base):
                    buf[p*3+k]=255-round((255-channel)*level/3)
            left+=6
    for i,name in enumerate(['A TEXT','B ID','C KEY','D PRIORITY']):
        m=45+i*91
        put(name,m-3*len(name),0)
        put('Hk7M2bZx',m-24,11,'ABCD'[i])
        put('1c0Vp4Gs',m-24,22,'ABCD'[i])
    buf[35*W*3:36*W*3]=bytes([183])*W*3
    put('row',3,36)
    for col in range(6):
        put(str(col+1),48+56*col,36)
    for i,(tags,fields) in enumerate(rows):
        if len(tags)!=6 or set(tags)-set('ABCD') or len(fields)!=6:
            raise ValueError('需要六个状态字母和六个字段')
        put(f'{i+1:03}',3,starts[i],idx=i)
        for j,(tag,s) in enumerate(zip(tags,fields)):
            if not (1<=len(s)<=8 and s.isascii() and s.isalnum()):
                raise ValueError(f'字段只支持 1 到 8 位 ASCII 字母或数字，收到 {s!r}')
            put(s,27+j*56,starts[i],tag,i)
    return bytes(buf),hits

def png(rgb):
    def num(n):
        return struct.pack('>I',n)
    def chunk(k,payload):
        return num(len(payload))+k+payload+num(binascii.crc32(k+payload))
    data=b''.join(b'\0'+rgb[i*W*3:(i+1)*W*3] for i in range(H))
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',num(W)+num(H)+bytes([8,2,0,0,0]))+
            chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--plan',choices=list(ALL_PLANS),default='three')
    args=cli.parse_args()
    lines=[s.split() for s in args.input.read_text(encoding='utf8').splitlines() if s.strip()]
    if not lines:
        cli.error('请提供至少一行内容')
    raw,overlap=draw([(s[0],s[1:])for s in lines],args.plan)
    with args.output.open('xb') as f:
        f.write(png(raw))
    print(f'{len(lines)} rows, {sum(overlap)} overlapping stroke pixels')
