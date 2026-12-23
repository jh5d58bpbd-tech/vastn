"""案件D（和食店）— 色付け版。dshop.py（図面どおりの形）にお客様の希望デザインを重ねる.

希望デザイン: refs/dshop/03_希望デザイン_店内.jpg / 05_希望デザイン_個室.jpg
- 客席の天井は木の格子天井（上は黒）＋黒いスポット
- 床：カウンター席＝塩ビシート（ライトグレー）／通路＝フロアタイル（ダークグレー）／座敷＝木目フローリング
- 壁：左官調のライトグレージュ。厨房は黒・ダークタイル＋酒棚
- 個室：ダークな壁・濃い絨毯・大理石調テーブル・布張りの椅子・ガラス球ペンダント・照明付き飾り棚・格子の引戸
- 間接照明は希望デザインにある所だけ（カウンター下・小上がりの縁・仕切りの足元・個室の天井と飾り棚）
レイアウト（位置・大きさ）は dshop.py のまま。カウンターは参考写真に合わせ H750＋背付き椅子（仮定）。
"""
import math
import random

import numpy as np

import dshop as D
from dshop import (MATS, NAMES, PRIMS, LIGHTS, VIEWS, srgb, setg, box, rr, cyl,
                   CH, X1, X2, XR, ZK, ZT, ZF, XC0, XC1, XT, XH, ZP, ZH2, ZH1, RH, XE1, XE2, ZA1, ZA2, XHS, TB, XK, RS, ST1, STAIRS, GENKAN, S2, XS0)

ENV = (0.01, 0.01, 0.01)
mat = D.mat
WARM = (1.0, 0.80, 0.58)

# ------------------------------------------------------------------ materials
# 2026-12 全体の色合い：大人の上品な和（低彩度でトーンをそろえる。生成りの左官・白木・墨色。品番未確定）
mat('plaster', (188, 178, 162), tex=3, bump=1.2, ks=0.02, ex=20)          # 2026-12 デザイン画像：明るめのベージュの左官調（品番未確定）
mat('plaster_dk', (70, 64, 58), tex=3, bump=1.4, ks=0.03, ex=30)     # 個室の壁
mat('kit_wall', (52, 50, 48), tex=3, bump=0.8, ks=0.05, ex=60)       # 厨房の壁（ダーク）
mat('ceil_blk', (36, 34, 32))                                       # ルーバーの奥（暖かいダークブラウン・デザイン画像）
mat('grid', (200, 176, 142), tex=4, ks=0.04, ex=60, axis=-1)         # 天井ルーバーの木（明るい木目・2026-12）
mat('vinyl_lt', (90, 86, 80), tex=12, bump=0.4, ks=0.06, ex=120)    # カウンター回りの床：グレージュのタイル（デザイン画像・品番未確定）
mat('tile_dk', (50, 48, 46), tex=12, ks=0.12, ex=260, bump=0.6)       # 通路 フロアタイル 600角
mat('wood_fl', (156, 104, 62), tex=1, ks=0.08, ex=200, axis=0)       # 座敷 木目フローリング
mat('carpet', (52, 48, 45), tex=8)                                   # 個室 絨毯
mat('ctr_top', (184, 150, 112), tex=4, ks=0.08, ex=160, axis=0)       # カウンター天板（厚板）
mat('ctr_front', (198, 189, 173), tex=3, bump=1.3, ks=0.02, ex=20)   # カウンターの腰：ベージュの左官調（デザイン画像）
mat('fabric_dk', (46, 44, 44), tex=8)
mat('fabric_tp', (96, 84, 74), tex=8)                              # 個室の椅子
mat('frame_wd', (96, 74, 56), tex=4, ks=0.05, ex=80)
mat('marble', (44, 41, 38), ks=0.18, ex=400, tex=3, bump=0.2)
mat('foil', (150, 124, 82), typ=4, ex=40)                            # 飾り棚の箔パネル
mat('blk', (22, 22, 22), ks=0.06, ex=120)
mat('panel', (190, 184, 174), tex=3, bump=1.4)                       # 仕切りの左官パネル
mat('glassb', (240, 236, 228), typ=2)
mat('bulb', (255, 255, 255), emit=(1.4, 1.0, 0.55))
mat('led', (255, 255, 255), emit=(0.080, 0.060, 0.034))           # 間接照明：控えめな電球色（2,700K 程度・大人っぽく上品に 2026-12）
mat('bottle1', (40, 64, 44), ks=0.2, ex=500)
mat('bottle2', (78, 50, 28), ks=0.2, ex=500)
mat('vase', (34, 30, 28), ks=0.15, ex=300)
mat('branch', (70, 54, 40))
mat('leaf', (78, 104, 44), tex=8)                                    # 鉢植えの葉（参考写真の雰囲気）
mat('flower', (214, 186, 70))
mat('zabuton', (48, 46, 50), tex=8)
mat('frosted', (200, 194, 184), typ=3)
mat('washi', (232, 222, 200), tex=3, bump=0.5, ks=0.01, ex=10)                # ついたての和紙調の面（品番未確定）
mat('candle', (255, 255, 255), emit=(2.0, 1.3, 0.6))
# 2026-12 変更（手描きスケッチ＋キッチン参考写真）
mat('stone', (124, 119, 111), tex=12, bump=0.9, ks=0.03, ex=30)         # 厨房の壁：石目調（グレーの石・品番未確定）
mat('ceil_flat', (54, 51, 48), tex=3, bump=0.4)                      # 客席の平天井（暖かいダークブラウン・デザイン画像）
mat('ceil_wd', (184, 156, 120), tex=1, ks=0.04, ex=80, axis=0)         # 厨房の天井：木の平天井（格子なし）
mat('tare_face', (198, 189, 173), tex=3, bump=1.3)                   # 垂れ壁：ベージュの左官調（デザイン画像）
mat('pot', (200, 200, 198), typ=4, ex=200)
mat('steel_pnl', (122, 122, 120), tex=3, bump=0.15, ks=0.35, ex=60)   # 厨房のステンレス（壁・フード・冷蔵庫：明るいヘアライン調）
mat('stone_lt', (178, 170, 156), tex=12, bump=1.0, ks=0.02, ex=20)   # 角の石の柱（ボーダー積み・品番未確定）
mat('joint', (120, 110, 96), tex=3)


def M(n): return NAMES[n]


def Ry(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def ell(c, radii, R, m, ns=False):
    Mx = np.diag([1/radii[0], 1/radii[1], 1/radii[2]]) @ np.array(R).T
    PRIMS.append((D.GROUP[0], 'ell', tuple(c), Mx, max(radii), NAMES[m], D.flags(ns)))


def obox(c, h, R, m, ns=False):
    PRIMS.append((D.GROUP[0], 'box', tuple(c), tuple(h), np.array(R), NAMES[m], D.flags(ns)))


def inside(c, x1, z1, x2, z2):
    return x1 <= c[0] <= x2 and z1 <= c[2] <= z2


# ------------------------------------------------------------------ remap the white model's materials by zone
CT = 0.75 + RS                       # カウンター天板：段上げ床から H750（FLから900・2026-12 仮）
CTR_K = CT / 1.03
new = []
for p in PRIMS:
    g, kind = p[0], p[1]
    q = list(p)
    name = [k for k, v in NAMES.items() if v == p[5]][0]
    c = p[2]
    if g in ('stools', 'lights'):
        continue                                            # 椅子・器具は作り直す
    if name == 'floor':
        q[5] = M('tile_dk')
    elif name == 'ceil':
        q[5] = M('ceil_blk')
    elif name == 'tile':
        q[5] = M('vinyl_lt')
    elif name == 'raised':
        q[5] = M('wood_fl')
    elif g == 'tare':
        q[5] = M('tare_face')
    elif name == 'wall':
        q[5] = M('steel_pnl') if inside(c, 1.2, 0.5, 7.1, 4.8) else M('plaster')
    elif g == 'counter':
        top = p[3][1] < 0.04
        cy, hy = c[1] * CTR_K, p[3][1] if top else p[3][1] * CTR_K
        if top:
            cy, hy = CT - 0.03, 0.03
        q[2] = (c[0], cy, c[2]); q[3] = (p[3][0], hy, p[3][2])
        q[5] = M('ctr_top') if top else M('ctr_front')
    elif g in ('kosh', 'hanko') and name == 'wood':
        if kind == 'rbx' and p[3][1] < 0.03 and p[3][0] > 0.5:
            q[5] = M('marble') if g == 'kosh' else M('ctr_top')           # テーブル天板
        elif kind == 'rbx':
            q[5] = M('fabric_tp') if g == 'kosh' else M('fabric_dk')      # 椅子の座・背
        else:
            q[5] = M('frame_wd')
    elif g == 'kosh' and name == 'dark':
        q[5] = M('blk')
    elif g == 'hori' and name == 'wood':
        if kind == 'rbx' and p[3][1] > 0.03:
            q[5] = M('zabuton')
        elif kind == 'rbx':
            q[5] = M('ctr_top')                                             # 座卓
        elif p[3][1] > 0.5:
            q[5] = M('panel')                                               # 仕切り
        else:
            q[5] = M('frame_wd')                                            # 框
    elif g in ('reg', 'entrance', 'store') and name == 'wood':
        q[5] = M('frame_wd')
    elif g == 'kitchen' and name == 'wood':
        q[5] = M('blk')
    new.append(tuple(q))
PRIMS[:] = new
LIGHTS[:] = []

# floors per zone (on top of the dark tile)
setg('floors')
box(XH, 0, 6.61, XR, 0.004, ZF, 'wood_fl')                 # 半個室 木目
box(X2 + 0.06, 0, 0.0, XR, 0.005, ZP - 0.06, 'carpet')      # 個室 絨毯
box(X1, 0, ZK, X2 - 0.06, 0.004, 4.48, 'kit_wall')          # 厨房の床（濃いグレー）

# 段上げの段鼻（木）
box(XC0, RS - 0.02, 6.45, XT + 0.02, RS + 0.002, 6.475, 'frame_wd')
box(XT - 0.005, RS - 0.02, ZP + 0.06, XT + 0.02, RS + 0.002, 6.475, 'frame_wd')

# ------------------------------------------------------------------ 掘りごたつの目隠し（2026-12 変更：2段の階段を上がった先に立てる）
# 座敷の縁（2段目の框の上）に、腰から下だけ縦格子、上は壁で閉じる。出入口は各席 W750（2席の境目側）
setg('screen')
SX1, SX2 = XHS, XHS + 0.05                 # 壁厚 50（座敷の縁）
YK = 1.00                                  # 格子の上端＝腰（FL+1,000・座敷の床から 600・仮）
HD = 2.20                                  # 出入口の上端（座敷の床から 1,800・仮）
YC = 2.42                                  # 天井
OPEN = ((3.83, ZA1), (ZA2, 5.63))          # 出入口 W750 ×2
def slats(z1, z2, y1, y2, p=0.105, w=0.03):
    n = max(1, int(round((z2 - z1) / p)))
    for k in range(n + 1):
        z = z1 + k * (z2 - z1) / n
        box(SX1 + 0.005, y1, z - w / 2, SX2 - 0.005, y2, z + w / 2, 'grid')
for (z1, z2, y0) in ((ZP + 0.06, 3.83, RH), (ZA1, ZA2, 0.0), (5.63, ZH1 - 0.05, RH)):
    slats(z1 + 0.03, z2 - 0.03, y0, YK - 0.03)                       # 腰から下の格子
    box(SX1, YK - 0.03, z1, SX2, YK, z2, 'frame_wd')                  # 格子の上の笠木
    box(SX1, YK, z1, SX2, YC, z2, 'plaster')                          # 上は壁で閉じる
for (z1, z2) in OPEN:
    box(SX1, HD, z1, SX2, YC, z2, 'plaster')                          # 出入口の上の小壁
    box(SX1 - 0.005, HD - 0.03, z1, SX2 + 0.005, HD, z2, 'frame_wd')  # 鴨居
    for z in (z1, z2 - 0.03):
        box(SX1 - 0.005, RH, z, SX2 + 0.005, HD, z + 0.03, 'frame_wd')  # 出入口の枠
# 階段の横の土間：靴を置くところ（石の床＋低い下足棚・品番未確定）
for (z1, z2) in GENKAN:
    box(XH, 0, z1, XHS, 0.006, z2, 'stone')                                  # 土間の床
    box(XHS - 0.02, 0, z1, XHS, RH, z2, 'frame_wd')                          # 座敷の縁の蹴込み
    box(XHS - 0.36, 0.10, z1 + 0.03, XHS - 0.02, 0.12, z2 - 0.03, 'frame_wd')   # 下足棚（2段）
    box(XHS - 0.36, 0.26, z1 + 0.03, XHS - 0.02, 0.28, z2 - 0.03, 'frame_wd')
    for zz in (z1 + 0.03, (z1 + z2) / 2 - 0.01, z2 - 0.05):
        box(XHS - 0.36, 0.0, zz, XHS - 0.02, 0.28, zz + 0.02, 'frame_wd')     # 棚の仕切り
    box(XHS - 0.30, 0.004, z1 + 0.03, XHS - 0.29, 0.10, z2 - 0.03, 'led', ns=True)   # 棚下の灯り（控えめ）
# 階段の手前の靴置き（D350）は通路と同じ黒のタイルのまま（2026-12 指示：白い土間はなし）
# 2席の間のついたて（座敷の間の溝に立てる・宴会時は外せる。木枠＋和紙調・H 座敷の床から1,200・仮）
TZ = (ZA1 + ZA2) / 2
TY = RH + 1.20
for (x1, x2) in ((SX2 + 0.02, (SX2 + XR) / 2 - 0.005), ((SX2 + XR) / 2 + 0.005, XR - 0.06)):
    box(x1, 0.06, TZ - 0.015, x2, TY, TZ + 0.015, 'frame_wd')                       # 枠（外形）
    box(x1 + 0.04, 0.22, TZ - 0.017, x2 - 0.04, TY - 0.04, TZ + 0.017, 'washi', ns=True)   # 和紙調の面
    for xx in (x1 + 0.06, x2 - 0.06):
        box(xx - 0.03, 0.0, TZ - 0.14, xx + 0.03, 0.06, TZ + 0.14, 'frame_wd')    # 脚（置くだけ）

# ------------------------------------------------------------------ 天井（2026-12 変更：格子 → 通路だけ一方向の木ルーバー）
# 通路（入口からまっすぐ、段上げの縁〜座敷の階段）の帯：入口から個室の方へ流れる一方向のルーバー（明るい木目・上は黒）
# それ以外の客席：H2,420 のチャコールの平天井。厨房：木の平天井（格子なし）。個室は折上げ天井のまま
setg('grid')
GY = 2.42
LX1, LX2 = XT, XH                                            # ルーバーの帯：入口からまっすぐの通路だけ（カウンターの上はホコリが落ちるので付けない・2026-12）
for (x1, z1, x2, z2) in ((2.53, 5.13, LX1, ZF),                # カウンター席の上
                         (XH, ZP + 0.06, XR, ZF),              # 座敷・半個室の上
                         (7.03, ZP + 0.06, LX1, 5.13),         # カウンター返しの上（平天井）
                         (1.545, ZT, 2.53, ZF)):               # トイレ前の通路
    box(x1, GY, z1, x2, CH, z2, 'ceil_flat')
x = LX1 + 0.09
while x < LX2 - 0.05:
    box(x - 0.0225, GY - 0.05, ZP + 0.06, x + 0.0225, GY + 0.08, ZF, 'grid'); x += 0.15
box(X1, 2.40, ZK, 6.93, 2.42, 5.03, 'ceil_wd')                # 厨房の木の平天井
box(X1, 2.40, ZK, X2 - 0.06, 2.42, ZP + 0.06, 'ceil_wd')       # 同（ドリンカー・バックヤード）
box(2.485, TB - 0.012, 5.03, 7.03, TB, 5.13, 'tare_face')      # 垂れ壁の下端
box(6.93, TB - 0.012, ZP + 0.06, 7.03, TB, 5.03, 'tare_face')
# 垂れ壁から客側へ跳ね出す軒（2026-12 スケッチ：L字・出 750・下端は垂れ壁と同じ FL+2,000・軒裏は木＋ダウンライト・仮）
NK = 0.75
EZ, EX = 5.13 + NK, 7.03 + NK                                 # 軒先の位置（長手／返し）
box(2.605, TB - 0.012, 5.13, EX, TB + 0.05, EZ, 'ceil_wd')   # 軒（長手）：軒裏は木目（2026-12 指示）
box(7.03, TB - 0.012, ZP + 0.06, EX, TB + 0.05, 5.13, 'ceil_wd')   # 軒（返し）
box(2.605, TB + 0.05, 5.13, EX, TB + 0.06, EZ, 'tare_face', ns=True)
box(7.03, TB + 0.05, ZP + 0.06, EX, TB + 0.06, 5.13, 'tare_face', ns=True)
box(2.605, TB - 0.05, EZ, EX + 0.04, TB + 0.08, EZ + 0.04, 'ctr_top')   # 軒先の鼻隠し（天板と同じ木・厚め）
box(EX, TB - 0.05, ZP + 0.06, EX + 0.04, TB + 0.08, EZ, 'ctr_top')
# 段上げの角の柱（100 角・段上げの床から天井まで・仮）
box(XT - 0.10, RS, 6.47 - 0.10, XT, GY, 6.47, 'frame_wd')

# ------------------------------------------------------------------ 照明：黒いスポット（格子の間）＋希望デザインの間接照明
setg('spots')
def spot(x, z, aim=None, I=3.2, inner=14, outer=32):
    y = GY - 0.18
    a = np.array(aim if aim is not None else (x, 0, z), float) - np.array([x, y, z]); a /= np.linalg.norm(a)
    cyl((x, GY, z), (x, y + 0.06, z), 0.006, 'blk', ns=True)
    cyl((x, y + 0.06, z), tuple(np.array([x, y, z]) + a*0.02), 0.035, 'blk', ns=True)
    light(tuple(np.array([x, y, z]) + a*0.06), I, d=tuple(a), inner=inner, outer=outer, col=(1.0, 0.91, 0.80))   # 電球色（2,700K 程度・オレンジに寄せすぎない）（参考写真の色）
light = D.light
def eave_dl(x, z, I=0.9):                                    # 軒裏のダウンライト（天板を照らす）
    cyl((x, TB - 0.014, z), (x, TB - 0.012, z), 0.032, 'lens', ns=True)
    light((x, TB - 0.05, z), I, inner=14, outer=32, col=(1.0, 0.91, 0.80))
for k in range(8):                                           # カウンター天板（軒裏から・デザイン画像のように等間隔）
    eave_dl(XC0 + 0.35 + k*0.62, 5.45, 0.55)
for z in (3.0, 3.6, 4.2, 4.8):
    eave_dl(7.38, z, 0.55)
for z in (3.3, 5.0, 6.8, 8.4):                               # 通路（床と壁を照らす）
    spot(9.0, z, (9.0, 0, z + 0.3), 2.2, outer=38)
spot(8.7, 8.7, (8.7, 0, 8.9), 2.4)                           # 入口・レジ
spot(XK, 3.82, (XK, 0.4, 3.82), 2.0); spot(XK, 5.74, (XK, 0.4, 5.74), 2.0)   # 座卓
spot(11.43, 7.96, (11.43, 0.75, 7.96), 3.2)                  # 半個室
for (x, z) in ((3.2, 6.9), (5.6, 6.9)):                      # カウンター後ろの壁を洗う
    spot(x, z, (x, 1.2, 7.3), 1.6, outer=40)
# 厨房（作業灯）
for (x, z) in ((3.4, 3.6), (4.6, 3.6), (5.8, 3.6), (3.4, 4.6), (5.8, 4.6), (3.0, 1.7), (5.2, 1.7)):
    cyl((x, 2.397, z), (x, 2.40, z), 0.035, 'lens', ns=True)       # 木天井のダウンライト
    D.light((x, 2.37, z), 1.6, col=(1.0, 0.92, 0.82))

setg('indirect')
LE = 0.012
box(XC0, CT - 0.05, 5.70, XC1, CT - 0.05 + LE, 5.72, 'led', ns=True)          # カウンター天板下（客側）
box(XC1 + 0.0, CT - 0.05, 3.56, XC1 + 0.02, CT - 0.05 + LE, 5.08, 'led', ns=True)
for (z1, z2) in STAIRS:                                                      # 階段の段鼻の下（足元）
    box(XS0 + 0.005, 0.02, z1 + 0.03, XS0 + 0.01, 0.02 + LE, z2 - 0.03, 'led', ns=True)
    box(ST1 - 0.045, S2 - 0.05, z1 + 0.03, ST1 - 0.04, S2 - 0.05 + LE, z2 - 0.03, 'led', ns=True)
box(XC0, RS - 0.03, 6.475, XT + 0.005, RS - 0.03 + LE, 6.48, 'led', ns=True)   # 段上げの段鼻の下（足元）
box(XT + 0.005, RS - 0.03, ZP + 0.1, XT + 0.01, RS - 0.03 + LE, 6.47, 'led', ns=True)

# ------------------------------------------------------------------ カウンター椅子（背付き・黒布張り・木脚）
setg('chairs')
def chair(x, z, face, seat='fabric_dk', frame='frame_wd', sh=0.45, back=0.82, y0=0.0):
    R = Ry(face); loc = lambda v: np.array([x, y0, z]) + R @ np.array(v)
    for (dx, dz) in ((-0.19, -0.18), (0.19, -0.18), (-0.19, 0.19), (0.19, 0.19)):
        cyl(tuple(loc((dx, 0, dz))), tuple(loc((dx, sh - 0.03, dz))), 0.016, frame)
    obox(loc((0, sh - 0.02, 0)), (0.22, 0.03, 0.21), R, seat)
    for dx in (-0.19, 0.19):
        cyl(tuple(loc((dx, sh, 0.19))), tuple(loc((dx, back, 0.20))), 0.016, frame)
    obox(loc((0, (sh + back) / 2 + 0.08, 0.21)), (0.21, (back - sh) / 2 - 0.04, 0.025), R, seat)
for k in range(6):
    chair(2.85 + k*0.775, 6.02, 0.0, y0=RS)
for z in (3.98, 4.71):
    chair(7.93, z, -math.pi/2, y0=RS)

# ------------------------------------------------------------------ 厨房：黒いフード・酒棚・器
setg('kitchen_deco')
box(2.85, 1.75, 2.75, 5.05, 2.40, 3.55, 'steel_pnl')                 # ステンレスのフード（デザイン画像：明るいステンレス）
# 厨房の背面（2026-12 デザイン画像＋手描き）：全面ステンレス張り、左にステンレスの棚と鍋、中央にコンロとフード、右に業務用冷蔵庫
box(2.24, 0.0, 2.735, 6.28, 2.40, 2.745, 'steel_pnl')                # 背面の壁：ステンレス張り
box(2.90, 1.74, 3.40, 5.00, 1.75, 3.50, 'led', ns=True)               # フードの下の灯り
for (cx, cz, r, h) in ((3.20, 3.30, 0.13, 0.16), (4.00, 2.92, 0.11, 0.12)):   # 鍋（コンロの上）
    cyl((cx, 0.87, cz), (cx, 0.87 + h, cz), r, 'pot')
for (cx, n) in ((5.6, 6), (5.85, 4)):                                  # 器の重ね（作業台）
    for i in range(n):
        cyl((cx, 0.85 + i*0.022, 4.75), (cx, 0.85 + i*0.022 + 0.018, 4.75), 0.11, 'ceramic')
# 右：業務用の縦型冷蔵庫（2枚扉・ステンレス・目安 W1,200×D650×H1,950）
box(5.10, 0.0, 2.75, 6.24, 1.95, 3.40, 'steel_pnl')
box(5.668, 0.10, 3.40, 5.672, 1.85, 3.401, 'blk')                      # 扉の合わせ目
for xh in (5.60, 5.74):
    box(xh - 0.012, 1.00, 3.40, xh + 0.012, 1.40, 3.43, 'blk')         # 取っ手（黒）
# 左：ステンレスの棚 2段＋鍋（デザイン画像）
for y in (1.30, 1.65):
    box(2.30, y, 2.745, 2.82, y + 0.02, 3.05, 'steel_pnl')
    for (cx, r, h) in ((2.42, 0.08, 0.11), (2.60, 0.07, 0.09), (2.75, 0.06, 0.10)):
        cyl((cx, y + 0.02, 2.90), (cx, y + 0.02 + h, 2.90), r, 'pot')
    box(2.32, y - 0.012, 3.00, 2.80, y - 0.002, 3.03, 'led', ns=True)  # 棚下の灯り
# 冷蔵庫の左：ステンレスの棚 1段＋鍋
box(5.06, 2.05, 2.745, 5.10, 2.06, 2.75, 'steel_pnl')
box(2.90, 1.70, 2.76, 5.00, 1.71, 2.80, 'led', ns=True)               # フード奥の壁際の灯り

# ------------------------------------------------------------------ 角の石の柱（デザイン画像＋手描き：厨房側の入隅、カウンター天板から垂れ壁まで・ボーダー積み）
PX1, PX2, PZ1, PZ2 = 6.58, 6.98, 4.68, 5.08                           # 約 400 角（仮）
box(PX1, 0.0, PZ1, PX2, TB, PZ2, 'stone_lt')
y = 0.16
while y < TB - 0.05:                                                  # 横目地（約150ピッチ）
    box(PX1 - 0.002, y, PZ1 - 0.002, PX2 + 0.002, y + 0.008, PZ2 + 0.002, 'joint', ns=True); y += 0.155
# ------------------------------------------------------------------ 返しの先の木格子（裏から灯り）＋柱（デザイン画像＋手描き）
LZ = ZP + 0.06
box(7.60, 0.0, LZ, 8.27, CT, LZ + 0.12, 'ctr_front')                  # 腰壁（カウンターの腰と同じ左官）
box(7.60, CT, LZ + 0.03, 8.27, CT + 0.03, LZ + 0.16, 'ctr_top')        # 笠木（天板と同じ木）
x = 7.64
while x < 8.24:
    box(x, CT + 0.03, LZ + 0.08, x + 0.03, CT + 0.95, LZ + 0.12, 'ctr_top'); x += 0.075   # 縦格子
box(7.60, CT + 0.95, LZ + 0.06, 8.27, CT + 0.99, LZ + 0.13, 'ctr_top')  # 格子の上枠
box(7.62, CT + 0.05, LZ + 0.001, 8.25, CT + 0.06, LZ + 0.02, 'led', ns=True)   # 格子の裏の灯り（壁を照らす）
box(8.27, 0.0, LZ, 8.37, GY, LZ + 0.10, 'ctr_top')                     # 格子の右の柱（床から天井）
# ------------------------------------------------------------------ ネタケース（手描き：カウンターの厨房側にのる低いガラスケース・仮）
box(3.10, CT, 5.10, 6.30, CT + 0.02, 5.36, 'steel_pnl')               # 底板
for xl in (3.14, 6.24):
    box(xl - 0.02, CT + 0.02, 5.12, xl + 0.02, CT + 0.06, 5.34, 'steel_pnl')   # 脚
box(3.10, CT + 0.06, 5.10, 6.30, CT + 0.07, 5.36, 'steel_pnl')
box(3.10, CT + 0.07, 5.34, 6.30, CT + 0.25, 5.36, 'glass', ns=True)    # 前面ガラス
box(3.10, CT + 0.25, 5.10, 6.30, CT + 0.26, 5.36, 'glass', ns=True)    # 上面ガラス
box(3.12, CT + 0.24, 5.12, 6.28, CT + 0.245, 5.14, 'led', ns=True)    # ケース内の灯り

# ------------------------------------------------------------------ 卓上の花と灯り（入れすぎない）
setg('deco')
def ikebana(x, y, z, s=1.0, seed=1):
    r = random.Random(seed)
    D.cyl((x, y, z), (x, y + 0.16*s, z), 0.06*s, 'vase')
    for i in range(7):
        a = r.random()*2*math.pi; h = r.uniform(0.25, 0.45)*s
        tip = (x + math.cos(a)*0.12*s, y + 0.16*s + h, z + math.sin(a)*0.12*s)
        cyl((x, y + 0.14*s, z), tip, 0.004, 'branch')
        for j in range(4):
            t = r.uniform(0.4, 1.0)
            pnt = (x + (tip[0]-x)*t + r.uniform(-0.02, 0.02), y + 0.14*s + (tip[1]-y-0.14*s)*t, z + (tip[2]-z)*t)
            ell(pnt, (0.012*s, 0.012*s, 0.012*s), np.eye(3), 'flower')
def plant(x, y, z, seed=11):                                     # 鉢植え（黒い鉢＋小枝の葉・参考写真の雰囲気）
    r = random.Random(seed)
    cyl((x, y, z), (x, y + 0.12, z), 0.17, 'vase')
    for i in range(9):
        a = r.random()*2*math.pi; h = r.uniform(0.30, 0.55); rr_ = r.uniform(0.08, 0.26)
        tip = (x + math.cos(a)*rr_, y + 0.12 + h, z + math.sin(a)*rr_)
        cyl((x, y + 0.10, z), tip, 0.006, 'branch')
        for j in range(7):
            t = r.uniform(0.35, 1.0)
            pnt = (x + (tip[0]-x)*t + r.uniform(-0.05, 0.05), y + 0.12 + (tip[1]-y-0.12)*t + r.uniform(-0.03, 0.03), z + (tip[2]-z)*t + r.uniform(-0.05, 0.05))
            ell(pnt, (0.045, 0.012, 0.03), Ry(r.random()*3.1), 'leaf')
def candle(x, y, z):
    cyl((x, y, z), (x, y + 0.08, z), 0.035, 'glassb', ns=True)
    cyl((x, y + 0.01, z), (x, y + 0.04, z), 0.018, 'candle', ns=True)
ikebana(3.0, CT, 5.35, 1.0, 3); candle(3.6, CT, 5.45); candle(5.4, CT, 5.45)
ikebana(XK, RH + 0.36, 3.6, 0.9, 5); ikebana(XK, RH + 0.36, 5.55, 0.9, 7)
candle(XK + 0.25, RH + 0.36, 3.95); candle(XK + 0.25, RH + 0.36, 5.9)

# ------------------------------------------------------------------ 個室：ダークな壁・折上げ天井の間接照明・ガラス球ペンダント・飾り棚・格子の引戸
setg('kosh_design')
e = 0.012
box(X2 + 0.06, 0, 0.0 + e, X2 + 0.06 + e, 2.40, ZP - 0.06, 'plaster_dk')            # 西
box(X2 + 0.06, 0, ZP - 0.06 - e, XT, 2.40, ZP - 0.06, 'plaster_dk')                 # 南（入口の左）
box(XH, 0, ZP - 0.06 - e, 11.97, 2.40, ZP - 0.06, 'plaster_dk')                    # 南（入口の右）
box(11.97 - e, 0, 0.0, 11.97, 2.40, 1.20, 'plaster_dk'); box(11.97, 0, 1.20, XR, 2.40, 1.20 + e, 'plaster_dk')   # 柱型
box(XR - e, 0, 1.20, XR, 2.40, ZP - 0.06, 'plaster_dk')                              # 東
box(X2 + 0.06, 0, 0.0, 8.40, 2.40, e, 'plaster_dk'); box(11.00, 0, 0.0, 11.97, 2.40, e, 'plaster_dk')
box(8.40, 0, 0.0, 11.00, 0.90, e, 'plaster_dk'); box(8.40, 2.00, 0.0, 11.00, 2.40, e, 'plaster_dk')
# 折上げ天井（H2,400 の下がり天井に中央の折上げ、縁に間接照明）
box(X2 + 0.06, 2.40, 0.0, XR, 2.45, 0.45, 'plaster_dk'); box(X2 + 0.06, 2.40, 2.10, XR, 2.45, ZP, 'plaster_dk')
box(X2 + 0.06, 2.40, 0.45, 7.80, 2.45, 2.10, 'plaster_dk'); box(11.40, 2.40, 0.45, XR, 2.45, 2.10, 'plaster_dk')
box(7.80, 2.45, 0.45, 11.40, 2.47, 2.10, 'plaster_dk') if False else None
box(7.80, 2.405, 0.47, 11.40, 2.405 + e, 0.48, 'led', ns=True); box(7.80, 2.405, 2.07, 11.40, 2.405 + e, 2.08, 'led', ns=True)
# 飾り棚（西の壁、箔パネル＋上からの光）
box(X2 + 0.072, 0.0, 0.55, X2 + 0.45, 0.80, 2.15, 'blk')
box(X2 + 0.072, 0.80, 0.70, X2 + 0.09, 1.85, 2.00, 'foil')
box(X2 + 0.09, 1.83, 0.70, X2 + 0.11, 1.84, 2.00, 'led', ns=True)
ikebana(X2 + 0.28, 0.80, 1.35, 1.2, 11)
# テーブル下の間接照明（大理石天板の下）
for tx in (9.14, 10.54):
    box(tx - 0.55, 0.05, 1.36 - 0.25, tx + 0.55, 0.62, 1.36 + 0.25, 'blk')
    box(tx - 0.56, 0.03, 1.36 - 0.26, tx + 0.56, 0.03 + e, 1.36 + 0.26, 'led', ns=True)
    candle(tx - 0.2, 0.72, 1.36); candle(tx + 0.25, 0.72, 1.30)
# ガラス球ペンダント（テーブル上に2群）
r = random.Random(4)
for tx in (9.14, 10.54):
    for i in range(7):
        px, pz = tx + r.uniform(-0.45, 0.45), 1.36 + r.uniform(-0.22, 0.22); py = r.uniform(1.55, 1.95)
        cyl((px, 2.40, pz), (px, py + 0.11, pz), 0.003, 'blk', ns=True)
        ell((px, py, pz), (0.11, 0.11, 0.11), np.eye(3), 'glassb', ns=True)
        ell((px, py, pz), (0.02, 0.03, 0.02), np.eye(3), 'bulb', ns=True)
    D.light((tx, 1.70, 1.36), 1.4, d=(0, -1, 0), inner=60, outer=88, rad=0.25, up=0.25, col=WARM)
D.light((X2 + 0.6, 2.2, 1.35), 1.0, d=(-0.6, -1, 0), inner=30, outer=70, rad=0.1, col=WARM)
# 窓は内側に格子＋すりガラスの建具（希望デザインの暗い個室に合わせる）
# 格子の引戸（開いた状態で左右に寄せる）＋入口・カウンター裏の壁の格子
def koushi(x1, x2, z, y2=2.05, n=None):
    box(x1, 0, z - 0.02, x2, 0.05, z + 0.02, 'frame_wd'); box(x1, y2 - 0.05, z - 0.02, x2, y2, z + 0.02, 'frame_wd')
    box(x1, 0, z - 0.02, x1 + 0.04, y2, z + 0.02, 'frame_wd'); box(x2 - 0.04, 0, z - 0.02, x2, y2, z + 0.02, 'frame_wd')
    x = x1 + 0.07
    while x < x2 - 0.06:
        box(x, 0.05, z - 0.012, x + 0.018, y2 - 0.05, z + 0.012, 'frame_wd'); x += 0.055
    box(x1 + 0.04, 0.05, z - 0.004, x2 - 0.04, y2 - 0.05, z + 0.004, 'glassb', ns=True)
koushi(XT - 0.60, XT - 0.02, ZP + 0.09)
box(8.38, 0.88, -0.16, 8.42, 2.02, 0.05, 'plaster_dk'); box(10.98, 0.88, -0.16, 11.02, 2.02, 0.05, 'plaster_dk')   # 窓の額縁（すき間の光を止める）
# 個室の窓（x 8.4–11.0, H900–2,000）の内側に格子戸4枚
for k in range(4):
    x1 = 8.40 + k*0.65
    box(x1, 0.90, 0.02, x1 + 0.65, 2.00, 0.03, 'frosted', ns=True)
    for xx in np.arange(x1 + 0.05, x1 + 0.62, 0.06):
        box(xx, 0.90, 0.03, xx + 0.016, 2.00, 0.05, 'frame_wd')
    box(x1, 0.90, 0.03, x1 + 0.65, 0.94, 0.05, 'frame_wd'); box(x1, 1.96, 0.03, x1 + 0.65, 2.00, 0.05, 'frame_wd')
koushi(XH + 0.02, XH + 0.60, ZP + 0.09)
# 入口の両開き扉も格子に
koushi(XE1 + 0.02, (XE1 + XE2) / 2 - 0.01, ZF - 0.03, y2=2.10)
koushi((XE1 + XE2) / 2 + 0.01, XE2 - 0.02, ZF - 0.03, y2=2.10)

# 座敷の仕切りに黒い枠（希望デザインの枠付きパネル）
setg('hori_frame')
box(XH, RH, ZH1 - 0.06, XH + 0.06, 1.36, ZH1 + 0.06, 'blk') if False else None

# exposure helper for the run script
EXPO = 0.70

# 追加の画角：半個室から 掘りごたつ席1 との間仕切り壁の方を見る
VIEWS['9_半個室_間仕切り壁'] = D.view(10.0, 9.0, 12.0, 6.6, 88)
