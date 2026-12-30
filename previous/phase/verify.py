"""重建所有测试图并检查每个 RGB 像素。"""
from render import draw
from utils import *
from PIL import Image
import hashlib
out=[]
for split in ['scan','test','logimg','lookup']:
 for d in load(split):
  f=d['name']+'.png';img=Image.open(f);source=load(d['source'])['rows']
  b=draw(source,d.get('flat',False),d['y'],d['x'],d.get('logs',False),d.get('prefix',False))
  assert img.mode=='RGB'and img.size==(364,603)and b==img.tobytes(),f
  out.append(dict(input=f,stage=split,width=364,height=603,sha256=hashlib.sha256(P(f).read_bytes()).hexdigest()))
dump('pixels',out)
assert len(out)==204
print(len(out),'PNG files verified pixel by pixel')
