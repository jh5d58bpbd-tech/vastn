"""案件D（和食店）工事用・職人説明用 図面セット（現在のデザイン＝3Dウォークと同じ形）.

出力: drawings/dshop/kouji/ に A3 横・約220dpi の PNG（1面1枚）と、まとめ PDF
寸法は render/dshop.py / dshop_color.py の値（計画値）。品番はすべて未確定。
現場で確認が要るもの（設備・電気容量・下地・不燃区分など）は「要確認」と書く。
"""
import os

from PIL import Image, ImageDraw

import dshop_zumen as Z
from dshop_zumen import D, F, W, H, DPI, INK, RED, GRY, mm, label, dim_h, dim_v, plan_base, col, T

OUT = os.path.join(Z.HERE, 'dshop', 'kouji')
os.makedirs(OUT, exist_ok=True)
DATE = '2026-12-26'
BLUE = (50, 100, 165); WOOD = (150, 105, 60); LEDC = (225, 135, 0); HAT = (120, 116, 110)

# ---------------------------------------------------------------- 寸法（dshop.py / dshop_color.py と同じ）
CH, GY, TB, RS, CT, RH = D.CH, 2.42, 2.00, 0.15, 0.90, 0.40
XC0, XC1, XT, XH, XR, ZP, ZF = D.XC0, D.XC1, D.XT, D.XH, D.XR, D.ZP, D.ZF
XHS = D.XHS; XS0 = D.XS0; ST1 = D.ST1; SR, S2 = D.SR, D.S2
ZA1, ZA2, ZH1 = D.ZA1, D.ZA2, D.ZH1
NK = 0.75; EZ, EX = 5.13 + NK, 7.03 + NK
PX1, PX2, PZ1, PZ2 = 6.58, 6.98, 4.68, 5.08
LZ = ZP + 0.06
SHEETS = []


def frame(d, no, name, scale, note=''):
    d.rectangle((30, 30, W - 30, H - 20), outline=INK, width=2)
    x0, y0 = 80, H - 150
    d.rectangle((x0, y0, W - 80, H - 30), outline=INK, width=3)
    d.rectangle((x0, y0, x0 + 190, H - 30), outline=INK, width=3)
    d.text((x0 + 30, y0 + 30), no, font=F(56), fill=INK)
    d.text((x0 + 220, y0 + 16), f'案件D（和食店）1F　{name}', font=F(46), fill=INK)
    d.text((x0 + 220, y0 + 72), f'縮尺 {scale}（A3）　{DATE}　作成：依頼者X　' + note, font=F(28), fill=INK)
    d.text((W - 1250, y0 + 24), '※ 寸法は計画値。品番は未確定。現場実測・各職で確認のうえ施工', font=F(28), fill=RED)


def new():
    im = Image.new('RGB', (W, H), 'white')
    return im, ImageDraw.Draw(im)


def save(im, no, fname):
    path = os.path.join(OUT, f'{no}_{fname}.png'); im.save(path); SHEETS.append(path)


def notes(d, x, y, lines, s=27, gap=44, head=None):
    if head:
        d.text((x, y), head, font=F(32), fill=INK); y += 56
    for t in lines:
        c = RED if t.startswith('！') else INK
        d.text((x, y), t.lstrip('！'), font=F(s), fill=c); y += gap
    return y


def hatch(d, box_, step=14, c=HAT, w=1):
    """45°の斜線ハッチ（切断面）."""
    x1, y1, x2, y2 = box_
    x1, x2 = sorted((x1, x2)); y1, y2 = sorted((y1, y2))
    hgt = y2 - y1
    k = x1 - hgt
    while k < x2:
        sx, sy, ex, ey = k, y2, k + hgt, y1          # 左下→右上
        if sx < x1: sy -= (x1 - sx); sx = x1
        if ex > x2: ey += (ex - x2); ex = x2
        if ex > sx: d.line((sx, sy, ex, ey), fill=c, width=w)
        k += step
    d.rectangle((x1, y1, x2, y2), outline=INK, width=2)


def leader(d, a, b, t, s=25, c=RED):
    d.line((*a, *b), fill=c, width=2); d.ellipse((a[0] - 6, a[1] - 6, a[0] + 6, a[1] + 6), fill=c)
    tw = d.textlength(t, font=F(s))
    tx = b[0] + 8 if b[0] >= a[0] else b[0] - tw - 8
    d.text((tx, b[1] - s / 2 - 2), t, font=F(s), fill=c, stroke_width=4, stroke_fill='white')


def dashed(d, a, b, c=INK, w=2, dash=16):
    import math
    L = math.dist(a, b); n = max(1, int(L // dash))
    for i in range(0, n, 2):
        t0, t1 = i / n, min(1, (i + 1) / n)
        d.line((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), fill=c, width=w)


S50 = 1000 / 50 / 25.4 * DPI
S20 = 1000 / 20 / 25.4 * DPI
OX, OZ = 420, 330
def P(x, z): return (OX + x * S50, OZ + z * S50)


# ================================================================== K-00 表紙・図面リスト
def k00():
    im, d = new()
    d.text((160, 160), '案件D（和食店）1F　内装工事　職人説明用 図面セット', font=F(72), fill=INK)
    d.text((160, 270), f'{DATE}　作成：依頼者X　（3Dウォークの現在のデザインと同じ形から作図）', font=F(34), fill=INK)
    lst = [('K-00', '表紙・図面リスト・共通の約束'), ('K-01', '平面詳細図（寸法）1/50'), ('K-02', '床仕上げ・段差図 1/50'),
           ('K-03', '天井伏図・照明配置図 1/50'), ('K-04', 'カウンター 断面詳細図 1/20'), ('K-05', '掘りごたつ席・階段・目隠し 断面詳細図 1/20'),
           ('K-06', '格子・柱・石の柱・ついたて 詳細図 1/20'), ('K-07', '立面図A カウンター・厨房 1/30'), ('K-08', '立面図B カウンター返し・石の柱 1/30'),
           ('K-09', '立面図C 掘りごたつ席・半個室 1/30'), ('K-10', '仕上げ表（品番未確定）'), ('K-11', '職種別の説明・工事の順序・確認事項')]
    y = 420
    d.text((160, y), '図面リスト', font=F(40), fill=INK); y += 80
    for no, t in lst:
        d.text((200, y), no, font=F(34), fill=INK); d.text((400, y), t, font=F(34), fill=INK); y += 62
    notes(d, 1900, 420, [
        '・寸法の単位は mm。FL＝通路（入口）の床仕上げ面を ±0 とする',
        '・寸法は計画値（3Dの形と同じ）。墨出し前に現場実測で確認',
        '・図面（元の平面図 1/50）と違う所は、この図面セットを優先し、',
        '  食い違いがあれば作業前に依頼者Xへ連絡',
        '・品番はすべて未確定（仕上げ表に「品番未確定」と記載）',
        '・照明器具の台数・位置は意匠上の計画。電気容量・回路は電気業者で確認',
        '・厨房の設備（給排水・ガス・排気）は既存・設備図を正とする（この図面は意匠のみ）',
        '・天井・壁の不燃区分（厨房まわり）は所轄の確認を取ってから材料を決める',
        '',
        '高さの基準（FL から）',
        '  客席天井 2,420 ／ 厨房天井 2,400 ／ 垂れ壁・軒の下端 2,000',
        '  カウンター天板 900（客側は段上げ +150 の上から 750）',
        '  座敷の床 400（1段目 150・2段目 370・敷居 30）',
        '  目隠しの格子の上端（腰）1,000 ／ 出入口の上端 2,200',
    ], head='共通の約束')
    frame(d, 'K-00', '表紙・図面リスト', '—')
    save(im, 'K-00', '表紙')


# ================================================================== K-01 平面詳細図
def k01():
    im, d = new()
    plan_base(d, P, S50, fade=0.55, skip=('chairs', 'stools', 'deco'))
    # X 方向の寸法（上側・2段）
    xs = [0, D.X1, XC0, XC1, XT, XH, XS0, ST1, XHS, XR]
    y1 = P(0, -0.45)[1]; y2 = P(0, -0.85)[1]
    for a, b in zip(xs[:-1], xs[1:]):
        if b - a < 0.2:
            dim_h(d, P(a, 0)[0], P(b, 0)[0], y1, mm(b - a), s=19)
        else:
            dim_h(d, P(a, 0)[0], P(b, 0)[0], y1, mm(b - a), s=22)
    dim_h(d, P(0, 0)[0], P(XR, 0)[0], y2, mm(XR))
    # Z 方向（左側）
    zs = [0, D.ZK, ZP, 3.56, 5.08, 5.68, 6.47, D.ZS if hasattr(D, 'ZS') else 8.185, ZF]
    xl1 = P(-0.45, 0)[0]; xl2 = P(-0.95, 0)[0]
    for a, b in zip(zs[:-1], zs[1:]):
        dim_v(d, xl1, P(0, a)[1], P(0, b)[1], mm(b - a), s=22)
    dim_v(d, xl2, P(0, 0)[1], P(0, ZF)[1], mm(ZF))
    # 右側：座敷
    zr = [ZP, ZA1, ZA2, ZH1, ZF]
    xr = P(XR + 0.45, 0)[0]
    for a, b in zip(zr[:-1], zr[1:]):
        dim_v(d, xr, P(0, a)[1], P(0, b)[1], mm(b - a), s=22, side=1)
    # カウンターまわりの詳細寸法（赤）
    dim_h(d, P(XC0, 0)[0], P(XC1, 0)[0], P(0, 6.95)[1], f'カウンター {mm(XC1 - XC0)}', s=24)
    dim_v(d, P(2.2, 0)[0], P(0, 5.08)[1], P(0, 5.68)[1], '600', s=20)
    dim_v(d, P(2.2, 0)[0], P(0, 5.68)[1], P(0, 6.47)[1], '段上げ 790', s=20)
    dim_h(d, P(6.98, 0)[0], P(XC1, 0)[0], P(0, 3.30)[1], '600', s=20)
    dim_h(d, P(XC1, 0)[0], P(XT, 0)[0], P(0, 3.30)[1], '790', s=20)
    dim_h(d, P(PX1, 0)[0], P(PX2, 0)[0], P(0, 4.45)[1], '400', s=20)
    dim_h(d, P(7.03, 0)[0], P(EX, 0)[0], P(0, 2.95)[1], '軒 750', s=20)
    dim_h(d, P(7.60, 0)[0], P(8.27, 0)[0], P(0, 2.45)[1], '格子 670', s=20)
    dim_h(d, P(XT, 0)[0], P(XH, 0)[0], P(0, 8.0)[1], f'通路 {mm(XH - XT)}', s=22)
    # 引出し
    for a, b, t in [((6.78, 4.88), (6.0, 4.15), '石の柱 400×400 FL〜2,000'),
                    ((8.32, 6.42), (8.0, 7.45), '柱 100×100（段上げ床〜天井）'),
                    ((7.95, 2.72), (6.2, 2.30), '腰壁 H900＋縦格子＋柱 100×100'),
                    ((4.7, 5.23), (3.6, 4.75), 'ネタケース W3,200×D260（仮）'),
                    ((3.0, 5.85), (3.0, 7.55), '軒先（鼻隠し）FL+2,000'),
                    ((XHS + 0.02, 3.4), (10.9, 3.05), '目隠し 厚50（腰下格子）'),
                    ((XHS + 0.02, 4.2), (10.9, 4.40), '出入口 W750'),
                    ((11.4, 4.73), (11.0, 4.98), 'ついたて（外せる）')]:
        leader(d, P(*a), P(*b), t)
    for x, z, t in [(4.6, 1.6, '厨房'), (9.8, 1.6, '個室'), (5.0, 6.2, 'カウンター席'), (8.95, 5.3, '通路'),
                    (11.4, 3.7, '掘りごたつ席2'), (11.4, 5.75, '掘りごたつ席1'), (11.1, 7.9, '半個室'), (0.75, 5.5, 'WC')]:
        label(d, P(x, z), t, 28)
    notes(d, W - 820, 230, ['・FL+1,200 で切断', '・濃い所＝壁（切断面）', '・茶の破線＝上部の軒',
                             '・家具は位置の目安', '・寸法は計画値、墨出し前に実測', '！・柱・石の柱の下地補強',
                             '！  （天井・床への固定）は大工と打合せ'], head='凡例・注記')
    frame(d, 'K-01', '平面詳細図（寸法）', '1/50')
    save(im, 'K-01', '平面詳細図')


# ================================================================== K-02 床仕上げ・段差図
def k02():
    im, d = new()
    plan_base(d, P, S50, fade=0.8, skip=('chairs', 'stools', 'deco', 'kosh', 'hanko', 'kosh_design', 'hori', 'kitchen', 'kitchen_deco', 'counter', 'reg'), eave=False)
    zones = [  # (x1,z1,x2,z2, 色, 名前, レベル)
        (D.X1, D.ZK, 7.03 - 0.06, 5.08, (150, 150, 150), '厨房 防滑床', '±0（要確認）'),
        (XC0, 5.68, XT, 6.47, col(T.NAMES['vinyl_lt']), '段上げ タイル', '+150'),
        (6.98 + 0.6, ZP + 0.06, XT, 5.68, col(T.NAMES['vinyl_lt']), '', '+150'),
        (XC0, 5.08, XC1, 5.68, col(T.NAMES['ctr_front']), 'カウンター', ''),
        (6.98, ZP + 0.06, XC1, 5.08, col(T.NAMES['ctr_front']), '', ''),
        (XHS, ZP + 0.06, XR, ZA1, col(T.NAMES['wood_fl']), '座敷 木目フローリング', '+400'),
        (XHS, ZA2, XR, ZH1 - 0.05, col(T.NAMES['wood_fl']), '座敷 木目フローリング', '+400'),
        (XS0, ZP + 0.06, ST1, ZA1, (205, 170, 130), '', ''),
        (ST1, ZP + 0.06, XHS, ZA1, (190, 150, 110), '', ''),
        (XS0, ZA2, ST1, ZH1 - 0.05, (205, 170, 130), '', ''),
        (ST1, ZA2, XHS, ZH1 - 0.05, (190, 150, 110), '', ''),
        (XH + 0.06, ZH1 + 0.05, XR, ZF, col(T.NAMES['wood_fl']), '半個室 木目フローリング', '±0'),
        (D.X2 + 0.06, 0, XR, ZP - 0.06, col(T.NAMES['carpet']), '個室 タイルカーペット', '±0'),
    ]
    for x1, z1, x2, z2, c, n, lv in zones:
        d.rectangle((*P(x1, z1), *P(x2, z2)), fill=c, outline=INK, width=2)
        cx, cz = (x1 + x2) / 2, (z1 + z2) / 2
        if n: label(d, P(cx, cz - 0.15), n, 24)
        if lv: label(d, P(cx, cz + 0.15 if n else cz), f'FL{lv}', 24, BLUE)
    # 通路
    label(d, P(8.95, 7.6), '通路・入口 フロアタイル 600角 濃グレー', 24); label(d, P(8.95, 7.95), 'FL±0', 24, BLUE)
    leader(d, P(9.71, 3.2), P(8.75, 2.95), '靴置き D350 FL±0', s=22)
    leader(d, P((XS0 + ST1) / 2, 3.6), P(8.75, 3.35), '1段目 FL+150', s=22)
    leader(d, P((ST1 + XHS) / 2, 4.0), P(8.75, 3.75), '2段目 FL+370', s=22)
    label(d, P(4.0, 7.6), 'フロアタイル（通路と同じ）FL±0', 24)
    # 段鼻＋足元の灯り
    for a, b in (((XC0, 6.47), (XT, 6.47)), ((XT, ZP + 0.06), (XT, 6.47))):
        d.line((*P(*a), *P(*b)), fill=WOOD, width=8); dashed(d, P(a[0], a[1] + 0.06), P(b[0] + 0.06 * (a[0] == b[0]), b[1] + 0.06 * (a[1] == b[1])), LEDC, 4, 12)
    for (z1, z2) in D.STAIRS:
        for x in (XS0, ST1):
            d.line((*P(x, z1), *P(x, z2)), fill=WOOD, width=6); dashed(d, P(x - 0.05, z1), P(x - 0.05, z2), LEDC, 4, 12)
    leader(d, P(5.0, 6.47), P(5.6, 7.15), '段鼻：木（框）＋下に足元の間接照明')
    leader(d, P(XS0, 5.9), P(10.6, 7.25), '階段の段鼻：木（框）＋下に足元の間接照明')
    # 断面の小さな説明（段差）
    bx, by, s = W - 900, 1300, 300
    d.text((bx, by - 380), '段差のしくみ（模式）', font=F(30), fill=INK)
    pts = [(0, 0), (0.35, 0), (0.35, SR), (0.60, SR), (0.60, S2), (0.85, S2), (0.85, RH), (1.6, RH), (1.6, -0.12), (0, -0.12)]
    d.polygon([(bx + u * s * 1.6 / 1.6, by - v * s) for u, v in pts], fill=(225, 215, 200), outline=INK)
    for (u, v, t) in ((0.17, 0.0, '靴置き ±0'), (0.47, SR, '150'), (0.72, S2, '370'), (1.2, RH, '座敷 400')):
        d.text((bx + u * s - 40, by - v * s - 40), t, font=F(22), fill=BLUE)
    d.text((bx, by + 60), '通路 → 靴置き D350 → 1段目 D250 → 2段目 D250 → 座敷', font=F(22), fill=INK)
    bx2, by2 = W - 900, 1800
    d.text((bx2, by2 - 260), 'カウンター前の段上げ（模式）', font=F(30), fill=INK)
    d.polygon([(bx2, by2), (bx2 + 200, by2), (bx2 + 200, by2 - RS * s), (bx2 + 560, by2 - RS * s), (bx2 + 560, by2 + 30), (bx2, by2 + 30)], fill=(210, 205, 195), outline=INK)
    d.rectangle((bx2 + 560, by2 - CT * s, bx2 + 740, by2 + 30), fill=col(T.NAMES['ctr_front']), outline=INK)
    d.text((bx2 + 20, by2 - 40), '通路 ±0', font=F(22), fill=BLUE); d.text((bx2 + 230, by2 - RS * s - 40), '段上げ +150', font=F(22), fill=BLUE)
    d.text((bx2 + 570, by2 - CT * s - 36), 'カウンター', font=F(22), fill=INK)
    frame(d, 'K-02', '床仕上げ・段差図', '1/50', '青字＝仕上げ面の高さ（FL から）')
    save(im, 'K-02', '床仕上げ段差図')


# ================================================================== K-03 天井伏図・照明配置図
def k03():
    im, d = new()
    plan_base(d, P, S50, fade=0.85, skip=('chairs', 'stools', 'deco', 'kosh', 'hanko', 'kosh_design', 'hori', 'kitchen', 'kitchen_deco', 'reg', 'screen'), eave=False)
    zones = [(2.53, 5.13, XT, ZF, col(T.NAMES['ceil_flat']), ''),
             (XH, ZP + 0.06, XR, ZF, col(T.NAMES['ceil_flat']), ''),
             (7.03, ZP + 0.06, XT, 5.13, col(T.NAMES['ceil_flat']), ''),
             (D.X1, D.ZK, 6.93, 5.03, col(T.NAMES['ceil_wd']), '厨房 木の平天井 CH2,400（不燃 要確認）'),
             (D.X2 + 0.06, 0, XR, ZP - 0.06, (120, 112, 104), '個室 下がり天井 H2,400＋中央 折上げ')]
    for x1, z1, x2, z2, c, n in zones:
        d.rectangle((*P(x1, z1), *P(x2, z2)), fill=tuple(int(v * 0.5 + 127) for v in c), outline=INK, width=2)
        if n: label(d, P((x1 + x2) / 2, (z1 + z2) / 2 - 0.25 if 'CH2,420' in n else (z1 + z2) / 2), n, 24)
    # 軒（上から見た下面）
    d.rectangle((*P(2.605, 5.13), *P(EX + 0.04, EZ + 0.04)), fill=(225, 200, 165), outline=WOOD, width=4)
    d.rectangle((*P(7.03, ZP + 0.06), *P(EX + 0.04, 5.13)), fill=(225, 200, 165), outline=WOOD, width=4)
    label(d, P(4.6, 8.3), '平天井 墨色 CH2,420', 24); label(d, P(11.0, 6.75), '平天井 墨色 CH2,420', 24)
    leader(d, P(3.0, 5.80), P(3.2, 6.45), '軒裏 木目 下端 FL+2,000（垂れ壁も同じ高さ）', s=22)
    # 通路のルーバー
    x = XT + 0.09
    while x < XH - 0.05:
        d.line((*P(x, ZP + 0.06), *P(x, ZF)), fill=WOOD, width=5); x += 0.15
    leader(d, P(8.80, 9.0), P(9.6, 9.65), '木ルーバー 45×130 @150（上部 黒塗装）・通路のみ', s=22)
    # 照明（dshop_color.py の配置）
    def DL(x, z, c=INK):
        a, b = P(x - 0.06, z - 0.06), P(x + 0.06, z + 0.06)
        d.ellipse((*a, *b), fill='white', outline=c, width=4)
        d.line((a[0], a[1], b[0], b[1]), fill=c, width=2); d.line((a[0], b[1], b[0], a[1]), fill=c, width=2)
    def SP(x, z, ax, az):
        a, b = P(x - 0.05, z - 0.05), P(x + 0.05, z + 0.05)
        d.ellipse((*a, *b), fill=INK)
        d.line((*P(x, z), *P(x + (ax - x) * 0.8 + 0.001, z + (az - z) * 0.8 + 0.12)), fill=INK, width=4)
    eave = [(XC0 + 0.35 + k * 0.62, 5.45) for k in range(8)] + [(7.38, z) for z in (3.0, 3.6, 4.2, 4.8)]
    for p in eave: DL(*p, c=(170, 90, 0))
    kit = [(3.4, 3.6), (4.6, 3.6), (5.8, 3.6), (3.4, 4.6), (5.8, 4.6), (3.0, 1.7), (5.2, 1.7)]
    for p in kit: DL(*p)
    spots = [(9.0, z, 9.0, z + 0.3) for z in (3.3, 5.0, 6.8, 8.4)] + [(8.7, 8.7, 8.7, 8.9), (D.XK, 3.82, D.XK, 3.82), (D.XK, 5.74, D.XK, 5.74),
                                                                     (11.43, 7.96, 11.43, 7.96), (3.2, 6.9, 3.2, 7.3), (5.6, 6.9, 5.6, 7.3)]
    for p in spots: SP(*p)
    # 間接照明
    led = [((XC0, 5.71), (XC1, 5.71), 'カウンター天板下（客側）'), ((XC1 + 0.01, 3.56), (XC1 + 0.01, 5.08), ''),
           ((XC0, 6.48), (XT, 6.48), '段上げ 段鼻下'), ((XT + 0.01, ZP + 0.1), (XT + 0.01, 6.47), ''),
           ((7.62, LZ + 0.01), (8.25, LZ + 0.01), '格子の裏'), ((2.9, 3.45), (5.0, 3.45), 'フード下'),
           ((7.80, 0.47), (11.40, 0.47), '個室 折上げ'), ((7.80, 2.07), (11.40, 2.07), '')]
    for (z1, z2) in D.STAIRS:
        led += [((XS0, z1 + 0.03), (XS0, z2 - 0.03), ''), ((ST1 - 0.04, z1 + 0.03), (ST1 - 0.04, z2 - 0.03), '')]
    for a, b, t in led:
        dashed(d, P(*a), P(*b), LEDC, 6, 14)
    leader(d, P(5.0, 5.71), P(5.6, 6.55), 'LED 天板下（客側）')
    leader(d, P(9.0, 5.0), P(8.0, 7.35), '通路スポット（床・壁を照らす）')
    leader(d, P(3.6, 5.45), P(3.2, 4.25), '軒裏ダウンライト（天板を照らす）')
    # 凡例・台数
    lx, ly = W - 820, 230
    d.text((lx, ly), '凡例・台数（計画）', font=F(32), fill=INK); ly += 60
    rows = [('軒裏ダウンライト（電球色 2,700K相当）', len(eave), (170, 90, 0), 'dl'),
            ('厨房ダウンライト（作業灯）', len(kit), INK, 'dl'),
            ('スポット（黒・天井付け）', len(spots), INK, 'sp'),
            ('間接照明 LED テープ（電球色・控えめ）', None, LEDC, 'led'),
            ('木ルーバー（通路のみ）', None, WOOD, 'lv')]
    for t, n, c, k in rows:
        if k == 'dl':
            d.ellipse((lx, ly, lx + 34, ly + 34), outline=c, width=4); d.line((lx, ly, lx + 34, ly + 34), fill=c, width=2); d.line((lx, ly + 34, lx + 34, ly), fill=c, width=2)
        elif k == 'sp':
            d.ellipse((lx + 4, ly + 4, lx + 30, ly + 30), fill=INK)
        elif k == 'led':
            dashed(d, (lx, ly + 17), (lx + 60, ly + 17), c, 6, 12)
        else:
            for i in range(4): d.line((lx + i * 15, ly, lx + i * 15, ly + 34), fill=c, width=4)
        d.text((lx + 80, ly), t + (f'　{n} 台' if n else ''), font=F(24), fill=INK); ly += 56
    notes(d, lx, ly + 20, ['・個室のガラス球ペンダント 2群、', '  飾り棚・テーブル下の間接は別途',
                           '・トイレ・倉庫の照明は元図どおり', '！・器具の品番・ワット数は未確定', '！・回路・スイッチ分けは電気業者と',
                           '！  打合せ（調光：客席・軒・間接）'])
    frame(d, 'K-03', '天井伏図・照明配置図', '1/50', '天井を下から見上げた図（平面と同じ向き）')
    save(im, 'K-03', '天井伏図照明配置図')


# ================================================================== 断面用の座標
class Sec:
    def __init__(self, d, ox, oy, s, u0, flip=False):
        self.d, self.ox, self.oy, self.s, self.u0, self.flip = d, ox, oy, s, u0, flip
    def X(self, u): return self.ox + ((self.u0 - u) if self.flip else (u - self.u0)) * self.s
    def Y(self, y): return self.oy - y * self.s
    def R(self, u1, y1, u2, y2, fill=None, outline=INK, w=2, cut=False):
        xa, xb = sorted((self.X(u1), self.X(u2))); ya, yb = sorted((self.Y(y1), self.Y(y2)))
        if cut:
            if fill: self.d.rectangle((xa, ya, xb, yb), fill=fill)
            hatch(self.d, (xa, ya, xb, yb))
            self.d.rectangle((xa, ya, xb, yb), outline=INK, width=3)
        else:
            self.d.rectangle((xa, ya, xb, yb), fill=fill, outline=outline, width=w)
    def L(self, u1, y1, u2, y2, c=INK, w=2): self.d.line((self.X(u1), self.Y(y1), self.X(u2), self.Y(y2)), fill=c, width=w)
    def P(self, u, y): return (self.X(u), self.Y(y))
    def dimv(self, u, y1, y2, t=None, side=1): dim_v(self.d, self.X(u), self.Y(y1), self.Y(y2), t or mm(y2 - y1), s=22, side=side)
    def dimh(self, u1, u2, y, t=None): dim_h(self.d, *sorted((self.X(u1), self.X(u2))), self.Y(y), t or mm(abs(u2 - u1)), s=22)


# ================================================================== K-04 カウンター断面詳細
def k04():
    im, d = new()
    # 長手カウンターを x=5.0 で切り、東から西を見る（左＝北＝厨房、右＝南＝客席）
    S = Sec(d, 260, 1900, S20, 2.70)
    cfr, ctop, wd = col(T.NAMES['ctr_front']), col(T.NAMES['ctr_top']), col(T.NAMES['ceil_wd'])
    # 床
    S.R(2.70, -0.08, 7.0, 0.0, fill=(235, 232, 226), cut=True)
    S.R(5.68, 0, 6.47, RS, fill=col(T.NAMES['vinyl_lt']), cut=True)           # 段上げ
    S.R(6.445, RS - 0.02, 6.475, RS + 0.002, fill=col(T.NAMES['frame_wd']))
    dashed(d, S.P(6.475, RS - 0.03), S.P(6.50, RS - 0.03), LEDC, 5, 6)
    # 厨房側：背面ステンレス壁・冷蔵庫・作業台（見え）
    S.R(2.735, 0, 2.745, 2.40, fill=col(T.NAMES['steel_pnl']))
    S.R(2.75, 0, 3.40, 1.95, fill=col(T.NAMES['steel_pnl']), outline=GRY)
    S.R(4.48, 0, 5.08, 0.85, fill=(205, 205, 205), outline=GRY)
    # カウンター本体（切断）
    S.R(5.08, 0, 5.68, CT - 0.06, fill=cfr, cut=True)
    S.R(5.06, CT - 0.06, 5.70, CT, fill=ctop, cut=True)
    dashed(d, S.P(5.70, CT - 0.05), S.P(5.72, CT - 0.05), LEDC, 6, 4)
    # ネタケース
    S.R(5.10, CT, 5.36, CT + 0.07, fill=col(T.NAMES['steel_pnl']))
    S.R(5.10, CT + 0.07, 5.36, CT + 0.26, fill=(225, 235, 238))
    # 垂れ壁・軒（切断）
    S.R(5.03, TB, 5.13, CH, fill=col(T.NAMES['tare_face']), cut=True)
    S.R(5.13, TB - 0.012, EZ, TB + 0.05, fill=wd, cut=True)
    S.R(EZ, TB - 0.05, EZ + 0.04, TB + 0.08, fill=ctop, cut=True)
    S.R(5.13, GY, 7.0, CH, fill=col(T.NAMES['ceil_flat']), cut=True)
    S.R(2.70, 2.40, 5.03, 2.42, fill=wd, cut=True)
    S.L(2.70, CH, 7.0, CH, w=3)
    # 軒裏ダウンライト
    S.R(5.42, TB - 0.014, 5.48, TB, fill=(250, 220, 150))
    for k in (-1, 1): dashed(d, S.P(5.45, TB - 0.02), S.P(5.45 + k * 0.35, CT + 0.02), (220, 170, 60), 2, 10)
    # 椅子（目安）
    S.R(5.95, RS + 0.45, 6.40, RS + 0.50, fill=(90, 90, 90)); S.R(6.35, RS + 0.50, 6.40, RS + 0.98, fill=(90, 90, 90))
    S.R(5.97, RS, 6.00, RS + 0.45, fill=(120, 100, 80)); S.R(6.35, RS, 6.38, RS + 0.45, fill=(120, 100, 80))
    # 寸法
    S.dimv(7.0, 0, RS, '150'); S.dimv(7.0, RS, CT, '750'); S.dimv(7.25, 0, TB, '2,000'); S.dimv(7.5, 0, GY, '2,420')
    S.dimv(7.75, 0, CH, f'{mm(CH)}（天井内の上限・要確認）')
    S.dimv(4.30, 0, CT, '900', side=-1); S.dimv(4.05, 0, 2.40, '2,400', side=-1)
    S.dimh(5.08, 5.68, -0.25, '600'); S.dimh(5.68, 6.47, -0.25, '790'); S.dimh(5.13, EZ, TB + 0.45, '軒の出 750')
    S.dimh(5.03, 5.13, TB + 0.70, '100')
    # 注記
    for a, b, t in [(S.P(5.38, CT - 0.03), (S.X(4.0), S.Y(1.12)), '天板：木 厚60（無垢 or 集成・品番未確定）両側 出20'),
                    (S.P(5.38, 0.45), (S.X(5.38) - 40, S.Y(0.30)), '腰：下地合板＋ベージュの左官調仕上げ'),
                    (S.P(5.71, CT - 0.05), (S.X(6.2) , S.Y(1.15)), 'LED テープ（天板の客側の下・電球色）'),
                    (S.P(5.23, CT + 0.2), (S.X(4.6), S.Y(1.62)), 'ネタケース（ステンレス台＋ガラス）仮'),
                    (S.P(5.08, 2.3), (S.X(4.0), S.Y(2.25)), '垂れ壁 厚100：LGS or 木下地＋左官調'),
                    (S.P(5.6, TB + 0.02), (S.X(6.4), S.Y(2.32)), '軒：木下地＋軒裏 木目（突板 等）'),
                    (S.P(EZ + 0.02, TB + 0.03), (S.X(6.6), S.Y(1.70)), '鼻隠し 40×130（天板と同じ木）'),
                    (S.P(5.45, TB - 0.01), (S.X(6.2), S.Y(1.85)), '軒裏ダウンライト φ75程度（12台）'),
                    (S.P(6.0, RS / 2), (S.X(6.5) , S.Y(-0.45)), '段上げ：束立て or 置床＋タイル、段鼻 木框＋足元LED')]:
        leader(d, a, b, t, s=24)
    label(d, S.P(3.4, 2.15), '厨房', 30); label(d, S.P(6.2, 2.20), '客席', 30)
    notes(d, W - 900, 230, ['・長手カウンターを南北に切った断面', '  （東から西を見る。左＝厨房、右＝客席）',
                             '・客側の天板高さ：段上げ床から 750', '・厨房側の天板高さ：厨房床から 900',
                             '・軒は垂れ壁から吊る：垂れ壁の下地を', '  上の躯体まで通して軒の荷重を受ける',
                             '！・軒の吊り・下地補強は大工で検討', '！・軒裏DL の配線は軒の中を通す（先行配線）',
                             '！・天板の材・厚み・仕上げ（オイル等）未確定', '・返し（L字の短い方）も同じ断面'], head='説明')
    frame(d, 'K-04', 'カウンター 断面詳細図', '1/20', '断面位置：K-01 のカウンター長手の中央')
    save(im, 'K-04', 'カウンター断面詳細図')


# ================================================================== K-05 掘りごたつ席 断面詳細
def k05():
    im, d = new()
    # z=4.0（席2）で切り、南から北を見る（左＝西＝通路、右＝東）
    S = Sec(d, 260, 1900, S20, 8.40)
    wf = col(T.NAMES['wood_fl'])
    S.R(8.40, -0.08, XR + 0.15, 0, fill=(235, 232, 226), cut=True)
    S.R(XR, 0, XR + 0.15, CH, fill=(200, 196, 190), cut=True)
    # 1段・2段・座敷
    S.R(XS0 + 0.03, 0, ST1, SR, fill=wf, cut=True)
    S.R(ST1, 0, XHS, S2, fill=wf, cut=True)
    S.R(XHS, 0, XR, RH, fill=wf, cut=True)
    for (x, y) in ((XS0, SR), (ST1, S2)):
        S.R(x - 0.01, y - 0.03, x + 0.03, y, fill=col(T.NAMES['frame_wd']))
        dashed(d, S.P(x + 0.0, 0.02 if x == XS0 else S2 - 0.05), S.P(x + 0.04, 0.02 if x == XS0 else S2 - 0.05), LEDC, 6, 5)
    # 掘りごたつの穴・座卓
    S.R(D.XK - 0.39, 0, D.XK + 0.39, RH, fill='white', cut=False)
    S.R(D.XK - 0.55, RH + 0.32, D.XK + 0.55, RH + 0.36, fill=col(T.NAMES['ctr_top']))
    S.R(D.XK - 0.02, 0.02, D.XK + 0.02, RH + 0.32, fill=(60, 60, 60))
    # 目隠し（切断）：腰まで格子、上は壁、出入口上の小壁
    S.R(XHS, RH, XHS + 0.05, 1.0, fill=None, cut=False)
    for k in range(4): S.L(XHS + 0.01 + k * 0.012, RH, XHS + 0.01 + k * 0.012, 0.97, c=WOOD, w=2)
    S.R(XHS, 0.97, XHS + 0.05, 1.0, fill=col(T.NAMES['frame_wd']), cut=True)
    S.R(XHS, 1.0, XHS + 0.05, GY, fill=col(T.NAMES['plaster']), cut=True)
    S.R(XH, GY, XR, CH, fill=col(T.NAMES['ceil_flat']), cut=True)
    S.R(8.40, GY, XH, CH, fill=(230, 225, 215))
    x = 8.49
    while x < XH:
        S.R(x - 0.0225, GY - 0.05, x + 0.0225, GY + 0.08, fill=col(T.NAMES['grid'])); x += 0.15
    S.L(8.40, CH, XR + 0.15, CH, w=3)
    # 寸法
    S.dimh(XH, XS0, -0.25, '350'); S.dimh(XS0, ST1, -0.25, '250'); S.dimh(ST1, XHS, -0.25, '250'); S.dimh(XHS, XR, -0.25, mm(XR - XHS))
    S.dimh(XT if XT > 8.4 else 8.40, XH, -0.25, '通路')
    S.dimv(9.0, 0, SR, '150', side=-1); S.dimv(9.0, SR, S2, '220', side=-1); S.dimv(9.0, S2, RH, '30', side=-1)
    S.dimv(XR + 0.35, 0, RH, '400'); S.dimv(XR + 0.35, RH, 1.0, '600'); S.dimv(XR + 0.35, 0, GY, '2,420')
    S.dimv(XR + 0.65, 0, 2.20, '出入口 2,200')
    S.dimv(D.XK + 0.75, RH, RH + 0.36, '360')
    for a, b, t in [(S.P(XS0 + 0.1, SR - 0.02), (S.X(9.2), S.Y(0.75)), '1段目 H150・踏面250（木框＋足元LED）'),
                    (S.P(ST1 + 0.1, S2 - 0.02), (S.X(9.2), S.Y(0.95)), '2段目 H370・踏面250（木框＋足元LED）'),
                    (S.P(XHS + 0.025, 0.7), (S.X(10.9), S.Y(1.30)), '目隠し：腰（FL+1,000）まで縦格子'),
                    (S.P(XHS + 0.025, 1.6), (S.X(10.9), S.Y(1.75)), '上は壁（厚50・左官調）'),
                    (S.P(D.XK, RH - 0.2), (S.X(11.9), S.Y(-0.40)), '掘りごたつの穴（深さ 400＝FL まで・要確認）'),
                    (S.P(9.7, 0.0), (S.X(9.5), S.Y(-0.62)), '靴置き：通路と同じ黒タイル'),
                    (S.P(9.0, GY - 0.05), (S.X(9.6), S.Y(2.05)), '通路の木ルーバー（断面）')]:
        leader(d, a, b, t, s=24)
    notes(d, W - 900, 230, ['・掘りごたつ席2 を東西に切った断面', '  （南から北を見る。左＝通路）',
                             '・座敷：置床 H400 ＋ 木目フローリング', '・2段目と座敷の差 30 は敷居（木）',
                             '・席1 も同じ断面（左右対称ではない、', '  出入口の位置は K-09 立面図C を参照）',
                             '！・掘りごたつの穴の深さ・暖房の有無', '！  ・電源は要確認', '！・置床の束・下地の仕様は大工と打合せ'], head='説明')
    frame(d, 'K-05', '掘りごたつ席・階段・目隠し 断面詳細図', '1/20', '断面位置：掘りごたつ席2 の中央（南から北を見る）')
    save(im, 'K-05', '掘りごたつ断面詳細図')


# ================================================================== K-06 格子・柱・石の柱・ついたて 詳細
def k06():
    im, d = new()
    ctop, cfr = col(T.NAMES['ctr_top']), col(T.NAMES['ctr_front'])
    # (1) 返しの奥の腰壁＋縦格子＋柱（南から見る立面）
    S = Sec(d, 220, 1850, S20, 7.50)
    S.R(7.60, 0, 8.27, CT, fill=cfr); S.R(7.60, CT, 8.27, CT + 0.03, fill=ctop)
    x = 7.64
    while x < 8.24:
        S.R(x, CT + 0.03, x + 0.03, CT + 0.95, fill=ctop); x += 0.075
    S.R(7.60, CT + 0.95, 8.27, CT + 0.99, fill=ctop)
    S.R(8.27, 0, 8.37, GY, fill=ctop)
    S.L(7.50, 0, 8.55, 0, w=4); S.L(7.50, GY, 8.55, GY, w=2)
    dashed(d, S.P(7.62, CT + 0.06), S.P(8.25, CT + 0.06), LEDC, 5, 12)
    S.dimv(7.52, 0, CT, '900', side=-1); S.dimv(7.52, CT, CT + 0.99, '990', side=-1); S.dimv(8.47, 0, GY, '2,420')
    S.dimh(7.60, 8.27, -0.25, '670'); S.dimh(8.27, 8.37, -0.25, '100'); S.dimh(7.64, 7.715, CT + 1.15, '@75')
    d.text((220, 520), '① 返しの奥の腰壁＋縦格子＋柱（南から見る）', font=F(30), fill=INK)
    notes(d, 220, 2030, ['腰壁：カウンター腰と同じ左官調', '笠木・格子・柱：天板と同じ木', '格子 30×40 @75、裏に LED（壁を照らす）', '柱 100×100 床〜天井'], s=23, gap=36)
    # (2) 石の柱（立面）
    S2_ = Sec(d, 1050, 1850, S20, 6.50)
    S2_.R(6.58, 0, 6.98, TB, fill=col(T.NAMES['stone_lt']))
    y = 0.16
    while y < TB - 0.05:
        S2_.L(6.58, y, 6.98, y, c=col(T.NAMES['joint']), w=3); y += 0.155
    S2_.L(6.45, 0, 7.10, 0, w=4)
    S2_.R(6.45, TB, 7.10, TB + 0.10, fill=col(T.NAMES['tare_face']))
    S2_.dimh(6.58, 6.98, -0.25, '400'); S2_.dimv(7.08, 0, TB, '2,000'); S2_.dimv(7.25, 0.16, 0.315, '目地 @155')
    d.text((1050, 520), '② 石の柱（カウンター返しの角）', font=F(30), fill=INK)
    notes(d, 1050, 2030, ['400×400、FL〜垂れ壁下端 2,000', 'ボーダー積み（横目地 約155ピッチ）', '！石の種類・張り方（本石／石調パネル）未確定', '！重さに応じて下地・アンカー要検討'], s=23, gap=36)
    # (3) 段上げの角の柱
    S3 = Sec(d, 1700, 1850, S20, 8.20)
    S3.R(8.20, 0, 8.55, RS, fill=col(T.NAMES['vinyl_lt']), cut=True)
    S3.R(8.27, RS, 8.37, GY, fill=col(T.NAMES['frame_wd']))
    S3.L(8.10, GY, 8.60, GY, w=2)
    S3.dimh(8.27, 8.37, -0.25, '100'); S3.dimv(8.47, RS, GY, '2,270')
    d.text((1650, 520), '③ 段上げの角の柱', font=F(30), fill=INK)
    notes(d, 1650, 2030, ['100×100（濃い木）', '段上げ床〜天井', '！位置・要否は確認待ち'], s=23, gap=36)
    # (4) ついたて
    S4 = Sec(d, 2250, 1850, S20, 10.40)
    S4.R(10.40, 0, XR, RH, fill=col(T.NAMES['wood_fl']), cut=True)
    x1, x2 = D.XHS + 0.07, (D.XHS + 0.05 + XR) / 2 - 0.005
    for (a, b) in ((x1, x2), (x2 + 0.01, XR - 0.06)):
        S4.R(a, 0.06, b, RH + 1.20, fill=col(T.NAMES['frame_wd']))
        S4.R(a + 0.04, 0.22, b - 0.04, RH + 1.16, fill=col(T.NAMES['washi']))
    S4.dimv(XR + 0.1, RH, RH + 1.20, '1,200（座敷から）'); S4.dimh(x1, XR - 0.06, -0.25, mm(XR - 0.06 - x1))
    d.text((2250, 520), '④ 席の間のついたて（外せる）', font=F(30), fill=INK)
    notes(d, 2250, 2030, ['木枠＋和紙調の面、2枚に分割', '宴会時は外して置床を敷く', '！和紙調の材（樹脂・強化和紙等）未確定'], s=23, gap=36)
    frame(d, 'K-06', '格子・柱・石の柱・ついたて 詳細図', '1/20')
    save(im, 'K-06', '格子柱石の柱ついたて詳細図')


# ================================================================== K-07〜09 立面図（dshop_zumen の図を番号付きで取り込む）
def elevs():
    Z.main()
    for no, src, nm in (('K-07', '02_立面図A_カウンター厨房.png', '立面図A'), ('K-08', '03_立面図B_返し石の柱.png', '立面図B'),
                        ('K-09', '04_立面図C_掘りごたつ半個室.png', '立面図C')):
        im = Image.open(os.path.join(Z.OUT, src)).convert('RGB'); d = ImageDraw.Draw(im)
        d.rectangle((82, H - 148, 268, H - 32), fill='white', outline=INK, width=3)
        d.text((110, H - 120), no, font=F(52), fill=INK)
        save(im, no, nm)


# ================================================================== K-10 仕上げ表
FIN = [
    ('床', '通路・入口・カウンター後ろ', 'フロアタイル 600角', '濃グレー（墨）', '靴置きも同じ'),
    ('床', 'カウンター前 段上げ（+150）', 'タイル', 'グレージュ', '段鼻：木框＋足元LED'),
    ('床', '掘りごたつ席 座敷（+400）・階段', '置床＋木目フローリング', '中間色の木', '框：濃い木'),
    ('床', '半個室', '木目フローリング', '中間色の木', ''),
    ('床', '個室', 'タイルカーペット', 'ダーク', ''),
    ('床', '厨房', '防滑床（長尺シート等）', '濃グレー', '既存・設備と要調整'),
    ('壁', '客席 一般', '左官調仕上げ', '生成り（ベージュ寄り）', ''),
    ('壁', 'カウンター腰・垂れ壁・格子の腰壁', '左官調仕上げ', 'ベージュ', ''),
    ('壁', '厨房 背面', 'ステンレス張り（ヘアライン）', 'ステンレス', '不燃'),
    ('壁', '個室', '左官調仕上げ', 'ダーク', '飾り棚：箔調パネル'),
    ('壁', '掘りごたつ 目隠し', '下：木の縦格子／上：左官調', '木：明るめ／壁：生成り', '笠木・鴨居・枠：濃い木'),
    ('天井', '客席 平天井 CH2,420', '塗装 or 左官調', '墨色（暖かいダークブラウン）', ''),
    ('天井', '通路', '木ルーバー 45×130 @150', '明るい木目', '上部：黒塗装'),
    ('天井', '軒裏（FL+2,000）', '木目（突板・シート等）', '白木〜中間色', '鼻隠し：天板と同じ木'),
    ('天井', '厨房 CH2,400', '木の平天井', '白木', '！不燃区分 要確認'),
    ('天井', '個室', '下がり天井＋中央 折上げ', 'ダーク', '折上げに間接照明'),
    ('造作', 'L字カウンター 天板', '木 厚60', '中間色の木', 'オイル等の仕上げ未定'),
    ('造作', '石の柱 400角', '石 ボーダー積み', '明るいベージュグレー', '本石／石調パネル 未定'),
    ('造作', '返しの奥 格子・柱', '木 格子30×40@75・柱100角', '天板と同じ木', '裏にLED'),
    ('造作', '段上げの角の柱 100角', '木', '濃い木', '確認待ち'),
    ('造作', 'ネタケース', 'ステンレス台＋ガラス', 'ステンレス', '形は仮（手描きからの解釈）'),
    ('造作', 'ついたて', '木枠＋和紙調', '濃い木＋生成り', '外せる'),
    ('厨房', '背面・フード・冷蔵庫・棚', 'ステンレス', 'ステンレス', '機器は機器図で確定'),
    ('建具', '入口 両開き・個室 引戸', '木の格子＋ガラス', '濃い木', ''),
]


def k10():
    im, d = new()
    cols = [(160, '区分'), (330, '場所・部位'), (1080, '仕上げ・材料'), (1820, '色の考え方'), (2420, '品番'), (2740, '備考')]
    y = 200
    d.rectangle((140, y, W - 140, y + 64), fill=(235, 230, 220), outline=INK, width=2)
    for x, t in cols: d.text((x, y + 14), t, font=F(30), fill=INK)
    y += 64
    for i, (k, p, m, c, n) in enumerate(FIN):
        d.rectangle((140, y, W - 140, y + 74), fill='white' if i % 2 == 0 else (248, 246, 242), outline=(180, 176, 170), width=1)
        for x, t in zip([cx for cx, _ in cols], (k, p, m, c, '品番未確定', n)):
            fc = RED if t.startswith('！') or t == '品番未確定' else INK
            d.text((x, y + 20), t.lstrip('！'), font=F(26), fill=fc)
        y += 74
    for x, _ in cols[1:]:
        d.line((x - 20, 200, x - 20, y), fill=(180, 176, 170), width=1)
    d.text((160, y + 30), '・色は「大人っぽく上品な和」：生成りの左官・白木・墨の天井。サンプルで色を決めてから発注する', font=F(26), fill=INK)
    d.text((160, y + 74), '・品番は推測で入れていない。決まり次第この表に追記', font=F(26), fill=INK)
    frame(d, 'K-10', '仕上げ表', '—')
    save(im, 'K-10', '仕上げ表')


# ================================================================== K-11 職種別の説明・順序・確認
def k11():
    im, d = new()
    blocks = [
        ('大工', ['段上げ（+150）の床組み・段鼻の木框', '座敷の置床（+400）・2段の階段・敷居', 'カウンター（L字）の下地・天板の取付け',
                 '垂れ壁と軒の下地（軒は垂れ壁から吊る）', '目隠しの格子・笠木・枠、ついたて', '返しの奥の腰壁＋格子＋柱、段上げの角の柱',
                 '通路の木ルーバー（45×130@150）']),
        ('左官・塗装', ['客席の壁：生成りの左官調', 'カウンター腰・垂れ壁・格子の腰壁：ベージュ', '客席の平天井：墨色', '個室：ダーク',
                     '！色は現場でサンプル塗りして確認']),
        ('電気', ['軒裏ダウンライト 12・厨房DL 7・スポット 10', '間接照明（天板下・段鼻下・階段・格子裏・フード下）',
                 '！軒・段鼻・階段は下地の前に先行配線', '！調光の回路分け（客席・軒・間接）', '！掘りごたつの電源の要否']),
        ('内装（床）', ['通路 600角タイル・段上げ タイル', '座敷・半個室 フローリング、個室 タイルカーペット', '厨房 防滑床']),
        ('石・金物・ガラス', ['石の柱 400角（ボーダー積み）', '厨房のステンレス張り・棚', 'ネタケース（ステンレス＋ガラス）※形は仮']),
        ('設備（厨房）', ['給排水・ガス・排気は既存／設備図を正とする', '！冷蔵庫・コンロ・シンクの位置は機器図で確定']),
    ]
    xs = [140, 1300, 2460]; y0 = [200, 200, 200]
    for i, (h, ls) in enumerate(blocks):
        cx = xs[i % 3]; y = y0[i % 3]
        y = notes(d, cx, y, ['・' + t if not t.startswith('！') else '！・' + t[1:] for t in ls], s=25, gap=40, head=f'■ {h}')
        y0[i % 3] = y + 40
    y = max(y0) + 20
    d.line((140, y, W - 140, y), fill=INK, width=2); y += 30
    d.text((140, y), '■ 工事の順序（目安）', font=F(32), fill=INK); y += 60
    seq = ['① 墨出し（この図面の寸法で、実測と照合）', '② 設備・電気の先行配管配線（軒・段鼻・階段・カウンター内）', '③ 床組み：段上げ・置床・階段',
           '④ 壁・垂れ壁・軒の下地、カウンター・格子・柱の下地', '⑤ 天井（平天井・厨房天井）→ ルーバー', '⑥ 左官・塗装、ステンレス張り、石の柱',
           '⑦ 床仕上げ（タイル・フローリング・カーペット）', '⑧ 天板・格子・枠・建具の取付け', '⑨ 照明器具・間接照明の取付け、点灯・調光の確認', '⑩ ネタケース・ついたて・家具の搬入、手直し']
    for i, t in enumerate(seq):
        d.text((160 + (i // 5) * 1700, y + (i % 5) * 46), t, font=F(26), fill=INK)
    y += 5 * 46 + 30
    d.text((140, y), '■ 確認待ち（決まってから施工）', font=F(32), fill=RED); y += 56
    for t in ['・ネタケースの形・寸法　・段上げの角の 100角の柱の要否　・すべての品番（床・壁・天井・石・照明）',
              '・厨房天井の不燃区分　・石の柱の材（本石／石調）　・掘りごたつの暖房・電源　・照明の回路・調光']:
        d.text((160, y), t, font=F(26), fill=RED); y += 44
    frame(d, 'K-11', '職種別の説明・工事の順序・確認事項', '—')
    save(im, 'K-11', '職種別説明と順序')


def main():
    k00(); k01(); k02(); k03(); k04(); k05(); k06(); elevs(); k10(); k11()
    order = sorted(SHEETS)
    ims = [Image.open(p).convert('RGB') for p in order]
    ims[0].save(os.path.join(OUT, '案件D_工事図面セット.pdf'), save_all=True, append_images=ims[1:], resolution=DPI)
    print('\n'.join(os.path.basename(p) for p in order))


if __name__ == '__main__':
    main()
