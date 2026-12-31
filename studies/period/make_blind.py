"""Rebuild the A/B reader folders and verify the original targets and PNG bytes."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CANVAS = HERE.parents[1] / "previous" / "canvas"

# create.py also runs stage C in its CLI. Import only the two required designs.
PLAN = """
from create import plan, make_b
plan('A', [('small', 364, 481, 0, 0, 'corners'),
           ('ref',   364, 603, 0, 0, 'corners'),
           ('large', 456, 754, 0, 0, 'corners')], 315203)
make_b()
"""
INSTRUCTIONS = """请按题单顺序查看同目录中 12 幅原始 PNG。只读完整原图，可复看。不要裁剪、放大、用 OCR、分析像素或看其他文件。题单每行第一个字段为图片名（省略 .png），后面是要读取的行号。
看每幅图顶部的四种样式。A 黑色直立，B 黑色右倾，C 紫色直立，D 紫色右倾。数字 0 红色、1 蓝色仅用来辨字，判断主色时看其他字符。请判断所列每行从左到右 6 格的样式，无需抄写文字。按原顺序输出，每幅图一行，图名后接 24 组六个字母，每组之间用一个空格。猜也要填齐，只提交答案，可以检查格式。

"""
ORGANIZER = """# 独立读图题

请把 A1、A2、A3、B1、B2、B3 分别给六个独立的新会话，一位读者仅获得一个文件夹。按 questions.txt 所列顺序提供 12 幅原始 PNG 和对应行号。保留每份原答，不反馈对错，文件名用文件夹名加 .ans。
"""


def check_targets(work):
    generated = []
    for stage in "AB":
        for job in json.loads((work / f"{stage}.json").read_text()):
            src = json.loads((work / (job["source"] + ".json")).read_text())
            for number in src["ask"]:
                y = job["top"] + job["y"][number - 1]
                for col, truth in enumerate(src["rows"][number - 1]["state"], start=1):
                    generated.append([stage, job["method"], str(job["reader"]), str(job["page"]),
                                      job["name"], str(number), str(y), str(col), truth])
    with (HERE / "targets.csv").open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        if next(rows) != "stage method reader page name row y col truth".split() or list(rows) != generated:
            raise ValueError("Generated questions or labels differ from targets.csv")
    print(f"{len(generated)} targets verified")


def build(destination):
    # Keep Node's module search path rooted inside the checkout.
    if destination.exists():
        raise FileExistsError(f"Choose a new directory: {destination}")
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        work = Path(tmp)
        for name in ("create.py", "utils.py", "raster.cjs", "paint.cjs", "font.json"):
            shutil.copyfile(CANVAS / name, work / name)
        subprocess.run([sys.executable, "-c", PLAN], cwd=work, check=True)
        check_targets(work)
        blind = work / "blind"
        blind.mkdir()
        (blind / "README.md").write_bytes(ORGANIZER.encode())
        hashes = []
        for stage in "AB":
            subprocess.run(["node", "raster.cjs", stage], cwd=work, check=True)
            for reader in "123":
                tag = stage + reader
                folder = blind / tag
                folder.mkdir()
                sheet = (work / f"{tag}.txt").read_text()
                (folder / "questions.txt").write_bytes((INSTRUCTIONS + sheet).encode())
                for line in sheet.splitlines():
                    name = line.split()[0] + ".png"
                    file = folder / name
                    (work / name).rename(file)
                    hashes.append(f"{hashlib.sha256(file.read_bytes()).hexdigest()}  {tag}/{name}")
        if sorted(hashes) != (HERE / "inputs.sha256").read_text().splitlines():
            raise ValueError("PNG hashes differ from inputs.sha256. Check sharp and libvips versions.")
        shutil.copytree(blind, destination)
        print(f"{len(hashes)} original PNGs verified and copied to {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
