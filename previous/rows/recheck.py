"""Regenerate synthetic keys and check the archived result tables offline."""
import argparse
import csv
import os
import shutil
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
STEPS = ['make', 'confirm', 'position', 'bonus', 'validation', 'make_queries', 'evaluate', 'analysis', 'eval_queries']
REPORTS = ['results.csv', 'by_page.csv', 'by_reader.csv', 'parity.csv', 'paired.csv', 'q_results.csv', 'q_paired.csv']
COST = 'costs.csv'
ANSWER_NAME = r'(?:[RLPMV]\d\d\.txt|Q\d\d\.ans)'

def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(work):
    answers = json.loads((ROOT / "answers.json").read_text(encoding="utf-8"))
    for name, body in answers.items():
        if not re.fullmatch(ANSWER_NAME, name):
            raise ValueError(name)
        (work / name).write_text(body, encoding="utf-8")
    costs = read_csv(ROOT / COST)
    if {Path(n).stem for n in answers} != {row["name"] for row in costs}:
        raise ValueError("Answer and cost tables cover different assignments")
    for row in costs:
        width = int(row.get("width", row.get("cols")))
        height = int(row.get("height", row.get("rows")))
        image = math.ceil(width / 32) * math.ceil(height / 32) * 1.2
        total = math.ceil(image) + int(row["guide"]) if width else int(row["compacted"])
        if round(image, 2) != float(row["image_est"]) or total != int(row.get("total_est", row.get("img_with_guide"))):
            raise ValueError(row["name"])
    (work / COST).write_bytes((ROOT / COST).read_bytes())
    for step in STEPS:
        subprocess.run([sys.executable, "-B", "-X", "utf8", str(ROOT / "scripts" / (step + ".py"))],
                       cwd=work, stdout=subprocess.DEVNULL, check=True)
    for report in REPORTS:
        if read_csv(work / report) != read_csv(ROOT / report):
            raise ValueError("Results differ in " + report)
    print(f"OK: {len(answers)} answers, {len(REPORTS)} reports, {len(costs)} input estimates")


PLANS = ['plan', 'confirm', 'position', 'bonus', 'validation', 'queries']
RENDERERS = [['render.cjs'], ['render.cjs', 'confirm.json'], ['position.cjs'], ['slots.cjs'], ['validation.cjs'], ['queries.cjs']]
RGB_DIGEST = "9179c41ffcd933085a3d7dd52e281f59306ba739cd483750960037bf5fa73cd4"

def requests(work):
    tasks = {}
    for plan in PLANS:
        for job in json.loads((work / (plan + ".json")).read_text(encoding="utf-8")):
            if plan == "queries":
                questions = [t["q"] + " " + t["input"] for t in job["tasks"]]
                tasks[job["source"]] = {"questions": questions}
            else:
                tasks[job["name"] + ".png"] = {"rows": job["rows"]}
    return tasks


def render(work, output, tasks):
    for script in (ROOT / "scripts").glob("*.cjs"):
        shutil.copyfile(script, work / script.name)
    for path in (work / p for p in tasks if p.endswith(".txt")):
        if not path.is_file():
            raise ValueError("Missing text control: " + path.name)
    # The archived JavaScript reads LF-delimited synthetic pages.
    for path in work.glob("*.txt"):
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
    shared = ROOT.parent / 'glyphs'
    glyphs = {}
    for path in sorted(shared.glob('*-*.json')):
        family, width = path.stem.split('-')
        glyphs.setdefault(width, {})[family] = json.loads(path.read_text(encoding='utf8'))
    (work / 'glyphs.json').write_text(json.dumps(glyphs), encoding='utf8')
    shutil.copyfile(shared / 'Cascadia-9.json', work / 'glyph9.json')
    # Render in a temporary directory while resolving sharp from the study's install.
    env = os.environ.copy()
    modules = [str(p / "node_modules") for p in (ROOT, *ROOT.parents)]
    if env.get("NODE_PATH"):
        modules.append(env["NODE_PATH"])
    env["NODE_PATH"] = os.pathsep.join(modules)
    for cmd in RENDERERS:
        subprocess.run(["node", *cmd], env=env, cwd=work, check=True)
    # Hash original filenames and decoded RGB samples, independent of PNG compression.
    verify = """
const fs = require('node:fs'), sharp = require('sharp')
const hash = require('node:crypto').createHash('sha256')
;(async () => {
  for (const name of fs.readdirSync('.').filter(s => s.endsWith('.png')).sort()) {
    hash.update(name)
    hash.update(await sharp(name).raw().toBuffer())
  }
  console.log(hash.digest('hex'))
})().catch(e => { console.error(e); process.exitCode = 1 })
"""
    actual = subprocess.check_output(["node", "-e", verify], cwd=work, env=env, text=True)
    if actual.strip() != RGB_DIGEST:
        raise ValueError("Rendered images differ from the archived RGB pixels")
    output.mkdir(parents=True, exist_ok=False)
    for name in tasks:
        shutil.copyfile(work / name, output / name)
    print(f"OK: verified original RGB pixels, exported {len(tasks)} inputs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path, metavar="NEW_DIR",
                        help="render inputs using Node.js and sharp")
    parser.add_argument("--requests", type=Path, metavar="NEW_JSON",
                        help="export row numbers and questions without answer keys")
    args = parser.parse_args()
    for target in (args.images, args.requests):
        if target and target.exists():
            parser.error(f"Output already exists: {target}")
    with TemporaryDirectory() as directory:
        work = Path(directory)
        check(work)
        tasks = requests(work)
        if args.images:
            render(work, args.images, tasks)
        if args.requests:
            args.requests.parent.mkdir(parents=True, exist_ok=True)
            with args.requests.open("x", encoding="utf-8") as out:
                json.dump(tasks, out, indent=2)
                out.write("\n")
