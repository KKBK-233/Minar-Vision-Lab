"""追加检验。使用不同的来源页，保持原有 16 + 2 行与 8 串的读法。"""
import argparse
from pathlib import Path
from experiment import ROOT,BUILD,make,generate,write_csv
from layout import ALL_PLANS
from score import grade,load_answers,summarize,compare

PLANS={name:ALL_PLANS[name]for name in ['dynamic','three','fit52']}
FOLDER=BUILD/'followup'
SEED=12465311


def followup():
    return make(seed=SEED,plans=PLANS,rounds=3,prefix='F')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=['generate','score'])
    cli.add_argument('--answers',type=Path,default=ROOT/'data/answers')
    cli.add_argument('--out',type=Path,default=FOLDER/'results')
    args=cli.parse_args()
    pages=followup()
    if args.action=='generate':
        generate(pages,FOLDER)
    else:
        results,details=grade(pages,load_answers(args.answers,'F',3))
        table=summarize(results,PLANS,ROOT/'data/followup.csv')
        pairs=[('three','fit52'),('dynamic','fit52'),('dynamic','three')]
        args.out.mkdir(exist_ok=True,parents=True)
        for name,items in [('summary',table),('details',details),('pages',results),('effects',compare(results,pairs))]:
            write_csv(args.out/(name+'.csv'),items)
        for row in table:
            print(row['plan'],row['cell_pct'],row['word_pct'],row['char_pct'])
