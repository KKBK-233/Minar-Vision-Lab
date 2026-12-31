"""从冻结的六列原题生成独立盲读目录，或按同一口径复算答卷。"""
import argparse
import csv
import hashlib
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def verify_files(index):
    for line in (ROOT / index).read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        check(actual == digest, f"文件摘要不符 {name}")


def questions(code):
    return (ROOT / "original" / f"{code}.txt").read_text(encoding="utf-8").strip()


def readers(batch):
    return [f"x{i:02d}" for i in range(1, 7) if batch == "all" or str((i-1)//3+1) == batch]


def prepare(out, jobs):
    # 不复制原图编号、正式题标记、来源页映射、既有答案或研究结论。
    out.mkdir(parents=True, exist_ok=False)
    for job in jobs:
        dest = out / job["reader"]
        dest.mkdir(exist_ok=True)
        slot, code = job["slot"], job["code"]
        shutil.copyfile(ROOT / "original" / f"{code}.png", dest / f"{slot}.png")
        shutil.copyfile(ROOT / "reader.txt", dest / "guide.txt")
        with (dest / "q.txt").open("a", encoding="utf-8", newline="") as f:
            f.write(f"{slot} {questions(code)}\n")


def parse(path):
    answers = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        slot, *items = line.split()
        check(slot in list("123456") and slot not in answers, f"{path} 图号错误或重复 {slot}")
        check(len(items) == 21, f"{path} 第 {slot} 图需要 21 项，收到 {len(items)} 项")
        for i, item in enumerate(items, 1):
            check(re.fullmatch(r"[A-D][A-Za-z0-9]{8}", item),
                  f"{path} 第 {slot} 图第 {i} 项需要样式和八个英数位")
        answers[slot] = items
    check(len(answers) == 6, f"{path} 需要 6 张图的答卷")
    return answers


def grade(row, tag, answer, words):
    col = int(row["col"]) - 1
    start = 8 * col
    line = "".join(words)
    hits = [sum(ch == line[offset+i] for i, ch in enumerate(answer))
            for offset in range(len(line)-7)]
    highest = max(hits)
    # 只记录疑似偏移，不把得分挪到其他位置。
    shift = 0
    if highest >= 4 and highest > hits[start] and hits.count(highest) == 1:
        shift = hits.index(highest) - start
    exact = answer == words[col]
    style = tag == row["tag"]
    return dict(chars=hits[start], word=int(exact), style=int(style), joint=int(exact and style),
                left=int(shift == -8), left6=int(shift == -8 and highest >= 6),
                left8=int(shift == -8 and highest == 8), right=int(shift == 8),
                small=int(0 < abs(shift) <= 2), shift=shift, best_match=highest)


def evaluate(jobs, folder, archived=False):
    truth = {(r["code"], r["row"]): r for r in read("truth.csv")}
    key = {(r["code"], int(r["idx"])): r for r in read("old.csv")}
    answers = {} if archived else {r: parse(folder / f"{r}.txt") for r in {j["reader"] for j in jobs}}
    result = []
    for job in jobs:
        code = job["code"]
        reader = job["old_reader" if archived else "reader"]
        slot = job["old_slot" if archived else "slot"]
        coords = questions(code).split()
        check(len(coords) == len(set(coords)) == 21, f"{code} 题单有误")
        for i, pos in enumerate(coords, 1):
            row = key[code, i]
            check(pos == row["row"].zfill(3) + "/" + row["col"], f"{code} 坐标不符")
            source = truth[code, row["row"]]
            words = source["words"].split()
            j = int(row["col"]) - 1
            check(row["truth"] == words[j] and row["tag"] == source["tags"][j], f"{code} 真值不符")
            if archived:
                tag, answer = row["answer_tag"], row["answer"]
            else:
                item = answers[reader][slot][i-1]
                tag, answer = item[0], item[1:]
            metrics = grade(row, tag, answer, words)
            if archived:
                for k in ("shift", "best_match", "chars", "word", "style", "joint"):
                    check(metrics[k] == int(row[k]), f"{code} 历史记录 {k} 不匹配")
            result.append(dict(reader=reader, slot=slot, code=code, idx=i, row=row["row"],
                               col=row["col"], area=row["area"], tag=row["tag"], truth=row["truth"],
                               answer_tag=tag, answer=answer, **metrics))
    return result


def summarize(group, rows):
    core = [r for r in rows if r["area"] == "core"]
    check(len(core) * 21 == len(rows) * 18, "正题数不符")
    def line(label, subset):
        return dict(group=group, subset=label, n=len(subset),
                    **{key: sum(r[key] for r in subset) for key in
                       ("left", "left6", "left8", "right", "small", "chars", "word", "style", "joint")})
    return [line("all", core), line("cols456", [r for r in core if int(r["col"]) >= 4]),
            *[line("col"+c, [r for r in core if r["col"] == c]) for c in "123456"]]


def validate():
    verify_files("first.sha256")
    verify_files("answers.sha256")
    jobs = read("first.csv")
    originals = read("manifest.csv")
    codes = {r["code"] for r in originals}
    check(len(jobs) == 36 and len(codes) == 18, "分配数量不对")
    check(len({(r["code"], r["slot"]) for r in jobs}) == 36, "复读图序未更换")
    for label in ("1", "2"):
        check({r["code"] for r in jobs if r["reader"] in readers(label)} == codes, "批次缺页")
    mixed = evaluate(originals, None, archived=True)
    pure = evaluate(jobs, ROOT / "answers")
    rows = summarize("mixed", mixed)
    for batch in ("1", "2"):
        rows += summarize("only"+batch, [r for r in pure if r["reader"] in readers(batch)])
    rows += summarize("only", pure)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify")
    for name in ("prepare", "score"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--batch", choices=("1", "2", "all"), default="all")
        cmd.add_argument("--out", type=Path, required=True, help="尚不存在的目录")
        if name == "score":
            cmd.add_argument("--answers", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "verify":
        rows = validate()
        actual = [{k: str(v) for k, v in row.items()} for row in rows]
        check(actual == read("summary.csv"), "复算与存档统计不符")
    else:
        verify_files("first.sha256")
        jobs = [j for j in read("first.csv") if j["reader"] in readers(args.batch)]
        if args.command == "prepare":
            prepare(args.out, jobs)
            print(f"已生成 {len(jobs)//6} 个独立题目目录")
            return
        fields = evaluate(jobs, args.answers)
        rows = summarize("new", fields)
        for reader in readers(args.batch):
            rows += summarize(reader, [r for r in fields if r["reader"] == reader])
        args.out.mkdir(parents=True, exist_ok=False)
        write(args.out / "details.csv", fields)
        write(args.out / "summary.csv", rows)
    for row in rows:
        if row["subset"] in ("all", "cols456"):
            n = row["n"]
            print(f"{row['group']:8} {row['subset']:8} 左错 {row['left']}/{n}  "
                  f"逐字 {row['chars']}/{8*n}  联合 {row['joint']}/{n}")


if __name__ == "__main__":
    main()
