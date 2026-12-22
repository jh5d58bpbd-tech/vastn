"""案件D（和食店）3Dパース（天井を外した俯瞰）。dshop_color.py の仕上げ・照明をそのまま使う."""
import math

import dshop_color as C
from dshop_color import PRIMS, NAMES, MATS, LIGHTS  # noqa: F401  (kyuke_cycles が参照)

CEIL = {NAMES['ceil_blk']}
keep = []
for p in PRIMS:
    g = p[0]
    if g in ('grid', 'spots', 'outside'):
        continue                                   # 格子天井・スポット器具・窓の外の空は外す（光は残す）
    if g == 'shell' and p[5] in CEIL:
        continue                                   # 天井板
    if g == 'kosh_design' and p[1] == 'box' and p[2][1] - p[3][1] >= 2.39:
        continue                                   # 個室の下がり天井・折上げ
    keep.append(p)
PRIMS[:] = keep
# 床スラブは建物の中だけにする（厨房の左＝屋外の部分を外す）
from dshop import X1, XR, ZT, ZF, T
fl = NAMES['tile_dk']
PRIMS[:] = [p for p in PRIMS if not (p[0] == 'shell' and p[5] == fl and p[3][0] > 6)]
C.setg('shell')
C.box(X1 - T, -T, -T, XR + T, 0, ZF + T, 'tile_dk')
C.box(-T, -T, ZT - T, X1 - T, 0, ZF + T, 'tile_dk')

ENV = (0.16, 0.16, 0.17)                           # 天井を外した分の、上からのやわらかい光


def bird(cx, cy, cz, tx, tz, fov, down):
    yaw = math.atan2(tx - cx, -(tz - cz))
    return dict(cam=(cx, cy, cz, yaw, fov, 0.0, 0.0), drop=set(), down=down)


VIEWS = {
    '3D_俯瞰_入口側から': bird(10.2, 12.8, 14.4, 6.3, 4.5, 56, 50),
    '3D_俯瞰_厨房側から': bird(1.0, 11.5, -5.8, 6.6, 4.8, 58, 44),
}
