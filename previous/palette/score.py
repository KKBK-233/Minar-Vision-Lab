import csv,json,sys
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
names=['one','two','three']
def calculate(rn):
    grouped=defaultdict(list)
    for j,n in enumerate(names):
        file=base/(rn+str(j+1)+'.txt')
        if not file.exists():continue
        key=json.loads((base/(rn+str(j+1)+".json")).read_text())
        resp={int(y[0]):y[1:] for x in file.read_text().splitlines() if (y:=x.upper().split())}
        assert len(resp)==len(key),(file,len(resp),len(key))
        for i,block in enumerate(key,1):
            pred=resp[i]
            assert len(pred)==8 and all(len(p)==8 for p in pred),(file,i,pred)
            for row,(top,btm) in enumerate(block['rows']):
                for k,txt in enumerate([top,btm]):
                    guess=pred[2*row+k]
                    points=sum(x==y for x,y in zip(txt,guess))
                    grouped[block['h']].append((j,i,row,k,k!=row%2,points,txt,guess))
    return grouped
def report(grouped,filename):
    def line(h,g):
        c=[r for r in g if r[4]]
        b=[r for r in g if not r[4]]
        def hit(a):return sum(r[5] for r in a)
        return ['#'+h,8*len(c),hit(c),hit(b),*[hit([r for r in c if r[0]==j]) for j in range(3)],hit([r for r in c if r[3]==0]),hit([r for r in c if r[3]==1]),sum(r[5]==8 for r in c),sum(r[5]==8 for r in b),sum(x[5]==y[5]==8 for x,y in zip(b,c))]
    result=sorted([line(h,g) for h,g in grouped.items()],key=lambda a:(-a[2],-a[3]))
    with (base/(filename+'.csv')).open('w',encoding='utf-8-sig',newline='') as fh:
        csv.writer(fh).writerows([['颜色','每层字符总数','彩色正确','黑色正确','彩色读者1','彩色读者2','彩色读者3','彩色在上','彩色在下','彩色整串','黑色整串','两层全对']]+result)
    for a in result:print(*a)
    return result
if __name__=='__main__':
    for name in ['r','f']:
        g=calculate(name)
        if g:report(g,name)
