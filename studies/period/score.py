"""读出各模型在相同题图上的答卷。正值表示留出页上的位置预测优于页均值基线。"""
import csv, argparse, re
from pathlib import Path
import numpy as np
base = Path(__file__).resolve().parent
conditions = {'A': ['small', 'ref', 'large'], 'B': ['white', 'marked', 'gray']}
models = {'p16_32': (16, 32), 'p14_28': (14, 28), 'p16': (16,), 'p32': (32,), 'p14': (14,), 'p28': (28,)}

def dump(output, rows):
    with output.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def load(folder):
    given = {}
    for group in ('A1', 'A2', 'A3', 'B1', 'B2', 'B3'):
        for ln in (folder / (group + '.ans')).read_text(encoding='utf-8-sig').splitlines():
            if not ln.strip():
                continue
            name, *ans = ln.split()
            if not name.startswith(group) or name in given:
                raise ValueError(f'Unexpected or duplicate image in {group}: {name}')
            if len(ans) != 24 or any(not re.fullmatch('[ABCD]{6}', a) for a in ans):
                raise ValueError(f'Expected 24 groups of six letters (A-D) for {name}')
            given[name] = ''.join(ans)
    with (base / 'targets.csv').open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 10368 or set(given) != {r['name'] for r in rows}:
        raise ValueError('Expected exactly 72 image answers matching targets.csv')
    used = dict.fromkeys(given, 0)
    for r in rows:
        n = r['name']
        r['answer'] = given[n][used[n]]
        used[n] += 1
        r['correct'] = int(r['truth'] == r['answer'])
    assert set(used.values()) == {144}
    return rows

def center(matrix):
    return matrix - matrix.mean(axis=1, keepdims=True)

def compare(y, z, periods):
    X = np.stack([center(f(2 * np.pi * y / t)) for t in periods for f in (np.sin, np.cos)], axis=-1)
    errors = []
    for k in range(len(y)):
        train = np.arange(len(y)) != k
        coef = np.linalg.lstsq(X[train].reshape(-1, X.shape[-1]), z[train].ravel(), rcond=None)[0]
        errors.append(np.mean((z[k] - X[k] @ coef) ** 2))
    return np.array(errors)

def analyse(folder, output):
    rows = load(folder)
    pages = []
    arr = []
    for stage, methods in conditions.items():
        for method in methods:
            cells = [r for r in rows if r['stage'] == stage and r['method'] == method]
            blocks = [[r for r in cells if int(r['page']) == p] for p in range(1, 13)]
            assert all((len(b) == 144 for b in blocks))
            y = np.array([[float(r['y']) for r in b] for b in blocks])
            raw = np.array([[r['correct'] for r in b] for b in blocks])
            z = center(raw)
            baseline = (z * z).mean(axis=1)
            loss = {k: compare(y, z, v) for k, v in models.items()}
            wins = loss['p16_32'] < loss['p14_28']
            for j in range(len(blocks)):
                pages.append(dict(stage=stage, method=method, page=j + 1, source=stage + str(j + 1), file=blocks[j][0]['name'], baseline=baseline[j], **{k: v[j] for k, v in loss.items()}))
            row = dict(stage=stage, method=method, n=raw.size, acc_pct=round(100 * raw.mean(), 3), wins16_32=int(sum(wins)), baseline=baseline.mean())
            for k, v in loss.items():
                row[k + '_gain_x100'] = round(100 * (baseline - v).mean(), 5)
                row[k + '_reduction_pct'] = round(100 * (1 - v.sum() / baseline.sum()), 3) if baseline.sum() > 0 else ''
            arr.append(row)
    output.mkdir(exist_ok=True, parents=True)
    dump(output / 'summary.csv', arr)
    dump(output / 'pages.csv', pages)
    dump(output / 'cells.csv', rows)
    print('Source / setup / paired score wins out of 12 / relative squared error reduction in %')
    print('                                 16+32     14+28     16      32       14       28')
    for r in arr:
        print(r['stage'], r['method'].ljust(10), r['wins16_32'], ' ' * 12, ' '.join((str(r[k + '_reduction_pct']).rjust(7) for k in models)))
    print('Total', sum((r['wins16_32'] for r in arr)), 'of', len(pages))
    grouped = []
    for name in sorted(set((p['source'] for p in pages))):
        block = [p for p in pages if p['source'] == name]
        assert len(block) == 3
        summary = {c: sum((p[c] for p in block)) / 3 for c in ['baseline', *models]}
        grouped.append(dict(source=name, **summary, win16_32=int(summary['p16_32'] < summary['p14_28']), beats16=int(summary['p16_32'] < summary['p16'])))
    dump(output / 'sources.csv', grouped)
    print('Source wins for 16+32 over 14+28 / over 16 alone', sum((t['win16_32'] for t in grouped)), sum((t['beats16'] for t in grouped)), 'of', len(grouped))
    b = sum((r['baseline'] for r in pages))
    for k in models:
        print(k, 'relative (%)', round(100 * (1 - sum((r[k] for r in pages)) / b), 4) if b else 'undefined')
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('input', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    analyse(args.input, args.output)
