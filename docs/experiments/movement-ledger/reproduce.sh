#!/usr/bin/env bash
# Supply a checkout, a directory containing the four converted learning npz files, and a fresh output directory.
set -euo pipefail
here=$(cd "$(dirname "$0")"; pwd)
root=$(realpath "$1")
data=$(realpath "$2")
export OUTDIR=$(realpath -m "$3")
mkdir "$OUTDIR"
d="$root/docs/experiments"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
mkdir -p transition-data/german job
for id in J03WMX J03WN1 J03WOH J03WOY; do
    cp "$data/DFL-MAT-$id.npz" transition-data/german/
done
cd job
cp "$d"/shared-availability/availability_anchor_{counter,settled}.py .
cp "$d"/professional-counterattack-audit/selected_manifest.json manifest.json
cp "$d"/positional-discipline/settled-manifest.json .
# This replay runs German sources exclusively. No SkillCorner files are needed.
sed '/^assert .*learn/d' "$d"/professional-counterattack-audit/source_selection.py >source_selection.py
export PYTHONPATH="$root:$d/whole-passage-defense"
if [[ ${4:-six} != six ]]; then
    case "$4" in
        validation) cp "$here/validation.json" . ;;
        shadow|team) ;;
        *) echo "Select six, shadow, team or validation" >&2; exit 1 ;;
    esac
    export PYTHONPATH="$tmp/job:$PYTHONPATH"
    python "$here/transfer.py" "$OUTDIR/$4.gz" "$4"
    exit
fi
for mode in native trace; do
    if [[ $mode = trace ]]; then
        cp -r "$root/practice" "$tmp/"
        for p in dual preview; do
            patch "$tmp/practice/world.cpp" < "$d/whole-passage-defense/$p-world.diff"
        done
        export PYTHONPATH="$tmp:$PYTHONPATH"
    fi
    IDS='58,68,156,225' python availability_anchor_counter.py german
    IDS='1006,1008' python availability_anchor_settled.py german
done
test "$(find "$OUTDIR/traces" -name '*.json.gz' | wc -l)" = 6
