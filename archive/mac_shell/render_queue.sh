#!/bin/zsh
# Render shots one after another at low priority (keeps the Mac usable).
#   src/tools/render_queue.sh <project> [--draft] s001 s002 ...   (no shot names = every shot in shots.json)
#   --draft = 640x360 fast review render, every other frame (12 fps look; edit.py holds each frame twice) (frames in projects/<project>/renders/<shot>_draft)
# Progress:  watch -n 2 cat projects/<project>/renders/progress.txt
cd "$(dirname "$0")/../.."
EP=$1; shift
P=projects/$EP
DRAFT=''; SUF=''
if [[ $1 == --draft ]]; then DRAFT=--draft; SUF=_draft; shift; fi
if (( $# )); then shots=("$@"); else shots=($(python3 -c "import json;print(' '.join(s['name'] for s in json.load(open('$P/shots.json'))))")); fi
total=0; for s in $shots; do total=$((total + $(python3 -c "import json;s=[x for x in json.load(open('$P/shots.json')) if x['name']=='$s'][0];print(max(1,round((s['t1']-s['t0'])*24)))"))); done
done_f=0
export PROG_TOTAL=$total PROG_START=$(date +%s) PROG_LABEL="$EP${SUF}"
for s in $shots; do
  rm -rf $P/renders/$s$SUF
  echo "loading $s (frames done so far: $done_f / $total) ..." > $P/renders/progress.txt
  PROG_DONE=$done_f nice -n 15 blender -b --factory-startup -P src/tools/shot.py -- $EP $s $DRAFT > $P/renders/$s$SUF.log 2>&1
  done_f=$((done_f + $(python3 -c "import json;s=[x for x in json.load(open('$P/shots.json')) if x['name']=='$s'][0];print(max(1,round((s['t1']-s['t0'])*24)))")))
  echo "$s done | $done_f / $total frames ($((done_f * 100 / total))%)" | tee -a $P/renders/progress_log.txt > $P/renders/progress.txt
done
echo "ALL DONE $done_f / $total frames" | tee -a $P/renders/progress_log.txt > $P/renders/progress.txt
