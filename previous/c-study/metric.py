from pathlib import Path
import csv,json,random,collections,math
root=Path(__file__).resolve().parent
def group(data,key):
    d=collections.defaultdict(list)
    for a in data:d[a[key]].append(a)
    return d
def read(prefix):
    out=[]
    for file in sorted(root.glob(prefix+'[123][123456789].json')):
        meta=json.loads(file.read_text())
        lines=file.with_suffix('.txt').read_text().upper().strip().splitlines()
        ans={int(a[0]):a[1:] for l in lines if (a:=l.split())}
        assert len(ans)==len(meta),(file,len(ans),len(meta))
        for n,m in enumerate(meta,1):
            assert len(ans[n])==8 and all(len(x)==8 for x in ans[n]),(file,n,ans[n])
            for j,(t,b) in enumerate(m['rows']):
                x,y=ans[n][2*j:2*j+2]
                u,v,w,h=(b,t,y,x) if (m.get('flip',0)+(j if m.get('alt',True) else 0))%2 else (t,b,x,y)
                red=sum(e==f for e,f in zip(u,w));blue=sum(e==f for e,f in zip(v,h))
                both=sum(e==f and g==i for e,f,g,i in zip(u,w,v,h))
                wrong=sum(int(e==i)+int(g==f) for e,f,g,i in zip(u,w,v,h) if e!=g)
                out.append(dict(stage=prefix,file=file.stem,reader=file.stem[1],step=file.stem[2],block=n,idx=m['id'],row=j+1,cond=m['cond'],dx=m['dx'],dy=m['dy'],pitch=m['pitch'],truthRed=u,truthBlue=v,guessRed=w,guessBlue=h,red=red,blue=blue,both=both,none=8-red-blue+both,correct=red+blue,wrongLayer=wrong,fullred=int(red==8),fullblue=int(blue==8),full=int(both==8),n=8))
    return out
def save(file,data):
    with (root/file).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def summary(data,key):
    return {k:{field:sum(s[field] for s in v) for field in ['n','red','blue','both','none','correct','wrongLayer','fullred','fullblue','full']} for k,v in group(data,key).items()}
def printscore(data,key):
    result=summary(data,key)
    for k,r in sorted(result.items()):
        n=r['n']
        print(k,n,*(round(r[c]/n*100,2) for c in ['red','blue','both']), r['full'],'/',n//8,'full layers',r['fullred']+r['fullblue'])
def compare(data,f,t,metric='both'):
    x=[s for s in data if s['cond']==f];y=[s for s in data if s['cond']==t]
    X=summary(x,'idx');Y=summary(y,'idx')
    assert X.keys()==Y.keys()
    for k,w in group(x+y,'idx').items():
        assert len(w)==8 and len(set((a['row'],a['truthRed'],a['truthBlue']) for a in w))==4,k
    dif=[(Y[k][metric]-X[k][metric])/32*100 for k in X]
    rng=random.Random(1287)
    boot=sorted(sum(rng.choices(dif,k=len(dif)))/len(dif) for _ in range(10000))
    result={'from':f,'to':t,'metric':metric,'delta_pp':round(sum(dif)/len(dif),3),'lo':round(boot[249],3),'hi':round(boot[9749],3),'win':sum(d>0 for d in dif),'tie':dif.count(0.),'loss':sum(d<0 for d in dif)}
    print(result)
    return result
def report(p):
    data=read(p)
    save(p+'-rows.csv',data)
    totals=summary(data,'cond')
    save(p+'-summary.csv',[dict(condition=k,**v) for k,v in sorted(totals.items())])
    if p=='G':
        printscore(data,'dy');printscore(data,'dx')
        for dy in range(10):print(dy,[round(totals[str(dx)+'_'+str(dy)]['both']/96*100,1) for dx in range(6)])
        print('best',sorted(totals.items(),key=lambda p:p[1]['both'],reverse=True)[:5])
    else:
        printscore(data,'cond')
        for k,d in group(data,'reader').items():print('reader',k);printscore(d,'cond')
        contrasts=[]
        for x,y in __import__('itertools').combinations(totals,2):contrasts.append(compare(data,x,y))
        save(p+'-comparisons.csv',contrasts)
    return data
if __name__=='__main__':
    import sys
    for p in sys.argv[1:] or ['L','G','V','D','K','T','M']:report(p)
