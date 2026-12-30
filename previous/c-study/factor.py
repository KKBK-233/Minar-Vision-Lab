# 均衡的偏移扫描，描述单独改变横纵偏移时格均值的变化
from geometry import *
from statistics import mean
def evaluate(data):
    print('每个组合各 3 块，3 名子智能体各 1 块')
    assert len(data)==720
    for g in group(data,'cond').values():assert len(g)==12 and len(group(g,'reader'))==3
    cells=summary(data,'cond')
    table=[]
    for cond,score in cells.items():
        x,y=map(int,cond.split('_'))
        table.append(dict(dx=x,dy=y,jointPct=round(score['both']*100/96,2),allPairs=score['full'],firstPct=round(score['red']*100/96,2),secondPct=round(score['blue']*100/96,2),inkPct=round(collision(x,y)*100,2)))
    save('grid.csv',sorted(table,key=lambda a:(a['dy'],a['dx'])))
    for col in ['both','correct','full']:
        z={k:r[col] for k,r in cells.items()}
        mu=mean(z.values())
        tss=sum((v-mu)**2 for v in z.values())
        xeff=sum((mean(z[f'{x}_{y}'] for y in range(10))-mu)**2 for x in range(6))*10
        yeff=sum((mean(z[f'{x}_{y}'] for x in range(6))-mu)**2 for y in range(10))*6
        print(col,'60 个格均值的横向、纵向和剩余变异占比 %',[round(v/tss*100,2) for v in [xeff,yeff,tss-xeff-yeff]])
    for a,q in group(data,'reader').items():
        print('reader',a,'dy',[(v['both'],v['full']) for _,v in sorted(summary(q,'dy').items())])
    print('实际测试字符串数',len(data)*2)
if __name__=='__main__':evaluate(read('G'))
