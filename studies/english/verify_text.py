"""比对输入和画图前每行的字符序列，不用图片内容为模型补字。"""
from render import chars
from aligned import shape_row,layout
from prepare import *
from archive_check import check
import re

def unpack(cells):
    out=[]
    i=0
    while i<len(cells):
        c,_,_,flag=cells[i]
        if flag:
            end=i+1
            while end<len(cells) and cells[end][3]:end+=1
            out.append(' '*int(''.join(q[0] for q in cells[i:end])))
            i=end
        else:
            out.append(c)
            i+=1
    return ''.join(out)
def verify():
    check()
    for n in names:
        lines=(src/(n+'.txt')).read_text().splitlines()
        for tag in 'BCDE':
            for line in lines:
                if tag=='C' and n.startswith('code'):w=7
                else:w=6
                if tag in ('D','E') and n.startswith('commits'):
                    copy=unpack(shape_row(line,tag)).lstrip()
                else:copy=unpack(chars(line,w,tag))
                exp=line.rstrip()
                if tag=='E' and n.startswith('commits'):
                    exp=re.sub(r'^(\d+\|)[0-9a-f]{40} ',r'\1',exp)
                assert copy==exp+'¶',(n,tag,line)
        print(n,len(lines),'rows OK')
if __name__=='__main__':verify()
