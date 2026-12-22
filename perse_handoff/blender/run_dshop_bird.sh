#!/bin/bash
# 案件D 3Dパース（天井を外した俯瞰）。使い方: ./run_dshop_bird.sh [W] [H] [SPP]
cd "$(dirname "$0")"
W=${1:-1440}; H=${2:-900}; SPP=${3:-128}
mkdir -p out/dshop_bird
for v in 3D_俯瞰_入口側から 3D_俯瞰_厨房側から; do
  SCENE=dshop_bird python3 kyuke_cycles.py $v $W $H $SPP out/dshop_bird/$v > out/dshop_bird/${v}_log.txt 2>&1 || { echo "$v failed"; continue; }
  CONTRAST=0.16 SAT=1.05 python3 post_cycles.py out/dshop_bird/$v.npy out/dshop_bird/dshop_$v.jpg 0.85
  echo "$v done $(date +%T)"
done
