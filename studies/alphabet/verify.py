"""离线重建 4×8 题图并逐字段复核两轮 Astra 答卷。"""
import argparse
import csv
import hashlib
import io
import json
import struct
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "frozen"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_data():
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name)
    design = read_json(ROOT / "design.json")
    readers = [r for groups in design.values() for g in groups.values() for r in g["readers"]]
    check(len(set(readers)) == len(readers) == 18, "reader IDs")
    with (DATA / "source.csv").open(encoding="utf-8", newline="") as f:
        corpus = {int(r["id"]): r["text"] for r in csv.DictReader(f)}
    targets = read_json(DATA / "targets.json")
    prompt = (DATA / "questions.txt").read_text(encoding="utf-8")
    check(list(corpus) == list(range(1, 108)) and len(set(corpus.values())) == 107, "source")
    check(len(set(targets)) == len(targets) == 18 and set(targets) <= corpus.keys(), "targets")
    check(prompt.endswith(", ".join(map(str, targets)) + "."), "prompt")
    return design, corpus, targets


def reconstruct():
    body = Image.open(DATA / "4x8.png").convert("RGB")
    header = Image.open(DATA / "header.png").convert("RGB")
    check(header.size == (844, 288) and body.size == (844, 272), "reference size")
    check(header.crop((0, 16, 844, 288)).tobytes() == body.tobytes(), "header body")
    band = header.crop((0, 0, 844, 16))
    images = {"gate48": {"old": body}, "footer48": {}}
    for trial, height, y, treatment in [("gate48", 288, 0, "key"), ("footer48", 304, 288, "footer")]:
        blank = Image.new("RGB", (844, height), "white")
        blank.paste(body, (0, 16))
        labelled = blank.copy()
        labelled.paste(band, (0, y))
        delta = ImageChops.difference(blank, labelled)
        count = sum(any(rgb) for rgb in struct.iter_unpack("BBB", delta.tobytes()))
        box = delta.getbbox()
        check(count == 3071 and box == (9, y + 2, 834, y + 14), trial + " difference")
        print(f"{trial}  {count} changed pixels  box={box}")
        images[trial].update({"blank": blank, treatment: labelled})
    return images


def geometry(trial, name, img, spec, body):
    """只描述输入像素坐标，不假定识别端分块。"""
    check(list(img.size) == spec["size"], name + " size")
    digest = hashlib.sha256(img.tobytes()).hexdigest()
    check(digest == spec["rgb_sha256"], name + " pixels")
    y = 0 if name == "old" else 16
    region = img.crop((0, y, 844, y + 272))
    check(region.tobytes() == body.tobytes(), name + " body")
    bbox = ImageChops.difference(region, Image.new("RGB", region.size, "white")).getbbox()
    check(bbox == (4, 4, 840, 268), name + " ink")
    starts = list(range(y + 4, y + 268, 8))
    patches = ((img.width + 31) // 32) * ((img.height + 31) // 32)
    return dict(trial=trial, image=name, size=img.size, rgb_sha256=digest, patches=patches,
                row_y=starts, y_mod_16=[v % 16 for v in starts], y_mod_32=[v % 32 for v in starts])


def distance(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for x in a:
        row = [prev[0] + 1]
        for k, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, prev[k] + 1, prev[k - 1] + (x != y)))
        prev = row
    return prev[-1]


def responses(trial, group, reader, corpus, targets):
    obj = read_json(ROOT / "answers" / (reader + ".jsonl"))
    extra = int(list(obj) == ["1"] and isinstance(obj["1"], dict))
    if extra:
        obj = obj["1"]
    check(set(obj) <= set(map(str, targets)) and all(isinstance(v, str) for v in obj.values()), reader)
    for i in targets:
        truth = corpus[i]
        value = obj.get(str(i), "").strip()
        other = next((k for k, text in corpus.items() if k != i and value == text), "")
        row = {}
        if trial == "footer48":
            matches = [str(k) for k, text in corpus.items()
                       if not other and len(value) >= 12 and value not in truth and value in text]
            row["substring_of"] = " ".join(matches)
        row.update(group=group, reader=reader, id=i, other_entry=other,
                   exact=int(value == truth), strict=int(value == truth and not extra),
                   wrapper=extra, edits=distance(value, truth), truth=truth, raw=value)
        yield row


def score(trial, groups, corpus, targets, info):
    details, overview = [], []
    items = {i: dict(id=i, text=corpus[i]) for i in targets}
    for name, spec in groups.items():
        readers = spec["readers"]
        rows = [r for reader in readers for r in responses(trial, name, reader, corpus, targets)]
        for i in targets:
            items[i][name] = sum(r["exact"] for r in rows if r["id"] == i)
        exact = sum(r["exact"] for r in rows)
        edits = sum(r["edits"] for r in rows)
        chars = sum(len(r["truth"]) for r in rows)
        check(len(rows) == 54 and chars == 2793, name + " totals")
        per = [sum(r["exact"] for r in rows if r["reader"] == reader) for reader in readers]
        overview.append(dict(
            group=name, readers=" ".join(readers), per_reader=" ".join(map(str, per)),
            n=len(rows), exact=exact, strict=sum(r["strict"] for r in rows),
            accuracy_pct=round(100 * exact / len(rows), 2),
            unanimous=sum(item[name] == 3 for item in items.values()),
            other_entry=sum(bool(r["other_entry"]) for r in rows), edits=edits, characters=chars,
            cer_pct=round(100 * edits / chars, 3),
            estimate=round(1.2 * info[spec["image"]]["patches"], 1)))
        details.extend(rows)
    treatment = "key" if trial == "gate48" else "footer"
    for item in items.values():
        item[treatment + "_minus_blank"] = item[treatment] - item["blank"]
    return {"summary": overview, "answers-by-item": list(items.values()), "detail": details}


def verify_csv(path, rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    out.seek(0)
    with path.open(encoding="utf-8", newline="") as f:
        expected = list(csv.reader(f))
    actual = list(csv.reader(out))
    check(len(actual) == len(expected), f"{path.name} length")
    for n, (a, b) in enumerate(zip(actual, expected), 1):
        check(a == b, f"{path.parent.name}/{path.name} row {n}")
    return out.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="导出到一个新目录")
    dest = parser.parse_args().out
    design, corpus, targets = load_data()
    images = reconstruct()
    if dest:
        dest.mkdir(parents=True, exist_ok=False)
    for trial, groups in design.items():
        info = {name: geometry(trial, name, img, groups[name], images["gate48"]["old"])
                for name, img in images[trial].items()}
        tables = score(trial, groups, corpus, targets, info)
        data = {key: verify_csv(ROOT / trial / (key + ".csv"), rows) for key, rows in tables.items()}
        for row in tables["summary"]:
            print(f"{trial} {row['group']:6s}  exact={row['exact']}/54  strict={row['strict']}/54"
                  f"  edits={row['edits']}  other={row['other_entry']}")
        if dest:
            folder = dest / trial
            folder.mkdir()
            for name, img in images[trial].items():
                img.save(folder / (name + ".png"))
            for name, blob in data.items():
                (folder / (name + ".csv")).write_bytes(blob)
            (folder / "geometry.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print("OK: 5 images, 18 readers, 324 responses, 6 CSV tables")


if __name__ == "__main__":
    main()
