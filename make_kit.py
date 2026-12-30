"""打包只包含题单和图像的读者材料，绝不写入答案、真值或版本分配。"""
import zipfile
from experiment import ROOT,BUILD,generate,make
from followup import FOLDER,followup


def make_kit():
    tasks=[(BUILD,make(),12),(FOLDER,followup(),9)]
    out=BUILD/'Minar-blind-kit.zip'
    out.parent.mkdir(exist_ok=True)
    prompt=(ROOT/'BLIND.md').read_text(encoding='utf8')
    expected=set()
    for folder,pages,n in tasks:
        generate(pages,folder)
    with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as pack:
        for folder,pages,n in tasks:
            for name in sorted({a['name'][:2] for a in pages}):
                pack.writestr(name+'/BLIND.md',prompt.replace('12 行',str(n)+' 行'))
                files=['questions.txt']+[a['name']+'.png'for a in pages if a['name'].startswith(name)]
                assert len(files)==n+1
                for entry in files:
                    pack.write(folder/name/entry,name+'/'+entry)
                expected.update([name+'/'+x for x in files+['BLIND.md']])
    with zipfile.ZipFile(out) as f:
        assert sorted(f.namelist())==sorted(expected)
        assert len(expected)==117 and f.testzip() is None
    print(out)


if __name__=='__main__':
    make_kit()
