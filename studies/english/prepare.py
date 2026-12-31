from pathlib import Path
import json,shutil
p=Path(__file__).resolve().parent
src=p/'source'
meta=json.loads((p/'pin.json').read_text())
names=list(meta['questions'])
def assign(label,source=src,legend=None,qs=None):
    for i in range(3):
        d=p/'blind'/(label+str(i+1));d.mkdir(exist_ok=True,parents=True)
        jobs=[]
        for k,n in enumerate(names[i:]+names[:i]):
            files=[]
            for j,f in enumerate(sorted(source.glob(n+'.page*.png'))):
                new=d/f"{k+1}-{j}.png"
                shutil.copyfile(f,new)
                files.append(new.name)
            assert files
            rule=(src/(n+'.legend.txt')).read_text() if legend is None else legend[n]
            lines=(qs or meta['questions'])[n]
            question='The pictures show a text, page after page. '+rule+'\n\nEach line starts with its number and "|". Copy these lines exactly, character for character, without the number, the bar, the spaces at the start and the ¶: '+', '.join(map(str,lines))+'. Do not use any tool. Answer only with a JSON object from the line number to its text.'
            jobs.append(f"Task {k+1}: "+' '.join(files)+'\n'+question)
        (d/'questions.txt').write_text('\n\n'.join(jobs))
if __name__=='__main__':assign('A')
