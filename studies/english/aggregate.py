from score import *
from collections import Counter
from statistics import mean
from holdout import choose
from select_plan import select
def totals():
    labels='ABCDEHI'
    assert choose()==json.loads((p/'held.json').read_text())
    assert select()==json.loads((p/'selected.json').read_text())
    everything=[report(label)for label in labels]
    for name,sets in zip(['scores','detail','sizes'],zip(*everything)):
        write(name+'.csv',sum(sets,[]))
    wrong,overview=[],[]
    for label,(vs,ds,sz) in zip(labels,everything):
        assert len(ds)==54
        r=vs[-1].copy()
        r['code']=vs[0]['exact']
        r['whole_log']=vs[1]['exact']+vs[2]['exact']
        r['code_cost']=vs[0]['image_est']
        r['log_cost']=round(sum(s['image_est']for s in vs[1:3]),1)
        r['total_groups']=sum(all(d['exact']for d in ds if d['line']==l and d['name']==n)for n,l in set((d['name'],d['line'])for d in ds))
        r['saving_pct']=round(100*(1-r['image_est']/everything[0][0][-1]['image_est']),2)
        overview.append(r)
        for n,line in sorted(set((x['name'],x['line']) for x in ds)):
            g=[d for d in ds if d['line']==line and d['name']==n]
            wrong.append(dict(label=label,name=n,line=line,exact=sum(q['exact']for q in g),edits=sum(q['edits']for q in g)))
    write('by-line.csv',wrong)
    write('overview.csv',overview)
    return overview
if __name__=='__main__':
    for x in totals():print(x)
