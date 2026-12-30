"""运行 python -m unittest，添加 VERIFY_ALL=1 可验证全部 99 张原始图。"""
import csv
import hashlib
import os
import struct
import unittest
import zlib
from collections import Counter

from experiment import make,question
from followup import followup,PLANS as EXTRA
from layout import ROOT,W,H,PLANS,draw,png
from score import ANSWERS,load_answers,grade,summarize


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages=make()
        with (ROOT/'data/manifest.csv').open(encoding='utf8') as f:
            cls.manifest={v['name']:v for v in csv.DictReader(f)}

    def test_design(self):
        self.assertEqual(len(self.pages),72)
        self.assertEqual(len(self.manifest),72)
        for i in range(1,7):
            group=[p for p in self.pages if p['reader']==i]
            self.assertEqual(len({p['page'] for p in group}),12)
            self.assertEqual(Counter(p['plan']for p in group),{k:2 for k in PLANS})
        for i in range(1,13):
            group=[p for p in self.pages if p['page']==i]
            self.assertEqual(set(p['plan']for p in group),set(PLANS))
            for p in group:
                self.assertEqual(p['rows'][:50],group[0]['rows'][:50])
                self.assertEqual(p['shared'],group[0]['shared'])
                self.assertEqual(p['copies'],group[0]['copies'])
                self.assertEqual(len(set(p['ask']+[r for r,c in p['copies']])),26)
                self.assertEqual(Counter(p['rows'][r-1][0][c-1]for r,c in p['copies']),
                                 {k:2 for k in 'ABCD'})
                self.assertEqual(len(question(p).split()),29)
                self.assertTrue(all(0<n<=len(p['rows'])for n in p['ask']))

    def test_periods(self):
        for k,ys in PLANS.items():
            self.assertGreaterEqual(min(ys),47)
            self.assertLessEqual(max(ys)+11,H)
            self.assertEqual(ys,sorted(set(ys)))
        self.assertEqual([y-1 for y in PLANS['three']],PLANS['offset'])
        for name,n,pixels in [('three',3,32),('offset',3,32),('seven',7,64),('four',4,32)]:
            y=PLANS[name]
            self.assertEqual({b-a for a,b in zip(y,y[n:])},{pixels})

    def test_pixels(self):
        pages=self.pages if os.environ.get('VERIFY_ALL')=='1' else self.pages[:6]
        for p in pages:
            m=self.manifest[p['name']]
            raw,hits=draw(p['rows'],p['plan'])
            self.assertEqual(m['rgb_sha256'],hashlib.sha256(raw).hexdigest())
            self.assertEqual(int(m['conflicts']),sum(hits))
            if p['plan'] not in ['four','seven']:
                self.assertEqual(sum(hits),0)
            img=png(raw)
            self.assertEqual(struct.unpack('>II',img[16:24]),(W,H))
            n=struct.unpack('>I',img[33:37])[0]
            decoded=zlib.decompress(img[41:41+n])
            self.assertEqual(len(decoded),H*(1+3*W))
            self.assertEqual(raw,b''.join(decoded[j+1:j+1+3*W]for j in range(0,len(decoded),1+3*W)))

    def test_followup(self):
        group=followup()
        self.assertEqual(len(group),27)
        self.assertEqual(len(EXTRA['fit52']),52)
        with (ROOT/'data/followup.csv').open(encoding='utf8')as f:
            manifest={v['name']:v for v in csv.DictReader(f)}
        for i in range(1,4):
            own=[p for p in group if p['reader']==i]
            self.assertEqual(Counter(p['plan']for p in own),{k:3 for k in EXTRA})
        for p in group:
            shared=group[(p['page']-1)*3]
            self.assertEqual(shared['shared'],p['shared'])
            self.assertEqual(shared['copies'],p['copies'])
            self.assertEqual(shared['rows'][:50],p['rows'][:50])
            self.assertEqual(len(set(p['ask']+[n for n,c in p['copies']])),26)
            if p['page']==1 or os.environ.get('VERIFY_ALL')=='1':
                raw,hits=draw(p['rows'],p['plan'])
                self.assertEqual(sum(hits),0)
                self.assertEqual(hashlib.sha256(raw).hexdigest(),manifest[p['name']]['rgb_sha256'])

    @unittest.skipUnless((ROOT/'reports/fit-summary.csv').exists(),'追加答卷尚未收齐')
    def test_fit_scoring(self):
        s,d=grade(followup(),load_answers(ANSWERS,'F',3))
        self.assertEqual(len(d),27*26)
        with (ROOT/'reports/fit-summary.csv').open(encoding='utf8')as f:
            rows=summarize(s,EXTRA,ROOT/'data/followup.csv')
            self.assertEqual(list(csv.DictReader(f)),[{k:str(v)for k,v in r.items()}for r in rows])

    def test_neighborhood(self):
        from neighbors import neighbors
        perfect = {p['name']: [p['rows'][r-1][0] for r in p['ask']] +
                   [p['rows'][r-1][1][j-1] for r,j in p['copies']] for p in self.pages}
        summary = neighbors(self.pages, perfect, PLANS)
        self.assertTrue(all(x['pct'] == 100 for x in summary))
        for plan in PLANS:
            total = sum(6 for p in self.pages if p['plan'] == plan for r in p['shared'] if 2 <= r <= 49)
            for feature in ('color', 'slant'):
                rows = [x for x in summary if x['feature'] == feature and x['plan'] == plan]
                self.assertEqual(total, sum(x['n'] for x in rows if x['cycle_row'] == 'all'))
                if plan in ('three','offset'):
                    self.assertEqual(total, sum(x['n'] for x in rows if x['cycle_row'] != 'all'))

    def test_examples(self):
        for plan in ('fixed','dynamic','three','offset','fit52','seven','four'):
            from layout import ALL_PLANS
            rows=make()[0]['rows'][:len(ALL_PLANS[plan])]
            rgb,_=draw(rows,plan)
            path=ROOT/'examples'/(plan+'.png')
            self.assertEqual(zlib.decompress(path.read_bytes()[41:-16]),
                             zlib.decompress(png(rgb)[41:-16]))

    def test_excess(self):
        with self.assertRaises(ValueError):
            draw(self.pages[0]['rows'][:53],'three')
        for s in ['abc$','九','012345678']:
            with self.assertRaises(ValueError):
                draw([('AAAAAA',[s]*6)],'fixed')

    def test_scoring(self):
        perfect={}
        for p in self.pages:
            perfect[p['name']]=([p['rows'][n-1][0] for n in p['ask']]+
                                [p['rows'][n-1][1][j-1] for n,j in p['copies']])
        perfect['R101'][-1]='?'+perfect['R101'][-1][1:]
        s,_=grade(self.pages,perfect)
        self.assertEqual((s[0]['cell'],s[0]['line'],s[0]['word'],s[0]['char'],s[0]['extra']),(96,16,7,63,12))
        del perfect['R101']
        with self.assertRaises(ValueError):
            grade(self.pages,perfect)

    @unittest.skipUnless((ROOT/'reports/summary.csv').exists(),'答卷尚未收齐')
    def test_published(self):
        s,d=grade(self.pages,load_answers(ANSWERS))
        self.assertEqual(len(d),72*26)
        with (ROOT/'reports/summary.csv').open(encoding='utf8')as f:
            self.assertEqual(list(csv.DictReader(f)),[{k:str(v)for k,v in r.items()}for r in summarize(s)])


if __name__=='__main__':
    unittest.main()
