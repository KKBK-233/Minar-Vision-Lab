"""取抽题成绩至少 53/54 中预算最少的版本，换读者逐条抄完整页。"""
from sentences import *
def pick():
    summary,_=score()
    eligible=[r for r in summary if r['exact']>=53]
    return min(eligible,key=lambda r:float(r['est']))['label']
def full_pack():
    label=pick()
    print('Full-page test',label)
    (dest/'selected.txt').write_text(label+'\n')
    for i in range(1,4):
        d=p/'blind'/('N'+str(i))
        d.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(dest/(label+'.png'),d/'1-0.png')
        (d/'questions.txt').write_text('Task 1: 1-0.png\nEach entry starts with a purple number and a bar and ends with a grey ¶. There may be multiple entries in one row. Transcribe ALL 107 numbered entries exactly, excluding their numbers, bars and ¶ marks. Preserve case, spaces and punctuation. Return one JSON object mapping the numbers 1 through 107 to their texts. Do not use any tool.')
def full_score(fixed=False):
    label=(dest/'selected.txt').read_text().strip()
    if not fixed:assert label==pick()
    detail=[]
    summary=[]
    for i in range(1,4):
        replies=json.loads((p/'answers'/f'N{i}.jsonl').read_text())
        replies,wrapper=normalized(replies)
        assert set(replies).issubset({str(j) for j in range(1,108)})
        for t in materials():
            j=t['id']
            s=t['text']
            raw=str(replies.get(str(j),'')).strip()
            detail.append(dict(label=label,reader=i,id=j,held=int(j not in targets()),wrapper=wrapper,strict=int(raw==s and not wrapper),exact=int(raw==s),edits=distance(s,raw),truth=s,raw=raw))
    for group in ['all','new','screened']:
        ds=[d for d in detail if group=='all'or d['held']==int(group=='new')]
        total=sum(d['exact']for d in ds)
        n3=sum(all(d['exact']for d in ds if d['id']==j)for j in {r['id']for r in ds})
        per=' '.join(str(sum(d['exact']for d in ds if d['reader']==i))for i in (1,2,3))
        summary.append(dict(label=label,group=group,n=len(ds),strict=sum(d["strict"] for d in ds),exact=total,per_reader=per,total_groups=n3,edits=sum(d['edits']for d in ds),length=sum(len(d['truth'])for d in ds)))
    write('sentences/whole.csv',summary)
    write('sentences/whole-detail.csv',detail)
    return summary,detail
if __name__=='__main__':
    import sys
    if '--score' in sys.argv: print(full_score(fixed='--fixed' in sys.argv)[0])
    else: full_pack()
