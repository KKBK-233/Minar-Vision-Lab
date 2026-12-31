#!/bin/sh
# Replay in a fresh directory, keeping the reference data intact.
set -eu
cd "$(dirname "$0")"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
mkdir -p build
dest=$(mktemp -d build/run.XXXXXX)
cp -R source answers fonts pin.json rgb.json *.py verify_original.cjs "$dest/"
(
    cd "$dest"
    python3 prepare.py
    python3 verify_text.py
    python3 render.py
    python3 aligned.py
    python3 archive_check.py
    python3 holdout.py
    python3 select_plan.py
    python3 aggregate.py
    if command -v node >/dev/null 2>&1; then
        node verify_original.cjs
    else
        echo 'Node.js unavailable. Skipping the additional upstream grade check.'
    fi
    python3 sentences.py
    python3 whole.py
    python3 whole.py --score
)
for file in overview.csv scores.csv by-line.csv sizes.csv held.json selected.json \
    sentences/source.csv sentences/targets.json sentences/results.csv \
    sentences/selected.txt sentences/whole.csv
do
    cmp "$file" "$dest/$file"
done
printf 'All reference files match. Replay output in %s\n' "$dest"
