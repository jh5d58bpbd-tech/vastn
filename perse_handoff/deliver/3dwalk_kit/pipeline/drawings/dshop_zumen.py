"""案件D（和食店）現在のデザインの 平面図・立面図（展開）を作る.

3Dウォークと同じ形（render/dshop_tour.py の PRIMS）から直接描くので、3D と図面がずれない。
出力: drawings/dshop/zumen/ に A3 横・約220dpi の PNG（1面1枚）
品番・機器寸法は未確定。寸法は render/dshop.py / dshop_color.py の値。
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'render'))
os.environ.setdefault('TOUR_MODE', 'night')
import dshop_tour as T                      # noqa: E402
import dshop as D                           # noqa: E402

OUT = os.path.join(HERE, 'dshop', 'zumen')
os.makedirs(OUT, exist_ok=True)
FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
def F(s): return ImageFont.truetype(FONT, s)

W, H = 3638, 2574                           # A3 横 @220dpi
DPI = 220
INK = (35, 33, 30); RED = (180, 50, 40); GRY = (130, 128, 124)
DATE = '2026-12-26'
INV = {v: k for k, v in T.NAMES.items()}
SKIP_G = {'dayfill', 'outside', 'spots', 'window'}
SKIP_M = {'sky', 'branch', 'flower', 'candle', 'bulb', 'foil'}


def col(i):
    lin = np.array(T.MATS[i][0])
    s = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    c = tuple(int(max(0, min(255, v * 255))) for v in s)
    if INV[i] in ('lens', 'led'): c = (250, 215, 140)
    # 図面用に少し淡く（線を読みやすく）
    return tuple(int(v * 0.72 + 255 * 0.28) for v in c)


def corners(p):
    """プリミティブの 8 隅（世界座標）。ell/cyl は外接箱."""
    k = p[1]
    if k in ('box', 'rbx'):
        c, h = np.array(p[2]), np.array(p[3]); R = np.array(p[4])
        pts = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    pts.append(c + R @ (h * (sx, sy, sz)))
        return np.array(pts)
    if k == 'cyl':
        a, b, r = np.array(p[2]), np.array(p[3]), p[4]
        return np.array([a - r, a + r, b - r, b + r])
    if k == 'ell':
        c, r = np.array(p[2]), p[4]
        return np.array([c - r, c + r])
    return None


PR = []
for p in T.PRIMS:
    if p[0] in SKIP_G or INV[p[5]] in SKIP_M: continue
    q = corners(p)
    if q is None: continue
    lo, hi = q.min(0), q.max(0)
    if (hi - lo).max() > 20: continue
    PR.append(dict(g=p[0], k=p[1], m=INV[p[5]], c=col(p[5]), lo=lo, hi=hi, q=q, p=p))


def title(d, name, scale, note=''):
    x0, y0 = 80, H - 150
    d.rectangle((x0, y0, W - 80, H - 30), outline=INK, width=3)
    d.text((x0 + 20, y0 + 16), f'案件D（和食店）1F　{name}', font=F(46), fill=INK)
    d.text((x0 + 20, y0 + 72), f'縮尺 {scale}（A3）　{DATE}　3Dウォーク（現在のデザイン）と同じ形から作図　' + note, font=F(28), fill=INK)
    d.text((W - 1180, y0 + 24), '※ 寸法は計画値（仮）。品番・機器寸法は未確定、現場で確認のこと', font=F(28), fill=RED)
    d.rectangle((30, 30, W - 30, H - 20), outline=INK, width=2)


def dim_h(d, x1, x2, y, t, s=24):
    d.line((x1, y, x2, y), fill=INK, width=2)
    for x in (x1, x2):
        d.line((x, y - 14, x, y + 14), fill=INK, width=2)
        d.line((x - 8, y + 8, x + 8, y - 8), fill=INK, width=3)
    w = d.textlength(t, font=F(s)); d.text(((x1 + x2) / 2 - w / 2, y - s - 8), t, font=F(s), fill=INK)


def dim_v(d, x, y1, y2, t, s=24, side=-1):
    d.line((x, y1, x, y2), fill=INK, width=2)
    for y in (y1, y2):
        d.line((x - 14, y, x + 14, y), fill=INK, width=2)
        d.line((x - 8, y + 8, x + 8, y - 8), fill=INK, width=3)
    tw = d.textlength(t, font=F(s))
    tx = x - tw - 12 if side < 0 else x + 12
    d.text((tx, (y1 + y2) / 2 - s / 2), t, font=F(s), fill=INK)


def mm(v): return f'{round(v * 1000):,}'


def label(d, xy, t, s=26, fill=INK):
    w = d.textlength(t, font=F(s))
    d.text((xy[0] - w / 2, xy[1] - s / 2), t, font=F(s), fill=fill, stroke_width=5, stroke_fill='white')


# ================================================================== 平面図
def plan_base(d, P, s, fade=0.0, skip=(), eave=True, CUT=1.20):
    """平面図の下地（FL+CUT で切断）。fade で淡く、skip でグループを省く."""
    def fc_(c): return tuple(int(v * (1 - fade) + 255 * fade) for v in c)
    gry = fc_(GRY)
    PRS = [r for r in PR if r['g'] not in skip]
    below = [r for r in PRS if r['hi'][1] <= CUT + 1e-3 and r['hi'][1] > -0.01 and not (r['k'] == 'box' and r['m'] in ('floor',))]
    below.sort(key=lambda r: r['hi'][1])
    for r in below:
        if r['k'] in ('box', 'rbx'):
            q = r['q']
            top = q[q[:, 1] >= q[:, 1].max() - 1e-6]
            pts = top[:, [0, 2]]
            ctr = pts.mean(0); ang = np.arctan2(pts[:, 1] - ctr[1], pts[:, 0] - ctr[0])
            pts = pts[np.argsort(ang)]
            poly = [P(*v) for v in pts]
            thin = (r['hi'][1] - r['lo'][1]) < 0.03 and r['hi'][1] < 0.02     # 床の仕上げ
            fc = tuple(int(v * 0.55 + 255 * 0.45) for v in r['c']) if thin else r['c']
            d.polygon(poly, fill=fc_(fc), outline=None if thin else gry, width=1 if thin else 2)
        elif r['k'] == 'cyl':
            a, b, rad = r['p'][2], r['p'][3], r['p'][4]
            if abs(a[0] - b[0]) < 1e-3 and abs(a[2] - b[2]) < 1e-3:
                x, z = a[0], a[2]
                d.ellipse((*P(x - rad, z - rad), *P(x + rad, z + rad)), fill=fc_(r['c']), outline=gry)
            else:
                d.line((*P(a[0], a[2]), *P(b[0], b[2])), fill=gry, width=max(2, int(rad * 2 * s)))
        elif r['k'] == 'ell':
            lo, hi = r['lo'], r['hi']
            d.ellipse((*P(lo[0], lo[2]), *P(hi[0], hi[2])), fill=fc_(r['c']), outline=gry)

    def dashed_rect(x1, z1, x2, z2, c=INK, w=3, dash=18):
        for (a, b) in (((x1, z1), (x2, z1)), ((x2, z1), (x2, z2)), ((x2, z2), (x1, z2)), ((x1, z2), (x1, z1))):
            A, B = np.array(P(*a)), np.array(P(*b)); L = np.linalg.norm(B - A); n = max(1, int(L // dash))
            for i in range(0, n, 2):
                d.line((*(A + (B - A) * i / n), *(A + (B - A) * min(n, i + 1) / n)), fill=c, width=w)
    NK = 0.75
    if eave:                                    # 上部（軒）：破線
        dashed_rect(D.XC0 + 0.025, 5.13, 7.03 + NK + 0.04, 5.13 + NK + 0.04, c=(150, 105, 60))
        dashed_rect(7.03, D.ZP + 0.06, 7.03 + NK + 0.04, 5.13, c=(150, 105, 60))
    # 切断面（FL+CUT を横切る部材）＝濃く
    cut = [r for r in PRS if r['lo'][1] < CUT < r['hi'][1] and r['k'] in ('box', 'rbx')]
    for r in cut:
        q = r['q']; pts = q[:, [0, 2]]
        x1, z1 = pts.min(0); x2, z2 = pts.max(0)
        wall = r['m'] in ('wall', 'plaster', 'plaster_dk', 'kit_wall', 'tare_face', 'ctr_front') and min(x2 - x1, z2 - z1) >= 0.05
        d.rectangle((*P(x1, z1), *P(x2, z2)), fill=(70, 66, 62) if wall else fc_(r['c']), outline=INK, width=3 if wall else 2)
    return dashed_rect


def plan():
    s = 1000 / 50 / 25.4 * DPI              # 1/50: px/m
    ox, oz = 420, 330
    P = lambda x, z: (ox + x * s, oz + z * s)
    ZF = D.ZF
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    plan_base(d, P, s)
    # 室名
    names = [((D.X1 + D.X2) / 2, 1.6, '厨房'), ((D.X2 + D.XR) / 2, 2.05, '個室'), (5.0, 6.15, 'カウンター席（段上げ +150）'),
             (8.95, 6.0, '通路'), (11.2, 3.75, '掘りごたつ席2'), (11.2, 5.8, '掘りごたつ席1'), (11.0, 7.9, '半個室'),
             (0.75, 5.5, 'WC1'), (0.75, 7.3, 'WC2'), (8.7, ZF - 0.25, '入口'),
             (4.7, 3.85, '厨房（ステンレス）'), (3.0, 8.4, '倉庫・クローゼット')]
    for x, z, t in names:
        label(d, P(x, z), t, 30)
    # 引出し注記
    notes = [((6.78, 4.88), (5.9, 4.15), '石の柱 400×400（横目地）'),
             ((8.32, 6.42), (7.7, 7.55), '100角の柱'),
             ((7.95, 2.80), (5.9, 2.35), '腰壁＋木の縦格子'),
             ((4.70, 5.23), (4.4, 4.55 + 0.0), 'ネタケース（仮）'),
             ((3.2, 5.85), (3.4, 6.95), '軒 出750（破線・上部 FL+2,000）'),
             ((9.85, 4.0), (9.85, 3.3), '低い2段＋靴置き'),
             ((10.39, 6.2), (11.1, 6.95), '目隠し（腰下格子・上壁）')]
    for a, b, t in notes:
        A, B = P(*a), P(*b)
        d.line((*A, *B), fill=RED, width=2); d.ellipse((A[0] - 6, A[1] - 6, A[0] + 6, A[1] + 6), fill=RED)
        label(d, (B[0], B[1] - 18), t, 24, RED)
    # 寸法
    dim_h(d, *[P(0, 0)[0], P(D.XR, 0)[0]], P(0, -0.55)[1], mm(D.XR))
    dim_h(d, P(D.XC0, 0)[0], P(D.XC1, 0)[0], P(0, ZF + 0.55)[1], f'カウンター {mm(D.XC1 - D.XC0)}')
    dim_h(d, P(D.XT, 0)[0], P(D.XH, 0)[0], P(0, ZF + 0.55)[1], f'通路 {mm(D.XH - D.XT)}')
    dim_h(d, P(D.XE1, 0)[0], P(D.XE2, 0)[0], P(0, ZF + 0.95)[1], f'入口 {mm(D.XE2 - D.XE1)}')
    dim_v(d, P(-0.55, 0)[0], P(0, 0)[1], P(0, ZF)[1], mm(ZF))
    dim_v(d, P(D.XR + 0.45, 0)[0], P(0, 0)[1], P(0, D.ZP)[1], mm(D.ZP), side=1)
    dim_v(d, P(D.XR + 0.45, 0)[0], P(0, D.ZP)[1], P(0, ZF)[1], mm(ZF - D.ZP), side=1)
    # 立面の位置
    for (x1, z1, x2, z2, t) in ((1.8, 7.75, 7.3, 7.75, 'A'), (8.6, 2.9, 8.6, 6.8, 'B'), (9.3, 2.9, 9.3, 8.9, 'C')):
        d.line((*P(x1, z1), *P(x2, z2)), fill=(60, 110, 170), width=3)
    for (x, z, t) in ((1.6, 7.75, 'A↑'), (8.6, 2.75, '←B'), (9.3, 9.05, 'C→')):
        label(d, P(x, z), t, 34, (60, 110, 170))
    # 凡例
    lx, ly = W - 760, 260
    d.text((lx, ly), '凡例', font=F(32), fill=INK)
    items = [((70, 66, 62), '壁（FL+1,200 で切断）'), (col(T.NAMES['ctr_top']), 'カウンター天板・木部'),
             (col(T.NAMES['steel_pnl']), 'ステンレス'), (col(T.NAMES['stone_lt']), '石（品番未確定）'),
             (col(T.NAMES['tile_dk']), '床タイル（濃グレー）'), (col(T.NAMES['vinyl_lt']), '段上げの床')]
    for i, (c, t) in enumerate(items):
        y = ly + 60 + i * 52
        d.rectangle((lx, y, lx + 60, y + 36), fill=c, outline=INK, width=2); d.text((lx + 80, y + 4), t, font=F(26), fill=INK)
    y = ly + 60 + len(items) * 52 + 10
    d.line((lx, y + 18, lx + 60, y + 18), fill=(150, 105, 60), width=3); d.text((lx + 80, y + 4), '上部の軒（破線）', font=F(26), fill=INK)
    d.line((lx, y + 70, lx + 60, y + 70), fill=(60, 110, 170), width=3); d.text((lx + 80, y + 56), '立面図の位置と向き', font=F(26), fill=INK)
    # 方位
    nx, ny = W - 200, 160
    d.polygon([(nx, ny - 60), (nx - 26, ny + 30), (nx, ny + 12), (nx + 26, ny + 30)], fill=INK)
    d.text((nx - 12, ny + 40), 'N', font=F(34), fill=INK)
    title(d, '平面図（現在のデザイン）', '1/50', 'FL+1,200 で切断')
    return im


# ================================================================== 立面図（断面から見る）
def elev(name, axis, cut, look, rng, u_range, notes, dims, fname):
    """axis='z': z=cut の面から look(-1=北/+1=南) を見る。axis='x': x=cut から look(-1=西/+1=東)."""
    u0, u1 = u_range
    span = u1 - u0
    for sc, lab in ((1 / 30, '1/30'), (1 / 40, '1/40'), (1 / 50, '1/50')):
        s = 1000 * sc / 25.4 * DPI
        if span * s < W - 1200 and D.CH * s < H - 700: break
    x0 = 300; y0 = int((H - 150) / 2 + D.CH * s / 2)
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    ai = 2 if axis == 'z' else 0             # 奥行き方向
    ui = 0 if axis == 'z' else 2             # 横方向
    flip = (axis == 'z' and look > 0) or (axis == 'x' and look < 0)
    U = lambda u: x0 + ((u1 - u) if flip else (u - u0)) * s
    Y = lambda y: y0 - y * s
    far, near = (cut + look * rng, cut)
    sel = []
    for r in PR:
        a_lo, a_hi = r['lo'][ai], r['hi'][ai]
        if look < 0 and not (a_hi > cut - rng and a_lo < cut): continue
        if look > 0 and not (a_lo < cut + rng and a_hi > cut): continue
        if r['hi'][ui] < u0 or r['lo'][ui] > u1: continue
        if r['m'] in ('ceil', 'floor') or r['g'] in ('chairs', 'stools'): continue
        if r['lo'][1] > D.CH + 0.01: continue
        sel.append(r)
    # 奥から手前へ
    sel.sort(key=lambda r: (r['lo'][ai] if look < 0 else -r['hi'][ai]))
    for r in sel:
        lo, hi = r['lo'].copy(), r['hi'].copy()
        a1, a2 = U(max(lo[ui], u0)), U(min(hi[ui], u1))
        xa, xb = sorted((a1, a2))
        yb, yt = Y(max(lo[1], 0)), Y(min(hi[1], D.CH))
        if xb - xa < 0.5 or yb - yt < 0.5:
            continue
        crosses = (lo[ai] < cut < hi[ai])
        if r['k'] in ('cyl',) and (hi[1] - lo[1]) < 0.05:
            continue
        fill = (70, 66, 62) if crosses and r['m'] in ('wall', 'plaster', 'kit_wall') else r['c']
        if r['k'] == 'ell':
            d.ellipse((xa, yt, xb, yb), fill=fill, outline=GRY)
        else:
            d.rectangle((xa, yt, xb, yb), fill=fill, outline=INK if crosses else GRY, width=3 if crosses else 1)
    # 外形
    d.line((U(u0), Y(0), U(u1), Y(0)), fill=INK, width=5)
    d.line((U(u0), Y(D.CH), U(u1), Y(D.CH)), fill=INK, width=2)
    d.text((x0, 120), name, font=F(40), fill=INK)
    for t, a, b, y in dims:
        dim_h(d, *sorted((U(a), U(b))), Y(0) + y, t)
    for (u, y1, y2, side) in [(u0, 0, D.CH, -1)]:
        dim_v(d, U(u) - 50 if not flip else U(u) + 50, Y(y1), Y(y2), f'CH{mm(D.CH)}', side=-1 if not flip else 1)
    vy = []
    for t, u, a, b in [n for n in notes if n[0] == 'dimy']:
        pass
    ny = 260
    for n in notes:
        if n[0] == 'dimy':
            _, u, a, b = n
            dim_v(d, U(u), Y(a), Y(b), mm(b - a), side=1)
        elif n[0] == 'note':
            d.text((W - 820, ny), n[1], font=F(26), fill=INK); ny += 42
        elif n[0] == 'lab':
            _, u, y, t = n
            label(d, (U(u), Y(y)), t, 26)
    title(d, name, lab, '奥の面まで見えがかり')
    im.save(os.path.join(OUT, fname))


def main():
    plan().save(os.path.join(OUT, '01_平面図.png'))
    CT, TB, GY, RS = 0.90, 2.00, 2.42, 0.15
    elev('立面図A　カウンター・厨房（客席から北を見る）', 'z', 7.3, -1, 7.3, (1.40, 8.45),
         [('note', '・カウンター天板 FL+900（段上げ +150 の上）'), ('note', '・垂れ壁 下端 FL+2,000、軒 出750'),
          ('note', '・軒裏 木目、鼻隠し 天板と同じ木'), ('note', '・軒裏ダウンライト 長手8・返し4'),
          ('note', '・厨房 背面・フード・冷蔵庫 ステンレス'), ('note', '・石の柱 400角（横目地 155ピッチ）'),
          ('note', '・ネタケースの形は手描きからの解釈（仮）'), ('note', '・品番はすべて未確定'),
          ('dimy', 8.43, 0, CT), ('dimy', 8.43, 0, TB), ('dimy', 1.62, 0, GY)],
         [(f'カウンター {mm(D.XC1 - D.XC0)}', D.XC0, D.XC1, 60), (mm(8.45 - 1.40), 1.40, 8.45, 130)],
         '02_立面図A_カウンター厨房.png')
    elev('立面図B　カウンター返し・石の柱（通路から西を見る）', 'x', 8.6, -1, 3.0, (2.55, 7.10),
         [('note', '・返し側の軒 出750（垂れ壁から東へ）'), ('note', '・返しの角に石の柱 400角（横目地）'),
          ('note', '・奥に厨房の冷蔵庫（ステンレス）'), ('note', '・左端：段上げの角の 100角の柱'),
          ('note', '・返しの奥の縦格子は立面図Aを参照'), ('note', '・品番はすべて未確定'),
          ('dimy', 6.95, 0, CT), ('dimy', 6.95, 0, TB)],
         [(mm(7.10 - 2.55), 2.55, 7.10, 80)], '03_立面図B_返し石の柱.png')
    elev('立面図C　掘りごたつ席・半個室（通路から東を見る）', 'x', 9.3, 1, 3.3, (2.55, D.ZF),
         [('note', '・低い2段（150・370）＋靴置き'), ('note', '・座敷の縁：腰 FL+1,000 から下は縦格子、上は壁'),
          ('note', '・出入口 W750×2（H2,200）'), ('note', '・席の間 外せるついたて（座敷から1,200）'),
          ('note', '・格子・和紙は品番未確定')],
         [(mm(D.ZF - 2.55), 2.55, D.ZF, 80)], '04_立面図C_掘りごたつ半個室.png')


if __name__ == '__main__':
    main()
