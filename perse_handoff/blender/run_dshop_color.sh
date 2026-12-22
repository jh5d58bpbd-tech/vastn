#!/bin/bash
# 案件D（和食店）色付けパース（希望デザイン反映）。使い方: ./run_dshop_color.sh [W] [H] [SPP] [view...]
cd "$(dirname "$0")"
W=${1:-1440}; H=${2:-900}; SPP=${3:-128}
shift 3 2>/dev/null
VIEWS=${@:-$(python3 -c "import sys;sys.path.insert(0,'../render');import dshop;print(' '.join(dshop.VIEWS))")}
mkdir -p out/dshop_color
for v in $VIEWS; do
  SCENE=dshop_color python3 kyuke_cycles.py $v $W $H $SPP out/dshop_color/$v > out/dshop_color/${v}_log.txt 2>&1 || { echo "$v failed (see out/dshop_color/${v}_log.txt)"; continue; }
  CONTRAST=${CONTRAST:-0.16} SAT=${SAT:-1.05} python3 post_cycles.py out/dshop_color/$v.npy out/dshop_color/dshop_color_$v.jpg ${EXPO:-0.42}
  echo "$v done $(date +%T)"
done
