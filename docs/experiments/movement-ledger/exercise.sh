#!/usr/bin/env bash
# Run on each build. Supply checkout, output folder, and original control clean.json.
set -eu
root=$(realpath "$1")
out=$(realpath -m "$2")
original=$(realpath -m "$3")
d="$root/docs/experiments"
here=$(cd "$(dirname "$0")"; pwd)
mkdir -p "$out"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -r "$root/practice" "$tmp/"
patch "$tmp/practice/world.cpp" < "$d/centre-back/pair-coaching/FIXTURE.patch"
cd "$tmp"
export PYTHONPATH="$tmp:$root:$d/whole-passage-defense"
python "$d/whole-passage-defense/clean.py" "$out/clean.json"
cp "$original" clean.json
cp "$d/centre-back/pair-coaching/freeze.py" .
python freeze.py "$out/frozen.json"
python "$here/fa.py" "$out/fa.gz"
