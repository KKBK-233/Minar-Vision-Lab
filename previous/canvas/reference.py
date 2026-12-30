"""为比较固定像素与比例缩放产生独立历史预测。"""
from utils import *
from create import profile
import numpy as np
prior=np.array(profile())
dump("prior",[dict(y=i,acc=v,n=sum(int(r["y32"])==i for r in getcsv("scan_cells"))) for i,v in enumerate(prior)])
def usage(w,h,m):return math.ceil(w/m)*math.ceil(h/m)
out=[]
for w,h in [(364,481),(364,603),(364,607),(364,608),(364,609),(364,616),(364,617),(384,608),(456,754)]:
 out.append(dict(w=w,h=h,gpt32=usage(w,h,32),tokens_1p2=math.ceil(usage(w,h,32)*1.2),spare_w32=(-w)%32,spare_h32=(-h)%32,claude28=usage(w,h,28),spare_w28=(-w)%28,spare_h28=(-h)%28))
dump('budgets',out)
