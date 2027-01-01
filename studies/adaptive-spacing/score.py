"""Python 3.10+。只读归档，逐题精确匹配。--write 输出表格，默认校验。"""
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

ref, raw, meta = map(load, ("reference.json", "readings.json", "manifest.json"))
arms = {"q": "roomy", "t": "fixed14", "m": "guard1", "v": "guard0"}
docs = ["code-1", "code-2", "commits-1", "commits-2", "chinese"]
assert set(docs) == set(ref) and set(raw) == set(arms)
assert len(meta) == 10
assert all(len(v) == 6 for v in ref.values())

def distance(x, y):
    """按 Unicode 码点计插入、删除、替换，不做语义纠错。"""
    if x == y:
        return 0
    a = list(range(len(y) + 1))
    for i, ch in enumerate(x, 1):
        b = [i]
        for j, other in enumerate(y, 1):
            b.append(min(a[j] + 1, b[-1] + 1, a[j-1] + (ch != other)))
        a = b
    return a[-1]

def fields(text):
    # 以单个空格为界。首字段缺字不导致后两个字段偏移。
    oid, _, rest = text.partition(" ")
    ts, _, desc = rest.partition(" ")
    return oid, ts, desc, rest

def tiles(which, key):
    return sum(meta[f"{d}.page{p}.png"][key]["tiles"] for d in which for p in (0,1))

def collect(key):
    results = []
    for d in docs:
        runs = raw[key][d]
        assert len(runs) == 3 and len({r["sheet"] for r in runs}) == 3
        for rep, r in enumerate(runs, 1):
            assert set(r["read"]) == set(ref[d])
            for line, target in ref[d].items():
                read = r["read"][line].strip()
                item = dict(arm=arms[key], doc=d, line=int(line), repeat=rep, sheet=r["sheet"],
                            exact=int(target == read), chars=len(target), edits=distance(target, read))
                item["lost_first"] = int(target[1:] == read and len(target) > 1)
                if d.startswith("commits"):
                    gold, got = fields(target), fields(read)
                    assert len(gold[0]) == 40 and len(gold[1]) == 10
                    for i, name in enumerate(["id", "timestamp", "description", "tail"]):
                        item[name] = int(gold[i] == got[i])
                    item["id_edits"] = distance(gold[0], got[0])
                results.append(item)
    return results

def summary(key, rows, scope, names):
    selected = [r for r in rows if r["doc"] in names]
    assert len(selected) == len(names)*18
    base, size = tiles(names,"q"), tiles(names,key)
    chars = sum(r["chars"] for r in selected)
    errors = sum(r["edits"] for r in selected)
    result = dict(arm=arms[key], scope=scope, blocks=size, image_est=f"{size*1.2:.1f}",
                  save_pct=f"{100*(base-size)/base:.2f}",
                  correct=sum(r["exact"] for r in selected), attempts=len(selected),
                  characters=chars, edits=errors, char_score_pct=f"{100*(1-errors/chars):.2f}")
    result["lost_first"] = sum(r["lost_first"] for r in selected)
    logs = [r for r in selected if "id" in r]
    result["log_rows"] = len(logs)
    for k in ("id","timestamp","description","tail","id_edits"):
        result[k] = sum(r[k] for r in logs) if logs else ""
    return result

def csvfile(name, rows):
    buf = io.StringIO(newline="")
    keys = list(dict.fromkeys(key for r in rows for key in r))
    writer = csv.DictWriter(buf, fieldnames=keys, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    f = ROOT / name
    if sys.argv[1:] == ["--write"]:
        f.write_text(buf.getvalue(),encoding="utf-8")
    elif f.read_text(encoding="utf-8") != buf.getvalue():
        raise SystemExit(f"{name} 与原答不一致")

def main():
    totals, details = [], []
    for k in arms:
        rows = collect(k)
        scopes = {"all":docs, "new":docs[:4], "code":docs[:2], "logs":docs[2:4]}
        scopes.update({name:[name] for name in docs})
        for scope, subset in scopes.items():
            z = summary(k,rows,scope,subset)
            totals.append(z)
            if scope in ("new","all"):
                print(z["arm"],scope,str(z["correct"])+"/"+str(z["attempts"]),
                      z["blocks"],"blocks",z["save_pct"]+"% saved",z["char_score_pct"]+"% char")
        details.extend(rows)
    csvfile("summary.csv",totals)
    csvfile("lines.csv",details)

if __name__ == "__main__":
    main()
