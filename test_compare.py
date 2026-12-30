"""比较工具的合成答卷校验。示例仅保留在临时目录。"""
import csv
from pathlib import Path
import tempfile
import unittest

from compare import run
from score import ANSWERS


class ComparisonTests(unittest.TestCase):
    def test_one_cell(self):
        for stage, prefix, n, count in [('main','R',1152,24), ('followup','F',864,12)]:
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for p in ANSWERS.glob(prefix + '?.ans'):
                    (root / p.name).write_bytes(p.read_bytes())
                target = root / 'result'
                with self.assertRaises(ValueError):
                    run(root, target, 'fixture', stage)
                # 取第一张图的第一个共同题，置换一个字母，确保正确性翻转。
                from experiment import make
                from followup import followup
                item = (make if stage == 'main' else followup)()[0]
                path = root / (prefix + '1.ans')
                lines = path.read_text().splitlines()
                ix = next(i for i,x in enumerate(lines) if x.split()[0] == item['name'])
                groups = lines[ix].split()
                row = item['shared'][0]
                i = item['ask'].index(row) + 1
                correct = item['rows'][row-1][0][0]
                was_right = groups[i][0] == correct
                groups[i] = (('B' if correct == 'A' else 'A') if was_right else correct) + groups[i][1:]
                lines[ix] = ' '.join(groups)
                path.write_text('\n'.join(lines) + '\n')
                run(root, target, 'fixture', stage)
                with (target / 'comparison.csv').open(encoding='utf-8') as f:
                    rows = list(csv.DictReader(f))
                self.assertEqual(len(rows), count)
                changed = [r for r in rows if r['metric']=='cell' and float(r['delta_pp'])!=0]
                self.assertEqual(len(changed), 1)
                self.assertEqual(changed[0]['plan'], item['plan'])
                self.assertEqual(int(changed[0]['n']), n)
                self.assertEqual(float(changed[0]['delta_pp']), round((-100 if was_right else 100) / n, 3))
                self.assertTrue(all(float(r['delta_pp'])==0 for r in rows if r['metric'] in ['word','char']))
