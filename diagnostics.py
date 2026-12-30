"""按三行节奏拆分识别率，并估计每页可正确读出的样式数量。"""
from collections import Counter
import random
from statistics import mean
from pathlib import Path
from experiment import BUILD,make,write_csv
from layout import ALL_PLANS
from score import ANSWERS,grade,load_answers


def split_cycles(detail,plans):
    result=[]
    for m in plans:
        for i in range(3):
            part=[q for q in detail if q['plan']==m and (q['row']-1)%3==i]
            shared=[q for q in part if q['task']=='shared']
            copy=[q for q in part if q['task']=='copy']
            residues=Counter(ALL_PLANS[m][j]%32 for j in range(i,50,3))
            result.append(dict(plan=m,cycle_row=i+1,mod32=' '.join(map(str,sorted(residues))),
                               n=len(shared)*6,cell=sum(k['hits']for k in shared),
                               cell_pct=round(mean(k['hits']for k in shared)*100/6,2),
                               word_n=len(copy),word=sum(k['exact']for k in copy),
                               char_pct=round(mean(k['hits']for k in copy)*100/8,2)))
    return result


def extrapolate(records,plans,anchor):
    # 共同题只估计前 50 行。新增区段单独抽样。返回的是估计数量，不是逐页全量读数。
    def values(plan):
        fixed=300
        tail=6*(len(ALL_PLANS[plan])-50)
        s=sorted([x for x in records if x['plan']==plan],key=lambda t:t['page'])
        return [fixed*t['cell']/96+tail*t['extra']/12 for t in s]
    ref=values(anchor)
    size=len(ref)
    rng=random.Random(14782)
    resamples=[rng.choices(range(size),k=size)for _ in range(20000)]
    result=[]
    for m in plans:
        v=values(m)
        diffs=[a-b for a,b in zip(v,ref)]
        diff=sorted(sum(diffs[i]for i in q)/size for q in resamples)
        capacity=len(ALL_PLANS[m])*6
        result.append(dict(plan=m,capacity=capacity,estimated_correct=round(mean(v),2),
                           estimated_errors=round(capacity-mean(v),2),baseline=anchor,
                           difference=round(mean(diffs),2),low=round(diff[499],2),high=round(diff[19499],2)))
    return result


if __name__=='__main__':
    import argparse
    from followup import followup,PLANS as F
    from layout import PLANS as R
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--answers',default=ANSWERS,type=Path)
    cli.add_argument('--out',default=BUILD/'analysis',type=Path)
    cli.add_argument('--main-only',action='store_true')
    args=cli.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    scores,details=grade(make(),load_answers(args.answers))
    write_csv(args.out/'cycles.csv',split_cycles(details,['offset','three']))
    write_csv(args.out/'estimated.csv',extrapolate(scores,R,'fixed'))
    if not args.main_only:
        scores,details=grade(followup(),load_answers(args.answers,'F',3))
        write_csv(args.out/'fit-estimated.csv',extrapolate(scores,F,'dynamic'))
