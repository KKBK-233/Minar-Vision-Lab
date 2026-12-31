"""独立复核。只用原来的题挑选方案，在未参与选择的行复测。"""
from prepare import *
from score import report,cost
from holdout import choose
def select():
    result={}
    for docs in [names[:1],names[1:]]:
        candidates=[]
        for label in 'ABCD':
            values,_,_=report(label)
            items=[x for x in values if x['name']in docs]
            # 先最大化整行全对数，同分时才看图像面积预算。
            candidates.append((-sum(x['exact']for x in items),sum(x['patch32']for x in items),label))
        for name in docs:result[name]=min(candidates)[2]
    return result

def choose_pack():
    selection=select()
    print('direct image selection',selection)
    (p/'selected.json').write_text(json.dumps(selection,indent=2))
    dest=p/'out/I'
    dest.mkdir(exist_ok=True)
    for f in dest.glob('*.png'):f.unlink()
    legend={}
    for n,label in selection.items():
        folder=src if label=='A' else p/'out'/label
        for f in folder.glob(n+'.page*.png'):
            shutil.copyfile(f,dest/f.name)
        legend[n]=(src/(n+'.legend.txt')).read_text()
        if label!='A': legend[n]+=' Purple line numbers and colored characters are plain text. Changes of color add no spaces.'
    assign('I',dest,legend,qs=choose())
if __name__=='__main__':choose_pack()
