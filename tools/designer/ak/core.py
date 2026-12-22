"""Mesh container, materials with small generated detail textures, AO baking, Blender object creation and glb export."""
import bpy, os, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from .sdf import *
from . import rig as R, sdf as S
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(ROOT, 'assets', 'models')
CACHE = '/tmp/ak_tex'; os.makedirs(CACHE, exist_ok=True)

class M:
    """V verts, F faces (n,4; -1 in last column = triangle), mat per-face names, C vertex colour, W weights, uv per-corner optional, sharp: use face-angle smoothing"""
    def __init__(s, V, F, mat='Primary', C=None, W=None, mode='body', uv=None, N=None, sharp=None, tag=None):
        s.V = A(V, float); F = A(F, int); s.F = np.c_[F, -np.ones(len(F), int)] if F.shape[1] == 3 else F
        s.mat = np.array([mat] * len(s.F), object) if isinstance(mat, str) else A(mat, object)
        s.C = np.ones((len(s.V), 3)) if C is None else np.broadcast_to(A(C, float), (len(s.V), 3)).copy(); s.W = W; s.mode = mode; s.uv = uv; s.sharp = np.full(len(s.F), 50. if sharp is None else sharp); s.B = None; s.NN = None; s.CA = None
    def copy(s): import copy; return copy.deepcopy(s)
    def w(s):
        if s.W is None: s.W = R.weights(s.V, s.mode)
        return s.W
    def bind(s, **bones):                             # rigid / mixed binding
        s.W = np.zeros((len(s.V), len(R.NAMES)))
        for k, v in bones.items(): s.W[:, R.ID[k]] = v
        return s
    def stiffen(s): 
        """whole piece uses the average weight of its verts: rigid plate"""
        w = s.w().mean(0); s.W = np.broadcast_to(w, s.W.shape).copy(); return s
    def move(s, d): s.V = s.V + A(d, float); return s
    def xf(s, Rm, t=(0, 0, 0)): s.V = s.V @ A(Rm, float).T + A(t, float); return s if np.linalg.det(A(Rm, float)) > 0 else s.flip()
    def scale(s, k): s.V = s.V * A(k, float); return s
    def flip(s):
        q = s.F[:, 3] >= 0; F = s.F.copy(); F[q] = F[q][:, ::-1]; F[~q, :3] = F[~q][:, 2::-1]
        if s.uv is not None: u = s.uv.copy(); u[q] = u[q][:, ::-1]; u[~q, :3] = u[~q][:, 2::-1]; s.uv = u
        s.F = F; return s
    def mirror(s):
        o = s.copy(); o.V = o.V * v3(-1, 1, 1); o.flip()
        if o.W is not None:
            W = o.W.copy()
            for i, n in enumerate(R.NAMES):
                if n.endswith('_L'): j = R.ID[n[:-1] + 'R']; W[:, i], W[:, j] = o.W[:, j], o.W[:, i]
            o.W = W
        if o.B is not None: o.B = o.B * v3(-1, 1, 1)
        return o
    def tint(s, f): s.C = s.C * (f(s.V) if callable(f) else A(f, float)); return s
    def setmat(s, m, mask=None): 
        if mask is None: s.mat[:] = m
        else: s.mat[mask] = m
        return s
    def centers(s): f = s.F.copy(); f[f[:, 3] < 0, 3] = f[f[:, 3] < 0, 0]; return s.V[f].mean(1)
    def normals(s):
        f = s.F.copy(); t = f[:, 3] < 0; f[t, 3] = f[t, 2]; n = np.cross(s.V[f[:, 2]] - s.V[f[:, 0]], s.V[f[:, 3]] - s.V[f[:, 1]]); n[t] = np.cross(s.V[f[t, 1]] - s.V[f[t, 0]], s.V[f[t, 2]] - s.V[f[t, 0]])
        vn = np.zeros_like(s.V)
        for k in range(4): m = s.F[:, k] >= 0; np.add.at(vn, s.F[m, k], n[m])
        return unit(vn), unit(n)
    def keep(s, fmask):
        s.F = s.F[fmask]; s.mat = s.mat[fmask]; s.sharp = s.sharp[fmask]
        if s.uv is not None: s.uv = s.uv[fmask]
        u = np.unique(s.F[s.F >= 0]); m = np.full(len(s.V), -1); m[u] = np.arange(len(u)); s.F = np.where(s.F >= 0, m[s.F], -1); s.V = s.V[u]; s.C = s.C[u]
        if s.W is not None: s.W = s.W[u]
        if s.B is not None: s.B = s.B[u]
        if getattr(s, 'NN', None) is not None: s.NN = s.NN[u]
        if getattr(s, 'CA', None) is not None: s.CA = s.CA[u]
        return s
    def cut(s, f, smooth=True):
        """keep faces with f(center) > 0; boundary verts are slid onto f = 0 (clean hems)"""
        s.keep(f(s.centers()) > 0)
        if smooth:
            e = edges_of(s.F); e = np.sort(e, 1); k, c = np.unique(e, axis=0, return_counts=True); b = np.unique(k[c == 1]); L = np.linalg.norm(s.V[e[:, 0]] - s.V[e[:, 1]], axis=1).mean(); b = b[np.abs(f(s.V[b])) < L * 1.6]; P = s.V[b]
            if len(b):
                for _ in range(3):
                    g = np.stack([(f(P + np.eye(3)[i] * 1e-4) - f(P - np.eye(3)[i] * 1e-4)) / 2e-4 for i in range(3)], 1); st = g * (f(P) / (g * g).sum(1).clip(1e-3))[:, None]
                    l = np.linalg.norm(st, axis=1, keepdims=True); P = P - st * np.minimum(1, .02 / np.maximum(l, 1e-9))
                s.V[b] = P
        return s
    def solidify(s, t, rim_mat=None, inner=True):
        """give cloth thickness: outer surface stays, inner shell + rim added (t>0 inward)"""
        n, _ = s.normals(); k = len(s.V); e = []
        F = s.F
        for i in range(4):
            j = np.where((i == 3) | ((i == 2) & (F[:, 3] < 0)), 0, i + 1); ok = F[:, i] >= 0; e.append(np.stack([F[ok, i], F[ok, j[ok]]], 1))
        e = np.concatenate(e); code = np.sort(e, 1); _, inv, cnt = np.unique(code, axis=0, return_inverse=True, return_counts=True); b = e[cnt[inv.ravel()] == 1]
        o = s.copy(); o.V = s.V - n * t; o.flip(); r = M(np.concatenate([s.V, o.V]), np.stack([b[:, 1], b[:, 0], b[:, 0] + k, b[:, 1] + k], 1), rim_mat or 'x')
        if rim_mat is None: r.mat = np.array([s.mat[0]] * len(r.F), object)
        r.C = np.concatenate([s.C, s.C]); W = None if s.W is None else np.concatenate([s.W, s.W]); r.W = W; r.mode = s.mode; r.uv = None
        out = M(r.V, np.concatenate([s.F, o.F + np.where(o.F >= 0, k, 0), r.F]) if inner else np.concatenate([s.F, r.F]), 'x', r.C, W, s.mode)
        out.mat = np.concatenate([s.mat, o.mat, r.mat]) if inner else np.concatenate([s.mat, r.mat]); out.sharp = np.full(len(out.F), 50.)
        if s.B is not None: d = o.V - s.V; out.B = np.concatenate([s.B, s.B + d])
        if s.uv is not None:
            z = np.zeros((len(r.F), 4, 2)); out.uv = np.concatenate([s.uv, o.uv, z]) if inner else np.concatenate([s.uv, z])
        return out
    def largest(s, minfrac=.12):
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e = edges_of(s.F); n = len(s.V); _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False); c = np.bincount(l[s.F[:, 0]], minlength=l.max() + 1); return s.keep(c[l[s.F[:, 0]]] > c.max() * minfrac)
    def tris(s): return int((s.F[:, 3] >= 0).sum() * 2 + (s.F[:, 3] < 0).sum())
    def subdiv(s, n=1, crease=None):
        """Catmull-Clark through Blender (keeps colour, weights and material)"""
        ob = to_obj('tmp', s, None, plain=True); md = ob.modifiers.new('s', 'SUBSURF'); md.levels = n; md.render_levels = n; md.boundary_smooth = 'PRESERVE_CORNERS' if crease else 'ALL'
        return _from_eval(ob, s)
    def remesh_decimate(s, ratio):
        ob = to_obj('tmp', s, None, plain=True); md = ob.modifiers.new('s', 'DECIMATE'); md.ratio = ratio; o = _from_eval(ob, s); lo, hi = s.V.min(0) - .004, s.V.max(0) + .004; bad = ~(np.isfinite(o.V).all(1) & (o.V > lo).all(1) & (o.V < hi).all(1))
        if bad.any():                              # a degenerate quadric can throw a vertex away: put it back on its neighbours
            e = edges_of(o.F); e = np.r_[e, e[:, ::-1]]
            for i in np.nonzero(bad)[0]: k = e[e[:, 0] == i, 1]; k = k[~bad[k]]; o.V[i] = o.V[k].mean(0) if len(k) else s.V.mean(0)
        return o
def _from_eval(ob, s):
    dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh(); n = len(me.vertices); V = np.zeros(n * 3); me.vertices.foreach_get('co', V)
    ls = np.zeros(len(me.polygons), int); lt = ls.copy(); mi = ls.copy(); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); me.polygons.foreach_get('material_index', mi)
    li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); F = np.full((len(ls), 4), -1); 
    for k in range(4): m = lt > k; F[m, k] = li[ls[m] + k]
    names = [m.name for m in me.materials]; C = np.zeros(n * 4); me.attributes['Col'].data.foreach_get('color', C); o = M(V.reshape(-1, 3), F, 'x', C.reshape(-1, 4)[:, :3], None, s.mode); o.mat = np.array(names, object)[mi]; o.mat = np.array([str(x).split('.')[0] for x in o.mat], object)
    if s.W is not None:
        o.W = np.zeros((n, len(R.NAMES)))
        for i, v in enumerate(me.vertices):
            for g in v.groups: o.W[i, g.group] = g.weight
    me2 = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me2); return o
def join(ms):
    ms = [m for m in ms if m is not None and len(m.F)]; off = 0; Fs = []; anyW = True
    for m in ms: Fs.append(m.F + np.where(m.F >= 0, off, 0)); off += len(m.V)
    o = M(np.concatenate([m.V for m in ms]), np.concatenate(Fs), 'x', np.concatenate([m.C for m in ms]), np.concatenate([m.w() for m in ms])); o.mat = np.concatenate([m.mat for m in ms]); o.sharp = np.concatenate([m.sharp for m in ms])
    if any(m.uv is not None for m in ms): o.uv = np.concatenate([cube_uv(m) if m.uv is None else m.uv for m in ms])
    if any(getattr(m, 'NN', None) is not None for m in ms): o.NN = np.concatenate([m.NN if getattr(m, 'NN', None) is not None else m.normals()[0] for m in ms])
    if any(getattr(m, 'CA', None) is not None for m in ms): o.CA = np.concatenate([m.CA if getattr(m, 'CA', None) is not None else np.ones(len(m.V)) for m in ms])
    if any(m.B is not None for m in ms): o.B = np.concatenate([m.B if m.B is not None else R.build_deform(m.V, m.W) for m in ms])
    return o

# ---------------------------------------------------------------- detail textures (periodic, generated)
def _fn(n, lo, hi, seed, aniso=(1, 1)):
    r = np.random.RandomState(seed); f = np.fft.fft2(r.randn(n, n)); k = np.fft.fftfreq(n) * n; kx, ky = np.meshgrid(k * aniso[0], k * aniso[1]); q = np.hypot(kx, ky)
    m = np.exp(-(np.log((q + 1e-6) / np.sqrt(lo * hi)) / np.log(hi / lo) * 1.6) ** 2); h = np.real(np.fft.ifft2(f * m)); return h / h.std()
def _tex(name):
    n = 256; g = np.arange(n) / n * 2 * np.pi; X, Y = np.meshgrid(g, g); a = None
    if name == 'weave':
        c = 24; w = np.sin(X * c) * np.sin(Y * c); h = np.abs(np.sin(X * c / 1)) * (w > 0) + np.abs(np.sin(Y * c / 1)) * (w <= 0) + .25 * _fn(n, 20, 80, 1); amp = .55; a = .90 + .06 * (h - h.mean()) + .035 * _fn(n, 2, 8, 2)
    elif name == 'knit':
        c = 14; h = np.abs(np.sin(X * c + 1.1 * np.sin(Y * c * 2))) + .2 * _fn(n, 20, 80, 1); amp = .9; a = .9 + .12 * (h - h.mean())
    elif name == 'leather':
        h = -np.abs(_fn(n, 8, 24, 3)) * .8 + .3 * _fn(n, 30, 90, 4); amp = .8; a = .88 + .08 * h + .05 * _fn(n, 1, 5, 5)
    elif name == 'hammer':
        h = -np.maximum(0, _fn(n, 5, 12, 6)) + .10 * _fn(n, 40, 100, 7); amp = .8; a = .92 + .04 * _fn(n, 1, 6, 8) + .03 * h
    elif name == 'marble':
        w = _fn(n, 1, 5, 9); v = np.exp(-np.abs(_fn(n, 1, 7, 10) + .5 * _fn(n, 6, 24, 11)) * 9); h = .15 * _fn(n, 20, 90, 12) - .5 * v; amp = .35; a = .95 + .02 * w - .28 * v
    elif name == 'skin':
        h = .5 * _fn(n, 40, 110, 13) + .4 * _fn(n, 14, 40, 14); amp = .22; a = .965 + .012 * _fn(n, 3, 14, 15) + .010 * _fn(n, 30, 90, 16)
    elif name == 'hair':
        h = _fn(n, 10, 40, 17, (1, .03)); amp = .7; a = .82 + .10 * h
    elif name == 'fur':
        h = _fn(n, 10, 50, 18, (1, .22)); amp = 1.6; a = .82 + .11 * h
    elif name == 'rock':
        h = _fn(n, 2, 9, 19) * .8 + .6 * _fn(n, 9, 40, 20) + .3 * _fn(n, 40, 110, 21); amp = 1.0; a = .85 + .07 * h
    elif name == 'wood':
        h = _fn(n, 6, 40, 22, (1, .07)); amp = .9; a = .84 + .09 * h
    elif name == 'lamellar':
        nr, nc = 4, 6; u, v = X / (2 * np.pi) * nc, Y / (2 * np.pi) * nr; fu, fv = u % 1, v % 1; pl = np.clip(np.minimum(fu, 1 - fu) * 9, 0, 1) * np.clip((1 - fv) * 7, 0, 1); lace = np.exp(-((np.abs(fu - .5) - .22) / .085) ** 2) * (np.abs(((fv * 3) % 1) - .5) < .40); h = pl * (.75 + .5 * fv) + lace * .55; h = np.real(np.fft.ifft2(np.fft.fft2(h) * np.exp(-(np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n))) * 5) ** 2))) * 2.2; amp = .9; a = .30 + .42 * pl + .32 * lace + .02 * _fn(n, 8, 60, 40)
    elif name == 'quilt':
        u, v = (X + Y) / (2 * np.pi) * 4, (X - Y) / (2 * np.pi) * 4; h = np.abs(np.sin(np.pi * u)) ** .5 * np.abs(np.sin(np.pi * v)) ** .5 * 4 + .15 * _fn(n, 20, 80, 41); amp = 1.0; a = .84 + .04 * h
    elif name == 'brocade':
        r_ = np.hypot(((X / (2 * np.pi) * 3) % 1) - .5, ((Y / (2 * np.pi) * 3) % 1) - .5); r2 = np.hypot(((X / (2 * np.pi) * 3) % 1) - .40, ((Y / (2 * np.pi) * 3) % 1) - .5); mo = ((r_ < .24) & (r2 > .20)).astype(float); st = np.exp(-((np.abs(((X / (2 * np.pi) * 3 + .5) % 1) - .5) * np.abs(((Y / (2 * np.pi) * 3 + .5) % 1) - .5)) / .0016)) * (np.hypot(((X / (2 * np.pi) * 3 + .5) % 1) - .5, ((Y / (2 * np.pi) * 3 + .5) % 1) - .5) < .17); h = 1.6 * (mo + st) + .5 * np.sin(X * 40) * np.sin(Y * 40); amp = .7; a = .62 + .36 * np.clip(mo + st, 0, 1) + .02 * _fn(n, 20, 80, 42)
    elif name == 'denim':
        h = np.sin((X + Y) * 34) + .5 * _fn(n, 30, 100, 43); amp = .5; a = .86 + .05 * np.sin((X + Y) * 34) + .06 * _fn(n, 2, 10, 44)
    elif name == 'scratch':
        h = _fn(n, 20, 110, 23, (1, .03)) * .25 + .3 * _fn(n, 3, 10, 24); amp = .35; a = .93 + .035 * h
    a = np.clip(a, .3, 1); hn = h * amp * 1.6 / n * 40; dx = (np.roll(hn, -1, 1) - np.roll(hn, 1, 1)); dy = (np.roll(hn, -1, 0) - np.roll(hn, 1, 0)); N = np.stack([-dx, -dy, np.ones_like(dx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    from PIL import Image
    Image.fromarray(((N * .5 + .5) * 255 + .5).astype(np.uint8)).save(f'{CACHE}/{name}_n.jpg', quality=88); srgb = np.where(a < .0031, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
    Image.fromarray((np.repeat(srgb[..., None], 3, 2) * 255).astype(np.uint8)).save(f'{CACHE}/{name}_a.jpg', quality=88)
def tex(name, kind):
    p = f'{CACHE}/{name}_{kind}.jpg'
    if not os.path.exists(p): _tex(name)
    im = bpy.data.images.get(f'{name}_{kind}') or bpy.data.images.load(p); im.name = f'{name}_{kind}'
    if kind == 'n': im.colorspace_settings.name = 'Non-Color'
    return im
def srgb(h):
    if isinstance(h, str): h = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    h = A(h, float); return np.where(h < .04045, h / 12.92, ((h + .055) / 1.055) ** 2.4)
MATS = {}
SMOOTH = False      # True: one area weighted normal per vertex, so toon outlines never split at hard edges (characters, gear and weapons)
MORPHN = True
def mat(name, color, rough=.7, metal=0., detail=None, scale=.25, nstr=1., emit=None, estr=0., alpha=1., two=False):
    MATS[name] = dict(color=srgb(color), rough=rough, metal=metal, detail=detail, scale=scale, nstr=nstr, emit=None if emit is None else srgb(emit), estr=estr, alpha=alpha, two=two)
def base_mats():
    MATS.clear(); mat('Skin', '#d9a07c', .55, detail='skin', scale=.12); mat('Hair', '#5a3620', .52, detail='hair', scale=.10); mat('Eyes', '#4f7f8c', .12); mat('Accent', '#c9973f', .35, .9); mat('Cloth', '#46577a', .85, detail='weave', scale=.14)
    mat('EyeWhite', '#efe9e0', .15); mat('Pupil', '#0b0a0c', .06); mat('Lash', '#1c1210', .8); mat('Face', '#ffffff', .8); mat('HairTip', '#5a3620', .52)
def get_mat(name):
    m = bpy.data.materials.get(name)
    if m: return m
    d = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; m.use_backface_culling = not d['two']
    b.inputs['Roughness'].default_value = d['rough']; b.inputs['Metallic'].default_value = d['metal']; col = (*d['color'], 1); b.inputs['Base Color'].default_value = col
    if d['detail']:
        ta = nt.nodes.new('ShaderNodeTexImage'); ta.image = tex(d['detail'], 'a'); mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1
        nt.links.new(ta.outputs[0], mu.inputs[6]); mu.inputs[7].default_value = col; nt.links.new(mu.outputs[2], b.inputs['Base Color'])
        if not SMOOTH: tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = tex(d['detail'], 'n'); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = d['nstr']; nt.links.new(tn.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if d['emit'] is not None: b.inputs['Emission Color'].default_value = (*d['emit'], 1); b.inputs['Emission Strength'].default_value = d['estr']
    if d['alpha'] < 1: b.inputs['Alpha'].default_value = d['alpha']; m.blend_method = 'BLEND'
    return m
def cube_uv(s):
    _, n = s.normals(); a = np.abs(n).argmax(1); f = s.F.copy(); t = f[:, 3] < 0; f[t, 3] = f[t, 2]; P = s.V[f]; u = np.zeros((len(f), 4, 2))
    for ax, (i, j) in {0: (1, 2), 1: (0, 2), 2: (0, 1)}.items(): m = a == ax; u[m, :, 0] = P[m][:, :, i]; u[m, :, 1] = P[m][:, :, j]
    sc = np.array([MATS.get(x, {}).get('scale', .25) for x in s.mat]); return u / sc[:, None, None]

# ---------------------------------------------------------------- AO
def bake_ao(ms, others=(), dist=.12, rays=20, strength=.75, floor=.35, tintc=(1.0, .82, .74)):
    """darken vertex colours by ray-cast occlusion against all meshes given; coloured slightly warm in the creases"""
    allm = list(ms) + list(others); V = []; F = []; o = 0
    for m in allm:
        V.append(m.V); q = m.F + o
        F += [f if g >= 0 else f[:3] for f, g in zip(q.tolist(), m.F[:, 3].tolist())]
        o += len(m.V)
    bv = BVHTree.FromPolygons(np.concatenate(V).tolist(), F); i = np.arange(rays) + .5; ph = np.pi * (1 + 5 ** .5) * i; cz = np.sqrt(1 - i / rays * .95); sz = np.sqrt(1 - cz ** 2); D = np.stack([np.cos(ph) * sz, np.sin(ph) * sz, cz], 1)
    for m in ms:
        n, _ = m.normals(); t = unit(np.cross(n, np.where(np.abs(n[:, [2]]) < .9, [[0, 0, 1.]], [[1., 0, 0]]))); b = np.cross(n, t); occ = np.zeros(len(m.V)); P = m.V + n * .0035
        for k in range(len(P)):
            p = Vector(P[k]); s = 0
            for d in D @ np.stack([t[k], b[k], n[k]]):
                h = bv.ray_cast(p, Vector(d), dist)[3]
                if h is not None: s += 1 - (h / dist) * .6
            occ[k] = s / rays
        occ = laplace(occ, m.F, 2, .5); a = np.clip(1 - strength * occ * 1.25, floor, 1); m.C = m.C * (1 - (1 - a)[:, None] * A([1.0, 1.0, 1.0]) * (2 - A(tintc)) / 1.05).clip(.12, 1)
    return ms

# ---------------------------------------------------------------- Blender objects
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); base_mats(); bpy.context.scene.render.fps = 30
def make_rig(bones=None, name='Rig'):
    a = bpy.data.armatures.new(name); ob = bpy.data.objects.new(name, a); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t, z in (bones or R.BONES_P):
        e = a.edit_bones.new(n); e.head = h; e.tail = t; e.align_roll(Vector(z)); e.use_deform = True
        if p: e.parent = a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return ob
def to_obj(name, m, arm, build=None, plain=False, bnames=None, weights=True, keys=None):
    VV = m.V
    if bnames is None and arm is not None and not plain:            # shared figure -> anime proportions
        Wp = R.norm4(m.w()); VV = R.prop(m.V, Wp); build = None if build is None else R.prop(build, Wp); keys = {a: R.prop(b, Wp) for a, b in (keys or {}).items()}
    me = bpy.data.meshes.new(name); nq = m.F[:, 3] >= 0; lt = np.where(nq, 4, 3); ls = np.r_[0, np.cumsum(lt)[:-1]]; li = m.F[m.F >= 0]
    me.vertices.add(len(m.V)); me.vertices.foreach_set('co', VV.ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li); me.polygons.add(len(m.F)); me.polygons.foreach_set('loop_start', ls); me.polygons.foreach_set('loop_total', lt)
    names = list(dict.fromkeys(m.mat)); 
    for n in names: me.materials.append(get_mat(n) if not plain else (bpy.data.materials.get(n) or (get_mat(n) if n in MATS else bpy.data.materials.new(n))))
    ix = {n: i for i, n in enumerate(names)}; me.polygons.foreach_set('material_index', [ix[x] for x in m.mat]); me.polygons.foreach_set('use_smooth', np.ones(len(m.F), bool)); me.update(calc_edges=True); me.validate(clean_customdata=False)
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[m.C, np.ones(len(m.V)) if getattr(m, 'CA', None) is None else m.CA].ravel()); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    if not plain:
        uv = cube_uv(m) if m.uv is None else m.uv; ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', uv[m.F >= 0].ravel())
        nn = getattr(m, 'NN', None)
        if nn is None and SMOOTH: nn = m.normals()[0]
        if nn is not None: me.use_auto_smooth = True; me.auto_smooth_angle = math.pi; me.normals_split_custom_set_from_vertices(nn.tolist())
        elif m.sharp.min() < 180:
            me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(float(m.sharp.min()) if np.ptp(m.sharp) == 0 else 50)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); bn = bnames or R.NAMES
    if m.W is not None or not plain and weights:
        W = m.w() if bnames is None else m.W
        if not plain: W = R.norm4(W)
        for i, n in enumerate(bn):
            g = ob.vertex_groups.new(name=n); k = np.nonzero(W[:, i] > 0)[0]
            for val in (np.unique(np.round(W[k, i], 3)) if len(k) else ()):
                kk = k[np.round(W[k, i], 3) == val]; g.add(kk.tolist(), float(val), 'REPLACE')
    if build is not None:
        ob.shape_key_add(name='Basis'); sk = ob.shape_key_add(name='build'); sk.data.foreach_set('co', build.ravel()); sk.value = 0
        for kn, kv in (keys or {}).items(): k2 = ob.shape_key_add(name=kn); k2.data.foreach_set('co', kv.ravel()); k2.value = 0
    if arm: ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    return ob
def skinned(name, m, arm):
    b = m.B if m.B is not None else R.build_deform(m.V, m.w()); return to_obj(name, m, arm, b)
def export(path, anims=False):
    path = path if path.startswith('/') else os.path.join(OUT, path); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_skins=True, export_morph=True, export_morph_normal=MORPHN, export_colors=True, export_animations=anims,
        export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_range=False, export_def_bones=False, export_influence_nb=4, export_all_influences=False, export_image_format='AUTO', export_jpeg_quality=88, export_tangents=False, export_optimize_animation_size=True, export_rest_position_armature=True, export_nla_strips=False)
    print('EXPORT', os.path.relpath(path, OUT), os.path.getsize(path) // 1024, 'KB', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'tris'); return path

# ---------------------------------------------------------------- parametric helpers
def grid(P, closed_u=False, closed_v=False, mat='Primary', uv=None, **k):
    """P (nu,nv,3) -> quad sheet. outward = du x dv"""
    nu, nv = P.shape[:2]; I = np.arange(nu * nv).reshape(nu, nv); a = I if not closed_u else np.r_[I, I[:1]]; a = a if not closed_v else np.c_[a, a[:, :1]]
    F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4); U = None
    if uv is not None:
        mu, mv = a.shape; uu, vv = np.meshgrid(np.linspace(0, uv[0], mu), np.linspace(0, uv[1], mv), indexing='ij'); Q = np.stack([uu, vv], -1); U = np.stack([Q[:-1, :-1], Q[1:, :-1], Q[1:, 1:], Q[:-1, 1:]], 2).reshape(-1, 4, 2)
    return M(P.reshape(-1, 3), F, mat, uv=U, **k)
def frames(C, up=None):
    """parallel transport frames along a curve"""
    T = np.gradient(C, axis=0); T = unit(T); n = np.zeros_like(C); u = A(up, float) if up is not None else (v3(0, 0, 1) if abs(T[0][2]) < .9 else v3(1, 0, 0)); u = unit(u - (u @ T[0]) * T[0])
    for i in range(len(C)): u = unit(u - (u @ T[i]) * T[i]); n[i] = u
    return T, n, np.cross(T, n)
def resample(C, n, tens=None):
    from scipy.interpolate import CubicSpline, PchipInterpolator
    C = A(C, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d /= d[-1]; return (CubicSpline(d, C) if len(C) > 2 else (lambda t: C[0] + (C[1] - C[0]) * t[:, None]))(np.linspace(0, 1, n))
def tube(C, r, seg=8, mat='Primary', n=None, up=None, flat=1.0, caps=True, closed=False, uv=None, prof=None, **k):
    """swept tube along control points C; r scalar/array of radii; flat = second-axis ratio (scalar/array); prof = (seg,2) custom profile"""
    C = resample(C, n) if n else A(C, float); m = len(C); r = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)); fl = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(flat))), np.atleast_1d(flat))
    if closed: Cc = np.r_[C[-3:], C, C[:3]]; T, a, b = frames(Cc, up); T, a, b = T[3:-3], a[3:-3], b[3:-3]
    else: T, a, b = frames(C, up)
    if prof is None: g = np.arange(seg) / seg * 2 * np.pi; prof = np.stack([np.cos(g), np.sin(g)], 1)
    prof = A(prof, float); P = C[:, None] + (prof[None, :, :1] * a[:, None] + prof[None, :, 1:] * b[:, None] * fl[:, None, None]) * r[:, None, None]
    s = grid(P, closed_u=closed, closed_v=True, mat=mat, uv=uv, **k).flip()
    if caps and not closed:
        ns = len(prof); V = np.r_[s.V, [C[0] - T[0] * r[0] * .5, C[-1] + T[-1] * r[-1] * .5]]; i = np.arange(ns); j = (i + 1) % ns; e = (m - 1) * ns; a0 = m * ns
        cf = np.r_[np.c_[np.full(ns, a0), j, i, np.full(ns, -1)], np.c_[np.full(ns, a0 + 1), e + i, e + j, np.full(ns, -1)]]; uvn = None if s.uv is None else np.concatenate([s.uv, np.zeros((len(cf), 4, 2))])
        o = M(V, np.r_[s.F, cf], mat, uv=uvn, **k); s = o
    return s.fixout()
def _fixout(s):
    """flip if the closed mesh has negative volume"""
    f = s.F.copy(); t = f[:, 3] < 0; f[t, 3] = f[t, 2]; c = s.V.mean(0); a, b, cc, d = [s.V[f[:, i]] - c for i in range(4)]; vol = (np.cross(a, b) * cc).sum() + (np.cross(a, cc) * d).sum(); return s.flip() if vol < 0 else s
M.fixout = _fixout
def lathe(prof, seg=24, mat='Metal', c=(0, 0, 0), ax=None, uv=None, **k):
    """prof [(r,z)] bottom->top; revolve round z (or ax)"""
    prof = A(prof, float); g = np.arange(seg) / seg * 2 * np.pi; P = np.stack([prof[:, None, 0] * np.cos(g), prof[:, None, 0] * np.sin(g), np.repeat(prof[:, None, 1], seg, 1)], -1); s = grid(P, closed_v=True, mat=mat, uv=uv, **k).fixout()
    if ax is not None: s.xf(basis(ax))
    return s.move(c)
def basis(z, x=None):
    z = unit(z); x = (v3(1, 0, 0) if abs(z[0]) < .9 else v3(0, 1, 0)) if x is None else A(x, float); x = unit(x - (x @ z) * z); return np.stack([x, np.cross(z, x), z], 1)
def plate(outline, t, bevel=.003, mat='Metal', dome=0., n_in=2, **k):
    """bevelled solid from a 2D closed outline (n,2) in the XY plane, extruded in z with rounded edges; dome lifts the centre"""
    o = A(outline, float); c = o.mean(0); T = np.roll(o, -1, 0) - np.roll(o, 1, 0); nn = unit(np.stack([T[:, 1], -T[:, 0]], 1)); 
    if ((o - c) * nn).sum() < 0: nn = -nn
    rings = [(o - nn * bevel, 0), (o - nn * bevel * .3, bevel * .3), (o, bevel), (o, t - bevel), (o - nn * bevel * .3, t - bevel * .3), (o - nn * bevel, t)]
    L = [np.c_[r, np.full(len(o), z)] for r, z in rings]; inn = o - nn * bevel; n = len(o)
    for i in range(1, n_in + 1): f = 1 - i / (n_in + .5); L.append(np.c_[c + (inn - c) * f, np.full(n, t + dome * (1 - f * f))])
    P = np.array(L); s = grid(P, closed_v=True, mat=mat); V = np.r_[s.V, [[*c, t + dome], [*c, 0]]]; i = np.arange(n); j = (i + 1) % n; e = (len(L) - 1) * n; 
    F = np.r_[s.F, np.c_[np.full(n, len(s.V)), e + j, e + i, np.full(n, -1)], np.c_[np.full(n, len(s.V) + 1), i, j, np.full(n, -1)]]
    return M(V, F, mat, sharp=35., **k).fixout()
