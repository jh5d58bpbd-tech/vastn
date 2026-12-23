"""案件D ウォークスルー（リアルタイム版）用：Cycles の照明を店全体のテクスチャに焼き込む.

    SCENE=dshop_tour TOUR_MODE=night python3 dshop_bake.py SIZE SPP OUT_DIR

1回目は面の割り付け（atlas）を作って OUT_DIR/mesh.npz に保存する。
2回目以降は mesh.npz の割り付けを使う（昼と夜で同じ形・同じ UV にするため）。
テクスチャは SIZE×SIZE を PAGES 枚。出力: OUT_DIR/<mode>_<page>.npy（線形 HDR・ノイズ除去済み）
"""
import ctypes
import os
import sys
import time

import numpy as np

import kyuke_cycles as K  # noqa: E402
import bpy  # noqa: E402

SIZE, SPP, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
PAGES = int(os.environ.get('PAGES', '2'))
MODE = os.environ.get('TOUR_MODE', 'night')
MESHF = os.path.join(OUT, 'mesh.npz')
os.makedirs(OUT, exist_ok=True)


def atlas(me, size, pages, pad=2):
    """面ごとに長方形を割り当てて棚詰め（窓なしの bpy では UV 展開の命令が使えないため自前）.
    店の外側・床に接した底面・天井裏など見えない面は小さくする。"""
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    nl, npoly = len(me.loops), len(me.polygons)
    lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv)
    ls = np.empty(npoly, np.int32); me.polygons.foreach_get('loop_start', ls)
    lt = np.empty(npoly, np.int32); me.polygons.foreach_get('loop_total', lt)
    nrm = np.empty(npoly * 3); me.polygons.foreach_get('normal', nrm); nrm = nrm.reshape(-1, 3)
    cen = np.empty(npoly * 3); me.polygons.foreach_get('center', cen); cen = cen.reshape(-1, 3)
    kx, ky, kz = cen[:, 0], cen[:, 2], -cen[:, 1]               # blender -> 図面座標
    w = np.ones(npoly)
    w[(kx < -0.01) | (kx > 12.53) | (kz < -0.01) | (kz > 9.22) | (ky > 2.62) | (ky < -0.01)] = 0.04
    w[(nrm[:, 2] < -0.9) & (ky < 0.03)] = 0.04                   # 床に置いた物の底
    w[(nrm[:, 2] > 0.9) & (ky > 2.55)] = 0.04                    # 天井裏
    loc2 = np.zeros((nl, 2)); dims = np.zeros((npoly, 2))
    for i, (s0, n) in enumerate(zip(ls, lt)):
        P_ = co[lv[s0:s0 + n]]
        nn = nrm[i]
        e = P_[1] - P_[0]; e -= nn * np.dot(e, nn)
        if np.linalg.norm(e) < 1e-9:
            e = np.cross(nn, [0, 0, 1] if abs(nn[2]) < 0.9 else [1, 0, 0])
        u = e / np.linalg.norm(e); v = np.cross(nn, u)
        q = np.stack([P_ @ u, P_ @ v], 1); q -= q.min(0)
        loc2[s0:s0 + n] = q; dims[i] = q.max(0)

    def pack(dens):
        wh = np.maximum(np.ceil(dims * dens * w[:, None]), 1) + 2 * pad
        order = np.argsort(-wh[:, 1]); pos = np.zeros((npoly, 2)); pg = np.zeros(npoly, np.int32)
        x = y = rowh = 0; p = 0
        for i in order:
            ww, hh = wh[i]
            if x + ww > size:
                x = 0; y += rowh; rowh = 0
            if y + hh > size:
                p += 1; x = y = rowh = 0
            pos[i] = (x, y); pg[i] = p; x += ww; rowh = max(rowh, hh)
        return pos, pg, wh, p

    lo, hi = 5.0, 3000.0
    for _ in range(24):
        mid = (lo + hi) / 2
        if pack(mid)[3] < pages:
            lo = mid
        else:
            hi = mid
    pos, pg, wh, _ = pack(lo)
    print('atlas %d x %d^2: %.0f texel/m (%.1f mm/texel)' % (pages, size, lo, 1000 / lo), flush=True)
    uv = np.zeros((nl, 2)); lpage = np.zeros(nl, np.int32)
    for i, (s0, n) in enumerate(zip(ls, lt)):
        inner = wh[i] - 2 * pad
        sc_ = np.where(dims[i] > 1e-9, inner / np.maximum(dims[i], 1e-9), 0)
        uv[s0:s0 + n] = pos[i] + pad + loc2[s0:s0 + n] * sc_ + np.where(dims[i] > 1e-9, 0, inner / 2)
        lpage[s0:s0 + n] = pg[i]
    return uv / size, lpage


def denoise(color, albedo, normal):
    """Blender 同梱の Open Image Denoise を直接呼ぶ."""
    import glob
    lib = ctypes.CDLL(sorted(glob.glob('/usr/local/lib/python3*/*-packages/bpy/lib/libOpenImageDenoise.so.2'))[0])
    lib.oidnNewDevice.restype = ctypes.c_void_p
    lib.oidnNewFilter.restype = ctypes.c_void_p
    dev = lib.oidnNewDevice(1); lib.oidnCommitDevice(ctypes.c_void_p(dev))
    f = ctypes.c_void_p(lib.oidnNewFilter(ctypes.c_void_p(dev), b'RT'))
    h, w_ = color.shape[:2]
    out = np.zeros_like(color)
    bufs = {'color': np.ascontiguousarray(color, np.float32), 'albedo': np.ascontiguousarray(albedo, np.float32),
            'normal': np.ascontiguousarray(normal, np.float32), 'output': out}
    for k, a in bufs.items():
        lib.oidnSetSharedFilterImage(f, k.encode(), a.ctypes.data_as(ctypes.c_void_p), 3,
                                     ctypes.c_size_t(w_), ctypes.c_size_t(h), ctypes.c_size_t(0),
                                     ctypes.c_size_t(0), ctypes.c_size_t(0))
    lib.oidnSetFilterBool(f, b'hdr', True)
    lib.oidnCommitFilter(f); lib.oidnExecuteFilter(f)
    err = ctypes.c_char_p()
    if lib.oidnGetDeviceError(ctypes.c_void_p(dev), ctypes.byref(err)):
        print('OIDN error', err.value, flush=True)
    return out


# 金属（ステンレス）は映り込みが主で、拡散だけの焼き込みでは真っ黒になる。
# 焼き込みでは「ヘアラインのステンレスを少し離れて見た明るさ」の拡散グレーに置き換える。
for i, m in enumerate(K.kyuke.MATS):
    if m[1] == 4:
        K.kyuke.MATS[i] = (tuple(c * 0.32 for c in m[0]), 0, 3, 0.0, m[4], m[5], 0.3, m[7])

t0 = time.time()
sc = K.build('p02_通路', 64, 32, SPP)
meshes = [o for o in sc.objects if o.type == 'MESH']
for o in meshes:
    o.visible_shadow = True
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
me = ob.data
print('faces', len(me.polygons), 'verts', len(me.vertices), flush=True)

if os.path.exists(MESHF):
    d = np.load(MESHF)
    assert len(d['loop_uv']) == len(me.loops), 'mesh changed: delete mesh.npz and bake again'
    uv, lpage = d['loop_uv'], d['loop_page']
else:
    uv, lpage = atlas(me, SIZE, PAGES)
    nl = len(me.loops)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3) @ K.P                       # blender -> 図面座標（three.js でそのまま使える）
    lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv)
    me.calc_loop_triangles()
    lt = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', lt)
    np.savez(MESHF, pos=co[lv], loop_uv=uv, loop_page=lpage, tri=lt.reshape(-1, 3))
if os.environ.get('ATLAS_ONLY'):
    sys.exit(0)

lm = me.uv_layers.new(name='LM')
me.uv_layers.active = lm
img = bpy.data.images.new('bake', SIZE, SIZE, float_buffer=True, alpha=False)
for m in me.materials:
    nt = m.node_tree
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = img
    un = nt.nodes.new('ShaderNodeUVMap'); un.uv_map = 'LM'
    nt.links.new(un.outputs['UV'], n.inputs['Vector'])
    for x in nt.nodes:
        x.select = False
    n.select = True; nt.nodes.active = n

cy = sc.cycles
cy.use_adaptive_sampling = False
cy.use_denoising = False
sc.render.bake.margin = 3
sc.render.bake.margin_type = 'EXTEND'


def bake(kind, spp, **kw):
    cy.samples = spp
    bpy.ops.object.bake(type=kind, margin=3, use_clear=True, **kw)
    return np.array(img.pixels[:], np.float32).reshape(SIZE, SIZE, 4)[::-1, :, :3].copy()


for p in range(PAGES):
    # 他のページの面はテクスチャの外へ逃がして焼かない
    u = uv.copy(); u[lpage != p] += 3.0
    lm.data.foreach_set('uv', u.astype(np.float32).ravel())
    col = bake('COMBINED', SPP, pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'DIFFUSE', 'TRANSMISSION'})
    alb = bake('DIFFUSE', 4, pass_filter={'COLOR'})
    nor = bake('NORMAL', 4, normal_space='OBJECT') * 2 - 1
    np.save(os.path.join(OUT, '%s_%d.npy' % (MODE, p)), denoise(col, alb, nor))
    np.save(os.path.join(OUT, '%s_%d_raw.npy' % (MODE, p)), col)
    print('page', p, 'done', round(time.time() - t0), 's', flush=True)
print('done', MODE, round(time.time() - t0), 's', flush=True)
