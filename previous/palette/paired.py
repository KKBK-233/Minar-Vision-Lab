from score import calculate
from itertools import combinations
g=calculate('f')
def blocks(values):
    return [sum(t[5] for t in values if t[4] and t[1]==i) for i in range(1,10)]
for a,b in combinations(g,2):
    d=[x-y for x,y in zip(blocks(g[a]),blocks(g[b]))]
    print(a,b,d,'胜 平 负',sum(x>0 for x in d),d.count(0),sum(x<0 for x in d))
