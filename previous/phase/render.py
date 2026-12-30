#!/usr/bin/env python3
"""不依赖第三方库的单层文字编码器。每行一个 6 字母状态码和六个字段。"""
from pathlib import Path
import argparse,json,math,struct,zlib,binascii
ROOT=Path(__file__).resolve().parent
FONT=json.loads((ROOT/'font.json').read_text())
LAYOUT=json.loads((ROOT/'policy.json').read_text())
W,H=364,603
PALETTE=[(0,0,0),(0,134,60),(148,0,194),(219,85,0)]
def draw(rows,flat=True,y=None,x=None,logs=False,prefix=False):
 """返回 RGB 字节。坐标为字格起点，未参与识别的旁路元数据不写入图片。"""
 if y is None:y=LAYOUT['adjusted']
 if x is None:x=[27+56*i for i in range(6)]
 if len(rows)>len(y):raise ValueError('最多 50 行')
 buf=bytearray(b'\xff'*(3*W*H));seen=set()
 def put(s,left,top,kind='A'):
  idx='ABCD'.index(kind)
  for c in s:
   if c not in FONT or c in '$|':raise ValueError(f'超出本字模测试范围的字符 {c!r}')
   ink=(215,0,30)if c=='0'else (0,63,224)if c=='1'else PALETTE[idx if flat else idx&2]
   for u,v,l in FONT[c]:
    d=round((5.5-v)*math.tan(math.pi/10))if not flat and idx%2 else 0
    a,b=left+u+d,top+v-1
    pos=(b*W+a)*3
    if not(0<=a<W and 0<=b<H and 0<=v-1<11)or pos in seen:raise ValueError('笔画越界或重叠')
    seen.add(pos)
    for k,channel in enumerate(ink):buf[pos+k]=255-round(l*(255-channel)/3)
   left+=6
 legend=['A OK','B RETRY','C CACHE','D ALERT']if logs else['A TEXT','B ID','C KEY','D PRIORITY']
 for i,title in enumerate(legend):
  mid=45+91*i
  put(title,mid-3*len(title),0)
  put('Hk7M2bZx',mid-24,11,'ABCD'[i])
  put('1c0Vp4Gs',mid-24,22,'ABCD'[i])
 buf[35*W*3:36*W*3]=bytes([183])*(W*3)
 put('row',3,36)
 for i,left in enumerate(x):
  head=['time','host','path','id','code/ms','size'][i] if logs else str(i+1)
  put(head,left+24-3*len(head),36)
 for i,row in enumerate(rows):
  if len(row['words'])!=len(x) or len(row['state'])!=len(x):raise ValueError('列数不正确')
  put(row['state'][3]+row['n'][1:] if prefix else row['n'],3,y[i])
  for col,(word,kind)in enumerate(zip(row['words'],row['state'])):
   if len(word)>8:raise ValueError(f'第 {i+1} 行第 {col+1} 列超过 8 字符')
   put(word,x[col],y[i],kind)
 return bytes(buf)
def png(rgb):
 def uint(n):return struct.pack('>I',n)
 def chunk(k,s):return uint(len(s))+k+s+uint(binascii.crc32(k+s))
 raw=b''.join(b'\0'+rgb[i*W*3:(i+1)*W*3]for i in range(H))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',uint(W)+uint(H)+bytes([8,2,0,0,0]))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
def parse(text):
 rows=[]
 for line in text.splitlines():
  if not line.strip():continue
  state,*fields=line.split()
  if len(state)!=6 or any(x not in 'ABCD'for x in state)or len(fields)!=6:raise ValueError('每行需要 6 个 A-D 标记连写和 6 个用空格分开的字段')
  rows.append(dict(state=state,words=fields,n=f'{len(rows)+1:03}'))
 if not 1<=len(rows)<=50:raise ValueError('请提供 1 到 50 行数据')
 return rows
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('input',type=Path);cli.add_argument('output',type=Path)
 cli.add_argument('--method',choices=['base','position','inks','combined','prefix'],default='combined')
 cli.add_argument('--logs',action='store_true',help='将表头和图例切换为合成日志格式')
 a=cli.parse_args();rows=parse(a.input.read_text(encoding='utf-8'))
 img=png(draw(rows,a.method in ['combined','inks','prefix'],LAYOUT['adjusted' if a.method in ['combined','position','prefix']else 'base'],logs=a.logs,prefix=a.method=='prefix'))
 with a.output.open('xb')as out:out.write(img)
 print(len(rows),'rows, 364 x 603 px')
