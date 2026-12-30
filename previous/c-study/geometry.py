# 取全部 36 种字形的平均深色笔画面积，按 9 像素周期估计长串内部的碰撞率
from metric import *
glyph=json.loads((root/'glyph.json').read_text())['9']
prob=[[sum(g[9*y+x]>=2 for g in glyph.values())/len(glyph) for x in range(9)] for y in range(15)]
total=sum(map(sum,prob))
def collision(x,y):
    if y<0:return collision(-x,-y)
    return sum(prob[j][i]*prob[j-y][(i-x)%9] for j in range(y,15) for i in range(9))/total
def values(x,y,p):
    single=collision(x,y)
    adjacent=collision(-x,p-y)
    return dict(dx=x,dy=y,pitch=p,ink_pct=round(single*100,2),neighbor_pct=round(adjacent*100,2),overlap_pct=round((single+adjacent)*100,2),long_gain_vs9=round(30/p,3),long_gain_vs8=round(224/(9*p),3))
if __name__=='__main__':
    save('geometry.csv',[values(x,y,p) for p in range(15,31) for y in range(15) for x in range(9)])
    for p in [15,16,17,18,19,20,21,22,23,24,26,28,30]:
        print(p, min((values(x,y,p) for y in range(0,min(15,p//2+1)) for x in range(6)),key=lambda t:t['overlap_pct']))
    for y in range(13):print(y,[round(100*collision(x,y),1) for x in range(6)])
