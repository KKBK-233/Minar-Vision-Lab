"""校验答卷并计算配对差异。样式、整行和内容抄写分开计分。"""
import argparse
import csv
from pathlib import Path
import random
import re

from experiment import BUILD,ROOT,make,write_csv
from layout import PLANS

ANSWERS=ROOT/'data'/'answers'
COUNTS={'cell':96,'line':16,'word':8,'char':64,'extra':12}


def load_answers(folder,prefix="R",count=6):
    rows={}
    for i in range(1,count+1):
        path=folder/f'{prefix}{i}.ans'
        for line in path.read_text(encoding='utf8').splitlines():
            if not line.strip():
                continue
            name,*groups=line.split()
            if name in rows or not name.startswith(f'{prefix}{i}') or len(groups)!=26:
                raise ValueError(f'{path.name} 题号或题数错误 {name}')
            if not all(re.fullmatch('[ABCD]{6}',a)for a in groups[:18]):
                raise ValueError(f'{name} 样式格式错误')
            # 抄错长度也应计入错误，绝不纠正、补字或忽略大小写。
            rows[name]=groups
    return rows


def grade(pages,answers):
    if {p['name'] for p in pages}!=set(answers):
        raise ValueError('缺页、重复页或有不属于本试验的页号')
    summary,details=[],[]
    for p in pages:
        result=answers[p['name']]
        key={t:p[t] for t in ['name','page','reader','plan']}
        counts=dict.fromkeys(COUNTS,0)
        for pos,s in zip(p['ask'],result[:18]):
            truth=p['rows'][pos-1][0]
            hits=sum(x==y for x,y in zip(truth,s))
            task='shared' if pos in p['shared'] else 'extra'
            if task=='shared':
                counts['cell']+=hits
                counts['line']+=int(truth==s)
            else:
                counts['extra']+=hits
            details.append(dict(**key,task=task,row=pos,col='',truth=truth,answer=s,hits=hits,exact=int(truth==s)))
        for (pos,col),s in zip(p['copies'],result[18:]):
            truth=p['rows'][pos-1][1][col-1]
            hits=sum(x==y for x,y in zip(truth,s))
            counts['word']+=int(truth==s)
            counts['char']+=hits
            details.append(dict(**key,task='copy',row=pos,col=col,truth=truth,answer=s,hits=hits,exact=int(truth==s)))
        summary.append(dict(**key,**counts))
    return summary,details


def compare(pages,pairs=None):
    # 同一份内容下不同版本由不同会话作答。配对单位是来源页。
    rng=random.Random(919228)
    size=len({p["page"]for p in pages})
    draws=[rng.choices(range(size),k=size)for _ in range(20000)]
    effects=[]
    for a,b in pairs or [('fixed','dynamic'),('fixed','offset'),('fixed','three'),('dynamic','three'),('offset','three'),('three','seven'),
                ('three','four'),('fixed','seven'),('fixed','four')]:
        for metric,n in list(COUNTS.items())[:4]:
            def series(m):
                return {s['page']:s[metric]for s in pages if s['plan']==m}
            x,y=series(a),series(b)
            delta=[y[i]-x[i]for i in range(1,size+1)]
            rates=sorted(sum(delta[i]for i in d)for d in draws)
            def pct(k):
                return round(k*100/(size*n),3)
            effects.append(dict(before=a,after=b,metric=metric,difference=pct(sum(delta)),
                                low=pct(rates[499]),high=pct(rates[19499]),
                                wins=sum(k>0 for k in delta),losses=sum(k<0 for k in delta)))
    return effects


def summarize(scores,plans=PLANS,manifest=ROOT/'data'/'manifest.csv'):
    with manifest.open(encoding='utf8') as f:
        images=list(csv.DictReader(f))
    if {x['name']:x['plan']for x in images}!={x['name']:x['plan']for x in scores}:
        raise ValueError('图像分配与计分配置不符')
    records=[]
    for plan,ys in plans.items():
        sub=[r for r in scores if r['plan']==plan]
        rec=dict(plan=plan,rows=len(ys),fields=len(ys)*6,
                 conflicts=sum(int(x['conflicts'])for x in images if x['plan']==plan))
        for key,n in COUNTS.items():
            rec[key]=sum(z[key]for z in sub)
            rec[key+'_total']=len(sub)*n
            rec[key+'_pct']=round(100*rec[key]/rec[key+'_total'],3)
        records.append(rec)
    return records


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--answers',type=Path,default=ANSWERS)
    cli.add_argument('--out',type=Path,default=BUILD/'results')
    opt=cli.parse_args()
    scores,details=grade(make(),load_answers(opt.answers))
    result=summarize(scores)
    opt.out.mkdir(exist_ok=True,parents=True)
    for name,items in [('pages',scores),('details',details),('summary',result),('effects',compare(scores))]:
        write_csv(opt.out/(name+'.csv'),items)
    print('plan          rows   cell%  line%  word%  char%   extra%')
    for a in result:
        print(f"{a['plan']:<13}{a['rows']:>5}",*(f"{a[m+'_pct']:6.1f}"for m in COUNTS))

if __name__=='__main__':
    main()
