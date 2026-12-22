#!/bin/bash
# 案件D ウォークスルー用 360°パノラマ（夜→昼）。使い方: ./run_dshop_tour.sh [W] [SPP] [mode...]
cd "$(dirname "$0")"
W=${1:-2560}; SPP=${2:-48}; H=$((W / 2))
shift 2 2>/dev/null
MODES=${@:-night day}
NODES=$(python3 -c "import sys;sys.path.insert(0,'../render');import dshop_tour;print(' '.join(dshop_tour.VIEWS))")
for m in $MODES; do
  mkdir -p out/dshop_tour/$m
  for v in $NODES; do
    TOUR_MODE=$m SCENE=dshop_tour python3 kyuke_cycles.py $v $W $H $SPP out/dshop_tour/$m/$v > out/dshop_tour/$m/${v}_log.txt 2>&1 || { echo "$m $v failed"; continue; }
    echo "$m $v rendered $(date +%T)"
  done
  python3 tour_post.py out/dshop_tour $m $([ $m = day ] && echo 0.62 || echo 0.30)
done
