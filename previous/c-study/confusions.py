from metric import *
def confusion(p):
    data=read(p)
    lines=[]
    for cond,rs in group(data,'cond').items():
        errors=collections.Counter()
        positions=collections.Counter()
        for r in rs:
            for k in ['Red','Blue']:
                for idx,(truth,guess) in enumerate(zip(r['truth'+k],r['guess'+k])):
                    if truth!=guess:
                        errors[(truth,guess)]+=1;positions[idx]+=1
        print(p,cond,'incorrect',sum(errors.values()),'O0',errors[('O','0')]+errors[('0','O')],'top',errors.most_common(4))
        for (t,g),n in errors.most_common():lines.append(dict(stage=p,cond=cond,truth=t,guess=g,count=n))
    return lines
if __name__=='__main__':
    import sys
    save('mistakes.csv',[r for p in sys.argv[1:] for r in confusion(p)])
