#!/bin/zsh
# Framing check: one draft still (middle frame) per shot, then a labelled contact sheet.
#   src/tools/stills.sh <project>/<partN> [shots...]      (no shot names = every shot)
# Output: <part>/renders/stills/<shot>.png + <part>/renders/stills_sheet.jpg
# Progress: watch -n 2 cat projects/<project>/<partN>/renders/progress.txt
cd "$(dirname "$0")/../.."
EP=$1; shift
P=projects/$EP
if (( $# )); then shots=("$@"); else shots=($(python3 -c "import json;print(' '.join(s['name'] for s in json.load(open('$P/shots.json')) if not s.get('fx')))")); fi
mkdir -p $P/renders/stills
n=${#shots}; i=0
for s in $shots; do
  i=$((i + 1))
  echo "stills $i/$n ($((i * 100 / n))%) | $s" > $P/renders/progress.txt
  nice -n 15 blender -b --factory-startup -P src/tools/shot.py -- $EP $s --still --draft > $P/renders/$s.still.log 2>&1
  if [[ -f $P/renders/${s}_still.png ]]; then mv $P/renders/${s}_still.png $P/renders/stills/$s.png; rm -f $P/renders/$s.still.log
  else echo "  FAILED $s (see $P/renders/$s.still.log)" | tee -a $P/renders/progress_log.txt; fi
done
python3 src/tools/contact_sheet.py $P/renders/stills $P/renders/stills_sheet.jpg 6 320
echo "stills done $n/$n (100%)" > $P/renders/progress.txt
