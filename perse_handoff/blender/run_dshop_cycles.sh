#!/bin/bash
# 案件D（和食店）白模型パース。使い方: ./run_dshop_cycles.sh [W] [H] [SPP] [view...]
cd "$(dirname "$0")"
W=${1:-1440}; H=${2:-900}; SPP=${3:-64}
shift 3 2>/dev/null
VIEWS=${@:-$(python3 -c "import sys;sys.path.insert(0,'../render');import dshop;print(' '.join(dshop.VIEWS))")}
mkdir -p out/dshop
for v in $VIEWS; do
  SCENE=dshop python3 kyuke_cycles.py $v $W $H $SPP out/dshop/$v > out/dshop/${v}_log.txt 2>&1 || { echo "$v failed (see out/dshop/${v}_log.txt)"; continue; }
  CONTRAST=${CONTRAST:-0.08} SAT=0 python3 post_cycles.py out/dshop/$v.npy out/dshop/dshop_$v.jpg ${EXPO:-0.85}
  echo "$v done $(date +%T)"
done
