"""Check archived scores with Python 3.12 or render test PNGs with Node.js and sharp."""
import argparse
import csv
import os
import shutil
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
DESIGN = ['survey', 'pairs', 'indexed', 'roles', 'dense']
SCORE = ['score', 'extra', 'role_score', 'dense_score', 'paired_roles']
TABLES = ['totals.csv', 'paired.csv', 'extra.csv', 'extra_paired.csv', 'role_summary.csv', 'dense_summary.csv', 'role_paired.csv']
NAME = '[HITKJRS][123][1-9]\\.ans'
COUNT = 180
ANSWERS = 'f1e7238e7f38e5f58f41495fecdbfdf8c00126eb7f0fc9e57425e07ee0db1d02'
TASKS = 'd5752dd970227fc6d5760eadb7493b248aa6a0348f3a312d57173131c9a43c94'


def digest(items):
    """Hash sorted file names and exact contents with unambiguous separators."""
    h = hashlib.sha256()
    for name, data in sorted(items):
        h.update(name.encode() + b'\0' + data + b'\0')
    return h.hexdigest()


def run(scripts, output):
    for script in scripts:
        result = subprocess.run(
            [sys.executable, '-B', '-X', 'utf8', HERE / 'scripts' / (script + '.py')],
            cwd=output, stdout=subprocess.PIPE, encoding='utf-8',
        )
        if result.returncode:
            print(result.stdout)
            raise SystemExit(f'{script}.py failed')


def read_table(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.reader(f))


def generate(output):
    run(DESIGN, output)
    tasks = [(p.name, p.read_bytes().replace(b'\r\n', b'\n')) for p in output.iterdir()]
    if digest(tasks) != TASKS:
        raise SystemExit('Generated tasks differ from the archive. Try CPython 3.12.')
    return len(tasks)


def export_images(destination):
    """Keep generated keys and assignments separate from the PNG directory."""
    if destination.exists():
        raise SystemExit('Choose a new directory for the PNG files')
    if not shutil.which('node'):
        raise SystemExit('Rendering requires Node.js 24 and sharp 0.35.6')
    with tempfile.TemporaryDirectory() as folder:
        temp = Path(folder)
        generate(temp)
        for source in (HERE / 'scripts').glob('*.cjs'):
            shutil.copyfile(source, temp / source.name)
        shutil.copyfile(HERE / 'scripts' / 'italic.json', temp / 'italic.json')
        shared = HERE.parent / 'glyphs'
        glyphs = {}
        for path in sorted(shared.glob('*-*.json')):
            family, width = path.stem.split('-')
            glyphs.setdefault(width, {})[family] = json.loads(path.read_text(encoding='utf8'))
        (temp / 'glyphs.json').write_text(json.dumps(glyphs), encoding='utf8')
        # draw.cjs reads the source page with explicit LF separators.
        for page in temp.glob('*-page.txt'):
            page.write_bytes(page.read_bytes().replace(b'\r\n', b'\n'))
        # The original renderers resolve their data relative to the script.
        env = os.environ.copy()
        search = [str(base / 'node_modules') for base in (HERE, *HERE.parents)]
        if env.get('NODE_PATH'):
            search.append(env['NODE_PATH'])
        env['NODE_PATH'] = os.pathsep.join(search)
        commands = [('draw.cjs', stage) for stage in 'HITKJ'] + [('roles.cjs',), ('dense.cjs',)]
        for command in commands + [('check_rgb.cjs',)]:
            subprocess.run(['node', *command], cwd=temp, env=env, check=True)
        destination.mkdir(parents=True, exist_ok=False)
        for image in temp.glob('*.png'):
            shutil.copyfile(image, destination / image.name)


def reproduce(output):
    raw = json.loads((HERE / 'answers.json').read_text(encoding='utf-8'))
    files = [(name, data.encode('utf-8')) for name, data in raw.items()]
    if len(files) != COUNT or digest(files) != ANSWERS:
        raise SystemExit('Archived answers do not match')
    task_count = generate(output)
    for name, data in files:
        if not re.fullmatch(NAME, name):
            raise SystemExit(f'Unexpected file name {name!r}')
        (output / name).write_bytes(data)
    run(SCORE, output)
    for table in TABLES:
        if read_table(HERE / table) != read_table(output / table):
            raise SystemExit(f'{table} differs from archive')
    print(f'OK: {COUNT} answers, {task_count} source files, {len(TABLES)} tables')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--images', type=Path, help='Export only verified test PNGs to a new directory')
    mode.add_argument('--out', type=Path, help='Keep the reconstruction in a new directory')
    args = parser.parse_args()
    if args.images:
        export_images(args.images)
    elif args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        reproduce(args.out.resolve())
    else:
        with tempfile.TemporaryDirectory() as folder:
            reproduce(Path(folder))
