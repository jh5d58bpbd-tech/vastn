"""焼き込み結果をブラウザ用に書き出す（リアルタイム・ウォークスルー）.

    python3 rt_export.py BAKE_DIR DEST_DIR

DEST_DIR/model.json : 形（位置・UV を 16bit に詰めて base64）ページごと
DEST_DIR/<mode>_<page>.jpg : 焼き込んだ見た目（パノラマと同じ仕上げ）
"""
import base64
import glob
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render'))
from post2 import aces  # noqa: E402

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
EXPO = {'night': 40.0, 'day': 5.2}            # パノラマ各地点の露出の中央値に合わせる（夜は 2026-12 デザイン画像の明るさに合わせて 26→40・大人の上品な和に合わせて少し抑える）
TINT = {'night': (1.0, 0.985, 0.955), 'day': (0.97, 1.0, 1.05)}   # 夜はデザイン画像の暖かい色合いに寄せる

d = np.load(os.path.join(src, 'mesh.npz'))
pos, uv, lpage, tri = d['pos'], d['loop_uv'], d['loop_page'], d['tri']
lo, hi = pos.min(0), pos.max(0)
out = {'min': lo.tolist(), 'max': hi.tolist(), 'pages': []}
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
for p in sorted(set(lpage.tolist())):
    t = tri[lpage[tri[:, 0]] == p]
    used, inv = np.unique(t.ravel(), return_inverse=True)
    q = np.round((pos[used] - lo) / (hi - lo) * 65535).astype(np.uint16)
    u = np.round(np.clip(uv[used], 0, 1) * 65535).astype(np.uint16)
    idx = inv.astype(np.uint32)
    out['pages'].append({'n': int(len(used)), 'pos': b64(q), 'uv': b64(u), 'idx': b64(idx)})
    print('page', p, 'verts', len(used), 'tris', len(t))
# 歩ける範囲（5cm 格子）: 床の高さ(cm) と 通れない所
G = 0.05
NX, NZ = int(np.ceil(12.6 / G)), int(np.ceil(9.3 / G))
T = pos[tri]                                               # (n,3,3)
nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(nrm, axis=1); nrm /= np.maximum(ar, 1e-12)[:, None]
pts, ups = [], []
for k in range(len(T)):
    a, b, c = T[k]
    L = max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b))
    m = int(min(max(L / 0.025, 1), 400))
    i, j = np.meshgrid(np.arange(m + 1), np.arange(m + 1)); ok = i + j <= m
    w1, w2 = i[ok] / m, j[ok] / m
    pp = a + (b - a) * w1[:, None] + (c - a) * w2[:, None]
    pts.append(pp); ups.append(np.full(len(pp), nrm[k, 1] > 0.9))
pts = np.vstack(pts); ups = np.concatenate(ups)
ix = np.clip((pts[:, 0] / G).astype(int), 0, NX - 1); iz = np.clip((pts[:, 2] / G).astype(int), 0, NZ - 1); y = pts[:, 1]
inb = (pts[:, 0] >= 0) & (pts[:, 0] < NX * G) & (pts[:, 2] >= 0) & (pts[:, 2] < NZ * G)
floor = np.full((NZ, NX), -1.0)
fl = inb & ups & (y <= 0.42) & (y >= -0.01)
np.maximum.at(floor, (iz[fl], ix[fl]), y[fl])
fh = floor[iz, ix]
blk = np.zeros((NZ, NX), bool)
bb = inb & (fh >= 0) & (y > fh + 0.12) & (y < fh + 1.75)
blk[iz[bb], ix[bb]] = True
blk |= floor < 0
zz, xx = (np.mgrid[0:NZ, 0:NX] + 0.5) * G
blk |= ((xx < 1.5) & (zz < 4.78)) | (xx > 12.52) | (zz > 9.205)   # 店の外（北西の切り欠き）
r = int(round(0.20 / G))
k_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
blk = cv2.dilate(blk.astype(np.uint8), k_) > 0
grid = np.where(floor < 0, 255, np.round(np.clip(floor, 0, 1.2) * 100)).astype(np.uint8)
grid[blk & (floor >= 0)] += 128
out['grid'] = {'g': G, 'nx': NX, 'nz': NZ, 'data': b64(grid)}
viz = np.where(floor[..., None] < 0, (40, 40, 40), np.where(blk[..., None], (60, 60, 200), (200, 200, 200) - floor[..., None] * 200))
cv2.imwrite(os.path.join(src, 'grid.png'), cv2.resize(viz.astype(np.uint8), None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST))
json.dump(out, open(os.path.join(dst, 'model.json'), 'w'))
print('model.json', os.path.getsize(os.path.join(dst, 'model.json')) // 1024, 'KB')

for f in sorted(glob.glob(os.path.join(src, '*_[0-9].npy'))):
    name = os.path.basename(f)[:-4]
    mode = name.split('_')[0]
    img = np.load(f).astype(np.float32)
    o = aces(img * np.array(TINT[mode], np.float32) * EXPO[mode])     # にじみ（bloom）はテクスチャでは付けない
    o = np.where(o <= 0.0031308, o * 12.92, 1.055 * np.power(np.maximum(o, 0), 1 / 2.4) - 0.055)
    con, sat = (0.11, 0.90) if mode == 'night' else (0.16, 1.05)   # 夜はデザイン画像のように柔らかいコントラスト
    o = np.clip(o + con * (o - 0.5) * (1 - np.abs(2 * o - 1)) * 2, 0, 1)
    o = np.clip(o - con * 0.04 * (1 - o) ** 3, 0, 1)
    g = (0.2126 * o[..., 0] + 0.7152 * o[..., 1] + 0.0722 * o[..., 2])[..., None]
    o = np.clip(g + (o - g) * sat, 0, 1)
    jp = os.path.join(dst, name + '.jpg')
    cv2.imwrite(jp, (o[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(name, os.path.getsize(jp) // 1024, 'KB')
