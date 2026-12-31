"""从两方原始盲答复核 F 组整串对照与四态混淆矩阵。"""
import csv
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from compare import run
from experiment import ROOT
from followup import followup
from score import ANSWERS, grade, load_answers

RECORD = ROOT / 'runs' / 'opus-5.6'


class OpusRecord(unittest.TestCase):
    def test_reports(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / 'check'
            run(RECORD / 'answers', target, 'claude-opus-5-6', 'followup')
            for filename in ['details.csv', 'pages.csv', 'summary.csv', 'comparison.csv']:
                with self.subTest(file=filename):
                    expected = (RECORD / 'followup' / filename).read_bytes()
                    self.assertEqual(expected, (target / filename).read_bytes())

    def test_styles_and_transcription(self):
        with (RECORD / 'followup' / 'style-confusion.csv').open(encoding='utf8') as f:
            matrix = list(csv.DictReader(f))
        self.assertEqual(len(matrix), 8)
        layouts = {}
        for label, folder, expected in [
            ('Astra', ANSWERS, (47, 1176, 2384, 2349)),
            ('Opus 5.6', RECORD / 'answers', (139, 1522, 1863, 2345)),
        ]:
            pages, details = grade(followup(), load_answers(folder, 'F', 3))
            self.assertEqual(len(pages), 27)
            self.assertEqual(len(details), 702)
            layouts[label] = {row['name']: row['word'] for row in pages}
            counts = Counter(
                (a, b) for row in details if row['task'] == 'shared'
                for a, b in zip(row['truth'], row['answer'])
            )
            self.assertEqual(sum(counts.values()), 2592)
            rows = [r for r in matrix if r['model'] == label]
            self.assertEqual({r['truth'] for r in rows}, set('ABCD'))
            for r in rows:
                self.assertEqual(int(r['total']), sum(int(r[k]) for k in 'ABCD'))
                for k in 'ABCD':
                    self.assertEqual(int(r[k]), counts[r['truth'], k])
            color = sum(n for (a, b), n in counts.items() if (a in 'AB') == (b in 'AB'))
            tilt = sum(n for (a, b), n in counts.items() if (a in 'BD') == (b in 'BD'))
            scores = tuple(sum(p[k] for p in pages) for k in ('word', 'char'))
            self.assertEqual((*scores, color, tilt), expected)
        self.assertEqual(layouts['Astra'].keys(), layouts['Opus 5.6'].keys())
        for name, correct in layouts['Astra'].items():
            self.assertGreater(layouts['Opus 5.6'][name], correct, name)


if __name__ == '__main__':
    unittest.main()
