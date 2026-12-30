"""把同题新盲答和 Astra 基线配对，单独输出新读者的分数与差值。"""
import argparse
from pathlib import Path

from experiment import ROOT, make, write_csv
from followup import PLANS as EXTRA, followup
from layout import PLANS
from score import ANSWERS, compare, grade, load_answers, summarize


def run(folder, target, label, stage):
    if stage == 'main':
        prefix, n, pages, layouts, source = 'R', 6, make(), PLANS, 'manifest.csv'
    else:
        prefix, n, pages, layouts, source = 'F', 3, followup(), EXTRA, 'followup.csv'
    # 不接受将原始答卷文件夹直接作为复测来源。
    if folder.resolve() == ANSWERS.resolve():
        raise ValueError('请使用独立的复测答卷目录')
    baseline = load_answers(ANSWERS, prefix, n)
    answers = load_answers(folder, prefix, n)
    if baseline == answers:
        raise ValueError('整轮答案与 Astra 原始答卷完全相同，请检查输入目录')
    first, _ = grade(pages, baseline)
    second, details = grade(pages, answers)
    manifest = ROOT / 'data' / source
    base = summarize(first, layouts, manifest)
    new = summarize(second, layouts, manifest)
    # 按同一来源页和方案配对。沿用主试验的重抽样方法，只对共同题计分。
    groups, pairs = [], []
    for records, marker in ((first, 'base'), (second, 'new')):
        for row in records:
            groups.append(dict(row, plan=marker + '-' + row['plan']))
    for plan in layouts:
        pairs.append(('base-' + plan, 'new-' + plan))
    effects = compare(groups, pairs)
    diffs = []
    for old, now in zip(base, new):
        plan = old['plan']
        assert plan == now['plan']
        for entry in (e for e in effects if e['before'] == 'base-' + plan):
            key = entry['metric']
            diffs.append(dict(stage=stage, plan=plan, metric=key, baseline='Astra',
                              challenger=label, n=old[key + '_total'], astra_correct=old[key],
                              new_correct=now[key], astra_pct=old[key + '_pct'],
                              new_pct=now[key + '_pct'], delta_pp=entry['difference'],
                              low_pp=entry['low'], high_pp=entry['high'],
                              pages_won=entry['wins'], pages_lost=entry['losses']))
    target.mkdir(parents=True, exist_ok=False)
    for name, rows in [('comparison', diffs), ('summary', new), ('pages', second), ('details', details)]:
        write_csv(target / (name + '.csv'), rows)
    print('已写入', target / 'comparison.csv')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage', choices=('main', 'followup'))
    cli.add_argument('--answers', type=Path, required=True)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--model', required=True, help='实际使用的模型或会话标签')
    opt = cli.parse_args()
    if not opt.model.strip() or opt.model.strip()[0] in '=+-@' or any(c in opt.model for c in '\r\n\t'):
        cli.error('模型名称无效')
    run(opt.answers, opt.out, opt.model.strip(), opt.stage)
