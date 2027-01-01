"""事后离线回放。索引只看完整快照，查询时不传题号、目标文档名或标准答案。"""
from collections import defaultdict
from score import ROOT, raw, ref, arms, collect, tiles, docs, csvfile


def build():
    index = defaultdict(set)
    time_index = defaultdict(set)
    n = 0
    for name in ("commits-1.txt", "commits-2.txt"):
        for line in (ROOT / name).read_text(encoding="utf-8").splitlines():
            text = line.partition("|")[2].strip()
            if not text:
                continue
            n += 1
            commit, tail = text.split(" ", 1)
            assert len(commit) == 40
            index[tail].add(commit)
            time_index[tail.split(" ", 1)[0]].add(commit)
    assert n == 155
    print("records",n,"distinct tails",len(index),"ambiguous tails",
          sum(len(s)>1 for s in index.values()),"ambiguous timestamps",
          sum(len(s)>1 for s in time_index.values()))
    return index


def recover(text, index):
    # 只替换首字段，保留原样时间戳、说明和所有标点。不唯一时保留原答并标为待复核。
    _, sep, tail = text.partition(" ")
    options = index.get(tail, set())
    if not sep or len(options) != 1:
        return text, False
    return next(iter(options)) + sep + tail, True


def main():
    lookup = build()
    report = []
    for key, arm in arms.items():
        for d in docs[2:4]:
            for r in raw[key][d]:
                for n, a in r["read"].items():
                    answer = a.strip()
                    got, hit = recover(answer, lookup)
                    target = ref[d][n]
                    report.append(dict(arm=arm,doc=d,sheet=r["sheet"],line=n,hit=int(hit),
                                       correct_before=int(answer==target),correct_after=int(got==target),
                                       changed=int(got!=answer),wrong_match=int(hit and got!=target)))
        cur = [r for r in report if r["arm"]==arm]
        print(arm,{k:sum(r[k] for r in cur) for k in ("hit","correct_before","correct_after","changed","wrong_match")})
    csvfile("replay.csv",report)
    for route in ("qqq","qmq","qmm","mmm"):
        c,l,h=route
        groups = [(docs[:2],c),(docs[2:4],l),(docs[4:],h)]
        size=sum(tiles(names,key) for names,key in groups)
        n=sum(r["exact"] for names,key in groups for r in collect(key) if r["doc"] in names)
        corrected=n+sum(r["correct_after"]-r["correct_before"] for r in report if r["arm"]==arms[l])
        print(route, size, f"{100*(1-size/tiles(docs,'q')):.2f}% saved", n, "raw", corrected,"after replay / 90")


if __name__ == "__main__":
    main()
