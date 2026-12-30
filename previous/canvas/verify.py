"""对原始 PNG 的逐像素差异、题目的交叉分配和计费分块进行核验。"""
from utils import *
from PIL import Image
import numpy as np,hashlib
rows=[]
for k in 'ABC':
 jobs=load(k)
 for page in range(1,13):
  z=[g for g in jobs if g['page']==page]
  assert len({g['method']for g in z})==len({g['reader']for g in z})==3
  cores=[];ims={}
  for g in z:
   f=P(g['name']+'.png');img=Image.open(f)
   assert img.mode=='RGB' and img.size==(g['w'],g['h'])
   assert not any(k in img.info for k in ['comment','description','exif'])
   arr=np.array(img);t,l,h=g['top'],g['left'],g['bh']
   if g['edge']=='corners':
    for r in [0,-4]:
     for u in [0,-4]:
      corner=arr[r:r+4 or None,u:u+4 or None]
      assert corner.shape==(4,4,3)and not corner.any()
      corner.fill(255)
   cores.append(arr[t:t+h,l:l+364].copy())
   ims[g['method']]=arr.copy()
   arr[t:t+h,l:l+364]=255 if g['edge']!='gray'else 228
   assert (arr==(255 if g['edge']!='gray'else 228)).all()
   w,ht=img.size
   rows.append(dict(name=f.name,stage=k,page=page,method=g['method'],w=w,h=ht,gpt32=math.ceil(w/32)*math.ceil(ht/32),claude28=math.ceil(w/28)*math.ceil(ht/28),sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
  assert np.array_equal(cores[0],cores[1])and np.array_equal(cores[0],cores[2])
  if k=='C':
   assert np.array_equal(ims['extend'][4:],ims['origin'])
   assert np.array_equal(ims['extend'][:603],ims['inside'])
for k in 'AB':
 for m in set(g['method']for g in load(k)):
  for phase in range(32):
   n=sum((g['y'][j-1]+g['top'])%32==phase for g in load(k)if g['method']==m for j in load(g['source'])['ask'])
   assert n==9
dump('verified',rows)
print(len(rows),'original PNG files passed, matching body pixels and balanced phase assignments.')
