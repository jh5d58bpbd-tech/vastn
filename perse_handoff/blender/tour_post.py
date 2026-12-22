"""360°パノラマの仕上げ。周辺減光なし・左右の継ぎ目をなじませる・部屋ごとの明るさの差をおさえる.

    python3 tour_post.py out_dir mode scale      (out_dir/<mode>/*.npy → out_dir/<mode>/*.jpg)
"""
import glob
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'render'))
from post2 import tonemap  # noqa: E402

d, mode, scale = sys.argv[1], sys.argv[2], float(sys.argv[3])
files = sorted(glob.glob(os.path.join(d, mode, '*.npy')))
auto = {}
for f in files:
    img = np.load(f).astype(np.float32)
    h = img.shape[0]
    L = 0.2126 * img[..., 0] + 0.7152 * img[..., 1] + 0.0722 * img[..., 2]
    L = L[int(h * 0.15):int(h * 0.85)]                 # 真上・真下（天井・床の極）は外して測る
    auto[f] = 0.19 / np.exp(np.mean(np.log(L + 1e-4)))
med = float(np.median(list(auto.values())))
for f in files:
    img = np.load(f).astype(np.float32)
    e = auto[f] ** 0.7 * med ** 0.3 * scale              # 部屋ごとの明るさの差は少しだけならす
    pad = 96
    img = np.concatenate([img[:, -pad:], img, img[:, :pad]], axis=1)   # 継ぎ目のにじみ対策
    out = tonemap(img, e, wb=(0.97, 1.0, 1.05), vignette=False)[:, pad:-pad]
    con, sat = 0.16, 1.05
    out = np.clip(out + con * (out - 0.5) * (1 - np.abs(2 * out - 1)) * 2, 0, 1)
    out = np.clip(out - con * 0.04 * (1 - out) ** 3, 0, 1)
    g = (0.2126 * out[..., 0] + 0.7152 * out[..., 1] + 0.0722 * out[..., 2])[..., None]
    out = np.clip(g + (out - g) * sat, 0, 1)
    jpg = f[:-4] + '.jpg'
    cv2.imwrite(jpg, (out[..., ::-1] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 84, cv2.IMWRITE_JPEG_PROGRESSIVE, 1])
    print(os.path.basename(jpg), round(e, 2))
