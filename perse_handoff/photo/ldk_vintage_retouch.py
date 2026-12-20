"""LDK 写真：床をヴィンテージ調の木に、クロスをくすんだ色に差し替える（写真の光・影はそのまま）.

    python3 ldk_vintage_retouch.py <src.jpg> <out.jpg> [--overlay] [--wall R,G,B] [--floor dark|mid]
"""
import sys
import cv2
import numpy as np

src, out = sys.argv[1], sys.argv[2]
im8 = cv2.imread(src); H, W = im8.shape[:2]
VP = (946.0, 1218.0)                         # 床の消失点（目地の線から推定）


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def lin(x):
    x = x.astype(np.float32) / 255
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def to8(x):
    x = np.clip(x, 0, 1)
    return (np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255 + 0.5).astype(np.uint8)


def srgb(r, g, b):
    return lin(np.array([[[b, g, r]]], np.uint8))[0, 0]


def poly(pts):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255); return m


# ------------------------------------------------------------------ masks
floor = poly([(0, 1502), (85, 1492), (420, 1380), (418, 1306), (560, 1292), (680, 1294), (680, 1348), (942, 1350),
              (942, 1298), (1360, 1298), (1530, 1335), (1530, 1346), (1932, 1448), (1932, 2576), (0, 2576)])
hsv = cv2.cvtColor(im8, cv2.COLOR_BGR2HSV)
wallish = ((hsv[..., 1] < 125) & (hsv[..., 2] > 100)).astype(np.uint8) * 255      # warm-lit walls; dark wood trims fall out
walls = np.zeros((H, W), np.uint8)
for p in ([(86, 0), (140, 0), (398, 398), (402, 1362), (90, 1452)],                    # left wall
          [(404, 732), (560, 866), (682, 862), (682, 1290), (560, 1284), (404, 1302)],  # hallway walls
          [(682, 600), (942, 600), (942, 1328), (682, 1328)],                           # centre pillar
          [(942, 852), (1396, 850), (1530, 762), (1530, 1332), (1360, 1294), (942, 1294)],  # dining walls
          [(1530, 602), (1932, 292), (1932, 1428), (1530, 1330)]):                      # right wall
    walls |= poly(p)
for p in ([(108, 722), (156, 722), (156, 810), (108, 810)], [(360, 862), (392, 862), (392, 936), (360, 936)],
          [(372, 1262), (396, 1262), (396, 1318), (372, 1318)], [(600, 1222), (650, 1222), (650, 1262), (600, 1262)],
          [(724, 885), (794, 885), (794, 975), (724, 975)],                             # intercom unit only
          [(826, 832), (948, 832), (948, 1086), (826, 1086)],                           # pass-through opening
          [(1019, 957), (1146, 957), (1146, 1106), (1019, 1106)],                       # small window
          [(1451, 652), (1560, 652), (1560, 846), (1451, 846)], [(1446, 858), (1554, 858), (1554, 1152), (1446, 1152)],  # windows
          [(1665, 1270), (1740, 1270), (1740, 1330), (1665, 1330)],                     # outlets
          ):
    walls[poly(p) > 0] = 0
walls = cv2.bitwise_and(walls, wallish)
# pendant: drop only its bright glass shades (the wall behind them stays in)
pend = poly([(1140, 845), (1295, 845), (1295, 945), (1140, 945)])
walls[(pend > 0) & (hsv[..., 2] > 205)] = 0
walls = cv2.morphologyEx(walls, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
walls = cv2.morphologyEx(walls, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
floor = cv2.bitwise_and(floor, cv2.bitwise_not(walls))

if '--overlay' in sys.argv:
    ov = im8.copy()
    for m, c in ((floor, (0, 0, 255)), (walls, (0, 255, 0))):
        ov[m > 0] = (ov[m > 0] * 0.45 + np.array(c) * 0.55).astype(np.uint8)
    cv2.imwrite(out, cv2.resize(ov, (W // 2, H // 2))); sys.exit()

img = lin(im8)


def mblur(x, m, s):
    mf = (m > 0).astype(np.float32)
    if x.ndim == 3:
        mf3 = mf[..., None]
        return cv2.GaussianBlur(x * mf3, (0, 0), s) / np.maximum(cv2.GaussianBlur(mf, (0, 0), s), 1e-4)[..., None]
    return cv2.GaussianBlur(x * mf, (0, 0), s) / np.maximum(cv2.GaussianBlur(mf, (0, 0), s), 1e-4)


def hashf(i):
    i = (i.astype(np.int64) * 374761393 + 668265263) & 0xffffffff
    i = ((i ^ (i >> 13)) * 1274126177) & 0xffffffff
    return ((i ^ (i >> 16)) & 0xffff) / 65535.0


def vnoise(u, v, seed=0):
    iu, iv = np.floor(u), np.floor(v); fu, fv = u - iu, v - iv
    fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
    h = lambda a, b: hashf((a + seed * 131) * 7919 + b * 104729)
    return (h(iu, iv) * (1 - fu) * (1 - fv) + h(iu + 1, iv) * fu * (1 - fv) + h(iu, iv + 1) * (1 - fu) * fv + h(iu + 1, iv + 1) * fu * fv)


def fbm(u, v, oct=4, seed=0):
    s, a, t = 0, 0.5, 0
    for o in range(oct):
        s += a * vnoise(u * 2 ** o, v * 2 ** o, seed + o); t += a; a *= 0.5
    return s / t


# ------------------------------------------------------------------ vintage floor (wide boards, mixed aged tones, matte)
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
dy = np.maximum(ys - VP[1], 8.0)
X = (xs - VP[0]) / dy                     # across (camera-height units)
Z = 1100.0 / dy                           # depth
PW = 0.15                                 # board width
row = np.floor(X / PW)
off = hashf(row * 3 + 7) * 3.0
zl = Z + off
plen = 3.2 + 1.6 * hashf(row * 5 + 1)               # long boards, random lengths per row
pid = np.floor(zl / plen)
t1 = 0.5 + 0.5 * (hashf(row * 17 + pid * 31 + 5) - 0.5) * 1.2; t2 = hashf(row * 29 + pid * 13 + 11)
mode = arg('--floor', 'mid')
if mode == 'dark':
    dark, light = np.array(srgb(58, 42, 31)), np.array(srgb(108, 80, 58))
else:
    dark, light = np.array(srgb(84, 62, 40)), np.array(srgb(140, 106, 66))
grey = np.array(srgb(110, 98, 80))                                        # weathered, greyish boards
base = dark * (1 - t1[..., None]) + light * t1[..., None]
base = base * (1 - 0.45 * (t2 > 0.88)[..., None]) + grey * (0.45 * (t2 > 0.88))[..., None]
u = (X - row * PW) / PW
grain = fbm(u * 9 + row * 3.1, zl * 2.2 + pid * 7, 4, 3)
streak = fbm(u * 30 + row, zl * 0.6, 3, 9)
knot = np.clip((fbm(u * 3 + row, zl * 1.3, 2, 21) - 0.78) * 6, 0, 1)
k = (0.80 + 0.34 * grain) * (0.90 + 0.16 * streak) * (1 - 0.30 * knot)
# board edges: dark joints, slightly worn edges
eu = np.minimum(u, 1 - u) * PW / np.maximum(1.0 / dy, 1e-6) / 1.0        # distance to edge in pixels
ez = np.minimum(np.mod(zl, plen), plen - np.mod(zl, plen)) * dy * dy / 1100.0
edge = np.clip(np.minimum(eu, ez) / 2.5, 0, 1)
k *= 0.55 + 0.45 * edge
ftex = base * k[..., None]
ftex = cv2.GaussianBlur(ftex, (0, 0), 0.7)

out_img = img.copy()
# light from the photo: soft, masked blur of the original floor (removes old grain, keeps shading & contact shadows)
Lf = mblur(img, floor, 18)
ref = np.median(img[floor > 0], axis=0)
Sf = Lf / ref
# keep a little of the photo's glossy reflection (window glow) but matte overall
lum = lambda a: a[..., 0] * 0.0722 + a[..., 1] * 0.7152 + a[..., 2] * 0.2126
spec = np.clip(lum(mblur(img, floor, 3)) / np.maximum(lum(Lf), 1e-4) - 1, 0, 1)[..., None]
newf = ftex * Sf * (1 + 0.25 * spec)
fm = cv2.GaussianBlur((floor > 0).astype(np.float32), (0, 0), 1.0)[..., None]
out_img = out_img * (1 - fm) + newf * fm

# ------------------------------------------------------------------ dusty wallcovering (keep the photo's emboss and shading)
wc = tuple(int(v) for v in arg('--wall', '188,180,168').split(','))
target = np.array(srgb(*wc))
wref = np.array(srgb(242, 240, 236))             # the existing white wallcovering (as a material)
noise = (0.97 + 0.06 * fbm(xs / 160, ys / 160, 4, 40))[..., None]       # faint plaster-like cloudiness
neww = img * (target / wref) * noise
wm = cv2.GaussianBlur((walls > 0).astype(np.float32), (0, 0), 1.0)[..., None]
out_img = out_img * (1 - wm) + neww * wm

# gentle vintage grade on the whole photo (a touch warmer, softer highlights)
o8 = to8(out_img).astype(np.float32) / 255
o8 = o8 * np.array([0.97, 1.0, 1.02])[None, None, :]           # BGR: slightly warm
o8 = 1 - (1 - np.clip(o8, 0, 1)) ** 1.04
cv2.imwrite(out, (np.clip(o8, 0, 1) * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
