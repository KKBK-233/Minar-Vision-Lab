"""将 21 页合成数据及盲答内嵌到离线复核页，图片由字模即时还原。"""
import json
from experiment import make
from followup import followup
from layout import ROOT,FONT,ALL_PLANS
from score import ANSWERS,load_answers


def payload():
    sections={}
    for title,pages,prefix,count in [('主试验',make(),'R',6),('追加试验',followup(),'F',3)]:
        answers=load_answers(ANSWERS,prefix,count)
        records={}
        for a in pages:
            key=str(a['page'])
            r=records.setdefault(key,dict(rows=[],v={}))
            if len(r['rows'])<len(a['rows']):
                r['rows']=[' '.join([tag,*fields]) for tag,fields in a['rows']]
            r['v'][a['plan']]=[a['name'],a['ask'],a['copies'],answers[a['name']],a['extra']]
        sections[title]=records
    return dict(font=FONT,plans=ALL_PLANS,sections=sections)


if __name__=='__main__':
    template=(ROOT/'tools/viewer.tpl').read_text(encoding='utf8')
    template=template.replace('/*PIXELS*/',(ROOT/'tools/raster.cjs').read_text(encoding='utf8').strip())
    data=json.dumps(payload(),separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
    (ROOT/'tools/Minar-review.html').write_text(template.replace('/*DATA*/',data),encoding='utf8')
