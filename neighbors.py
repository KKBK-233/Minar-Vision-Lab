"""按上下相邻行是否与目标一致拆分错误。只作事后描述，不估计因果效应。"""
from collections import Counter
from pathlib import Path
import argparse
from experiment import make, BUILD, write_csv
from followup import followup, PLANS as ADDITIONAL
from layout import PLANS
from score import grade, load_answers, ANSWERS


def neighbors(pages, answers, plans):
    source = {p['name']: p['rows'] for p in pages}
    _, detail = grade(pages, answers)
    counts = Counter()
    right = Counter()
    for item in detail:
        number = item['row']
        if item['task'] != 'shared' or not 2 <= number <= 49:
            continue
        matrix = source[item['name']]
        above = matrix[number - 2][0]
        below = matrix[number][0]
        plan = item['plan']
        groups = ['all']
        if plan in ('offset', 'three'):
            groups.append(str(1 + (number - 1) % 3))
        for actual, guess, up, down in zip(item['truth'], item['answer'], above, below):
            for feature, first in [('color', 'AB'), ('slant', 'AC')]:
                target = actual in first
                same_up = int((up in first) == target)
                same_down = int((down in first) == target)
                for group in groups:
                    key = (plan, group, feature, same_up, same_down)
                    counts[key] += 1
                    right[key] += int((guess in first) == target)
    records = []
    for plan in plans:
        for key in sorted(counts):
            if key[0] != plan:
                continue
            _, group, feature, up, down = key
            records.append(dict(plan=plan, cycle_row=group, feature=feature,
                                same_above=up, same_below=down, n=counts[key],
                                correct=right[key], pct=round(100 * right[key] / counts[key], 2)))
    return records


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--answers', type=Path, default=ANSWERS)
    cli.add_argument('--out', type=Path, default=BUILD/'analysis')
    cli.add_argument('--main-only', action='store_true')
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out/'neighbors.csv', neighbors(make(), load_answers(args.answers), PLANS))
    if not args.main_only:
        raw = load_answers(args.answers, 'F', 3)
        write_csv(args.out/'fit-neighbors.csv', neighbors(followup(), raw, ADDITIONAL))
