"""案件D（和食店）職人説明用 図面セットを作る.

出力: drawings/dshop/ に PNG（A3・約220dpi）と、まとめPDF・仕上げ表xlsx・メモmd
寸法・位置は図面（refs/dshop/02_平面図_PDF.png, 1/50）と render/dshop.py / dshop_color.py の値。
図面から読めないもの（照明・コンセント・高さ・品番）はすべて「仮定」「未確認」と明記する。
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'dshop')
os.makedirs(OUT, exist_ok=True)
FONT = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
def F(s): return ImageFont.truetype(FONT, s)

K = 2                                    # 元ラスター(110dpi) → 220dpi
PX = 1000 / 11.545                       # 1m あたりの元ラスターpx（1/50 @110dpi）
OX, OZ = 374, 180                        # 図面原点（北西の角）の元ラスターpx
DX = 170 * K                              # 図面を左へ寄せて凡例の場所を作る
def P(x, z): return (K * (OX + x * PX) - DX, K * (OZ + z * PX))
W, H = 1819 * K, 1287 * K
DATE = '2026-12-22'
INK = (30, 30, 30)
RED = (190, 40, 40)

# ------------------------------------------------------------------ 寸法（render/dshop.py と同じ）
CH = 2.60; X1, X2, XR = 1.500, 7.028, 12.520; ZK, ZT, ZF = 0.750, 4.780, 9.205
XS = 1.545; XE1, XE2 = 7.830, 9.600; XC0, XC1 = 2.580, 7.580; XT, XH = 8.370, 9.540
ZP, ZH2, ZH1 = 2.600, 4.910, 6.610; RH = 0.40
ZA1, ZA2 = 4.580, 4.880                  # 席2と席1の間の通路（宴会時だけ置床）
ZW1, ZW2, ZS = ZT + 1.375, ZT + 1.375 + 1.500, 8.185


def base_plan(fade=0.0):
    im = Image.open(os.path.join(ROOT, 'refs/dshop/02_平面図_PDF.png')).convert('RGB')
    im = im.resize((W, H), Image.LANCZOS)
    pad = Image.new('RGB', (W, H), 'white'); pad.paste(im.crop((DX, 0, W, H)), (0, 0)); im = pad
    if fade:
        im = Image.blend(im, Image.new('RGB', im.size, 'white'), fade)
    d = ImageDraw.Draw(im)
    d.rectangle((0, H - 100 * K, W, H), fill='white')
    d.rectangle((W - 800, 60, W, H), fill='white')                # 元の枠線（右側）を消して凡例の場所に          # 元の下端の注記を消す
    return im


def title(d, name, scale, note=''):
    x0, y0 = 40 * K, H - 62 * K
    d.rectangle((x0, y0, W - 40 * K, H - 14 * K), outline=INK, width=3)
    d.text((x0 + 16, y0 + 12), f'案件D（和食店）1F　{name}', font=F(44), fill=INK)
    d.text((x0 + 16, y0 + 66), f'縮尺 {scale}（A3）　{DATE}　作成：依頼者X（パース担当）　' + note, font=F(28), fill=INK)
    d.text((W - 40 * K - 900, y0 + 20), '※ 図面（1/50）を正とする。仮定・未確認の項目は現場で確認のこと', font=F(26), fill=RED)


def poly_rect(x1, z1, x2, z2):
    return [P(x1, z1), P(x2, z1), P(x2, z2), P(x1, z2)]


# ================================================================== 1. 仕上げ区分 平面図（床）
def sheet_floor():
    im = base_plan()
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    A = 105
    C = {
        'tile': ((70, 70, 70), 'フロアタイル 600角 ダークグレー（石目調）', '客席通路・入口・レジまわり'),
        'vinyl': ((150, 200, 235), '塩ビシート ライトグレー', 'カウンター席の前'),
        'wood': ((215, 150, 80), '木目フローリング', '掘りごたつ席（小上がりH400）・半個室'),
        'carpet': ((120, 60, 110), 'タイルカーペット ダーク', '個室'),
        'kit': ((80, 160, 90), '厨房床（防滑・防水仕様）', '調理スペース・バックヤード'),
        'wc': ((230, 200, 60), '塩ビシート（トイレ用）', 'トイレ1・2'),
        'store': ((180, 180, 180), '長尺シート（仮定）', '倉庫・クローゼット・階段下'),
    }
    def fill(key, pts): d.polygon(pts, fill=C[key][0] + (A,))
    fill('tile', poly_rect(XS, ZT, XR, ZF))                                  # 客席全体（あとで上書き）
    fill('tile', poly_rect(XT, ZP + 0.06, XH, ZT))                          # 個室前の通路
    fill('kit', [P(X1, ZK), P(X2, ZK), P(X2, ZP), P(6.98, ZP), P(6.98, 5.08), P(X1, 5.08)])
    fill('vinyl', poly_rect(XC0, 5.70, XT, 6.47)); fill('vinyl', poly_rect(6.98, ZP + 0.06, XT, 5.70))
    fill('wood', poly_rect(XH, ZP + 0.06, XR, ZF))
    fill('tile', poly_rect(XH, ZA1, XR, ZA2))                               # 席の間の通路（宴会時は置床）
    fill('carpet', poly_rect(X2 + 0.06, 0.0, XR, ZP - 0.06))
    fill('wc', poly_rect(0.0, ZT, XS - 0.06, ZW2))
    fill('store', poly_rect(XS + 0.06, ZS, 5.50, ZF)); fill('store', poly_rect(0.0, ZW2 + 0.06, XS, ZF + 1.62))
    # 見切り（素材の境目）
    for (a, b) in [((XC0, 6.47), (XT, 6.47)), ((XT, ZP + 0.06), (XT, 6.47)), ((XH, ZP + 0.06), (XH, ZF))]:
        d.line([P(*a), P(*b)], fill=(200, 30, 30, 255), width=6)
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
    # 段差の注記
    x, y = P(XH + 0.15, ZP + 1.6); d.text((x, y), '小上がり\nFL+400', font=F(30), fill=INK)
    x, y = P(XH + 0.15, ZF - 0.75); d.text((x, y), 'FL±0', font=F(30), fill=INK)
    x, y = P(XH + 1.6, ZA1 - 0.02); d.text((x, y), '通路 FL±0（宴会時は置床）', font=F(24), fill='white')
    # 凡例
    lx, ly = W - 760, 90 * K
    d.text((lx, ly), '床の仕上げ区分', font=F(40), fill=INK); ly += 70
    for k, (col, name, where) in C.items():
        d.rectangle((lx, ly, lx + 70, ly + 44), fill=tuple(int(c * A / 255 + 255 * (1 - A / 255)) for c in col), outline=INK)
        d.text((lx + 90, ly - 2), name, font=F(27), fill=INK); d.text((lx + 90, ly + 30), where, font=F(22), fill=(90, 90, 90))
        ly += 92
    d.line((lx, ly + 20, lx + 70, ly + 20), fill=(200, 30, 30), width=6); d.text((lx + 90, ly + 4), '見切り材（素材の境目）', font=F(27), fill=INK)
    ly += 80
    notes = ['・品番はすべて未確認', '・床材の厚さが違うので、境目で', '  段差が出ないよう下地で調整', '・カウンター席の床は希望デザインに', '  合わせ塩ビシート（図面のハッチは', '  タイル表示 → 要確認）',
             '・厨房床は保健所・設備と要確認', '・倉庫まわりの床は仮定']
    for n in notes:
        d.text((lx, ly), n, font=F(24), fill=INK); ly += 36
    title(d, '仕上げ区分図（床）', '1/50')
    return im


# ================================================================== 2. 照明・コンセント位置図（仮定）
def sheet_elec():
    im = base_plan(fade=0.55); d = ImageDraw.Draw(im)
    r = 16
    def spot(x, z): X, Y = P(x, z); d.ellipse((X - r, Y - r, X + r, Y + r), fill=INK)
    def dl(x, z): X, Y = P(x, z); d.ellipse((X - r, Y - r, X + r, Y + r), outline=INK, width=4); d.line((X - r, Y - r, X + r, Y + r), fill=INK, width=3); d.line((X - r, Y + r, X + r, Y - r), fill=INK, width=3)
    def pend(x, z): X, Y = P(x, z); d.ellipse((X - 22, Y - 22, X + 22, Y + 22), outline=(180, 120, 20), width=5); d.ellipse((X - 7, Y - 7, X + 7, Y + 7), fill=(180, 120, 20))
    def line(x1, z1, x2, z2): d.line([P(x1, z1), P(x2, z2)], fill=(230, 140, 0), width=9)
    def outlet(x, z, lab=''):
        X, Y = P(x, z); d.ellipse((X - 14, Y - 14, X + 14, Y + 14), fill='white', outline=(30, 90, 200), width=4)
        d.line((X - 6, Y - 4, X - 6, Y + 4), fill=(30, 90, 200), width=3); d.line((X + 6, Y - 4, X + 6, Y + 4), fill=(30, 90, 200), width=3)
        if lab: d.text((X + 18, Y - 14), lab, font=F(20), fill=(30, 90, 200))
    def sw(x, z):
        X, Y = P(x, z); d.ellipse((X - 10, Y - 10, X + 10, Y + 10), fill=(30, 90, 200))
    # スポット（格子天井の間・黒）— dshop_color.py と同じ位置
    for k in range(5): spot(XC0 + 0.45 + k * 0.95, 5.38)
    for z in (3.9, 4.7): spot(XC1 - 0.30, z)
    for z in (3.3, 5.0, 6.8, 8.4): spot(9.0, z)
    spot(8.7, 8.7); spot(11.0, 3.82); spot(11.0, 5.74); spot(11.43, 7.96); spot(3.2, 6.9); spot(5.6, 6.9)
    # 厨房・トイレ・倉庫（ダウンライト）
    for x in (3.4, 4.6, 5.8): dl(x, 3.6)
    for x in (2.6, 5.0): dl(x, 1.7)
    dl(0.77, ZT + 0.69); dl(0.77, ZW1 + 0.75); dl(2.6, 8.7); dl(4.6, 8.7); dl(0.77, 8.9)
    # 個室：ガラス球ペンダント（2群）＋折上げ天井の間接
    pend(9.14, 1.36); pend(10.54, 1.36)
    line(7.80, 0.47, 11.40, 0.47); line(7.80, 2.07, 11.40, 2.07)
    line(X2 + 0.10, 0.70, X2 + 0.10, 2.00)                                   # 飾り棚
    # 客席の間接照明
    line(XC0, 5.71, XC1, 5.71); line(XC1 + 0.01, 3.56, XC1 + 0.01, 5.08)    # カウンター天板下
    line(XH - 0.11, ZP + 0.1, XH - 0.11, ZA1 - 0.05); line(XH - 0.11, ZA2 + 0.05, XH - 0.11, ZH1)   # 小上がりの縁
    line(XC0, 6.47, XT, 6.47)                                                 # カウンター席の床の縁
    # コンセント（すべて仮定）
    for x in (2.4, 3.6, 4.8, 6.0): outlet(x, 4.40)
    outlet(5.3, 2.62, '酒棚'); outlet(2.0, 1.0); outlet(5.5, 0.9)
    outlet(7.2, 8.6, 'レジ'); outlet(7.15, 1.2, '個室'); outlet(12.40, 3.2, '掘り2'); outlet(12.40, 5.4, '掘り1'); outlet(12.40, 8.4, '半個室')
    outlet(0.10, ZT + 0.40, '便座'); outlet(0.10, ZW1 + 0.40, '便座'); outlet(3.0, 8.10, '清掃')
    sw(7.75, 8.15); sw(1.62, ZT + 0.25); sw(1.62, ZW1 + 0.25); sw(XT - 0.05, ZP + 0.25)
    # 凡例
    lx, ly = W - 760, 90 * K
    d.text((lx, ly), '照明・コンセント（仮定）', font=F(38), fill=INK); ly += 80
    def leg(fn, text, sub=''):
        nonlocal ly
        fn(ly); d.text((lx + 90, ly - 4), text, font=F(26), fill=INK)
        if sub: d.text((lx + 90, ly + 28), sub, font=F(21), fill=(90, 90, 90))
        ly += 78
    leg(lambda y: d.ellipse((lx + 20, y, lx + 52, y + 32), fill=INK), 'スポット（黒）20台', '格子天井の間に取付・角度可変')
    leg(lambda y: (d.ellipse((lx + 20, y, lx + 52, y + 32), outline=INK, width=4), d.line((lx + 20, y, lx + 52, y + 32), fill=INK, width=3)), 'ダウンライト 10台', '厨房・トイレ・倉庫・階段下')
    leg(lambda y: d.ellipse((lx + 14, y - 6, lx + 58, y + 38), outline=(180, 120, 20), width=5), 'ガラス球ペンダント 2群', '個室テーブル上（1群7灯の想定）')
    leg(lambda y: d.line((lx, y + 16, lx + 70, y + 16), fill=(230, 140, 0), width=9), '間接照明（LEDライン）', '電源装置の置き場所を確保')
    leg(lambda y: d.ellipse((lx + 22, y + 2, lx + 50, y + 30), fill='white', outline=(30, 90, 200), width=4), 'コンセント', '位置・口数・専用回路は仮定')
    leg(lambda y: d.ellipse((lx + 26, y + 6, lx + 46, y + 26), fill=(30, 90, 200)), 'スイッチ', '入口近くに客席回路をまとめる想定')
    notes = ['・図面に電気の記載がないため', '  全てパースから起こした仮定', '・厨房機器の電源（200V等）・', '  ガス・換気は設備業者と確定', '・調光（客席・個室）を推奨', '・掘りごたつの暖房の有無は要確認']
    for n in notes: d.text((lx, ly), n, font=F(24), fill=INK); ly += 36
    title(d, '照明・コンセント位置図（仮定）', '1/50', '天井高 CH2,600（仮定）')
    return im


# ================================================================== 3〜7. 展開図
class Elev:
    """1面の展開図。u は左から右（m）、y は床から（m）."""
    def __init__(self, name, width, items, ceil=CH, floor_note='', ceil_note=''):
        self.name, self.w, self.items, self.ceil = name, width, items, ceil
        self.floor_note, self.ceil_note = floor_note, ceil_note


def draw_elev(d, e, x0, y0, s):
    """x0,y0 = 左下（床）。s = px/m"""
    X = lambda u: x0 + u * s; Y = lambda y: y0 - y * s
    d.text((x0, Y(e.ceil) - 110), e.name, font=F(34), fill=INK)
    d.rectangle((X(0), Y(e.ceil), X(e.w), Y(0)), outline=INK, width=5)
    for it in e.items:
        k = it[0]
        if k == 'rect':                          # ('rect', u1, y1, u2, y2, label, fill)
            _, u1, y1, u2, y2, lab, fil = it
            d.rectangle((X(u1), Y(y2), X(u2), Y(y1)), outline=INK, width=3, fill=fil)
            if lab: d.text((X(u1) + 8, Y(y2) + 6), lab, font=F(22), fill=INK)
        elif k == 'open':                        # 開口（扉・窓）: ('open', u1, y1, u2, y2, label, koushi)
            _, u1, y1, u2, y2, lab, ko = it
            d.rectangle((X(u1), Y(y2), X(u2), Y(y1)), outline=INK, width=4, fill=(250, 250, 250))
            if ko:
                u = u1 + 0.06
                while u < u2 - 0.04:
                    d.line((X(u), Y(y2) + 4, X(u), Y(y1) - 4), fill=(140, 95, 55), width=3); u += 0.06
            d.line((X(u1), Y(y1), X(u2), Y(y2)), fill=(170, 170, 170), width=2)
            d.text((X(u1) + 8, Y(y2) + 6), lab, font=F(22), fill=INK, stroke_width=4, stroke_fill='white')
            dim_h(d, X(u1), X(u2), Y(0) + 46, f'{round((u2 - u1) * 1000):,}')
            dim_v(d, X(u2) + 30, Y(y1), Y(y2), f'H{round((y2 - y1) * 1000):,}' if y1 == 0 else f'{round(y1 * 1000):,}〜{round(y2 * 1000):,}')
        elif k == 'hline':                       # ('hline', u1, u2, y, label, color)
            _, u1, u2, y, lab, col = it
            d.line((X(u1), Y(y), X(u2), Y(y)), fill=col, width=7)
            if lab: d.text((X(u1) + 6, Y(y) - 34), lab, font=F(21), fill=col, stroke_width=3, stroke_fill='white')
        elif k == 'vline':
            _, u, y1, y2, lab, col = it
            d.line((X(u), Y(y1), X(u), Y(y2)), fill=col, width=6)
            if lab: d.text((X(u) + 8, Y((y1 + y2) / 2)), lab, font=F(21), fill=col)
        elif k == 'text':
            _, u, y, lab = it
            d.text((X(u), Y(y)), lab, font=F(22), fill=INK, stroke_width=3, stroke_fill='white')
        elif k == 'dimy':                        # 高さ寸法 ('dimy', u, y1, y2)
            _, u, y1, y2 = it
            dim_v(d, X(u), Y(y1), Y(y2), f'{round((y2 - y1) * 1000):,}')
    dim_h(d, X(0), X(e.w), Y(0) + 100, f'{round(e.w * 1000):,}')
    dim_v(d, X(0) - 40, Y(0), Y(e.ceil), f'CH{round(e.ceil * 1000):,}')
    if e.floor_note: d.text((X(0), Y(0) + 128), '床：' + e.floor_note, font=F(22), fill=INK)
    if e.ceil_note: d.text((X(0), Y(0) + 160), '天井：' + e.ceil_note, font=F(22), fill=INK)


def dim_h(d, x1, x2, y, t):
    d.line((x1, y, x2, y), fill=INK, width=2)
    for x in (x1, x2): d.line((x, y - 12, x, y + 12), fill=INK, width=2)
    w = d.textlength(t, font=F(22)); d.text(((x1 + x2) / 2 - w / 2, y - 30), t, font=F(22), fill=INK)


def dim_v(d, x, y1, y2, t):
    d.line((x, y1, x, y2), fill=INK, width=2)
    for y in (y1, y2): d.line((x - 12, y, x + 12, y), fill=INK, width=2)
    tw = d.textlength(t, font=F(20))
    d.text((x - tw - 10, (y1 + y2) / 2 - 12), t, font=F(20), fill=INK)


def sheet_elevs(room, elevs, notes, key_plan):
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    maxw = max(e.w for e in elevs)
    for sc, lab in ((1 / 30, '1/30'), (1 / 40, '1/40'), (1 / 50, '1/50')):
        s = 1000 * sc / 25.4 * 220           # px/m at 220dpi
        if maxw * s < 1450 and max(e.ceil for e in elevs) * s < 800: break
    cp = max(e.ceil for e in elevs) * s
    cols = [140, 140 + 1650]; rows = [int(200 + cp), int(200 + cp) + int(cp) + 340]
    for i, e in enumerate(elevs[:4]):
        draw_elev(d, e, cols[i % 2] + 60, rows[i // 2], s)
    # キープラン
    kx, ky, kw = W - 420, 90, 360
    d.text((kx, ky), 'キープラン', font=F(26), fill=INK)
    sc_k = kw / XR
    d.rectangle((kx, ky + 40, kx + XR * sc_k, ky + 40 + ZF * sc_k), outline=INK, width=2)
    x1, z1, x2, z2 = key_plan
    d.rectangle((kx + x1 * sc_k, ky + 40 + z1 * sc_k, kx + x2 * sc_k, ky + 40 + z2 * sc_k), fill=(240, 160, 90), outline=RED, width=3)
    d.text((kx, ky + 60 + ZF * sc_k), 'A=北 B=東 C=南 D=西\n（各面を部屋の内側から見る）', font=F(22), fill=INK)
    ny = ky + 160 + ZF * sc_k
    for n in notes:
        d.text((kx - 40, ny), n, font=F(22), fill=INK); ny += 34
    title(d, f'展開図　{room}', lab)
    return im


LED = (230, 140, 0); BLK = (60, 60, 60)
def koshitsu():
    w, dd = XR - (X2 + 0.06), ZP - 0.06
    fl, cl = 'タイルカーペット ダーク', '下がり天井 H2,400（左官調ダーク）＋中央 折上げ（間接照明）'
    A = Elev('A 北面（窓側）', w, [
        ('open', 8.40 - 7.088, 0.90, 11.00 - 7.088, 2.00, '既存窓＋内側に格子戸4枚（すりガラス）', True),
        ('rect', 11.97 - 7.088, 0, w, 2.40, '柱型', (225, 225, 225)),
        ('hline', 0, w, 2.40, '下がり天井 H2,400', INK),
        ('text', 0.15, 1.5, '壁：左官調仕上げ ダーク')], ceil=CH, floor_note=fl, ceil_note=cl)
    B = Elev('B 東面', dd, [('rect', 0, 0, 1.20, 2.40, '柱型（出 550）', (225, 225, 225)),
                         ('hline', 0, dd, 2.40, '', INK), ('text', 1.35, 1.5, '壁：左官調 ダーク')], floor_note=fl, ceil_note=cl)
    C = Elev('C 南面（出入口側）', w, [
        ('open', XR - XH, 0, XR - XT, 2.05, '格子引戸（片引き）', True),
        ('hline', 0, w, 2.40, '', INK), ('text', 0.15, 1.5, '壁：左官調 ダーク')], floor_note=fl, ceil_note=cl)
    D = Elev('D 西面（飾り棚）', dd, [
        ('rect', dd - 2.15, 0, dd - 0.55, 0.80, '飾り台（黒）', (70, 70, 70)),
        ('rect', dd - 2.00, 0.80, dd - 0.70, 1.85, '箔調パネル', (205, 180, 120)),
        ('hline', dd - 2.00, dd - 0.70, 1.83, '間接照明', LED), ('dimy', dd - 0.40, 0, 0.80), ('dimy', dd - 0.40, 0.80, 1.85),
        ('hline', 0, dd, 2.40, '', INK)], floor_note=fl, ceil_note=cl)
    notes = ['・テーブル 1,400×800 ×2台（大理石調）', '・椅子 8脚（布張り）', '・ペンダント吊り位置は下地補強', '・折上げ・飾り棚の間接照明は', '  電源装置の点検口を設ける',
             '・格子戸・引戸の寸法は製作図で確定', '・品番はすべて未確認']
    return sheet_elevs('個室', [A, B, C, D], notes, (X2, 0, XR, ZP))


def hori():
    w, dd = XR - XH, ZH1 - (ZP + 0.06)
    fl, cl = '木目フローリング（小上がり FL+400）', '木格子天井＋上部 黒'
    A = Elev('A 北面（個室との壁）', w, [('rect', 0, 0, w, RH, '小上がり（置床）', (235, 205, 160)), ('dimy', w - 0.25, 0, RH),
                                     ('text', 0.15, 1.5, '壁：左官調 ライトグレージュ'), ('hline', 0, w, 2.25, '格子天井 下端（仮）', (140, 95, 55))], floor_note=fl, ceil_note=cl)
    a1, a2 = ZA1 - (ZP + 0.06), ZA2 - (ZP + 0.06)
    B = Elev('B 東面（外壁）', dd, [('rect', 0, 0, a1, RH, '席2', (235, 205, 160)), ('rect', a2, 0, dd, RH, '席1', (235, 205, 160)),
                                ('text', a1 - 0.05, 0.62, '通路 300（宴会時は置床）'), ('dimy', 0.2, 0, RH),
                                ('text', 0.15, 1.6, '壁：左官調'), ('hline', 0, dd, 2.25, '', (140, 95, 55))], floor_note=fl, ceil_note=cl)
    C = Elev('C 席の間の通路（西から見る断面）', XR - XH, [('rect', 0, 0, XR - XH, RH, '置床（宴会時に敷く・取り外し式）', (245, 230, 205)),
                                                     ('text', 0.1, 0.9, '普段は通路（FL±0 フロアタイル）'), ('dimy', XR - XH - 0.25, 0, RH)],
               ceil=CH, floor_note='通路 FL±0／置床 FL+400', ceil_note=cl)
    D = Elev('D 西面（通路側・框）', dd, [('rect', 0, 0, a1, RH, '框（木）', (200, 150, 100)), ('rect', a2, 0, dd, RH, '框（木）', (200, 150, 100)),
                                     ('hline', 0, a1 - 0.05, 0.03, '框下 間接照明', LED), ('hline', a2 + 0.05, dd, 0.03, '', LED), ('dimy', 0.2, 0, RH),
                                     ('text', 0.15, 1.6, '壁なし（通路へ開放）')], floor_note='通路側 FL±0 フロアタイル', ceil_note=cl)
    notes = ['・掘りごたつ穴 780×1,060／780×1,040', '  （図面から実測。深さ・暖房の有無は要確認）', '・座卓・座布団は家具（別途）', '・框の間接照明は上がり口の足元灯を兼ねる',
             '・席2と席1の間は普段は通路（幅 約300）', '  宴会時だけ置床を敷いて席をつなぐ', '・品番はすべて未確認']
    return sheet_elevs('掘りごたつ席', [A, B, C, D], notes, (XH, ZP, XR, ZH1))


def hanko():
    w, dd = XR - XH, ZF - ZH1
    fl, cl = '木目フローリング（FL±0）', '木格子天井＋上部 黒'
    A = Elev('A 北面（掘り席1との間仕切り壁）', w, [('text', 0.15, 1.6, '間仕切り壁：左官調 ライトグレージュ（天井まで・仮定）')], floor_note=fl, ceil_note=cl)
    B = Elev('B 東面（外壁）', dd, [('text', 0.15, 1.6, '壁：左官調 ライトグレージュ')], floor_note=fl, ceil_note=cl)
    C = Elev('C 南面（正面の外壁）', w, [('text', 0.15, 1.6, '壁：左官調 ライトグレージュ')], floor_note=fl, ceil_note=cl)
    D = Elev('D 西面（袖壁）', dd, [('rect', 0, 0, ZF - 7.68, CH, '袖壁', (232, 226, 214)), ('text', ZF - 7.68 + 0.15, 1.6, '開放（通路側）')], floor_note=fl, ceil_note=cl)
    notes = ['・テーブル 1,980×900 想定・椅子4脚', '・掘り席1との間は間仕切り壁（図面の二重線）', '  高さは天井までと仮定', '・袖壁の仕上げは左官調', '・品番はすべて未確認']
    return sheet_elevs('半個室', [A, B, C, D], notes, (XH, ZH1, XR, ZF))


def counter():
    L = XC1 - XC0
    fl, cl = 'カウンター席 塩ビシート／厨房 防滑床', '客席 木格子天井＋上部 黒／厨房 黒（不燃）'
    A = Elev('A カウンター正面（客席から北を見る）', XT - X1, [
        ('rect', XC0 - X1, 0, XC1 - X1, 0.69, 'カウンター腰（左官調 ダークグレー）', (150, 146, 140)),
        ('rect', XC0 - X1 - 0.02, 0.69, XC1 - X1 + 0.02, 0.75, '', (200, 150, 95)),
        ('text', XC0 - X1 + 1.5, 0.95, '天板：木 厚60（仮）H750'),
        ('hline', XC0 - X1, XC1 - X1, 0.67, '天板下 間接照明', LED), ('dimy', XC0 - X1 - 0.25, 0, 0.75),
        ('rect', 2.24 - X1, 1.10, 6.28 - X1, 2.05, '酒棚 3段（木）', (220, 190, 150)),
        ('rect', 2.85 - X1, 1.75, 5.05 - X1, 2.15, 'フード（黒）', (70, 70, 70)),
        ('text', 0.1, 2.3, '奥の壁：黒（不燃材 要確認）')], floor_note=fl, ceil_note=cl)
    B = Elev('B 返し側面（東から見る）', 5.70 - 3.54, [
        ('rect', 0, 0, 5.70 - 3.54, 0.69, '腰', (150, 146, 140)), ('rect', 0, 0.69, 5.70 - 3.54, 0.75, '', (200, 150, 95)),
        ('hline', 0, 5.70 - 3.54, 0.67, '間接照明', LED), ('dimy', 0.2, 0, 0.75)], floor_note='塩ビシート', ceil_note=cl)
    C = Elev('C 厨房 機器面（南を見る）', 6.31 - 2.09, [
        ('rect', 0, 0, 0.95, 0.85, '2槽シンク', (205, 205, 205)), ('rect', 0.95, 0, 2.6, 0.85, '冷蔵庫台', (205, 205, 205)),
        ('rect', 2.6, 0, 4.22, 0.85, '冷蔵庫台', (205, 205, 205)), ('dimy', 4.0, 0, 0.85),
        ('text', 0.1, 1.6, 'カウンター（客席側）')], floor_note='厨房 防滑床', ceil_note='黒（不燃）')
    D = Elev('D 倉庫・クローゼット面（席の後ろ・南）', 5.555 - XS, [
        ('open', 1.90 - XS, 0, 2.70 - XS, 2.0, '倉庫 扉', False), ('open', 4.10 - XS, 0, 5.20 - XS, 2.0, 'クローゼット 扉', False),
        ('text', 0.1, 2.25, '壁：左官調 ライトグレージュ')], floor_note='フロアタイル', ceil_note='木格子天井')
    notes = ['・カウンターは希望デザインに合わせ', '  H750＋背付き椅子（図面はスツール', '  表記 → 高さ要確認）', '・椅子 6＋2脚（位置は図面どおり）',
             '・天板の材種・厚みは要確認', '・厨房機器の寸法は機器図で確定', '・品番はすべて未確認']
    return sheet_elevs('カウンターまわり', [A, B, C, D], notes, (X1, ZK, XT, 6.47))


def toilet():
    w = XS
    fl, cl = '塩ビシート（トイレ用）', 'ビニルクロス'
    A = Elev('トイレ1 西面（便器）', 1.375, [('rect', 0.50, 0, 0.90, 0.45, '便器', (240, 240, 240)), ('text', 0.05, 1.6, '壁：ビニルクロス（色未確認）')], floor_note=fl, ceil_note=cl)
    B = Elev('トイレ1 東面（扉）', 1.375, [('open', 1.375 - 1.10, 0, 1.375 - 0.35, 2.0, '扉', False)], floor_note=fl, ceil_note=cl)
    C = Elev('トイレ2 西面（便器・手洗い）', 1.50, [('rect', 0.40, 0, 0.80, 0.45, '便器', (240, 240, 240)),
                                            ('rect', 1.05, 0.78, 1.40, 0.82, '手洗い', (240, 240, 240)), ('dimy', 1.45, 0, 0.80)], floor_note=fl, ceil_note=cl)
    D = Elev('トイレ2 東面（扉）', 1.50, [('open', 1.50 - 1.10, 0, 1.50 - 0.35, 2.0, '扉', False)], floor_note=fl, ceil_note=cl)
    notes = ['・北面・南面は仕切り壁のみ', '・器具（便器・手洗い）の新設／既存は要確認', '・紙巻器・手すり・鏡の位置は仮定なし', '  （現場で決定）', '・換気扇の位置は設備と確認', '・品番はすべて未確認']
    return sheet_elevs('トイレ1・2', [A, B, C, D], notes, (0, ZT, XS, ZW2))


# ================================================================== 仕上げ表
FINISH = [
    # 部屋, 部位, 仕上げ, 品番, 備考
    ('客席通路・入口', '床', 'フロアタイル 600角 ダークグレー（石目調・ややツヤ）', '', '品番未確認'),
    ('客席通路・入口', '巾木', 'ソフト巾木 黒 H60', '', '仮定'),
    ('客席共通', '壁', '左官調仕上げ ライトグレージュ', '', '下地PB／材料・工法未確認'),
    ('客席共通', '天井', '木格子（見付50×成110・ピッチ450）＋上部 黒塗装', '', '格子寸法はパース上の仮定'),
    ('客席共通', '照明', 'スポット 黒（格子の間）', '', '台数・位置は照明図（仮定）'),
    ('カウンター席', '床', '塩ビシート ライトグレー', '', '図面ハッチはタイル表示→要確認'),
    ('カウンター', '天板', '木（無垢または突板）厚60 H750', '', '材種・高さ要確認'),
    ('カウンター', '腰', '左官調 ダークグレー', '', ''),
    ('カウンター', '照明', '天板下 間接照明（LEDライン・暖色）', '', '控えめな明るさ'),
    ('カウンター席', '椅子', '背付き椅子 黒布張り・木脚 8脚', '', '家具・別途'),
    ('厨房', '床', '防滑床（長尺シートまたは塗床）', '', '保健所・設備と要確認'),
    ('厨房', '壁', '黒（不燃仕上げ）', '', '火気まわりの不燃 要確認'),
    ('厨房', '天井', '黒（不燃）', '', ''),
    ('厨房', '造作', '酒棚 3段（木）＋棚下照明', '', ''),
    ('個室', '床', 'タイルカーペット ダーク', '', '品番未確認'),
    ('個室', '壁', '左官調仕上げ ダーク', '', ''),
    ('個室', '天井', '下がり天井H2,400＋中央折上げ（間接照明）', '', '高さは仮定'),
    ('個室', '建具', '格子引戸（片引き）', '', '製作図で確定'),
    ('個室', '窓', '既存窓の内側に格子戸4枚（すりガラス）', '', ''),
    ('個室', '造作', '飾り台（黒）＋箔調パネル＋間接照明', '', ''),
    ('個室', '照明', 'ガラス球ペンダント 2群', '', '吊り下地補強'),
    ('個室', '家具', '大理石調テーブル2台・布張り椅子8脚', '', '家具・別途'),
    ('掘りごたつ席', '床', '木目フローリング（置床 FL+400）', '', '品番未確認'),
    ('掘りごたつ席', '框', '木', '', '框下 間接照明'),
    ('掘りごたつ席', '席の間', '普段は通路（FL±0・フロアタイル）', '', '幅 約300（図面から実測）'),
    ('掘りごたつ席', '置床', '宴会時に敷く取り外し式の置床（FL+400）', '', '仕様・保管場所 要確認'),
    ('掘りごたつ席', '掘りごたつ', '穴 780×1,060／780×1,040', '', '深さ・暖房 要確認'),
    ('半個室', '床', '木目フローリング（FL±0）', '', ''),
    ('半個室', '壁', '左官調 ライトグレージュ', '', ''),
    ('半個室', '間仕切り壁', '掘りごたつ席1との間・天井まで（仮定）', '', '下地 軽鉄＋PB 想定'),
    ('入口', '建具', '木格子 両開き扉', '', '外観パースは作らない（ご指示）'),
    ('トイレ1・2', '床', '塩ビシート（トイレ用）', '', ''),
    ('トイレ1・2', '壁・天井', 'ビニルクロス', '', '色未確認'),
    ('倉庫・クローゼット・階段下', '床・壁', '長尺シート／ビニルクロス', '', '仮定'),
]


def sheet_finish():
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    cols = [(120, '部屋', 560), (680, '部位', 260), (940, '仕上げ', 1500), (2440, '品番', 420), (2860, '備考', 700)]
    y = 120; rh = 60
    d.text((120, 40), '仕上げ表（品番が未確認のものは空欄）', font=F(40), fill=INK)
    d.rectangle((120, y, 3560, y + rh), fill=(230, 230, 230), outline=INK, width=3)
    for x, n, w in cols: d.text((x + 12, y + 14), n, font=F(30), fill=INK)
    y += rh
    for row in FINISH:
        d.rectangle((120, y, 3560, y + rh), outline=INK, width=2)
        for (x, n, w), v in zip(cols, row): d.text((x + 12, y + 14), v, font=F(27), fill=RED if v.startswith('品番') or '要確認' in v else INK)
        for x, n, w in cols[1:]: d.line((x, y, x, y + rh), fill=INK, width=2)
        y += rh
    title(d, '仕上げ表', '―')
    return im


SEQ = [
    ('1. 解体・墨出し', ['スケルトンの状態で、図面の主要寸法（間口12,520・奥行9,205・厨房5,528 など）を現地で照合', '既存窓（個室）・柱型・階段下の位置を確認し、ずれがあれば図面に反映してから墨出し']),
    ('2. 設備の先行工事', ['給排水：厨房の2槽シンク・冷蔵庫台まわり、トイレ2か所・手洗い。排水勾配のために床上げが要るか確認', 'グリストラップ・ガス・フード排気ダクトの経路を先に決める（格子天井の上を通るので、黒塗装の前に）',
                     '空調・換気の位置を照明位置図と重ならないよう調整']),
    ('3. 床下地・小上がり', ['掘りごたつ席の置床 FL+400 と掘りごたつの穴枠（780×1,060／780×1,040）', '席2と席1の間は普段は通路（FL±0）。宴会用の置床（取り外し式）は寸法を合わせて製作し、保管場所も決める', '框下の間接照明は、置床の段階で配線とLEDの溝を用意',
                       '厨房床の防水・防滑仕様は保健所・設備と確認']),
    ('4. 軽鉄・天井下地・間仕切り', ['個室：下がり天井 H2,400・中央折上げ（間接照明の溝）、ペンダントの吊り下地補強', '客席：格子天井の吊り下地（格子は後付け）、スポットの配線を先行',
                           '飾り棚・酒棚・カウンターの壁下地補強']),
    ('5. 電気配線', ['照明・コンセントは位置図（仮定）をもとに施主・電気業者と確定してから配線', '間接照明の電源装置は点検できる場所へ。調光回路を推奨']),
    ('6. ボード・左官・塗装', ['格子天井の上（スラブ・ダクト・配管）を先に黒塗装', '壁の左官調仕上げ（客席 ライトグレージュ／個室 ダーク）、厨房は不燃仕上げ']),
    ('7. 床仕上げ', ['素材ごとに厚さが違うので、境目（見切り）で段差が出ないよう下地で調整', 'フロアタイル→塩ビシート→フローリング→タイルカーペットの順に、汚れやすい所から']),
    ('8. 造作・建具', ['木格子天井の取付（スポット位置に合わせて割り付け）', 'カウンター・酒棚・飾り台・框・格子引戸・入口扉・個室の窓の格子戸']),
    ('9. 器具付け・仕上げ', ['照明器具・LED・ペンダント・スイッチ・コンセントプレート', '厨房機器の据付・接続、トイレ器具', '試験点灯（間接照明は控えめな明るさに調整）→ 美装・引き渡し']),
]


def sheet_seq():
    im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
    d.text((120, 40), '工事の順序メモ（この現場の注意点）', font=F(40), fill=INK)
    y = 130
    for h, items in SEQ:
        d.text((120, y), h, font=F(34), fill=INK); y += 52
        for it in items:
            d.text((180, y), '・' + it, font=F(27), fill=INK); y += 42
        y += 14
    d.text((120, y + 10), '※ 消防（内装制限・感知器やスプリンクラーの格子天井内の配置）と保健所の確認は、着工前に済ませること', font=F(27), fill=RED)
    title(d, '工事の順序メモ', '―')
    return im


def main():
    sheets = [('01_仕上げ区分図_床', sheet_floor), ('02_照明コンセント位置図_仮定', sheet_elec),
              ('03_展開図_個室', koshitsu), ('04_展開図_掘りごたつ席', hori), ('05_展開図_半個室', hanko),
              ('06_展開図_カウンターまわり', counter), ('07_展開図_トイレ', toilet), ('08_仕上げ表', sheet_finish), ('09_工事の順序メモ', sheet_seq)]
    only = sys.argv[1:]
    ims = []
    for name, fn in sheets:
        if only and not any(o in name for o in only): continue
        im = fn(); p = os.path.join(OUT, name + '.png'); im.save(p, optimize=True); ims.append(im); print(p)
    if not only:
        ims[0].save(os.path.join(OUT, '案件D_職人説明図面セット.pdf'), save_all=True, append_images=ims[1:], resolution=220)
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        wb = Workbook(); ws = wb.active; ws.title = '仕上げ表'
        ws.append(['部屋', '部位', '仕上げ', '品番', '備考'])
        for c in ws[1]: c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='DDDDDD')
        for r in FINISH: ws.append(list(r))
        for col, w in zip('ABCDE', (26, 12, 52, 18, 34)): ws.column_dimensions[col].width = w
        wb.save(os.path.join(OUT, '案件D_仕上げ表.xlsx'))


if __name__ == '__main__':
    main()
