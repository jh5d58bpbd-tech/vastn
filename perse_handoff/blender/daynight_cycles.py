"""昼・夜の2パターンを同じ画角で描くためのラッパー（既存の kyuke_cycles.py は変更しない）.

    TIME=day|night SCENE=<シーン> [VARIANT=<案>] python3 daynight_cycles.py <view> W H SPP out_prefix

- day  : シーンのまま（窓の外光＋照明）
- night: 窓の外を夜空に、外光（昼光色のライト）を消し、室内の照明だけで描く
シーンモジュールを先に読み込んで書き換えてから kyuke_cycles を読み込むので、
kyuke_cycles 側は同じ（書き換え済みの）モジュールを使う。
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'render'))
sys.path.insert(0, HERE)

scene = importlib.import_module(os.environ.get('SCENE', 'kyuke'))

if os.environ.get('TIME', 'day') == 'night':
    # 窓の外の空パネル → 暗い夜空
    if 'sky' in scene.NAMES:
        i = scene.NAMES['sky']
        c, typ, tex, ks, ex, emit, bump, axis = scene.MATS[i]
        scene.MATS[i] = (c, typ, tex, ks, ex, (0.004, 0.006, 0.014), bump, axis)
    # 昼光色（青み >= 赤み）のライト＝外光を消す。電球色・温白色の室内照明は残す
    scene.LIGHTS[:] = [l for l in scene.LIGHTS if l[3][2] < l[3][0]]
    scene.ENV = (0.01, 0.012, 0.02)

import kyuke_cycles  # noqa: E402  (uses the already-modified scene module)

if __name__ == '__main__':
    kyuke_cycles.main()
