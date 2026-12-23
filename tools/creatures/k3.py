"""Creature kit v3 (grounded high fantasy). Blender space: Z up, model faces -Y, its left = +X, metres. Runs inside Blender (bpy only for decimation, scans and ray casts), writes the .glb itself.
G = one piece of surface with one material: v f n uv c w. Two colour modes:
  own textures (names in MAT):  c = rgb multiplier (paint x ambient occlusion)
  Slot.surface (mats.gd SURF):  c = (ambient occlusion, edge wear, dirt), uv in metres"""
import sys, os, json, struct, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from kit import *
import kit as K
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.spatial import cKDTree
SRC = '/home/claude/src/creatures/'; UPZ = v3(0, 0, 1)
def ssm(a, b, x): return sstep(a, b, x)
def norm3(p, e=1.): return np.linalg.norm(p, axis=-1)
# ------------------------------------------------------------------ surface
class G:
    def __init__(s, v, f, mat='Body', n=None, uv=None, c=None, w=None, card=False, base=None):
        s.v = A(v, float).reshape(-1, 3); s.f = A(f, int).reshape(-1, 3); s.mat = mat; s.n = n; k = len(s.v); s.uv = np.zeros((k, 2)) if uv is None else A(uv, float); s.c = np.ones((k, 3)) if c is None else np.broadcast_to(A(c, float), (k, 3)).copy(); s.w = w; s.card = card; s.base = base; s.key = np.arange(k); s.aok = 1.; s.done = False
        if n is None: s.renorm()
    def copy(s): import copy; return copy.deepcopy(s)
    def renorm(s, ang=None):
        n = np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]); o = np.zeros((s.key.max() + 1, 3))
        for k in range(3): np.add.at(o, s.key[s.f[:, k]], n)
        s.n = unit(o)[s.key]; return s
    def sub(s, i, f):
        """vertices i (with repeats) and new faces"""
        o = G(s.v[i], f, s.mat, s.n[i], s.uv[i], s.c[i], None if s.w is None else s.w[i], s.card, None if s.base is None else s.base[i]); o.key = np.unique(s.key[i], return_inverse=True)[1]; o.aok = s.aok; o.done = s.done; return o
    def keep(s, m): u, inv = np.unique(s.f[m], return_inverse=True); return s.sub(u, inv.reshape(-1, 3))
    def split(s, mask, mat): a, b = s.keep(~mask), s.keep(mask); b.mat = mat; return a, b
    def cen(s): return s.v[s.f].mean(1)
    def flat(s):
        """hard edges"""
        i = s.f.ravel(); o = s.sub(i, np.arange(len(i)).reshape(-1, 3)); o.key = np.arange(len(i)); return o.renorm()
    def crease(s, deg=35):
        """split normals where faces meet at more than deg"""
        fn = unit(np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]])); ar = np.linalg.norm(np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]), axis=1); m = len(s.f); K_ = s.key[s.f].ravel(); fi = np.repeat(np.arange(m), 3); o = np.argsort(K_, kind='stable'); st = np.r_[0, np.nonzero(np.diff(K_[o]))[0] + 1, len(o)]; N = np.zeros((m * 3, 3)); ct = math.cos(math.radians(deg))
        for a, b in zip(st[:-1], st[1:]): j = o[a:b]; q = fn[fi[j]]; g = (q @ q.T > ct) * ar[fi[j]][None]; N[j] = g @ q
        r = s.sub(s.f.ravel(), np.arange(m * 3).reshape(-1, 3)); r.n = unit(N); q = np.round(np.c_[r.v * 1e5, r.n * 50, r.uv * 1e4]).astype(np.int64); _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); o = r.sub(i, inv[r.f]); return o
    def move(s, *d): s.v = s.v + A(d[0] if len(d) == 1 else d, float); return s
    def xf(s, R, t=(0, 0, 0), k=1.):
        R = A(R, float) * k; s.v = s.v @ R.T + A(t, float); s.n = unit(s.n @ np.linalg.inv(R)); s.f = s.f if np.linalg.det(R) > 0 else s.f[:, ::-1].copy(); return s
    def scale(s, k): k = np.broadcast_to(A(k, float), 3); return s.xf(np.diag(k))
    def rot(s, p=0, y=0, r=0, c=(0, 0, 0)): c = A(c, float); s.v = s.v - c; return s.xf(E(p, y, r), c)
    def warp(s, fn): s.v = fn(s.v); return s.renorm()
    def mirror(s, rig=None):
        o = s.copy(); m = v3(-1, 1, 1); o.v = o.v * m; o.n = o.n * m; o.f = o.f[:, ::-1].copy()
        if o.w is not None and rig: o.w = s.w[:, [rig.id[rig.mir(n)] for n in rig.names]]
        return o
    def paint(s, fn): s.c = s.c * np.broadcast_to(fn(s.v, s.n) if callable(fn) else A(fn, float), s.c.shape); return s
    def m(s, name): s.mat = name; return s
    def noao(s, k=0.): s.aok = k; return s
def gm(m, mat=None):
    """kit.Mesh -> G"""
    m.norm(); return G(m.V, m.F, mat or str(m.mat[0]), m.N.copy())
def cat(gs):
    gs = [g for g in gs if g is not None and len(g.f)]; o = 0; F, KY = [], []; ko = 0
    for g in gs: F.append(g.f + o); KY.append(g.key + ko); o += len(g.v); ko += g.key.max() + 1
    c = np.concatenate; r = G(c([g.v for g in gs]), c(F), gs[0].mat, c([g.n for g in gs]), c([g.uv for g in gs]), c([g.c for g in gs]), c([g.w for g in gs]) if all(g.w is not None for g in gs) else None, gs[0].card); r.key = c(KY); r.aok = gs[0].aok; return r
# ------------------------------------------------------------------ distance fields
def pch(x, y, t):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(x, A(y, float), axis=0)(np.clip(t, x[0], x[-1]))
class Sweep:
    """organic tube: C control points, R rows (side, top, bottom[, squareness]) half widths in the frame of `up`"""
    def __init__(s, C, R, up=UPZ, m=72, cap=1.):
        C = A(C, float); R = A(R, float); R = R[:, None] * np.ones(3) if R.ndim == 1 else R; R = np.c_[R, R[:, 1]] if R.shape[1] == 2 else R; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d /= d[-1]; t = np.linspace(0, 1, m); s.C = resample(C, m); s.R = pch(d, R, t); s.T = unit(np.gradient(s.C, axis=0)); up = A(up, float); U = np.zeros_like(s.C); u = up if up.ndim == 1 else None
        for i in range(m): q = up if up.ndim == 1 else up[min(len(up) - 1, int(round(t[i] * (len(up) - 1))))]; q = q - (q @ s.T[i]) * s.T[i]; U[i] = unit(q)
        s.U = U; s.S = np.cross(U, s.T); s.kd = cKDTree(s.C); s.cap = cap; s.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.C, axis=0), axis=1))]; s.t = t
    def param(s, P):
        i = s.kd.query(P)[1]; n = len(s.C); best = np.full(len(P), 1e9); B = np.zeros(len(P))
        for a in (np.clip(i - 1, 0, n - 2), np.clip(i, 0, n - 2)):
            ab = s.C[a + 1] - s.C[a]; q = np.clip(((P - s.C[a]) * ab).sum(1) / (ab * ab).sum(1), 0, 1); d = ((P - s.C[a] - ab * q[:, None]) ** 2).sum(1); k = d < best; best[k] = d[k]; B[k] = (a + q)[k]
        return B
    def fr(s, b): i = np.minimum(b.astype(int), len(s.C) - 2); f = (b - i)[:, None]; g = lambda X: X[i] * (1 - f) + X[i + 1] * f; return g(s.C), unit(g(s.T)), unit(g(s.U)), unit(g(s.S)), g(s.R)
    def __call__(s, P):
        c, T, U, S, R = s.fr(s.param(P)); q = P - c; x, y, a = (q * S).sum(1), (q * U).sum(1), (q * T).sum(1); rx = R[:, 0]; ry = np.where(y > 0, R[:, 1], R[:, 2]); ra = np.minimum(rx, ry) * s.cap; k0 = np.sqrt((x / rx) ** 2 + (y / ry) ** 2 + (a / ra) ** 2); k1 = np.sqrt((x / rx ** 2) ** 2 + (y / ry ** 2) ** 2 + (a / ra ** 2) ** 2); return np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -np.minimum(rx, ry))
    def at(s, t, ang=0., off=0.):
        """point and normal on the surface; ang 0 = up, 90 = side"""
        c, T, U, S, R = [x[0] for x in s.fr(A([t * (len(s.C) - 1)], float))]; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); ry = R[1] if ca > 0 else R[2]; k = 1 / math.hypot(ca / ry, sa / R[0]); d = U * ca + S * sa; n = unit(U * ca / ry ** 2 + S * sa / R[0] ** 2); return c + d * (k + off), n
def sm(ds, k):
    d = ds[0]
    for x in ds[1:]: d = smin(d, x, k)
    return d
def lim(P, pts, r=None): pts = A(pts, float); return pts.min(0), pts.max(0)
def scan_load(name, dec=None):
    """triangles of a Poly Haven model in Blender axes (Z up)"""
    c = SRC + 'sdf/%s_%s.npz' % (name, dec); os.makedirs(SRC + 'sdf', exist_ok=True)
    if not os.path.exists(c):
        bpy.ops.import_scene.gltf(filepath=SRC + f'ph/{name}/{name}.gltf'); V, F = [], []; o = 0; dg = bpy.context.evaluated_depsgraph_get()
        for ob in list(bpy.context.selected_objects):
            if ob.type == 'MESH':
                me = ob.data; me.calc_loop_triangles(); v = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', v); f = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', f); V.append(v.reshape(-1, 3) @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]); F.append(f.reshape(-1, 3) + o); o += len(V[-1])
        for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
        V, F = np.concatenate(V), np.concatenate(F); m = weld(Mesh(V, F), 1e-5); V, F = m.V, m.F
        if dec: V, F = decimate(Mesh(V, F), dec)
        np.savez(c, V=V, F=F)
    d = np.load(c); return d['V'], d['F']
def comps(V, F):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(V); return connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)), False)[1]
class MeshSDF:
    """a scan (already placed) as a distance field on a cached grid"""
    def __init__(s, V, F, h, pad=.12, tag=None, close=0):
        import hashlib; tg = SRC + 'sdf/g_%s.npz' % hashlib.md5(V.tobytes() + F.tobytes() + str((h, pad, close)).encode()).hexdigest()[:16]; os.makedirs(SRC + 'sdf', exist_ok=True)
        if not os.path.exists(tg):
            b = BVHTree.FromPolygons(V.tolist(), F.tolist()); lo, hi = V.min(0) - pad, V.max(0) + pad; ax = [np.arange(lo[k], hi[k] + h, h) for k in range(3)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); D = np.zeros(len(P), np.float32); fn = b.find_nearest; kd = cKDTree(V); far = kd.query(P)[0]
            for i, p in enumerate(P.tolist()):
                q, n, j, d = fn(p); D[i] = d if (p[0] - q[0]) * n[0] + (p[1] - q[1]) * n[1] + (p[2] - q[2]) * n[2] > 0 else -d
            np.savez(tg, D=D.reshape([len(a) for a in ax]), lo=lo, h=h)
        z = np.load(tg); s.D, s.lo, s.h = z['D'], z['lo'], float(z['h']); s.hi = s.lo + (A(s.D.shape) - 1) * s.h
    def __call__(s, P):
        from scipy.ndimage import map_coordinates
        Q = np.clip(P, s.lo, s.hi); return map_coordinates(s.D, ((Q - s.lo) / s.h).T, order=1, mode='nearest') + np.linalg.norm(P - Q, axis=1)
def sdf(f, lo, hi, h, dec=None, mat='Body', relax=2): return gm(body(f, v3(*lo), v3(*hi), h, 'x', dec, relax), mat)
def deci(g, ratio, pass_n=True):
    V, F = decimate(Mesh(g.v, g.f), ratio); o = G(V, F, g.mat); t = cKDTree(g.v)
    if pass_n: i = t.query(V)[1]; o.n = unit(o.n + g.n[i] * 1.5)
    if g.w is not None: d, i = t.query(V, k=3); w = 1 / (d + 1e-5); o.w = (g.w[i] * w[..., None]).sum(1) / w.sum(1)[:, None]
    return o
# ------------------------------------------------------------------ UVs
def uvbox(g, tile=1., off=(0, 0), rot=0):
    """box projection, seams split; tile = metres per picture. v = -z on the sides"""
    fn = np.cross(g.v[g.f[:, 1]] - g.v[g.f[:, 0]], g.v[g.f[:, 2]] - g.v[g.f[:, 0]]); a = np.abs(unit(fn)) * [1, 1, .9]; ax = a.argmax(1); k = (g.f + ax[:, None] * len(g.v)).ravel(); u, inv = np.unique(k, return_inverse=True); i, q = u % len(g.v), u // len(g.v); o = g.sub(i, inv.reshape(-1, 3)); P = o.v; o.uv = np.where((q == 0)[:, None], np.stack([P[:, 1], -P[:, 2]], 1), np.where((q == 1)[:, None], np.stack([P[:, 0] + .37, -P[:, 2] + .21], 1), np.stack([P[:, 0] + .61, P[:, 1]], 1))) / tile + A(off, float); return o
def uvflow(g, charts, tile=1., uk=1., vk=1.):
    """charts: [(points along the hair direction, seam-opposite direction[, radius weight])]: unrolls each face round its nearest line. u round, v along, in pictures"""
    C = []; ce = g.cen(); best = np.full(len(g.f), 1e9); pick = np.zeros(len(g.f), int)
    for j, ch in enumerate(charts):
        sw = Sweep(ch[0], np.ones((len(ch[0]), 3)), ch[1]); C.append(sw); b = sw.param(ce); d = np.linalg.norm(ce - sw.fr(b)[0], axis=1) / (ch[2] if len(ch) > 2 else 1); k = d < best; best[k] = d[k]; pick[k] = j
    # let small islands join their neighbours
    adj = {}; from collections import Counter
    for _ in range(2):
        vv = [[] for _ in range(g.key.max() + 1)]
        vp = np.zeros((g.key.max() + 1, len(charts))); [np.add.at(vp, (g.key[g.f[:, k]], pick), 1) for k in range(3)]; pick = (vp[g.key[g.f]].sum(1) + np.eye(len(charts))[pick] * 2).argmax(1)
    out = []
    for j, sw in enumerate(C):
        if not (pick == j).any(): continue
        q = g.keep(pick == j); b = sw.param(q.v); c, T, U, S, _ = sw.fr(b); r = q.v - c; x, y = (r * S).sum(1), (r * U).sum(1); an = np.arctan2(x, y); rr = np.hypot(x, y); n = len(sw.C); bi = np.clip(b.round().astype(int), 0, n - 1); R_ = np.bincount(bi, rr, n) / np.maximum(np.bincount(bi, minlength=n), 1); ok = np.bincount(bi, minlength=n) > 0; R_ = np.interp(np.arange(n), np.nonzero(ok)[0], R_[ok]); from scipy.ndimage import gaussian_filter1d; R_ = gaussian_filter1d(R_, 5, mode='nearest'); R_ = R_ * .4 + R_.mean() * .6
        L = np.interp(b, np.arange(n), sw.L); fa = an[q.f]; wr = (np.ptp(fa, axis=1) > pi); wf = wr[:, None] & (fa < 0); k = (q.f + wf * len(q.v)).ravel(); u, inv = np.unique(k, return_inverse=True); i, h = u % len(q.v), u // len(q.v); o = q.sub(i, inv.reshape(-1, 3)); o.key = q.key[i]; o.uv = np.stack([(an[i] + h * 2 * pi) * np.interp(b[i], np.arange(n), R_) * uk / tile + j * .37, L[i] * vk / tile + j * .19], 1); out.append(o)
    r = cat(out); return r
def uvsoft(g, tile=1.): return uvbox(g, tile)
# ------------------------------------------------------------------ cards: feathers, fur, leaves
def cards(p, d, n, L, W, mat, col, ncol=8, nx=2, ny=4, bend=.15, cup=.18, rgb=1., root=.5, tipc=1., nmix=.5, raise_=0., side=0., vr=(0, 1), rs=None, w=None, flip=True, base=None):
    """k strips. p root, d direction, n facing; bend: tip sinks towards the body (part of L), raise_: root angle away from it; side: sideways curve; root: brightness at the root"""
    p = A(p, float).reshape(-1, 3); k = len(p); rs = rs or np.random.RandomState(1); br = lambda x, m=None: np.broadcast_to(A(x, float), (k,) if m is None else (k, m)); d = unit(br(d, 3)); n = br(n, 3); n = unit(n - (n * d).sum(1, keepdims=True) * d); s = np.cross(d, n); L, W, bend, cup, raise_, side, col = br(L), br(W), br(bend), br(0. if nx == 1 else cup), br(raise_), br(side), br(col).astype(int); t = np.linspace(0, 1, ny + 1); x = np.linspace(-1, 1, nx + 1)
    T, X = [q.ravel() for q in np.meshgrid(t, x, indexing='ij')]; m = len(T); al = (T - .25 * np.abs(bend)[:, None] * T ** 3) * L[:, None]; h = (raise_[:, None] * T - bend[:, None] * T ** 2) * L[:, None] - (cup * W)[:, None] * X ** 2; sd = W[:, None] * X * .5 * 1. + side[:, None] * L[:, None] * T ** 2
    V = p[:, None] + d[:, None] * al[..., None] + n[:, None] * h[..., None] + s[:, None] * sd[..., None]; gi = np.arange(m).reshape(ny + 1, nx + 1); a, b, c_, e = [q.ravel() for q in (gi[:-1, :-1], gi[:-1, 1:], gi[1:, 1:], gi[1:, :-1])]; f = np.r_[np.stack([a, b, c_], 1), np.stack([a, c_, e], 1)]; F = (f[None] + (np.arange(k) * m)[:, None, None]).reshape(-1, 3)
    fl = np.where(rs.rand(k) < .5, -1., 1.) if flip else np.ones(k); U = (col[:, None] + .5 + .5 * X[None] * fl[:, None] * .985) / ncol; vv = vr[0] + (vr[1] - vr[0]) * np.broadcast_to(T, (k, m)); g = G(V.reshape(-1, 3), F, mat, uv=np.stack([U, vv], -1).reshape(-1, 2), card=True); fc = (g.n.reshape(k, m, 3) * n[:, None]).sum(-1).mean(1) < 0
    if fc.any(): g.f[np.repeat(fc, len(f))] = g.f[np.repeat(fc, len(f))][:, ::-1]; g.renorm()
    g.n = unit(g.n * (1 - nmix) + np.repeat(n, m, 0) * nmix); rgb = np.broadcast_to(A(rgb, float), (k, 3)) if np.ndim(rgb) else np.full((k, 3), float(rgb)); sh = (root + (1 - root) * ssm(0, .45, T))[None, :, None] * (1 + (A(tipc, float) - 1) * ssm(.55, 1, T)[:, None])[None]; g.c = (rgb[:, None] * sh).reshape(-1, 3); g.base = np.repeat(p if base is None else base, m, 0)
    if w is not None: g.w = np.repeat(w, m, 0)
    g.per = m; return g
def scatter(g, s, mask=None, rs=None, dens=9):
    """evenly spaced points on g, s = spacing (number or function of points). returns points, normals, weights"""
    rs = rs or np.random.RandomState(3); a = np.linalg.norm(np.cross(g.v[g.f[:, 1]] - g.v[g.f[:, 0]], g.v[g.f[:, 2]] - g.v[g.f[:, 0]]), axis=1) / 2; c = g.cen()
    if mask is not None: a = a * (mask(c) > 0)
    sf = (lambda P: np.full(len(P), float(s))) if not callable(s) else s; e = a / sf(c) ** 2; N = int(e.sum() * dens); i = rs.choice(len(a), N, p=e / e.sum()); r = rs.rand(N, 2); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); b = np.c_[1 - r.sum(1), r]; P = (g.v[g.f[i]] * b[..., None]).sum(1); Nn = unit((g.n[g.f[i]] * b[..., None]).sum(1)); W = None if g.w is None else (g.w[g.f[i]] * b[..., None]).sum(1); S = sf(P); kd = cKDTree(P); al = np.ones(N, bool); ok = []
    for j in range(N):
        if al[j]: ok.append(j); q = kd.query_ball_point(P[j], S[j]); al[q] = False
    ok = A(ok); return P[ok], Nn[ok], None if W is None else W[ok]
def coat(g, s, L, W, flow, mat, cols, ncol=8, mask=None, rgb=None, rs=None, jit=.12, lift=.0, raise_=.15, bend=.07, **k):
    """cover g with cards that lie along flow(P). L, W numbers or functions of P"""
    rs = rs or np.random.RandomState(5); P, N, Wt = scatter(g, s, mask, rs); n = len(P); q = lambda x: x(P) if callable(x) else np.full(n, float(x)); d = flow(P) if callable(flow) else np.repeat(A(flow, float)[None], n, 0); d = unit(d - (d * N).sum(1, keepdims=True) * N) + rs.randn(n, 3) * jit; d = unit(d - (d * N).sum(1, keepdims=True) * N); L, W = q(L) * (1 + .13 * rs.randn(n)).clip(.6, 1.4), q(W) * (1 + .1 * rs.randn(n)).clip(.7, 1.3); c = rgb(P, N) if callable(rgb) else (np.ones((n, 3)) if rgb is None else np.repeat(A(rgb, float).reshape(1, -1) * np.ones(3), n, 0)); c = c * (1 + .10 * rs.randn(n, 1)).clip(.6, 1.35); return cards(P + N * lift, d, N, L, W, mat, rs.choice(cols, n), ncol, rgb=c, raise_=q(raise_), bend=q(bend), rs=rs, w=Wt, base=P + N * .01, **k)
def stamp(proto, P, X, Nn, S, w=None, rs=None):
    """copies of a small G (root at 0, +y along, +z facing) at points P with direction X, normal N, scale S (k or k,3)"""
    P = A(P, float).reshape(-1, 3); k = len(P); m = len(proto.v); X = unit(np.broadcast_to(X, (k, 3))); Nn = np.broadcast_to(Nn, (k, 3)); Nn = unit(Nn - (Nn * X).sum(1, keepdims=True) * X); R = np.stack([np.cross(X, Nn), X, Nn], 2); S = A(S, float); S = np.broadcast_to(S[:, None] if S.ndim == 1 else S, (k, 3)); V = np.einsum('kij,kmj->kmi', R, proto.v[None] * S[:, None]) + P[:, None]; N = unit(np.einsum('kij,kmj->kmi', R, proto.n[None] / S[:, None])); F = (proto.f[None] + (np.arange(k) * m)[:, None, None]).reshape(-1, 3); g = G(V.reshape(-1, 3), F, proto.mat, N.reshape(-1, 3), (proto.uv[None] * S[:, None, :2]).reshape(-1, 2), np.tile(proto.c, (k, 1))); g.key = (proto.key[None] + (np.arange(k) * (proto.key.max() + 1))[:, None]).ravel()
    if w is not None: g.w = np.repeat(w, m, 0)
    g.per = m; return g
def eyeball(c, r, look, which=0, mat='Eye', up=UPZ, n=10):
    """small wet eye: sphere with a picture of the iris on the front. which = 0 amber, 1 pale slit, 2 dark, 3 ember"""
    F = frame(up, look); a = np.linspace(0, pi * .62, n); g = np.arange(16) / 16 * 2 * pi; P = np.stack([np.outer(sin(a), cos(g)), np.outer(sin(a), sin(g)), np.repeat(cos(a)[:, None], 16, 1)], -1); m = gm(gridm(P, True).fixout(), mat); q = m.v[:, :2] / np.maximum(np.linalg.norm(m.v[:, :2], axis=1, keepdims=True), 1e-9) * (np.arccos(np.clip(m.v[:, 2], -1, 1)) / (pi / 2))[:, None]; m.uv = np.stack([(which + .5 + .5 * q[:, 0].clip(-.98, .98)) / 4, .5 - .5 * q[:, 1].clip(-.98, .98)], 1); m.n = unit(m.v); return m.xf(F * r, c)
def horn(C, r, mat='Horn', seg=10, n=22, flat=1., up=None, tile=.35, ridge=0., rk=9., tw=0.):
    """tapered horn, claw, tusk, tooth: rings when ridge > 0"""
    C = resample(C, n); r = interp(r, n) if np.ndim(r) else float(r) * np.linspace(1, .04, n) ** .8
    if ridge: r = r * (1 + ridge * np.sin(np.linspace(0, 1, n) ** .8 * rk * 2 * pi) * np.linspace(1, .2, n))
    fl = np.ones(n) * flat; T, a, b = ptframes(C, up); g = np.arange(seg + 1) / seg * 2 * pi + tw; P = C[:, None] + (cos(g)[None, :, None] * b[:, None] + sin(g)[None, :, None] * a[:, None] * fl[:, None, None]) * r[:, None, None]; m = gm(gridm(P).fixout(), mat); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; m.uv = np.stack([np.tile(np.linspace(0, 1, seg + 1), n) * max(.5, r.max() * 6 / tile), np.repeat(L, seg + 1) / tile], 1); k = np.arange(n * (seg + 1)).reshape(n, -1).copy(); k[:, -1] = k[:, 0]; m.key = np.unique(k.ravel(), return_inverse=True)[1]; m.renorm(); return m
def tubeg(C, r, mat, seg=10, n=None, up=None, flat=1., tile=1., closed=False):
    """tube with clean UVs: u round, v along (metres / tile)"""
    C = resample(C, n) if n else A(C, float); n = len(C)
    if closed: C = np.r_[C, C[:1]]; n += 1
    r = interp(r, n); fl = interp(flat, n); T, a, b = ptframes(C, up)
    if closed: T[0] = T[-1] = unit(C[1] - C[-2]); a[0] = a[-1] = unit(a[0] + a[-1]); b[0] = b[-1] = np.cross(T[0], a[0])
    g = np.arange(seg + 1) / seg * 2 * pi; P = C[:, None] + (cos(g)[None, :, None] * b[:, None] + sin(g)[None, :, None] * a[:, None] * fl[:, None, None]) * r[:, None, None]; Lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; rm = r.mean(); caps = [] if closed else [(0, -1), (-1, 1)]; ids = np.arange(n * (seg + 1)).reshape(n, -1).copy(); ids[:, -1] = ids[:, 0]; m = gridm(P); V = list(m.V); F = m.F.tolist(); UV = np.stack([np.tile(np.linspace(0, 1, seg + 1) * 2 * pi * rm, n), np.repeat(Lg, seg + 1)], 1).tolist(); key = ids.ravel().tolist()
    if closed: key = np.array(key).reshape(n, -1); key[-1] = key[0]; key = key.ravel().tolist()
    for e, sg in caps:
        if r[e] > 1e-4: j = len(V); V.append(C[e] + sg * T[e] * r[e] * .35); UV.append([0, Lg[e]]); key.append(j + 10 ** 6); b0 = (n + e if e < 0 else 0) * (seg + 1); F += [[b0 + q, b0 + q + 1, j][::(1 if sg < 0 else -1)] for q in range(seg)]
    f = np.array(F); o = G(np.array(V), f, mat, uv=np.array(UV) / tile); o.key = np.unique(key, return_inverse=True)[1]; o.renorm(); fa = np.cross(o.v[o.f[:, 1]] - o.v[o.f[:, 0]], o.v[o.f[:, 2]] - o.v[o.f[:, 0]]); q = cKDTree(C).query(o.v[o.f].mean(1))[1]
    if (fa * (o.v[o.f].mean(1) - C[q])).sum() < 0: o.f = o.f[:, ::-1].copy(); o.renorm()
    return o
def strap(P, N, w, t, mat='Primary.leather', wr=None):
    """leather band through points P lying on normals N, width w, thickness t"""
    P, N = A(P, float), A(N, float); T = unit(np.gradient(P, axis=0)); N = unit(N - (N * T).sum(1, keepdims=True) * T); S = np.cross(T, N); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; pr = [(-1, -.2), (-1, .75), (-.86, 1), (.86, 1), (1, .75), (1, -.2)]; ww = interp(w, len(P))[:, None]; R_ = np.stack([P + S * ww * .5 * a + N * t * b for a, b in pr], 1); m = gm(gridm(R_), mat); m.uv = np.stack([np.tile(A([0, .1, .2, .8, .9, 1]) * np.mean(w), len(P)), np.repeat(L, 6)], 1); q = (m.n * np.repeat(N, 6, 0)).sum() < 0; m.f = m.f[:, ::-1].copy() if q else m.f; m.renorm(); m.c[:] = (1, 0, 0); m.c[np.tile([0, 1, 1, 1, 1, 0], len(P)) > 0, 1] = np.tile([0, .75, .35, .35, .75, 0], len(P))[np.tile([0, 1, 1, 1, 1, 0], len(P)) > 0]; m.done = 'ao'; return m
def plateg(o, t, mat, bevel=.2, dome=0., tile=1.): m = gm(plate(o, t, 'x', bevel, dome), mat); return uvbox(m, tile)
def shell(f, lo, hi, h, t0, t1, region, mat, dec=.4, uv=1.):
    """plate that follows the body f: between offsets t0 and t1 (numbers or functions of P), where region(P) < 0"""
    a = (lambda P: t0) if not callable(t0) else t0; b = (lambda P: t1) if not callable(t1) else t1
    def g(P): d = f(P); return smax(np.maximum(d - b(P), a(P) - d), region(P), h * .4)
    return uvbox(sdf(g, lo, hi, h, dec, mat, 1).crease(38), uv)
def loopon(f, c, n, m=40, off=.006, far=.9):
    """closed ring of points where the plane (c, n) meets the body f"""
    B_ = basis(n); a = np.arange(m) / m * 2 * pi; D = -(np.outer(cos(a), B_[:, 0]) + np.outer(sin(a), B_[:, 1])); Q = march(f, A(c) - D * far, D, 60, far * 1.05); return Q - D * off, -D
def band(f, c, n, w, t, mat='Primary.leather', m=44, off=.004, far=.9):
    """strap right round the body"""
    P, N = loopon(f, c, n, m, off, far); P = np.r_[P, P[:1]]; N = np.r_[N, N[:1]]; return strap(P, N, w, t, mat)
def buckle(p, along, face, w, mat='Trim.brass', r=.12): a = np.arange(16) / 16 * 2 * pi; q = circ(w * .5, 16, w * .42, 5.); g = tubeg(np.c_[q, 0 * q[:, 0]], w * r * .7, mat, 6, closed=True); b = tubeg([(0, -w * .42, w * .03), (0, w * .42, w * .05)], w * .05, mat, 5, 2); return [x.xf(frame(along, face), p) for x in (g, b)]
def linkline(rg, P, r, mat, bones, seg=6, n=16, flat=1.):
    """rope or rein whose weights run evenly through the bones (stretches between them)"""
    P = resample(A(P), n); g = tubeg(P, r, mat, seg, flat=flat); t = cKDTree(P).query(g.v)[1] / (n - 1) * (len(bones) - 1); g.w = np.zeros((len(g.v), len(rg.names))); i = np.minimum(t.astype(int), len(bones) - 2); f = t - i; ids = A([rg.id[b] for b in bones]); r_ = np.arange(len(t)); g.w[r_, ids[i]] += 1 - f; g.w[r_, ids[i + 1]] += f; return g
# ------------------------------------------------------------------ light and wear baked into vertex colours
def bake_ao(gs, D, rays=28, floor=.0, occl=None):
    """ambient occlusion for every G, cards use the point they grow from. Sets c"""
    oc = [g for g in (occl or gs) if not g.card]; V = np.concatenate([g.v for g in oc]); o = 0; F = []
    for g in oc: F.append(g.f + o); o += len(g.v)
    b = BVHTree.FromPolygons(V.tolist(), np.concatenate(F).tolist()); i = np.arange(rays) + .5; ph = np.arccos(1 - i / rays * .98); th = pi * (1 + 5 ** .5) * i; H = np.stack([sin(ph) * cos(th), sin(ph) * sin(th), cos(ph)], 1); rc = b.ray_cast
    for g in gs:
        P = g.v if not g.card or g.base is None else g.base; q = np.round(np.c_[P * 2e3, g.n * (8 if not g.card else 3)]).astype(np.int64); _, u, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); ao = np.zeros(len(u))
        for k, j in enumerate(u):
            n = g.n[j]; x = unit(np.cross(n, (1, 0, 0) if abs(n[0]) < .8 else (0, 1, 0))); d = H[:, :1] * x + H[:, 1:2] * np.cross(n, x) + H[:, 2:] * n; p = (P[j] + n * D * .012).tolist(); s = 0.
            for r in d.tolist():
                h = rc(p, r, D)[3]; s += 1. if h is None else (h / D) ** .6
            ao[k] = s / rays
        a = ao[inv]
        if len(g.f) and not g.card: a = lap(g, a, 2)
        g.ao = np.clip(floor + (1 - floor) * a, 0, 1)
def lap(g, x, it=3):
    k = g.key; n = k.max() + 1; e = np.concatenate([k[g.f[:, [0, 1]]], k[g.f[:, [1, 2]]], k[g.f[:, [2, 0]]]]); q = np.bincount(k, x, n) / np.bincount(k, minlength=n).clip(1); d = np.bincount(e.ravel(), minlength=n).clip(1)
    for _ in range(it): q = q * .5 + .5 * (np.bincount(e[:, 0], q[e[:, 1]], n) + np.bincount(e[:, 1], q[e[:, 0]], n)) / d
    return q[k]
def convex(g, it=1):
    """+ on edges, - in creases (about -1..1)"""
    k = g.key; n = k.max() + 1; e = np.concatenate([g.f[:, [0, 1]], g.f[:, [1, 2]], g.f[:, [2, 0]]]); d = g.v[e[:, 0]] - g.v[e[:, 1]]; l = np.linalg.norm(d, axis=1).clip(1e-9); c0 = (d * g.n[e[:, 0]]).sum(1) / l; c1 = -(d * g.n[e[:, 1]]).sum(1) / l; o = np.bincount(k[e[:, 0]], c0, n) + np.bincount(k[e[:, 1]], c1, n); m = np.bincount(k[e.ravel()], minlength=n).clip(1); return lap(g, (o / m)[k], it)
def finish(gs, size, D=None, dirt=0., dirt_h=.25, wear=1., floor=.0, aop=1.15, aomin=.16, rays=28):
    """bake everything and write the final vertex colours"""
    gs = [g for g in gs if g is not None and len(g.f)]; bake_ao(gs, D or size * .16, rays, floor); rs = np.random.RandomState(4)
    for g in gs:
        a = 1 - (1 - g.ao ** aop) * g.aok
        if '.' in g.mat and g.mat not in MAT:
            k = g.c.copy(); we = np.clip(ssm(.10, .42, convex(g, 0)) * wear, 0, 1) if g.done != 'ao' else k[:, 1]; z = g.v[:, 2]; dr = np.clip(1 - z / max(dirt_h, 1e-6), 0, 1) * dirt * (.6 + .8 * rs.rand(len(z))); g.c = np.stack([a * (k[:, 0]), np.where(a < .35, we * .4, we), np.clip(dr + (.35 * dirt * (1 - a)), 0, 1)], 1)
        else: g.c = np.clip(g.c * (aomin + (1 - aomin) * a[:, None]), 0, 1)
    return gs
# ------------------------------------------------------------------ materials
MAT = {}
def srgb1(h): return srgb(h)
def own(name, tex=None, color='#ffffff', rough=1., metal=0., cut=None, two=False, emi=None, emitex=None, nk=1., orm=None, nrm=None, blend=False):
    """material with our own textures (assets/models/monsters/tex/<tex>_*). cut = alpha scissor. color multiplies the picture (hex sRGB or linear rgb)"""
    MAT[name] = dict(tex=tex, color=srgb(color), rough=rough, metal=metal, cut=cut, two=two, emi=None if emi is None else srgb(emi) if isinstance(emi, str) else A(emi, float), emitex=emitex, nk=nk, orm=orm, nrm=nrm, blend=blend); return name
TEXD = os.path.join(OUT, 'monsters', 'tex')
# ------------------------------------------------------------------ rig
class Rig3(Rig):
    """kit.Rig plus digitigrade feet: chains listed in paws take (dx, dy, dz, pitch) at the TOE; the hock moves with the pitch"""
    def __init__(s, bones, chains=None, springs=None, paws=()): super().__init__(bones, chains, springs); s.paws = set(paws); assert len(set(s.names)) == len(s.names), 'bone names repeat'
    def solve(s, pose, st=None, dt=1 / 30.):
        if s.paws:
            pose = dict(pose)
            for c in s.paws:
                q = pose.get('>' + c)
                if q is not None:
                    q = tuple(q) + (0,) * (6 - len(q)); e = s.chains[c][2]; h, t = s.d[e][2], s.d[e][3]; R = E(-q[3], q[4], q[5]); o = t + R @ (h - t) - h; pose['>' + c] = (q[0] + o[0], q[1] + o[1], q[2] + o[2], q[3], q[4], q[5]); toe = next((n for n in s.names if s.d[n][1] == e and n.startswith('toe')), None)
                    if toe: u = pose.get(toe, (0, 0, 0)); pose[toe] = (u[0] + q[3] * (1 if q[3] > 0 else .5), u[1], u[2])
        return super().solve(pose, st, dt)
    def w1(s, g, bone): g.w = np.zeros((len(g.v), len(s.names))); g.w[:, s.id[bone]] = 1; return g
    def wskin(s, g, only=None, p=5, eps=.02, smooth=6, rad=None):
        m = Mesh(g.v, g.f, 'x', g.n); m.F = g.key[g.f]; m.V = np.zeros((g.key.max() + 1, 3)); m.V[g.key] = g.v; s.skin(m, only, p, eps, smooth, rad); g.w = m.W[g.key]; return g
    def walong(s, g, names, first=None): m = Mesh(g.v, g.f[:1], 'x', g.n); s.along(m, names, first); g.w = m.W; return g
    def wnear(s, g, ref, rigid=False): t = cKDTree(ref.v); g.w = np.repeat(ref.w[t.query(g.v.mean(0)[None])[1]], len(g.v), 0) if rigid else ref.w[t.query(g.v)[1]]; return g
# ------------------------------------------------------------------ writer
C3 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def quats(M):
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(M).as_quat()
def write(path, gs, rig=None, acts=None, nodes=None, fps=30):
    """nodes: {name: point or (point, bone)}; every action is a list of poses"""
    b = bytearray(); J = dict(asset=dict(version='2.0', generator='akropolis creatures 3'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=os.path.basename(path), children=[])], buffers=[{}], bufferViews=[], accessors=[], meshes=[], materials=[]); ND = J['nodes']; reltex = os.path.relpath(TEXD, os.path.dirname(os.path.join(OUT, path)))
    def acc(a, typ, comp=5126, tgt=None, mm=False, norm=False):
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5122: np.int16}[comp]; a = np.ascontiguousarray(a, dt)
        while len(b) % 4: b.append(0)
        v = dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes); v.update(dict(target=tgt) if tgt else {}); b.extend(a.tobytes()); J['bufferViews'].append(v); o = dict(bufferView=len(J['bufferViews']) - 1, componentType=comp, count=len(a), type=typ); o.update(dict(normalized=True) if norm else {})
        if mm: a2 = a.reshape(len(a), -1); o['min'], o['max'] = [float(x) for x in a2.min(0)], [float(x) for x in a2.max(0)]
        J['accessors'].append(o); return len(J['accessors']) - 1
    img = {}
    def tex(f):
        if f not in img: assert os.path.exists(os.path.join(TEXD, f)), f; J.setdefault('images', []).append(dict(uri=os.path.normpath(reltex + '/' + f))); J.setdefault('samplers', [dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); J.setdefault('textures', []).append(dict(source=len(J['images']) - 1, sampler=0)); img[f] = len(J['textures']) - 1
        return dict(index=img[f])
    mid = {}
    def mat(n):
        if n in mid: return mid[n]
        q = MAT.get(n); m = dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[.7, .7, .7, 1], metallicFactor=0, roughnessFactor=.6))
        if q:
            p = m['pbrMetallicRoughness']; p.update(baseColorFactor=[float(x) for x in q['color'].clip(0, 1)] + [1], metallicFactor=q['metal'], roughnessFactor=min(q['rough'], 1.)); t = q['tex']
            if t:
                ex = lambda k: next((f for e in ('jpg', 'webp') for f in (f'{t}_{k}.{e}'.replace('pbr/', '../../../textures/pbr/'),) if os.path.exists(os.path.join(TEXD, f))), None); p['baseColorTexture'] = tex(ex('col')); nn = q['nrm'] or ex('nrm'); oo = q['orm'] or ex('orm')
                if nn: m['normalTexture'] = dict(tex(nn), scale=q['nk'])
                if oo: p['metallicRoughnessTexture'] = tex(oo); m['occlusionTexture'] = tex(oo)
            if q['cut'] is not None: m['alphaMode'] = 'MASK'; m['alphaCutoff'] = q['cut']
            if q['blend']: m['alphaMode'] = 'BLEND'
            if q['two']: m['doubleSided'] = True
            if q['emi'] is not None:
                e = q['emi']; k = max(1., e.max()); m['emissiveFactor'] = [float(x) for x in e / k]
                if q['emitex']: m['emissiveTexture'] = tex(q['emitex'])
                if k > 1: m['extensions'] = dict(KHR_materials_emissive_strength=dict(emissiveStrength=float(k))); J['extensionsUsed'] = ['KHR_materials_emissive_strength']
        J['materials'].append(m); mid[n] = len(J['materials']) - 1; return mid[n]
    up = lambda p: A(p, float) @ C3.T; bn = {}
    if rig:
        r = len(ND); ND.append(dict(name='Rig', children=[])); ND[0]['children'].append(r); ibm = []
        for n, p, h, t in rig.b:
            i = len(ND); bn[n] = i; ND.append(dict(name=n, translation=[float(x) for x in up(h - (rig.d[p][2] if p else 0))])); ND[bn[p] if p else r].setdefault('children', []).append(i); M = np.eye(4); M[:3, 3] = -up(h); ibm.append(M.T)
        J['skins'] = [dict(joints=list(bn.values()), skeleton=bn[rig.names[0]], inverseBindMatrices=acc(np.array(ibm).reshape(-1, 16), 'MAT4'))]
    fam = {}
    for g in gs: fam.setdefault(g.mat, []).append(g)
    pr = []; nt = 0; rep = []
    for n, L in fam.items():
        q = cat(L); a = np.linalg.norm(np.cross(q.v[q.f[:, 1]] - q.v[q.f[:, 0]], q.v[q.f[:, 2]] - q.v[q.f[:, 0]]), axis=1) > 1e-10; q = q.keep(a); nt += len(q.f); rep.append('%s:%d' % (n, len(q.f))); at = dict(POSITION=acc(up(q.v), 'VEC3', tgt=34962, mm=True), NORMAL=acc(up(unit(q.n)), 'VEC3', tgt=34962), TEXCOORD_0=acc(q.uv, 'VEC2', tgt=34962), COLOR_0=acc(np.c_[np.round(q.c.clip(0, 1) * 255), np.full(len(q.v), 255)], 'VEC4', 5121, 34962, norm=True))
        if rig: k = np.argsort(-q.w, 1)[:, :4]; w = np.take_along_axis(q.w, k, 1); w = np.where(w < .01, 0, w); w /= w.sum(1, keepdims=True).clip(1e-9); at['JOINTS_0'] = acc(np.where(w > 0, k, 0), 'VEC4', 5121 if len(rig.names) < 256 else 5123, 34962); at['WEIGHTS_0'] = acc(w, 'VEC4', tgt=34962)
        pr.append(dict(attributes=at, indices=acc(q.f.ravel(), 'SCALAR', 5123 if len(q.v) < 65535 else 5125, 34963), material=mat(n)))
    J['meshes'].append(dict(name='Body', primitives=pr)); nd = dict(name='Body', mesh=0); nd.update(dict(skin=0) if rig else {}); ND.append(nd); ND[0]['children'].append(len(ND) - 1)
    for n, q in (nodes or {}).items():
        pt, bone = q if isinstance(q, tuple) and len(q) == 2 and isinstance(q[1], str) else (q, None); i = len(ND); ND.append(dict(name=n, translation=[float(x) for x in up(A(pt, float) - (rig.d[bone][2] if bone else 0))])); ND[bn[bone] if bone else 0].setdefault('children', []).append(i)
    if rig and acts:
        J['animations'] = []; I = np.eye(3); use = set(); todo = []
        for name, (kind, fr) in acts.items():
            N = len(fr); st = {}; R = {n: np.zeros((N, 3, 3)) for n in rig.names}; T = {n: np.zeros((N, 3)) for n in rig.names}; S = {n: np.ones((N, 3)) for n in rig.names}; hs = set()
            if rig.springs:
                for _ in range(3 if kind == 'loop' else 1):
                    for f in (fr[:-1] if kind == 'loop' else [fr[0]] * 60): rig.solve(f, st)
            for i, f in enumerate(fr):
                Gg, Lo = rig.solve(f, st)
                for n, p, _, _ in rig.b:
                    R[n][i] = (Gg[p].T if p else I) @ Gg[n]; T[n][i] = Lo[n]
                    if '*' + n in f: z = A(f['*' + n], float) + 1; S[n][i] = np.maximum(np.repeat(z, 3) if len(z) == 1 else z, .001)
            todo.append((name, N, R, T, S))
            for n in rig.names: use |= {(n, k) for k, z in (('rotation', np.abs(R[n] - I).max() > 1e-4), ('translation', np.abs(T[n]).max() > 1e-5), ('scale', np.abs(S[n] - 1).max() > 1e-4)) if z}
        for name, N, R, T, S in todo:                          # every action drives every bone that any action moves, so no pose leaks from one into the next
            t = acc(np.arange(N) / fps, 'SCALAR', mm=True); t2 = acc(A([0., (N - 1) / fps]), 'SCALAR', mm=True); an = dict(name=name, channels=[], samplers=[])
            def ch(bone, pth, o, typ, *k):
                c = np.abs(o - o[:1]).max() < 1e-6; e = 40. if pth == 'rotation' else .0006; o = np.stack([o[0], o[0] + e]) if c else o      # two keys a hair apart: Godot drops tracks that equal the rest pose
                an['samplers'].append(dict(input=t2 if c else t, output=acc(o, typ, *k, norm=pth == 'rotation'))); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=bn[bone], path=pth)))
            for n, p, h, _ in rig.b:
                if (n, 'rotation') in use: q = quats(C3 @ R[n] @ C3.T); sg = np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1)]); ch(n, 'rotation', np.round(q * sg[:, None] * 32767), 'VEC4', 5122)
                if (n, 'translation') in use: ch(n, 'translation', up(h - (rig.d[p][2] if p else 0) + T[n]), 'VEC3')
                if (n, 'scale') in use: ch(n, 'scale', S[n][:, [0, 2, 1]], 'VEC3')
            J['animations'].append(an)
    while len(b) % 4: b.append(0)
    J['buffers'][0]['byteLength'] = len(b); j = json.dumps({k: v for k, v in J.items() if v != []}).encode(); j += b' ' * (-len(j) % 4); p = os.path.join(OUT, path + '.glb'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + bytes(b))
    P = np.concatenate([g.v for g in gs]); print('OK %-26s %6d tris %5d KB  %d mats  size %.2f x %.2f x %.2f  z %.2f..%.2f | %s' % (path, nt, os.path.getsize(p) // 1024, len(fam), *np.ptp(P, 0), P[:, 2].min(), P[:, 2].max(), ' '.join('%s %.2f' % (n, (len(f) - 1) / fps) for n, (_, f) in (acts or {}).items()) + '\n   ' + ' '.join(rep)), flush=True)
REG3 = {}
def model(path):
    def d(fn): REG3[path] = fn; return fn
    return d
# telegraphed clips end so that the blow lands at 86 % of the clip (monster.gd plays them at length / (cast + 0.35)); the way back to idle is the game's blend
CUT = dict(hunt_boreas=dict(special=2.8), hunt_keraunos=dict(special=2.6), hunt_kerberon=dict(special=3.), kolossus=dict(special=3., slam=3., sweep=2.5), mnemon=dict(slam=2.9, sweep=2.6, special=2.8, chisel=2.), aello=dict(special=2.6, slam=2.8, sweep=2.6), grove_boar=dict(special=1.9), frost_ram=dict(special=1.9), amphora_crab=dict(special=2.1), bronze_cicada=dict(special=2.3), snow_harpy=dict(special=2.3), marble_sentinel=dict(special=2.8), cloud_ray=dict(special=1.8), paper_wasp=dict(special=1.5), sakura_treant=dict(special=2.5), storm_fox=dict(special=1.7), eclipse_knight=dict(special=2.2), clock_jester=dict(special=2.3), ink_wraith=dict(special=2.2))
def build(names):
    for p, fn in REG3.items():
        if any(n in (p, p.split('/')[-1], p.split('/')[0]) for n in names):
            K.fresh(); MAT.clear(); basemats(); r = fn(); [r[2].__setitem__(a, (r[2][a][0], r[2][a][1][:int(round(T * 30)) + 1])) for a, T in CUT.get(p.split('/')[-1], {}).items()]; write(p, *r[:3], **(r[3] if len(r) > 3 else {}))
def basemats():
    own('Eye', 'eyes', '#ffffff', .07); own('Horn', 'horn', '#b8a488'); own('Claw', 'horn', '#3a3634', .7); own('Tooth', 'horn', '#d8cdb0', .7)
