"""案件D（和食店）ウォークスルー用 360°パノラマ。仕上げ・家具は dshop_color.py と同じ.

TOUR_MODE=night（既定）: 今の色付けパースと同じ、間接照明が効く夜の照明
TOUR_MODE=day          : 営業中の昼。全体を明るくする照明を足し、窓の外も明るくする
"""
import os

import dshop_color as C
from dshop_color import PRIMS, NAMES, MATS, LIGHTS, ENV  # noqa: F401
from dshop import RH, CH

MODE = os.environ.get('TOUR_MODE', 'night')
if MODE == 'day':
    C.setg('dayfill')
    # 客席の全体照明（天井から広く柔らかく）— 昼の営業の明るさ
    # 2026-12：光源を天井（GY 2.42）から離して小さくし、天井に丸い光だまり（水玉）が出ないようにした
    for x in (3.4, 5.4, 7.6, 9.0, 10.6, 11.8):
        for z in (6.15, 7.6, 8.7) if x < 9.5 else (3.4, 5.6, 7.9):
            C.light((x, 2.20, z), 1.6, inner=70, outer=89, rad=0.15, col=(1.0, 0.95, 0.88))
    for x in (8.0, 9.6, 11.2):
        C.light((x, 2.05, 1.3), 1.2, inner=70, outer=89, rad=0.15, col=(1.0, 0.95, 0.88))   # 個室
    C.light((9.0, 2.20, 4.2), 1.6, inner=70, outer=89, rad=0.15, col=(1.0, 0.95, 0.88))
    C.light((2.05, CH - 0.3, 6.4), 0.25, inner=70, outer=89, rad=0.4)                    # トイレ前
    for z in (5.4, 6.9):
        C.light((0.8, CH - 0.3, z), 0.25, inner=70, outer=89, rad=0.4)                   # トイレ
    NAMES_SKY = NAMES['sky']
    i = NAMES_SKY
    m = list(MATS[i]); MATS[i] = tuple(m)          # 空はそのまま（窓は格子戸で隠れる）
    ENV = (0.05, 0.05, 0.055)
else:
    C.setg('nightfill')
    for z in (5.4, 6.9):
        C.light((0.8, CH - 0.3, z), 0.10, inner=50, outer=80, rad=0.15)                  # トイレのダウンライト
    C.light((2.05, CH - 0.3, 6.4), 0.10, inner=50, outer=80, rad=0.15)

EYE = 1.55                      # 目線（立った大人）
SIT = RH + 0.80                 # 掘りごたつに座った目線


def node(x, z, y=EYE):
    return dict(cam=(x, y, z, 0.0, 90, 0.0, 0.0), drop=set(), pano=True)


VIEWS = {
    'p01_入口': node(9.05, 8.25),
    'p02_通路': node(9.00, 5.70),
    'p03_カウンター席': node(4.60, 6.75),
    'p04_カウンター返し': node(8.05, 4.30),
    'p05_個室前': node(8.95, 3.15),
    'p06_個室': node(8.05, 1.36),
    'p07_掘りごたつ席2': node(10.05, 3.82, SIT),
    'p08_掘りごたつ席1': node(10.05, 5.74, SIT),
    'p09_半個室': node(10.05, 7.30),
    'p10_トイレ前': node(2.05, 6.55),
    'p11_トイレ1': node(1.05, 5.05),
}
