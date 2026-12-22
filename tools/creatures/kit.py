"""Creature kit v2 (anime look). Blender space: Z up, model faces -Y, its left = +X, metres.
Everything is a triangle Mesh with one clean normal per vertex (no splits, so the ink hull never gaps).
SDF bodies get normals from the field, flat parts get face-weighted normals over tiny bevels."""
import bpy, os, sys, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(ROOT, 'assets', 'models')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'designer'))
from ak.sdf import *
sin, cos, pi = np.sin, np.cos, np.pi
def sym(P): return np.abs(P[:, :1]) * v3(1, 0, 0) + P * v3(0, 1, 1)
def rad(a): return np.radians(a)

# ------------------------------------------------------------------ mesh
class Mesh:
    def __init__(s, V, F, mat='Body', N=None, C=None, fw=None):
        s.V = A(V, float).reshape(-1, 3); F = A(F, int)
        if F.shape[1] == 4:                                   # quads (or tris padded with -1) -> tris, shortest diagonal
            t = F[:, 3] < 0; q = F[~t]; d = np.linalg.norm(s.V[q[:, 0]] - s.V[q[:, 2]], axis=1) <= np.linalg.norm(s.V[q[:, 1]] - s.V[q[:, 3]], axis=1)
            a = np.where(d[:, None], q[:, [0, 1, 2]], q[:, [0, 1, 3]]); b = np.where(d[:, None], q[:, [0, 2, 3]], q[:, [1, 2, 3]])
            if fw is not None: fw = A(fw, float); fw = np.r_[fw[t], fw[~t], fw[~t]]
            F = np.r_[F[t][:, :3], a, b]
        s.F = F; s.mat = np.array([mat] * len(F), object) if isinstance(mat, str) else A(mat, object)
        s.N = None if N is None else A(N, float); s.C = np.ones((len(s.V), 3)) if C is None else np.broadcast_to(A(C, float), (len(s.V), 3)).copy()
        s.fw = np.ones(len(F)) if fw is None else A(fw, float); s.W = None
    def copy(s): import copy; return copy.deepcopy(s)
    def tris(s): return len(s.F)
    def fn(s): return np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]])
    def norm(s):
        if s.N is None:
            n = s.fn() * s.fw[:, None]; o = np.zeros_like(s.V)
            for k in range(3): np.add.at(o, s.F[:, k], n)
            b = np.linalg.norm(o, axis=1) < 1e-14
            if b.any():
                n = s.fn(); q = np.zeros_like(s.V)
                for k in range(3): np.add.at(q, s.F[:, k], n)
                o[b] = q[b]
            s.N = unit(o)
        return s.N
    def cen(s): return s.V[s.F].mean(1)
    def flip(s): s.F = s.F[:, ::-1].copy(); s.N = None if s.N is None else -s.N; return s
    def fixout(s):
        c = s.V.mean(0); a, b, d = [s.V[s.F[:, i]] - c for i in range(3)]; return s.flip() if (np.cross(a, b) * d).sum() < 0 else s
    def move(s, *d): s.V = s.V + A(d[0] if len(d) == 1 else d, float); return s
    def scale(s, k): k = np.broadcast_to(A(k, float), 3); s.V = s.V * k; s.N = None if s.N is None else unit(s.N / k); return s if np.prod(k) > 0 else s._f()
    def _f(s): s.F = s.F[:, ::-1].copy(); return s
    def xf(s, Rm, t=(0, 0, 0)):
        Rm = A(Rm, float); s.V = s.V @ Rm.T + A(t, float)
        if s.N is not None: s.N = unit(s.N @ np.linalg.inv(Rm))
        return s if np.linalg.det(Rm) > 0 else s._f()
    def rot(s, p=0, y=0, r=0, c=(0, 0, 0)): c = A(c, float); s.move(-c); return s.xf(E(p, y, r), c)
    def warp(s, f): s.V = f(s.V); s.N = None; return s
    def mirror(s, rig=None):
        o = s.copy(); o.V = o.V * v3(-1, 1, 1); o._f()
        if o.N is not None: o.N = o.N * v3(-1, 1, 1)
        if o.W is not None and rig:
            for i, n in enumerate(rig.names): o.W[:, i] = s.W[:, rig.id[rig.mir(n)]]
        return o
    def tint(s, f): s.C = s.C * (f(s.V) if callable(f) else A(f, float)); return s
    def grad(s, a, b, ca, cb, sharp=0.):
        """colour multiplier ca at point a blending to cb at point b"""
        a, b = A(a, float), A(b, float); d = b - a; t = np.clip((s.V - a) @ d / (d @ d), 0, 1); t = t * t * (3 - 2 * t); ca, cb = [np.broadcast_to(A(c, float), 3) for c in (ca, cb)]; s.C = s.C * (ca + (cb - ca) * t[:, None]); return s
    def setmat(s, m, mask=None): s.mat[slice(None) if mask is None else mask] = m; return s
    def paint(s, g, mat, only=None):
        """recolour the region g(P) < 0 with an exact, clean edge: triangles are split along the curve"""
        d = g(s.V); F = s.F; act = np.ones(len(F), bool) if only is None else np.isin(s.mat, [only] if isinstance(only, str) else only)
        L = np.sqrt(np.linalg.norm(s.fn(), axis=1)).mean(); u = np.unique(F[act]); m = np.zeros(len(d), bool); m[u] = True; d = np.where(m & (np.abs(d) < L * .06), 0, d)
        sd = np.sign(d)[F]; cr = act & (sd.max(1) > 0) & (sd.min(1) < 0); s.norm()
        if mat is not None: s.mat[act & ~cr & (sd.max(1) <= 0)] = mat
        if not cr.any(): return s
        V, N, C, W = [s.V], [s.N], [s.C], [s.W] if s.W is not None else None; nv = len(s.V); cache = {}; nf, nm, nw = [], [], []
        def mid(a, b):
            nonlocal nv
            k = (min(a, b), max(a, b))
            if k not in cache:
                a, b = k; t = d[a] / (d[a] - d[b]); p = s.V[a] + (s.V[b] - s.V[a]) * t
                V.append(p[None]); N.append(unit(s.N[a] * (1 - t) + s.N[b] * t)[None]); C.append((s.C[a] * (1 - t) + s.C[b] * t)[None])
                if W is not None: W.append((s.W[a] * (1 - t) + s.W[b] * t)[None])
                cache[k] = nv; nv += 1
            return cache[k]
        for i in np.nonzero(cr)[0]:
            f = F[i].tolist(); q = [d[j] for j in f]; pos, neg = [], []
            for j in range(3):
                a, b = f[j], f[(j + 1) % 3]; da, db = q[j], q[(j + 1) % 3]
                if da >= 0: pos.append(a)
                if da <= 0: neg.append(a)
                if da * db < 0: e = mid(a, b); pos.append(e); neg.append(e)
            for poly, mm in ((pos, s.mat[i]), (neg, s.mat[i] if mat is None else mat)):
                for j in range(1, len(poly) - 1): nf.append([poly[0], poly[j], poly[j + 1]]); nm.append(mm); nw.append(s.fw[i])
        k = ~cr; s.F = np.r_[F[k], np.array(nf)]; s.mat = np.r_[s.mat[k], np.array(nm, object)]; s.fw = np.r_[s.fw[k], nw]; s.V = np.concatenate(V); s.N = np.concatenate(N); s.C = np.concatenate(C)
        if W is not None: s.W = np.concatenate(W)
        return s
    def region(s, gs, mat, only=None):
        """faces where every g < 0; cuts along each g, so thin stripes survive on coarse meshes"""
        for g in gs: s.paint(g, None, only)
        c = s.cen(); k = np.all([g(c) < 0 for g in gs], 0)
        if only is not None: k &= np.isin(s.mat, [only] if isinstance(only, str) else only)
        s.mat[k] = mat; return s
    def stripe(s, u, at, w, mat, only=None, more=()):
        """line where the coordinate u(P) is within w of `at`"""
        return s.region([lambda P: u(P) - at - w, lambda P: at - w - u(P), *more], mat, only)
    def keep(s, m):
        s.norm(); s.F = s.F[m]; s.mat = s.mat[m]; s.fw = s.fw[m]; u = np.unique(s.F); r = np.full(len(s.V), -1); r[u] = np.arange(len(u)); s.F = r[s.F]; s.V, s.N, s.C = s.V[u], s.N[u], s.C[u]
        if s.W is not None: s.W = s.W[u]
        return s
def join(ms):
    ms = [m for m in ms if m is not None and len(m.F)]; o = 0; F = []
    for m in ms: m.norm(); F.append(m.F + o); o += len(m.V)
    r = Mesh(np.concatenate([m.V for m in ms]), np.concatenate(F), 'x', np.concatenate([m.N for m in ms]), np.concatenate([m.C for m in ms])); r.mat = np.concatenate([m.mat for m in ms])
    if all(m.W is not None for m in ms): r.W = np.concatenate([m.W for m in ms])
    return r

# ------------------------------------------------------------------ bodies from distance fields
def decimate(m, ratio):
    me = bpy.data.meshes.new('t'); me.from_pydata(m.V.tolist(), [], m.F.tolist()); ob = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(ob); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio; md.use_symmetry = False
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.zeros(len(e.vertices) * 3); e.vertices.foreach_get('co', V); F = np.array([list(p.vertices) for p in e.polygons]); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return V.reshape(-1, 3), F
def body(f, lo, hi, h, mat='Body', dec=None, relax=2):
    """mesh the field f inside the box lo..hi with cell size h; normals come from the field"""
    h = h * 1.01373                                              # keep flat faces off the grid planes
    ax = [symaxis(hi[k], h) if k == 0 and abs(lo[0] + hi[0]) < 1e-6 else axis(lo[k], hi[k], h) for k in range(3)]
    V, Q, N = surface_nets(f, *ax, relax=relax); m = Mesh(V, Q, mat)
    if dec: V, F = decimate(m, dec); V = project(f, V, 2, maxstep=h); m = Mesh(V, F, mat)
    m.f = f; m.N = unit(grad(f, m.V, h * .25)); return m
def march(f, P, D, it=40, far=9.):
    P = A(P, float).copy(); D = unit(A(D, float)); t = np.zeros(len(P))
    for _ in range(it): t = np.minimum(t + f(P + D * t[:, None]) * .85, far)
    return P + D * t[:, None]

# ------------------------------------------------------------------ parts
def E(p, y=0, r=0):
    """pitch + = lean forward/down, yaw + = turn to own left, roll + = tilt to own left (degrees)"""
    p, y, r = np.radians([p, y, r]); c, s = np.cos, np.sin
    return np.array([[c(y), -s(y), 0], [s(y), c(y), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]]) @ np.array([[c(r), 0, s(r)], [0, 1, 0], [-s(r), 0, c(r)]])
def basis(z, x=None):
    z = unit(z); x = (v3(1, 0, 0) if abs(z[0]) < .9 else v3(0, 1, 0)) if x is None else A(x, float); x = unit(x - (x @ z) * z); return np.stack([x, np.cross(z, x), z], 1)
def frame(y, n):
    """columns: x = side, y = along, z = facing n"""
    y = unit(y); n = A(n, float); n = unit(n - (n @ y) * y); return np.stack([np.cross(y, n), y, n], 1)
def resample(C, n):
    from scipy.interpolate import CubicSpline
    C = A(C, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d /= d[-1]; t = np.linspace(0, 1, n)
    return CubicSpline(d, C)(t) if len(C) > 2 else C[0] + (C[1] - C[0]) * t[:, None]
def ptframes(C, up=None):
    T = unit(np.gradient(C, axis=0)); n = np.zeros_like(C); u = A(up, float) if up is not None else (v3(0, 0, 1) if abs(T[0][2]) < .9 else v3(1, 0, 0)); u = unit(u - (u @ T[0]) * T[0])
    for i in range(len(C)): u = unit(u - (u @ T[i]) * T[i]); n[i] = u
    return T, n, np.cross(T, n)
def gridm(P, closed_v=False, closed_u=False, mat='Body', **k):
    nu, nv = P.shape[:2]; I = np.arange(nu * nv).reshape(nu, nv); a = np.r_[I, I[:1]] if closed_u else I; a = np.c_[a, a[:, :1]] if closed_v else a
    return Mesh(P.reshape(-1, 3), np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4), mat, **k)
def interp(r, m): r = np.atleast_1d(A(r, float)); return np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(r)), r)
def tube(C, r, mat='Body', seg=10, n=None, up=None, flat=1., closed=False, prof=None, twist=0.):
    """swept closed tube. r = radii along it, flat = ratio of the second axis (the one across `up`), round caps when r does not reach ~0"""
    C = resample(C, n) if n else A(C, float); m = len(C); r = interp(r, m); fl = interp(flat, m)
    if closed: Cc = np.r_[C[-3:], C, C[:3]]; T, a, b = [x[3:-3] for x in ptframes(Cc, up)]
    else: T, a, b = ptframes(C, up)
    g = np.arange(seg) / seg * 2 * pi; pr = np.stack([cos(g), sin(g)], 1) if prof is None else A(prof, float); tw = np.linspace(0, twist, m)[:, None]; ca, sa = cos(tw), sin(tw); a, b = a * ca + b * sa, b * ca - a * sa
    P = C[:, None] + (pr[None, :, :1] * b[:, None] + pr[None, :, 1:] * a[:, None] * fl[:, None, None]) * r[:, None, None]
    if closed: return gridm(P, True, True, mat).fixout()
    pre, post = [], []                                        # rounded caps
    for end, sg, st in ((0, -1, pre), (-1, 1, post)):
        if r[end] > 1e-3:
            for q in ((38, 68) if seg > 7 else (50,)): st.append(C[end] + sg * T[end] * r[end] * sin(rad(q)) * min(1, fl[end] * 1.2) + (P[end] - C[end]) * cos(rad(q)))
    L = pre[::-1] + list(P) + post; e0 = C[0] - T[0] * r[0] * min(1, fl[0] * 1.2); e1 = C[-1] + T[-1] * r[-1] * min(1, fl[-1] * 1.2); P = np.array(L); k = len(pr); s = gridm(P, True, mat=mat); nv = len(s.V); i = np.arange(k); j = (i + 1) % k; e = (len(P) - 1) * k
    # gridm winds one way, close with fans of the matching winding
    F = np.r_[s.F, np.stack([np.full(k, nv), i, j], 1), np.stack([np.full(k, nv + 1), e + j, e + i], 1)]
    return Mesh(np.r_[s.V, [e0, e1]], F, mat).fixout()
def lathe(prof, mat='Body', seg=24, c=(0, 0, 0), ax=None, n=None, x=None):
    """profile [(r, z)] revolved round z or ax; r = 0 at the ends closes it. n = smooth resample"""
    p = A(prof, float); p = resample(np.c_[p, 0 * p[:, 0]], n)[:, :2] if n else p; p[:, 0] = np.maximum(p[:, 0], 1e-5); g = np.arange(seg) / seg * 2 * pi
    m = gridm(np.stack([p[:, None, 0] * cos(g), p[:, None, 0] * sin(g), np.repeat(p[:, None, 1], seg, 1)], -1), True, mat=mat).fixout()
    if ax is not None: m.xf(basis(ax, x))
    return weld(m).move(c)
def weld(m, e=1e-4):
    k = np.round(m.V / e).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[m.F]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    o = Mesh(m.V[i], F[ok], 'x', None, m.C[i], m.fw[ok]); o.mat = m.mat[ok]; return o
def ball(c, r, mat='Body', n=9, seg=None):
    a = np.linspace(-pi / 2, pi / 2, n); r = np.broadcast_to(A(r, float), 3); return lathe(np.stack([cos(a), sin(a)], 1), mat, seg or n + 5).scale(r).move(c)
def lens(L, w, t, mat='Body', nx=9, bend=0., side=0., tipw=0., peak=.42, sharp=1., curl=0., rootw=.35):
    """closed petal / feather / leaf / flame: root at 0, along +y, facing +z. w half width, t half thickness, peak = where it is widest"""
    u = np.linspace(0, 1, nx); k = np.log(.5) / np.log(peak); prof = sin(pi * np.clip(u, 0, 1) ** k) ** (.8 * sharp); prof = np.maximum(prof, np.where(u < peak, rootw * np.sqrt(np.clip(1 - 0 * u, 0, 1)), 0)); prof[-1] = tipw; prof[0] = rootw * .55
    z = bend * L * u ** 2; x = side * L * u ** 2; y = L * u - abs(bend) * L * .3 * u ** 3; R_ = []
    for i in range(nx): ww, tt = w * prof[i], t * max(prof[i] ** .7, .12 if i < nx - 1 else .02); R_.append([(x[i] + ww * cos(a), y[i], z[i] + tt * sin(a) + curl * ww * cos(a) ** 2) for a in (0, .9, pi / 2, pi - .9, pi, pi + .9, 1.5 * pi, -.9)])
    P = np.array(R_); m = gridm(P, True, mat=mat); nv = len(m.V); i = np.arange(8); j = (i + 1) % 8; e = (nx - 1) * 8
    return Mesh(np.r_[m.V, [P[0].mean(0), P[-1].mean(0)]], np.r_[m.F, np.stack([np.full(8, nv), i, j], 1), np.stack([np.full(8, nv + 1), e + j, e + i], 1)], mat).fixout()
def place(m, p, along, face): return m.xf(frame(along, face), p)
# 2D outlines -------------------------------------------------------
def circ(r, n=24, ry=None, p=2.): a = np.arange(n) / n * 2 * pi; c, s = cos(a), sin(a); return np.stack([np.sign(c) * np.abs(c) ** (2 / p) * r, np.sign(s) * np.abs(s) ** (2 / p) * (r if ry is None else ry)], 1)
def star2(n, R, r, rot=pi / 2): a = rot + np.arange(2 * n) / n * pi; q = np.where(np.arange(2 * n) % 2 == 0, R, r); return np.stack([cos(a) * q, sin(a) * q], 1)
def chaikin(p, it=1, k=.25):
    p = A(p, float)
    for _ in range(it): q = np.roll(p, -1, 0); p = np.stack([p * (1 - k) + q * k, p * k + q * (1 - k)], 1).reshape(-1, 2)
    return p
def heart2(r, n=28): a = np.arange(n) / n * 2 * pi; return np.stack([16 * sin(a) ** 3, 13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)], 1) * r / 16
def crescent2(R, r, off, n=14):
    """moon opening towards +x"""
    x = (R * R - r * r + off * off) / (2 * off); a0 = math.acos(np.clip(x / R, -1, 1)); a1 = math.acos(np.clip((x - off) / r, -1, 1)); a = np.linspace(a0, 2 * pi - a0, n); b = np.linspace(2 * pi - a1, a1, n)[1:-1]; return np.r_[np.stack([R * cos(a), R * sin(a)], 1), np.stack([off + r * cos(b), r * sin(b)], 1)]
BOLT = A([(-.05, 1), (.42, 1), (.12, .32), (.48, .32), (-.30, -1), (-.06, -.08), (-.42, -.08)])
def gear2(n, R, r, w=.5): p = []; [p.extend([(q * math.cos(a), q * math.sin(a)) for q, a in ((r, t0), (R, t0 + .18 * d), (R, t0 + w * d), (r, t0 + (w + .18) * d))]) for d in (2 * pi / n,) for t0 in np.arange(n) * d]; return A(p)
def plate(o, t, mat='Body', bevel=.15, dome=0., side=None):
    """flat solid from a simple 2D outline in XY, thickness t centred on z = 0. bevel = fraction of t. Flat face normals, soft edges. side = material of the rim"""
    o = A(o, float); ar = (o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum(); o = o if ar > 0 else o[::-1]; n = len(o); e = np.roll(o, -1, 0) - o; en = unit(np.stack([e[:, 1], -e[:, 0]], 1)); pn = np.roll(en, 1, 0); mi = unit(en + pn); mi = mi / np.clip((mi * en).sum(1), .45, 1)[:, None]; b = t * bevel
    L = [np.c_[o - mi * b, np.full(n, t / 2 + dome)], np.c_[o, np.full(n, t / 2 - b)], np.c_[o, np.full(n, -t / 2 + b)], np.c_[o - mi * b, np.full(n, -t / 2)]]; V = np.concatenate(L); F, fw, mt = [], [], []; i = np.arange(n); j = (i + 1) % n
    for k, wgt in ((0, 0.), (1, 1.), (2, 0.)): F += [np.stack([i + k * n, i + (k + 1) * n, j + (k + 1) * n], 1), np.stack([i + k * n, j + (k + 1) * n, j + k * n], 1)]; fw += [wgt] * (2 * n); mt += [side or mat] * (2 * n)
    T = np.array(tessellate_polygon([[Vector((*p, 0)) for p in L[0][:, :2]]])); a, b_, c = [L[0][T[:, q], :2] for q in range(3)]; s = (b_[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b_[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); T[s < 0] = T[s < 0][:, ::-1]
    F += [T, T[:, ::-1] + 3 * n]; fw += [4.] * (2 * len(T)); mt += [mat] * (2 * len(T)); m = Mesh(V, np.concatenate(F), 'x', fw=fw); m.mat = np.array(mt, object); return m
def poly(V, faces, mat='Body', bevel=.02):
    """bevelled polyhedron with flat facets: crystals, folded paper, blocks. faces wind outward or not, fixed here"""
    V = A(V, float); cc = V.mean(0); NV, F, fw, mt = [], [], [], []; corner = {}; mats = mat if isinstance(mat, (list, tuple)) else [mat] * len(faces)
    for fi, f in enumerate(faces):
        f = list(f); P = V[f]; n = np.cross(P[1] - P[0], P[2] - P[0]); 
        if n @ (P.mean(0) - cc) < 0: f = f[::-1]; P = V[f]
        k = len(f); b0 = len(NV)
        for i in range(k):
            a, b, c = P[i - 1], P[i], P[(i + 1) % k]; u, w = unit(a - b), unit(c - b); sn = max(.35, np.linalg.norm(np.cross(u, w))); lim = min(np.linalg.norm(a - b), np.linalg.norm(c - b)) * .3; NV.append(b + (u + w) / sn * min(bevel, lim)); corner[(fi, f[i])] = b0 + i
        for i in range(1, k - 1): F.append([b0, b0 + i, b0 + i + 1]); fw.append(1.); mt.append(mats[fi])
        faces[fi] = f
    ed = {}
    for fi, f in enumerate(faces):
        for i in range(len(f)): ed[(f[i], f[(i + 1) % len(f)])] = fi
    nxt = {}
    for (a, b), fi in ed.items():
        if (b, a) in ed:
            g = ed[(b, a)]; nxt[(a, fi)] = g
            if a < b: q = [corner[(fi, a)], corner[(g, a)], corner[(g, b)], corner[(fi, b)]]; F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; fw += [0., 0.]; mt += [mats[fi]] * 2
    for v in range(len(V)):
        fs = [fi for fi, f in enumerate(faces) if v in f]
        if len(fs) > 2:
            o = [fs[0]]
            while len(o) < len(fs) and (v, o[-1]) in nxt and nxt[(v, o[-1])] not in o: o.append(nxt[(v, o[-1])])
            r = [corner[(x, v)] for x in o]
            for i in range(1, len(r) - 1): F.append([r[0], r[i], r[i + 1]]); fw.append(0.); mt.append(mats[o[0]])
    NV, F = A(NV), A(F); fn = np.cross(NV[F[:, 1]] - NV[F[:, 0]], NV[F[:, 2]] - NV[F[:, 0]]); fl = (fn * (NV[F].mean(1) - cc)).sum(1) < 0; F[fl] = F[fl][:, ::-1]
    m = Mesh(NV, F, 'x', fw=fw); m.mat = np.array(mt, object); return m
def sheet(V, faces, t, mat='Body', bevel=.3):
    """folded paper: thin crisp facets, each given thickness t (list of 3D polygons over V)"""
    V = A(V, float); out = []; mats = mat if isinstance(mat, (list, tuple)) else [mat] * len(faces)
    for f, mm in zip(faces, mats):
        P = V[list(f)]; c = P.mean(0); n = unit(np.cross(P[1] - P[0], P[2] - P[0])); x = unit(P[1] - P[0]); y = np.cross(n, x); o = np.stack([(P - c) @ x, (P - c) @ y], 1); out.append(plate(o, t, mm, bevel).xf(np.stack([x, y, n], 1), c))
    return join(out)
def crystal(p, d, L, r, mat='Ice', n=6, seed=0, base=.25, bevel=.12):
    """faceted crystal with a base point, belt and tip"""
    rs = np.random.RandomState(seed); a = np.arange(n) / n * 2 * pi + rs.rand(); q = r * (1 + .25 * (rs.rand(n) - .5)); s = L * .68
    V = np.r_[np.stack([cos(a) * q * .62, sin(a) * q * .62, 0 * a], 1), np.stack([cos(a) * q, sin(a) * q, 0 * a + s * (.8 + .3 * rs.rand(n))], 1), [[0, 0, L], [0, 0, -L * base]]]; fs = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n + i, n + (i + 1) % n, 2 * n] for i in range(n)] + [[(i + 1) % n, i, 2 * n + 1] for i in range(n)]
    return poly(V, fs, mat, r * bevel).xf(basis(d), p)

# ------------------------------------------------------------------ drawn faces: flat art laid on a body surface
def polar(o, c=None, nr=3):
    """triangulated star-shaped patch: returns 2D points, tris"""
    o = A(o, float); c = o.mean(0) if c is None else A(c, float); n = len(o); P = [c[None]] + [c + (o - c) * ((k + 1) / nr) for k in range(nr)]; F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for k in range(nr - 1): a = 1 + k * n; F += [t for i in range(n) for j in ((i + 1) % n,) for t in ([a + i, a + n + i, a + n + j], [a + i, a + n + j, a + j])]
    return np.concatenate(P), np.array(F)
class Face:
    """projects 2D drawings on field f. c: point in front of the surface, n: outward, up. All layers share it"""
    def __init__(s, f, c, n, up=(0, 0, 1), back=.3, unitoff=.0028):
        s.f = f; s.n = unit(n); up = A(up, float); s.v = unit(up - (up @ s.n) * s.n); s.u = np.cross(s.v, s.n); s.c = A(c, float) + s.n * back; s.far = back * 3; s.o = unitoff; s.k = 0
    def patch(s, P2, F, mat, lift=None, C=None):
        s.k += 1; P = s.c + P2[:, :1] * s.u + P2[:, 1:2] * s.v; Q = march(s.f, P, -s.n[None], far=s.far); ok = np.abs(s.f(Q)) < .02 * np.ptp(P2, 0).max() + .001
        if not ok.all() and ok.any():
            from scipy.spatial import cKDTree; dq = ((Q - P) @ -s.n)[ok]; Q[~ok] = P[~ok] - s.n * dq[cKDTree(P2[ok]).query(P2[~ok])[1]][:, None]      # past the edge: keep the depth of the nearest hit
        N = unit(grad(s.f, Q, 2e-3)); l = s.o * (s.k if lift is None else lift); m = Mesh(Q + s.n * l * .6 + N * l * .6, F, mat, N, C); a = m.fn() @ s.n
        return m if a.sum() > 0 else m._f()
    def shape(s, o, mat, c=None, nr=3, lift=None, C=None): P, F = polar(o, c, nr); return s.patch(P, F, mat, lift, None if C is None else C(P))
    def stroke(s, pts, w, mat='Lash', n=16, lift=None):
        """tapered brush line through 2D points"""
        q = resample(np.c_[A(pts, float), np.zeros(len(pts))], n)[:, :2]; T = unit(np.gradient(q, axis=0)); nn = np.stack([-T[:, 1], T[:, 0]], 1); ww = interp(w, n)[:, None]; P = np.concatenate([q - nn * ww, q, q + nn * ww]); i = np.arange(n - 1); F = np.concatenate([np.stack([i + a, i + 1 + a, i + n + 1 + a], 1) for a in (0, n)] + [np.stack([i + a, i + n + 1 + a, i + n + a], 1) for a in (0, n)]); return s.patch(P, F, mat, lift)
def iris_hi(m): c = [int(m[0][i:i + 2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(int(x + (255 - x) * .55) for x in c)
def eye(fc, w, h, iris='Eyes', at=(0, 0), look=(0, 0), lid=None, low=None, isize=.78, pupil=.5, p=2.3, lash=.16, white='EyeWhite', sq=1.12, shine=1., slit=False, ring=None, side=1, n=32, rim=(1.15, .45, .45), depth=False):
    """big graphic anime eye. w,h half sizes; lid=(height, slope) flat cut from above in units of h (slope + = angry, inner side low), low the same from below.
    side: +1 when the inner corner is towards -u"""
    at = A(at, float); a = np.arange(n) / n * 2 * pi; L = []
    def cl(q, g=0.):
        q = q.copy(); u = q[:, 0] / w * side
        if lid: q[:, 1] = np.minimum(q[:, 1], h * (lid[0] + lid[1] * u) + g)
        if low: q[:, 1] = np.maximum(q[:, 1], h * (low[0] + low[1] * u) - g * .6)
        return q
    o = circ(w, n, h, p); wh = cl(o); lw = lash * min(w, h); q = unit(o); la = cl(o + q * lw * np.where(o[:, 1] > 0, rim[1] + (rim[0] - rim[1]) * np.abs(q[:, 1]) ** .8, rim[1] + (rim[2] - rim[1]) * np.abs(q[:, 1]) ** .8)[:, None] * (1 + rim[3] * q[:, :1] * side if len(rim) > 3 else 1), lw * 1.2)
    # little wing at the outer corner
    k = np.argmin(np.abs(np.arctan2(la[:, 1], la[:, 0] * side) - .35)); la[k] = la[k] + A([side * lw * 1.5, lw * .9])
    L.append(fc.shape(la + at, 'Lash', at + wh.mean(0))); L.append(fc.shape(wh + at, white, at + wh.mean(0)))
    def inside(c, rx, ry, sc=.97):
        d = np.stack([cos(a) * rx, sin(a) * ry], 1); t = np.ones(n)
        q = wh * sc; e = np.roll(q, -1, 0) - q; en = np.stack([e[:, 1], -e[:, 0]], 1); has = lambda p: ((p[:, None] - q[None]) * en[None]).sum(2).max(1) <= 1e-12      # convex, counter-clockwise
        lo, hi = np.zeros(n), np.ones(n)
        if has(c + d).all(): return c + d
        for _ in range(14): m = (lo + hi) / 2; ok = has(c + d * m[:, None]); lo, hi = np.where(ok, m, lo), np.where(ok, hi, m)
        return c + d * lo[:, None]
    c = wh.mean(0) * .6 + A(look, float) * [w, h]; r = min(w, h) * isize; rx, ry = r, r * sq
    if ring: L.append(fc.shape(inside(c, rx * 1.12, ry * 1.12) + at, 'Pupil', c + at))
    if depth: L.append(fc.shape(inside(c, rx, ry) + at, iris + '.rim', c + at)); MATS[iris + '.rim'] = depth; rx, ry = rx * .87, ry * .89
    L.append(fc.shape(inside(c, rx, ry) + at, iris, c + at, 4, C=lambda P: (lambda t: np.clip(.42 + .75 * t if not depth else .10 + 1.25 * t, .1, 1.25)[:, None] * np.ones(3))(np.clip(.5 - (P[:, 1] - at[1] - c[1]) / (2 * ry), 0, 1))))
    pr = (rx * pupil * (.34 if slit else 1), ry * pupil * (1.35 if slit else 1)); L.append(fc.shape(inside(c + [0, ry * .08], *pr) + at, 'Pupil', c + at + [0, ry * .08]))
    if depth: L.append(fc.shape(inside(c + [0, -ry * .58], rx * .55, ry * .26) + at, iris + '.hi', c + at + [0, -ry * .58], nr=2)); MATS[iris + '.hi'] = (iris_hi(MATS[iris]), None)
    if shine:
        L.append(fc.shape(circ(r * .30 * shine, 14, r * .36 * shine) + at + c + [-.38 * r, .42 * r], 'Glow.shine', nr=2)); L.append(fc.shape(circ(r * .15 * shine, 12) + at + c + [.40 * r, -.42 * r], 'Glow.shine', nr=2, lift=fc.k))
    return L
def handm(W, d, n, r=1., curl=(18, 26, 22), spread=6., thumb=30, h=.0062, mat='Skin', dec=.6):
    """slim anime hand as one body. W wrist, d finger direction, n palm normal (the side fingers curl to); r scale"""
    d = unit(d); n = A(n, float); n = unit(n - (n @ d) * d); s = np.cross(d, n); F = np.stack([s, d, n], 1); ch = []; c = np.cumsum(rad(A(curl, float)))
    for i, (x, l) in enumerate(((-.027, .058), (-.0095, .066), (.0085, .062), (.0255, .049))):
        a = rad(spread * (i - 1.5)); p = v3(x, .082, 0); q = [p - v3(0, .03, 0), p]; seg = (l * .46, l * .32, l * .26)
        for j in range(3): q.append(q[-1] + v3(sin(a) * cos(c[j]), cos(a) * cos(c[j]), sin(c[j])) * seg[j])
        ch.append((q, [.0125, .0108, .0098, .0088, .0066]))
    a = rad(thumb); ch.append(([v3(-.018, .022, .006), v3(-.018 - .030 * sin(a + .25), .040, .012), v3(-.022 - .050 * sin(a + .2), .062, .020), v3(-.024 - .056 * sin(a), .086, .026)], [.0145, .0125, .0108, .0070]))
    def f(P):
        q = (P - W) @ F / r; b = smin(ell(q, (0, .048, -.001), (.036, .046, .0150)), cone(q, (0, -.02, 0), (0, .03, 0), .0205, .022), .02)
        for C, R_ in ch: b = smin(b, chain(q, C, R_, .003), .0045)
        return b * r
    o = A(W) + F @ v3(0, .06, .02) * r; e = np.full(3, .125) * r; m = body(f, o - e, o + e, h * r, mat, dec, relax=1); m = m.keep(np.ones(len(m.F), bool)); return m
def blush(fc, at, w, h, mat='Face.blush'): return fc.shape(circ(w, 18, h) + A(at, float), mat, nr=2)

# ------------------------------------------------------------------ rig and actions
def ik(a, t, l1, l2, pole):
    v = t - a; d = np.linalg.norm(v); dm = min(max(d, abs(l1 - l2) + .01), (l1 + l2) * .9985); u = v / max(d, 1e-9); c = (l1 * l1 + dm * dm - l2 * l2) / (2 * l1 * dm); s = np.sqrt(max(0, 1 - c * c)); p = unit(pole - (pole @ u) * u); return a + u * l1 * c + p * l1 * s, a + u * dm, p
def align(a0, b0, a1, b1): f = lambda a, b: (lambda x, y: np.stack([x, y, np.cross(x, y)], 1))(unit(a), unit(b - (b @ unit(a)) * unit(a))); return f(a1, b1) @ f(a0, b0).T
def arc(a, b):
    """shortest rotation taking unit a to unit b"""
    v = np.cross(a, b); c = a @ b
    if c < -.9999: return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
class Rig:
    def __init__(s, bones, chains=None, springs=None):
        """bones [(name, parent, head, tail)] parents first. chains {name: (upper, lower, end|None, pole)} IK, posed with '>name'.
        springs {bone: (stiffness, damping, gravity)} follow-through, simulated in every action"""
        s.b = [(n, p, A(h, float), A(t, float)) for n, p, h, t in bones]; s.names = [x[0] for x in s.b]; s.id = {n: i for i, n in enumerate(s.names)}; s.d = {x[0]: x for x in s.b}; s.chains = chains or {}; s.springs = springs or {}
    def mir(s, n): return n[:-2] + ('_R' if n.endswith('_L') else '_L') if n[-2:] in ('_L', '_R') else n
    def bind(s, m, bone):
        if isinstance(m, (list, tuple)): return [s.bind(x, bone) for x in m]
        m.W = np.zeros((len(m.V), len(s.names))); m.W[:, s.id[bone]] = 1; return m
    def skin(s, m, only=None, p=5, eps=.02, smooth=6, rad=None):
        W = np.zeros((len(m.V), len(s.names)))
        for n in (only or s.names): _, _, a, b = s.d[n]; ab = b - a; t = np.clip((m.V - a) @ ab / (ab @ ab), 0, 1); W[:, s.id[n]] = (1 / (np.linalg.norm(m.V - a - t[:, None] * ab, axis=1) / (rad or {}).get(n, 1) + eps)) ** p
        W /= W.sum(1, keepdims=True); m.W = laplace(W, m.F, smooth, .5) if smooth else W; return m
    def along(s, m, names, first=None):
        """smooth blend along a chain of bones (tails, wings, ribbons, necks)"""
        P = [s.d[n][2] for n in names] + [s.d[names[-1]][3]]; best = np.full(len(m.V), 1e9); S = np.zeros(len(m.V))
        for i in range(len(names)):
            a, b = P[i], P[i + 1]; ab = b - a; t = (m.V - a) @ ab / (ab @ ab); tc = np.clip(t, 0, 1); d = np.linalg.norm(m.V - a - tc[:, None] * ab, axis=1); k = d < best - 1e-9; best[k] = d[k]; S[k] = i + tc[k]
        m.W = np.zeros((len(m.V), len(s.names))); u = np.clip(S - .5, 0 if not first else -1, len(names) - 1); i = np.floor(u).astype(int); f = u - i; f = f * f * (3 - 2 * f); r = np.arange(len(S)); ids = np.array([s.id[n] for n in names] + [s.id[names[-1]], s.id[first] if first else 0]); m.W[r, ids[i]] += 1 - f; m.W[r, ids[np.minimum(i + 1, len(names) - 1)]] += f; return m
    def near(s, m, ref, rigid=False):
        from scipy.spatial import cKDTree
        k = cKDTree(ref.V); m.W = np.repeat(ref.W[k.query(m.V.mean(0)[None])[1]], len(m.V), 0) if rigid else ref.W[k.query(m.V)[1]]; return m
    def both(s, ms): ms = ms if isinstance(ms, list) else [ms]; return ms + [m.mirror(s) for m in ms]
    def solve(s, pose, st=None, dt=1 / 30.):
        G, P, L = {}, {}, {}; done, ks = {}, {}
        for c, (u, l, e, pole, *_) in s.chains.items():
            if '>' + c in pose: done[u] = c
        for n, p, h, t in s.b:
            Gp = G[p] if p else np.eye(3); o = A(pose.get('@' + n, (0, 0, 0)), float); L[n] = o; P[n] = (P[p] + Gp @ (h - s.d[p][2]) if p else h) + Gp @ o
            if n in ks: G[n] = ks[n]; continue
            r = pose.get(n); G[n] = Gp @ E(*r) if r is not None else Gp.copy()
            if n in done:
                u, l, e, pole, *rl = s.chains[done[n]]; q = pose['>' + done[n]]; lh, lt = s.d[l][2], s.d[l][3]; T = lt + A(q[:3], float); pw = A(pole, float); Gr = G[rl[0]] if rl else np.eye(3); T = P[rl[0]] + Gr @ (T - s.d[rl[0]][2]) if rl else T; pp0 = Gr @ pw; k, a_, pp = ik(P[n], T, np.linalg.norm(lh - h), np.linalg.norm(lt - lh), pp0); r1, r2 = unit(lh - h), unit(lt - lh)
                G[n] = align(r1, pw, unit(k - P[n]), pp); ks[l] = align(r2, pw, unit(a_ - k), pp)
                if e: ks[e] = Gr @ E(-(q[3] if len(q) > 3 else 0), q[4] if len(q) > 4 else 0, q[5] if len(q) > 5 else 0)
            elif st is not None and n in s.springs:
                k, c, g = s.springs[n]; d = G[n] @ (t - h); T = P[n] + d
                if n not in st: st[n] = [T.copy(), np.zeros(3), P[n].copy()]
                x, v, pp = st[n]
                for j in range(4): a_ = k * (T - x) - c * v - v3(0, 0, g); v = v + a_ * dt / 4; x = x + v * dt / 4
                q = x - P[n]; q = q * np.linalg.norm(d) / max(np.linalg.norm(q), 1e-6); u0, u1 = unit(d), unit(q); an = u0 @ u1
                if an < .34: u1 = unit(u1 - u0 * (u1 @ u0)) * .94 + u0 * .34; u1 = unit(u1); q = u1 * np.linalg.norm(d)
                st[n] = [P[n] + q, v, P[n]]; G[n] = arc(u0, u1) @ G[n]
        return G, L
    def bake(s, rig, name, fr, loop):
        B = {n: np.array(rig.data.bones[n].matrix_local.to_3x3()) for n in s.names}; act = bpy.data.actions.new(name); act.use_fake_user = True; act.id_root = 'OBJECT'; N = len(fr); Q = {n: np.zeros((N, 4)) for n in s.names}; T = {n: np.zeros((N, 3)) for n in s.names}; Sc = {n: np.ones((N, 3)) for n in s.names}; st = {}
        if s.springs:
            for _ in range(3 if loop else 1):
                for f in (fr[:-1] if loop else [fr[0]] * 60): s.solve(f, st)
        for i, f in enumerate(fr):
            G, L = s.solve(f, st)
            for n, p, _, _ in s.b:
                D = (G[p].T if p else np.eye(3)) @ G[n]; q = np.array(Matrix((B[n].T @ D @ B[n]).tolist()).to_quaternion()); Q[n][i] = q if i == 0 or q @ Q[n][i - 1] >= 0 else -q; T[n][i] = B[n].T @ L[n]
                if '*' + n in f: z = A(f['*' + n], float) + 1; z = np.repeat(z, 3) if len(z) == 1 else z; Sc[n][i] = np.maximum(np.diag(B[n].T @ np.diag(z) @ B[n]), .001)
        for n in s.names:
            for path, dat, k, z in (('rotation_quaternion', Q[n], 4, None), ('location', T[n], 3, 0), ('scale', Sc[n], 3, 1)):
                if z is not None and np.abs(dat - z).max() < 1e-6: continue
                for j in range(k): fc = act.fcurves.new(f'pose.bones["{n}"].{path}', index=j); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co', np.stack([np.arange(N), dat[:, j]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', [1] * N); fc.update()
        act.use_frame_range = True; act.frame_start = 0; act.frame_end = N - 1
def rescale(ms, rg, acts, K):
    """design in human units, ship in game size"""
    for m in ms: m.V = m.V * K
    rg.b = [(n, p, h * K, t * K) for n, p, h, t in rg.b]; rg.d = {x[0]: x for x in rg.b}; rg.springs = {k: (a, b, g * K) for k, (a, b, g) in rg.springs.items()}
    for _, fr in acts.values():
        for f in fr:
            for k in list(f):
                if k[0] == '@': f[k] = tuple(x * K for x in f[k])
                elif k[0] == '>': f[k] = tuple(x * K if i < 3 else x for i, x in enumerate(f[k]))
    return ms, rg, acts
def loop(dur, fn): n = int(round(dur * 30)); r = [fn(i / n) for i in range(n + 1)]; return ('loop', r)
def keys(ks, base=None, dur=None, over=None):
    """[(seconds, pose)] pchip interpolated; poses are added on top of base. over(t) -> pose adds continuous motion"""
    from scipy.interpolate import PchipInterpolator
    base = base or {}; ks = [(t, plus(base, p)) for t, p in ks]; w = {}
    for _, p in ks:
        for k, v in p.items(): w[k] = max(w.get(k, 0), len(v))
    ch = [(k, i) for k in w for i in range(w[k])]; t = [k[0] for k in ks]; Y = np.array([[(tuple(p.get(c, ())) + (0,) * 9)[i] for c, i in ch] for _, p in ks], float); f = PchipInterpolator(t, Y); out = []; dur = dur or t[-1]
    for x in np.arange(int(round(dur * 30)) + 1) / 30:
        v = f(np.clip(x, t[0], t[-1])); o = {}
        for (c, i), q in zip(ch, v): o.setdefault(c, []).append(q)
        o = {k: tuple(q) for k, q in o.items()}; out.append(plus(o, over(x)) if over else o)
    return ('once', out)
def plus(a, b):
    o = dict(a)
    for k, v in b.items():
        u = o.get(k, ()); m = max(len(u), len(v)); u = tuple(u) + (0,) * (m - len(u)); v = tuple(v) + (0,) * (m - len(v)); o[k] = tuple(x + y for x, y in zip(u, v))
    return o
def mirpose(p):
    o = {}
    for k, v in p.items():
        pre = k[0] if k[0] in '@>*' else ''; n = k[len(pre):]; n = n[:-1] + {'L': 'R', 'R': 'L'}[n[-1]] if n[-1] in 'LR' and (pre == '>' or n[-2] == '_') else n; v = list(v) + [0] * (3 - len(v)) if pre != '*' else list(v)
        if pre == '*': o[pre + n] = tuple(v)
        elif pre == '@': o[pre + n] = (-v[0], v[1], v[2])
        elif pre == '>': o[pre + n] = tuple([-v[0]] + v[1:4] + [-x for x in v[4:]])
        else: o[n] = (v[0], -v[1], -v[2])
    return o
def blink(t, times, bones=('eye_L', 'eye_R'), w=.07):
    """scale the eye bones shut at the given times (same unit as t)"""
    k = max([max(0, 1 - abs(t - x) / w) for x in times] + [0]); k = min(1, k * 1.6); return {'*' + b: (0, 0, -.92 * k) for b in bones} if k > 0 else {'*' + b: (0, 0, 0) for b in bones}
def pulse(t, a, b, soft=.05): return float(sstep(a, a + soft, t) * (1 - sstep(b - soft, b, t)))

# ------------------------------------------------------------------ materials and export
MATS = {}
def srgb(h):
    h = A([int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]) if isinstance(h, str) else A(h, float); return np.where(h < .04045, h / 12.92, ((h + .055) / 1.055) ** 2.4)
def mats(**k):
    """name=colour or (colour, glow colour) ; '__' in a name becomes '.', the part before it is the toon family (Metal, Trim, Glow, Eyes, Hair ...)"""
    MATS.clear(); MATS.update({'Lash': ('#2a1a2e', None), 'Pupil': ('#1c1026', None), 'EyeWhite': ('#ffffff', '#4a4654'), 'Glow.shine': ('#ffffff', '#c8c8c8'), 'Face.blush': ('#ff9aa0', '#30100f'), 'Eyes': ('#50b0ff', '#123048')})
    for n, v in k.items(): MATS[n.replace('__', '.')] = (v, None) if isinstance(v, str) else v
def getmat(n):
    m = bpy.data.materials.get(n)
    if m: return m
    c, g = MATS[n][:2]; m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*srgb(c), 1); b.inputs['Roughness'].default_value = .7; b.inputs['Metallic'].default_value = 0; m.use_backface_culling = True
    if g: b.inputs['Emission Color'].default_value = (*srgb(g), 1); b.inputs['Emission Strength'].default_value = 1
    return m
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30
def toobj(name, m, rig=None, arm=None):
    m.norm(); a = np.linalg.norm(m.fn(), axis=1) > 1e-12; m.F = m.F[a]; m.mat = m.mat[a]; _, u = np.unique(np.sort(m.F, 1), axis=0, return_index=True); u.sort(); m.F = m.F[u]; m.mat = m.mat[u]
    me = bpy.data.meshes.new(name); n = len(m.F); me.vertices.add(len(m.V)); me.vertices.foreach_set('co', m.V.ravel()); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', m.F.ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n) * 3); me.polygons.foreach_set('loop_total', np.full(n, 3))
    ns = list(dict.fromkeys(m.mat)); [me.materials.append(getmat(x)) for x in ns]; ix = {x: i for i, x in enumerate(ns)}; me.polygons.foreach_set('material_index', [ix[x] for x in m.mat]); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); me.update(calc_edges=True); me.validate(clean_customdata=False)
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[m.C.clip(0, 1), np.ones(len(m.V))].ravel()); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    me.use_auto_smooth = True; me.normals_split_custom_set_from_vertices(m.N.tolist()); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if rig:
        W = np.where(m.W < .01, 0, m.W); k = np.argsort(-W, 1)[:, :4]; o = np.zeros_like(W); r = np.arange(len(W))[:, None]; o[r, k] = W[r, k]; W = o / o.sum(1, keepdims=True)
        for i, nm in enumerate(rig.names):
            g = ob.vertex_groups.new(name=nm); q = np.nonzero(W[:, i])[0]; z = np.round(W[q, i], 2)
            for val in np.unique(z): g.add(q[z == val].tolist(), float(val) or .005, 'REPLACE')
        ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    return ob
def save(path, ms, rig=None, acts=None, seat=None, nodes=None):
    """ms: meshes. seat: (bone, point) adds the empty node Seat"""
    fam = {}; J = join(ms); arm = None
    if rig:
        a = bpy.data.armatures.new('Rig'); arm = bpy.data.objects.new('Rig', a); bpy.context.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
        for n, p, h, t in rig.b:
            e = a.edit_bones.new(n); e.head = h; e.tail = t; d = unit(t - h); e.align_roll(Vector((0, 0, 1) if abs(d[1]) > .8 else (0, -1, 0)))
            if p: e.parent = a.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
    toobj('Body', J, rig, arm)
    if rig:
        arm.animation_data_create()
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
        for n, (kind, fr) in acts.items(): rig.bake(arm, n, fr, kind == 'loop')
        if seat:
            e = bpy.data.objects.new('Seat', None); bpy.context.collection.objects.link(e); e.parent = arm; e.parent_type = 'BONE'; e.parent_bone = seat[0]; bpy.context.view_layer.update(); e.matrix_world = Matrix.Translation(Vector(seat[1]))
        arm.animation_data.action = bpy.data.actions['idle']; bpy.context.scene.frame_set(0)
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True); bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_skins=True, export_morph=False, export_colors=True, export_texcoords=False, export_animations=bool(rig), export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_range=False, export_def_bones=False, export_influence_nb=4,
        export_all_influences=False, export_image_format='AUTO', export_tangents=False, export_optimize_animation_size=True, export_rest_position_armature=True, export_nla_strips=False)
    lo, hi = J.V.min(0), J.V.max(0); print('OK %-28s %6d tris %5d KB  size %.2f x %.2f x %.2f' % (path, len(J.F), os.path.getsize(p) // 1024, *(hi - lo)), flush=True)
REG = {}
def model(path):
    def d(fn): REG[path] = fn; return fn
    return d
def build(names):
    for p in REG:
        if any(n == p.split('/')[-1] or n == p or n == p.split('/')[0] for n in names): fresh(); save(p + '.glb', *REG[p]())

def rock(c, r, mat='Raw', seed=0, n=16, bevel=.06):
    """chiselled stone: convex hull of random points, crisp bevelled facets"""
    from scipy.spatial import ConvexHull
    rs = np.random.RandomState(seed); r = np.broadcast_to(A(r, float), 3); d = unit(rs.randn(n * 3, 3)); K = []
    for x in d:
        if all(x @ k < .80 for k in K): K.append(x)
        if len(K) >= n: break
    V = A(K) * (.86 + .20 * rs.rand(len(K)))[:, None]; h = ConvexHull(V); return poly(V * r, [list(f) for f in h.simplices], mat, r.min() * bevel).move(c)
def facets(P, c, r, n=26, seed=0):
    """distance to a chiselled ellipsoid (max of planes)"""
    rs = np.random.RandomState(seed); D = unit(rs.randn(n * 6, 3)); K = []
    for x in D:
        if all(x @ k < .84 for k in K): K.append(x)
    r = A(r, float); q = P - A(c, float); return np.max([q @ k - np.linalg.norm(k * r) * (.90 + .10 * rs.rand()) for k in K], 0)
# ------------------------------------------------------------------ shared creature helpers
def cloud(pts, h, mat='Cloud', k=.03, dec=.5, lo=None, hi=None, **kw):
    """cumulus made of balls [(x, y, z, r)]"""
    q = A(pts, float); f = lambda P: (lambda d: d)(__import__('functools').reduce(lambda a, b: smin(a, b, k), [sph(P, c[:3], c[3]) for c in q])); m = body(f, (q[:, :3] - q[:, 3:]).min(0) - h * 2, (q[:, :3] + q[:, 3:]).max(0) + h * 2, h, mat, dec, relax=1); return m
def on(k, m=1.): return ((k * m - 1),) * 3                                   # scale channel: 0 hidden .. 1 shown
def step(p, stride, lift, duty=.6, toe=30):
    """foot path for phase p, planted for `duty`: (x, y, z, pitch)"""
    p = p % 1
    if p < duty: u = p / duty; return (0, stride * (u - .5), 0, 0)
    u = (p - duty) / (1 - duty); e = u * u * (3 - 2 * u); return (0, stride * (.5 - e), lift * sin(pi * u), -toe * sin(pi * min(1, u * 1.3)))
def quadrig(S, tail=3, extra=(), springs=None, jaw=True):
    """S: hip mid sh nk (base of the neck to skull) nose, t0..tn, f0..f3, h0..h3, e0 e1, eye, jaw0 jaw1; left side"""
    B = [('root', None, (0, 0, 0), (0, 0, .1)), ('body', 'root', S['hip'], S['mid']), ('chest', 'body', S['mid'], S['sh']), ('neck', 'chest', S['sh'], S['nk']), ('head', 'neck', S['nk'], S['nose'])]; ch = {}
    if jaw: B.append(('jaw', 'head', S['jaw0'], S['jaw1']))
    for i in range(tail): B.append((f'tail_{i + 1}', 'body' if i == 0 else f'tail_{i}', S['t'][i], S['t'][i + 1]))
    for s, q in (('L', 1), ('R', -1)):
        m = lambda p: A(p, float) * v3(q, 1, 1)
        for a, k in (('fore', 'f'), ('hind', 'h')): B += [(f'{a}_up_{s}', 'chest' if k == 'f' else 'body', m(S[k + '0']), m(S[k + '1'])), (f'{a}_lo_{s}', f'{a}_up_{s}', m(S[k + '1']), m(S[k + '2'])), (f'{a}_ft_{s}', f'{a}_lo_{s}', m(S[k + '2']), m(S[k + '3']))]; ch[k + s] = (f'{a}_up_{s}', f'{a}_lo_{s}', f'{a}_ft_{s}', (0, 1 if k == 'f' else -1, 0))
        B += [('ear_' + s, 'head', m(S['e0']), m(S['e1'])), ('eye_' + s, 'head', m(S['eye']), m(S['eye']) + v3(0, 0, .1))]
    return Rig(B + list(extra), ch, springs)
FEET = {'>fL': (0, 0, 0, 0), '>fR': (0, 0, 0, 0), '>hL': (0, 0, 0, 0), '>hR': (0, 0, 0, 0)}
def feet(f=(0, 0, 0), h=None): h = f if h is None else h; return {'>fL': f, '>fR': f, '>hL': h, '>hR': h}
def quadwalk(t, H, stride, lift, bounce=1.):
    a = 2 * pi * t; o = {'@body': (.008 * H * sin(a), 0, .022 * H * bounce * sin(2 * a + .5)), 'body': (2 * bounce * sin(2 * a), 4 * sin(a), 2.5 * sin(a)), 'chest': (-2 * bounce * sin(2 * a), -6 * sin(a), -2 * sin(a)), 'neck': (5 * bounce * sin(2 * a - .4), 3 * sin(a), 0), 'head': (-5 * bounce * sin(2 * a - .9), 2 * sin(a), 0), 'ear_L': (0, 0, 6 * sin(2 * a)), 'ear_R': (0, 0, -6 * sin(2 * a))}
    for c, ph in (('hL', 0), ('fL', .28), ('hR', .5), ('fR', .78)): o['>' + c] = step(t + ph, stride, lift)
    return o
