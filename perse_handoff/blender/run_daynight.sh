#!/bin/bash
# 同じ画角で 昼・夜 の2枚を書き出す。
# 使い方: SCENE=kyuke [VARIANT=cafe] ./run_daynight.sh <view> [W] [H] [SPP]
#   → out/daynight/<SCENE>_<view>_day.jpg / _night.jpg
cd "$(dirname "$0")"
V=$1; W=${2:-1440}; H=${3:-900}; SPP=${4:-128}
[ -z "$V" ] && { echo "使い方: SCENE=<シーン> ./run_daynight.sh <view> [W] [H] [SPP]"; exit 1; }
S=${SCENE:-kyuke}
mkdir -p out/daynight
for T in day night; do
  P=out/daynight/${S}_${V}_${T}
  TIME=$T SCENE=$S python3 daynight_cycles.py $V $W $H $SPP $P > ${P}_log.txt 2>&1 || { echo "$T failed (see ${P}_log.txt)"; continue; }
  # 夜は暗さを残すため露出を控えめにする
  if [ $T = night ]; then E=${EXPO_NIGHT:-0.45}; else E=${EXPO_DAY:-0.85}; fi
  CONTRAST=${CONTRAST:-0.12} SAT=${SAT:-1.0} python3 post_cycles.py $P.npy $P.jpg $E
  echo "$T done $(date +%T)"
done
