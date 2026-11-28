#!/bin/zsh
# Rebuild the shared library (.blend files) from the scripts in src/. New items are picked up automatically:
#   src/characters/<name>.py  -> characters/<name>/<name>.blend     (hair_*.py files are helpers, not characters)
#   src/sets/<name>.py        -> sets/<name>/<name>.blend
#   src/props/props.py        -> props/props.blend
# Usage:  ./build.sh                 everything
#         ./build.sh characters | sets | props
#         ./build.sh girl_lead apartment     specific items
cd "$(dirname "$0")"
CHARS=(${(f)"$(ls src/characters/*.py | xargs -n1 basename | sed 's/\.py$//' | grep -v '^hair_' | grep -v '^_')"})
SETS=(${(f)"$(ls src/sets/*.py | xargs -n1 basename | sed 's/\.py$//' | grep -v '^_')"})
if (( $# == 0 )); then targets=($CHARS props $SETS); else targets=(); fi
for a in "$@"; do
  case $a in
    characters) targets+=($CHARS) ;;
    sets) targets+=($SETS) ;;
    *) targets+=($a) ;;
  esac
done
for t in $targets; do
  if (( ${CHARS[(Ie)$t]} )); then src=src/characters/$t.py; out=characters/$t/$t.blend
  elif [[ $t == props ]]; then src=src/props/props.py; out=props/props.blend
  elif (( ${SETS[(Ie)$t]} )); then src=src/sets/$t.py; out=sets/$t/$t.blend
  else echo "unknown item: $t (not in src/characters, src/sets, or 'props')"; continue; fi
  echo "== building $t"
  blender -b --factory-startup -P $src 2>&1 | grep -E "SAVED|Error|Traceback"
  rm -f "${out}1"
done
