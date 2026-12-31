"""Recompute the four arms, post-hoc index replay and two retrieval trials."""
import csv
import hashlib
import json
import math
import re
import string
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPERIMENT = json.loads((ROOT / "experiment.json").read_text(encoding="utf-8"))
TOKENS = EXPERIMENT["tokens"]
INDEX = EXPERIMENT["index"]
ORDER = EXPERIMENT["order"]
TRUTH = EXPERIMENT["truth"]


def distance(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, s in enumerate(a, 1):
        row = [i]
        for j, t in enumerate(b, 1):
            row.append(min(row[-1] + 1, prev[j] + 1, prev[j - 1] + (s != t)))
        prev = row
    return prev[-1]


def filtered(text, allowed):
    return "".join(c for c in text if c in allowed)


def restore(key, body):
    """Consult only the two-field index. None means retry, scored as failure."""
    sha, timestamp = INDEX[key]
    match = re.fullmatch(r"([0-9]{10}) (.+)", body)
    if match and match[1] == timestamp:
        return sha + " " + body
    return None


def score(arm):
    pages = sorted((a for a in ORDER if a["arm"] == arm), key=lambda a: a["p"])
    assert [a["p"] for a in pages] == [1, 2, 3, 4]
    assert len({a["reader"] for a in pages}) == len({a["t"] for a in pages}) == 4
    chars = errors = code = commit = ids = times = subjects = punct = retries = 0
    hash_errors = digit_errors = replay = flagged = 0
    page_exact, estimates = [], []
    for a in pages:
        p = a["p"]
        estimates.append(round(1.2 * math.ceil(a["width"] / 32) * math.ceil(a["height"] / 32), 1))
        answers = {}
        for line in a["raw"]:
            label, sep, body = line.partition("|")
            assert sep and int(label) not in answers
            answers[int(label)] = body
        assert set(answers) == set(range(1, 9))
        hits = 0
        for q in TRUTH[p - 1]:
            key = f"{p}/{q['id']}"
            raw, expected = answers[q["id"]], q["text"]
            is_commit = q["kind"] == "commit"
            hidden = is_commit and arm == "D"
            visible = expected[41:] if hidden else expected
            chars += len(visible)
            errors += distance(visible, raw)
            result = restore(key, raw) if hidden else raw
            hits += result == expected
            if is_commit:
                sha, ts, subject = expected.split(" ", 2)
                assert INDEX[key] == [sha, ts]
                commit += result == expected
                read_id, _, tail = raw.partition(" ")
                if hidden:
                    tail = raw
                    ids += result is not None
                    retries += result is None
                else:
                    ids += read_id == sha
                    hash_errors += distance(sha, read_id)
                    digit_errors += distance(filtered(sha, "01"), filtered(read_id, "01"))
                    replayed = restore(key, tail)
                    replay += replayed == expected
                    flagged += replayed is None
                stamp, _, message = tail.partition(" ")
                times += stamp == ts
                subjects += message == subject
            else:
                code += raw == expected
                punct += filtered(raw, string.punctuation) == filtered(expected, string.punctuation)
        page_exact.append(str(hits))
    assert estimates == TOKENS["image_estimates"][arm]
    est = round(sum(estimates), 1)
    print(f"{arm} exact={code + commit}/32, edits={errors}/{chars}, retry={retries}")
    if arm != "D":
        after = code + replay
        print(f"  post-hoc exact={after}/32, retry={flagged}, accepted errors={32 - after - flagged}")
    return dict(arm=arm, chars=chars, edits=errors, char_accuracy_pct=round(100 * (1 - errors / chars), 3),
                exact=code + commit, code=code, commit=commit, id_ok=ids, timestamp=times,
                subject=subjects, code_punct=punct, hash_edits=hash_errors if arm != "D" else "",
                hash01_edits=digit_errors if arm != "D" else "", retries=retries, est=est,
                raw_saving_pct=round(100 * (1 - est / sum(TOKENS["body"])), 2),
                page_exact="/".join(page_exact))


def retrieval():
    test = EXPERIMENT["retrieval"]
    for name, digest in test["frozen"].items():
        assert hashlib.sha256(test[name].encode()).hexdigest() == digest
    originals = {"NONE": None}
    source = ROOT.parent / "english" / "source"
    files = {}
    if source.is_dir():
        for name, blob in EXPERIMENT["source_blobs"].items():
            data = (source / name).read_bytes().replace(b"\r\n", b"\n")
            assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == blob
            files[name] = data.decode().splitlines()
    for p, page in enumerate(TRUTH, 1):
        for q in page:
            text = q.get("original", q["text"])
            if files:
                assert files[q["name"] + ".txt"][q["n"] - 1] == f"{q['n']}|{text}"
            assert text.strip() == q["text"]
            originals[f"{p}/{q['id']}"] = text
    print("Retrieval source:", "verified Git blobs" if files else "embedded excerpts")
    key = test["key"].splitlines()
    for mode in ("image", "plain"):
        answers = test[mode]
        assert len(answers) == len(key) == len(test["requests"].splitlines()) - 1 == 14
        fetched = [originals[a] for a in answers]
        missed = [i for i, (a, b) in enumerate(zip(answers, key), 1) if a != b]
        exact = sum(value == originals[k] for value, k in zip(fetched, key))
        print(f"{mode}: pointers={14 - len(missed)}/14, exact incl. NONE={exact}/14, missed={missed}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Please run without -O so that checks are enabled.")
    assert len(ORDER) == 16
    rows = [score(arm) for arm in "ABCD"]
    with (ROOT / "summary.csv").open(encoding="utf-8-sig", newline="") as handle:
        assert list(csv.DictReader(handle)) == [{k: str(v) for k, v in row.items()} for row in rows]
    print("summary.csv verified")
    retrieval()
