"""python3 -m weapons.forge [id ...] : every weapon from code. Grip at the origin, blade +Y, front +Z. Parts are named Slot.surface (see Mats), UVs in metres, vertex colour R ao, G wear, B dirt."""
import sys, numpy as np
from human import glbw
from gear3.clib import Tree
A = np.asarray; pi = np.pi; OUT = __file__.rsplit('/tools/', 1)[0] + '/assets/models/weapons/'
def ss(a, b, x): t = np.clip((A(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def un(v): return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(1e-12)
def rot(ax, deg): a = np.radians(deg); x = un(A(ax, float)); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
class M:
    """vertices, faces, uv, wear"""
    def __init__(s, p, f, uv, g=None): s.p = A(p, float); s.f = A(f, int).reshape(-1, 3); s.uv = A(uv, float); s.g = np.zeros(len(s.p)) if g is None else np.broadcast_to(A(g, float), len(s.p)).copy()
    def at(s, x=0, y=0, z=0, r=None, k=1.): s.p = (s.p * k) @ (np.eye(3) if r is None else r).T + np.array([x, y, z], float); s.f = s.f if np.prod(np.broadcast_to(k, 3)) > 0 else s.f[:, ::-1]; return s
    def cp(s): return M(s.p.copy(), s.f.copy(), s.uv.copy(), s.g.copy())
    def mx(s): return s.cp().at(k=np.array([-1, 1, 1.]))
def plus(*q): o = np.cumsum([0] + [len(a.p) for a in q]); return M(np.concatenate([a.p for a in q]), np.concatenate([a.f + b for a, b in zip(q, o)]), np.concatenate([a.uv for a in q]), np.concatenate([a.g for a in q]))
def grid(P, uv, g=0., closed=False, flip=False):
    n, m, _ = P.shape; i = np.arange(n * m).reshape(n, m); a, b, c, d = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]; F = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]); return M(P.reshape(-1, 3), F[:, ::-1] if flip else F, uv.reshape(-1, 2), np.broadcast_to(g, (n, m)).reshape(-1))
def lathe(pr, k=28, g=0., tw=0., sq=1.):
    """profile [(r, y)] turned round Y; k small = facetted"""
    pr = A(pr, float); a = np.linspace(0, 2 * pi, k + 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; th = a[None] + tw * (pr[:, 1:] - pr[0, 1]); P = np.stack([pr[:, :1] * np.sin(th), np.repeat(pr[:, 1:], k + 1, 1), pr[:, :1] * np.cos(th) * sq], -1); return grid(P, np.stack([np.repeat(a[None], len(pr), 0) * pr[:, 0].max(), np.repeat(s[:, None], k + 1, 1)], -1), A(g)[..., None] if np.ndim(g) else g, flip=False if pr[-1, 1] > pr[0, 1] else True)
def path(pts, n=40, closed=False):
    from scipy.interpolate import CubicSpline; pts = A(pts, float); pts = np.r_[pts, pts[:1]] if closed else pts; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; return CubicSpline(t / t[-1], pts, bc_type='periodic' if closed else 'natural')(np.linspace(0, 1, n))
def tube(P, r, k=10, g=0., tw=0., flat=1., up=(0, 0, 1)):
    P = A(P, float); n = len(P); r = np.broadcast_to(A(r, float), n); T = un(np.gradient(P, axis=0)); U = np.zeros_like(P); u = un(np.cross(T[0], up)) if np.linalg.norm(np.cross(T[0], up)) > .05 else un(np.cross(T[0], [1, .1, 0])); 
    for i in range(n): u = un(u - T[i] * (u @ T[i])); U[i] = u
    V = np.cross(T, U); a = np.linspace(0, 2 * pi, k + 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; th = a[None] + tw * s[:, None]; Q = P[:, None] + (U[:, None] * np.cos(th)[..., None] + V[:, None] * np.sin(th)[..., None] * flat) * r[:, None, None]; return grid(Q, np.stack([np.repeat(a[None], n, 0) * r.max(), np.repeat(s[:, None], k + 1, 1)], -1), A(g)[..., None] if np.ndim(g) else g)
def ring(R, r, k=36, m=10, g=.2): a = np.linspace(0, 2 * pi, k); P = np.stack([R * np.cos(a), R * np.sin(a), a * 0], -1); T = np.stack([-np.sin(a), np.cos(a), a * 0], -1); U = np.stack([np.cos(a), np.sin(a), a * 0], -1); b = np.linspace(0, 2 * pi, m + 1); Q = P[:, None] + r * (U[:, None] * np.cos(b)[None, :, None] + np.array([0, 0, 1.]) * np.sin(b)[None, :, None]); return grid(Q, np.stack([np.repeat(b[None], k, 0) * r, np.repeat(a[:, None], m + 1, 1) * R], -1), g, flip=True)
def edge(Y, xl, xr, th, ridge=.5, wear=1., back=False, fuller=0., z0=None):
    """a forged blade: stations Y, left/right outline, half thickness. ridge 0..1 position of the ridge from the left edge, back=True makes the left side a blunt spine, fuller cuts a groove."""
    Y, xl, xr, th = [np.broadcast_to(A(v, float), len(Y)) for v in (Y, xl, xr, th)]; n = len(Y); c = xl + (xr - xl) * ridge; b = (xr - xl); out = []; z0 = np.zeros(n) if z0 is None else z0
    if back: S = [(xl, th * .75, .5), (xl + b * .10, th, .15), (c, th, .0), (xr - b * .16, th * .52, .45), (xr, th * 0, wear)]
    elif fuller: S = [(xl, th * 0, wear), (xl + b * .13, th * .55, .4), (c - b * .13, th, .25), (c - b * .07, th * (1 - fuller), .0), (c + b * .07, th * (1 - fuller), .0), (c + b * .13, th, .25), (xr - b * .13, th * .55, .4), (xr, th * 0, wear)]
    else: S = [(xl, th * 0, wear), (xl + b * .16, th * .5, .4), (c, th, .22), (xr - b * .16, th * .5, .4), (xr, th * 0, wear)]
    for sg in (1, -1):
        for (x0, t0, g0), (x1, t1, g1) in zip(S[:-1], S[1:]): P = np.stack([np.stack([x0, Y, z0 + sg * t0], -1), np.stack([x1, Y, z0 + sg * t1], -1)], 1); out.append(grid(P, P[..., :2], np.stack([np.full(n, g0), np.full(n, g1)], 1), flip=sg < 0))
    if back: P = np.stack([np.stack([xl, Y, z0 - th * .75], -1), np.stack([xl, Y, z0 + th * .75], -1)], 1); out.append(grid(P, P[..., 1:], .5))
    return plus(*out)
def slab(O, t, bev=.004, inner=None):
    """a flat outline (counter-clockwise, star-shaped) as a bevelled plate of half thickness t"""
    O = A(O, float); n = len(O); d = np.roll(O, -1, 0) - np.roll(O, 1, 0); N = un(np.stack([-d[:, 1], d[:, 0]], -1)); I = O + N * bev; c = O.mean(0); out = []
    for sg in (1, -1):
        P = np.stack([np.c_[O, np.full(n, sg * (t - min(bev, t * .8)))], np.c_[I, np.full(n, sg * t)]], 0); P = np.concatenate([P, P[:, :1]], 1); out.append(grid(P, P[..., :2], A([[1.], [.35]]), flip=sg > 0)); q = np.r_[np.c_[I, np.full(n, sg * t)], [[*c, sg * t]]]; i = np.arange(n); f = np.stack([i, (i + 1) % n, np.full(n, n)], -1); out.append(M(q, f if sg > 0 else f[:, ::-1], q[:, :2], np.r_[np.full(n, .3), 0]))
    P = np.stack([np.c_[O, np.full(n, t - min(bev, t * .8))], np.c_[O, np.full(n, -t + min(bev, t * .8))]], 0); P = np.concatenate([P, P[:, :1]], 1); out.append(grid(P, np.stack([np.repeat(np.arange(n + 1)[None] * .01, 2, 0), P[..., 2]], -1), .8)); return plus(*out)
def box(w, h, d, b=.006):
    P, F, U, G = [], [], [], []
    X = [np.array([x, y, z]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; H = np.array([w, h, d]) / 2; out = []
    for ax in range(3):
        for s in (1, -1):
            u, v = (ax + 1) % 3, (ax + 2) % 3; q = np.zeros((4, 3)); q[:, ax] = s * H[ax]
            for i, (a, c) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]): q[i, u] = a * (H[u] - b); q[i, v] = c * (H[v] - b)
            out.append(M(q, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(0, 2, 1), (0, 3, 2)], q[:, [u, v]], .2))
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for a in (-1, 1):
            for c in (-1, 1):
                q = np.zeros((4, 3)); q[[0, 1], ax] = -(H[ax] - b), H[ax] - b; q[[2, 3], ax] = H[ax] - b, -(H[ax] - b); q[:2, u] = a * H[u]; q[:2, v] = c * (H[v] - b); q[2:, u] = a * (H[u] - b); q[2:, v] = c * H[v]; f = [(0, 1, 2), (0, 2, 3)]; n = np.cross(q[1] - q[0], q[2] - q[0]); m = np.zeros(3); m[u], m[v] = a, c; out.append(M(q, f if n @ m > 0 else [x[::-1] for x in f], np.c_[q[:, ax], [0, 0, b, b]], .9))
    for x in X: q = np.array([[x[0] * H[0], x[1] * (H[1] - b), x[2] * (H[2] - b)], [x[0] * (H[0] - b), x[1] * H[1], x[2] * (H[2] - b)], [x[0] * (H[0] - b), x[1] * (H[1] - b), x[2] * H[2]]]); out.append(M(q, [(0, 1, 2)] if np.prod(x) > 0 else [(0, 2, 1)], q[:, :2], 1.))
    return plus(*out)
def gem(r, h, k=6): return lathe([(0, -h), (r * .8, -h * .35), (r, 0), (r * .8, h * .35), (0, h)], k)
def crystal(r, h, k=6, tilt=0): return lathe([(0, 0), (r * .75, .02 * h), (r, h * .15), (r * .82, h * .72), (0, h)], k)
def studs(P, N, r=.004): return plus(*[lathe([(r * 1.1, 0), (r, r * .5), (r * .6, r * .9), (0, r)], 8, .6).at(*p, r=frame(n)) for p, n in zip(A(P, float), np.broadcast_to(A(N, float), (len(P), 3)))])
def frame(y, z=(0, 0, 1)): y = un(A(y, float)); z = A(z, float) if abs(un(A(z, float)) @ y) < .95 else np.array([1., 0, 0]); z = un(z - y * (z @ y)); return np.stack([np.cross(y, z), y, z], 1)
def wrap(y0, y1, r, w=.012, h=.0022, sq=1., n=None, g=.35):
    """cord or leather wound round a grip"""
    n = n or int((y1 - y0) / w); t = np.linspace(0, 1, n * 16); a = t * n * 2 * pi; rr = r(y0 + (y1 - y0) * t) if callable(r) else r; P = np.stack([np.cos(a) * rr, y0 + (y1 - y0) * t, np.sin(a) * rr * sq], -1); o = np.stack([np.cos(a), a * 0, np.sin(a) * sq], -1); s = np.array([(-.5, 0), (-.35, 1), (.35, 1), (.5, 0)]); Q = P[:, None] + o[:, None] * (s[:, 1] * h)[None, :, None] + np.array([0, 1., 0]) * (s[:, 0] * w * .96)[None, :, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return grid(Q, np.stack([np.repeat((s[:, 0] * w)[None], len(P), 0), np.repeat(L[:, None], 4, 1)], -1), A([0, g, g, 0])[None], flip=False)
def diamondwrap(y0, y1, r, sq, n=9):
    """crossed silk wrap over ray skin (katana)"""
    o = []
    for sd in (1, -1):
        for d in (1, -1):
            t = np.linspace(0, 1, n * 10 + 1); a = d * t * n * pi + (0 if sd > 0 else pi); P = np.stack([np.cos(a) * r, y0 + (y1 - y0) * t, np.sin(a) * r * sq], -1); lift = .0012 + .0010 * np.cos(t * n * pi * 2 + (0 if d > 0 else pi)); u = np.stack([np.cos(a), 0 * a, np.sin(a) * sq], -1); s = np.array([(-.5, .3), (-.3, 1), (.3, 1), (.5, .3)]); Q = P[:, None] + u[:, None] * (lift[:, None] + s[:, 1] * .0014)[..., None] + np.array([0, 1., 0]) * (s[:, 0] * .0085)[None, :, None]; o.append(grid(Q, np.stack([np.repeat((s[:, 0] * .01)[None], len(P), 0), np.repeat((t * (y1 - y0) * 2)[:, None], 4, 1)], -1), A([0, .3, .3, 0])[None], flip=d < 0))
    return plus(*o)
def curl(c, r0, r1, a0, a1, w, t, n=36, m=1.):
    """scrollwork"""
    a = np.radians(np.linspace(a0, a1, n)); r = np.linspace(r0, r1, n); P = np.stack([c[0] + np.cos(a) * r * m, c[1] + np.sin(a) * r, 0 * a], -1); return tube(P, np.linspace(w, w * .45, n), 8, .5, flat=t)
def chainlinks(P, r=.008, w=.0018):
    o = []
    P = A(P, float); 
    for i in range(len(P) - 1): d = P[i + 1] - P[i]; o.append(ring(r, w, 14, 6).at(k=np.array([.72, 1.15, 1])).at(*((P[i] + P[i + 1]) / 2), r=frame(d, (0, 0, 1)) @ rot((0, 1, 0), 90 * (i % 2))))
    return plus(*o)
def outward(q):
    """turn every closed shell the right way out"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    k = np.unique(np.round(q.p / 2e-6).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); F = k[q.f]; n = k.max() + 1; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); _, lab = cc(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False); fl = lab[F[:, 0]]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])
    for c in np.unique(fl):
        i = fl == c; t = q.p[q.f[i & ok]]
        if len(t) < 4: continue
        E = np.sort(np.concatenate([F[i & ok][:, [0, 1]], F[i & ok][:, [1, 2]], F[i & ok][:, [2, 0]]]), 1); _, cn = np.unique(E, axis=0, return_counts=True)
        if (cn == 1).mean() > .25: continue
        t = t - t.reshape(-1, 3).mean(0)
        if (np.cross(t[:, 0], t[:, 1]) * t[:, 2]).sum() < 0: q.f[i] = q.f[i][:, ::-1]
    return q
def save(name, parts):
    """bake occlusion against the whole weapon, crease normals, write"""
    allp = plus(*[q for _, q in parts]); T = Tree(allp.p, allp.f); g = glbw.Glb(); C = glbw.C; by = {}
    for m, q in parts: by.setdefault(m, []).append(q)
    pr = []
    for m, L in by.items():
        q = outward(plus(*L)); a, b, c = q.p[q.f[:, 0]], q.p[q.f[:, 1]], q.p[q.f[:, 2]]; fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1); k = ar > 1e-12; q.f, fn = q.f[k], fn[k]; un_ = un(fn)
        key = np.unique(np.round(q.p / 2e-6).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); cor = q.f.reshape(-1); fi = np.repeat(np.arange(len(q.f)), 3); o = np.argsort(key[cor], kind='stable'); kk = key[cor][o]; st = np.r_[0, np.nonzero(np.diff(kk))[0] + 1, len(kk)]; N = np.zeros((len(cor), 3))
        for s, e in zip(st[:-1], st[1:]): i = o[s:e]; F = fi[i]; w = (un_[F] @ un_[F].T) > .72; N[i] = w @ fn[F]
        N = un(N); P = q.p[cor]; h, inv = np.unique(np.c_[cor, np.round(N * 200)].astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1); f1 = np.zeros(len(h), int); f1[inv] = np.arange(len(cor)); P, N, uv, w = P[f1], N[f1], q.uv[cor][f1], q.g[cor][f1]; F = inv.reshape(-1, 3)
        ao = np.clip(T.ao(P, N, dist=.10) * 1.12, .12, 1) ** 1.2
        pr.append((m, dict(p=P @ C, n=N @ C, uv=uv, f=F, c=np.stack([ao, np.clip(w, 0, 1) * ss(.25, .8, ao), .35 * (1 - ao), np.ones(len(P))], 1))))
    g.mesh(name, pr); g.save(OUT + name + '.glb'); print(name, sum(len(d['f']) for _, d in pr))
from . import armoury
if __name__ == '__main__':
    for n in sys.argv[1:] or armoury.W: save(n, armoury.W[n]())
