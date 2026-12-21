"""Vectorised signed distance modelling + surface nets mesher (numpy only)."""
import numpy as np
from scipy.ndimage import maximum_filter
A = np.asarray
def v3(*a): return np.array(a, float)
def unit(v): v = A(v, float); return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(1e-12)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ssub(a, b, k): return smax(a, -b, k)          # a minus b

def ell(P, c, r, R=None):
    q = P - A(c, float)
    if R is not None: q = q @ A(R)                 # R columns = local axes
    r = A(r, float); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
    return np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -r.min())
def sph(P, c, r): return np.linalg.norm(P - A(c, float), axis=1) - r
def cone(P, a, b, ra, rb=None):                    # capsule with varying radius
    rb = ra if rb is None else rb; a = A(a, float); b = A(b, float); ab = b - a
    t = np.clip((P - a) @ ab / (ab @ ab), 0, 1)
    return np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
def chain(P, pts, rs, k=0.004):
    d = None
    for i in range(len(pts) - 1):
        e = cone(P, pts[i], pts[i + 1], rs[i], rs[i + 1]); d = e if d is None else smin(d, e, k)
    return d
def box(P, c, h, r=0.0, R=None):
    q = P - A(c, float)
    if R is not None: q = q @ A(R)
    q = np.abs(q) - (A(h, float) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def torus(P, c, n, R, r):
    n = unit(n); q = P - A(c, float); h = q @ n; rad = np.linalg.norm(q - h[:, None] * n, axis=1)
    return np.hypot(rad - R, h) - r
def plane(P, c, n): return (P - A(c, float)) @ unit(n)

def spline(ts, ys):
    """monotone-ish cubic (pchip) through table"""
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(A(ts, float), A(ys, float), extrapolate=False); a, b = ts[0], ts[-1]
    return lambda t: f(np.clip(t, a, b))
class Loft:
    """axis a->b, cross-section half widths from table rows [t, uNeg, uPos, vNeg, vPos, cu, cv]; u,v given axes; p = squareness"""
    def __init__(s, a, b, u, table, p=2.0):
        s.a = A(a, float); s.b = A(b, float); s.L = np.linalg.norm(s.b - s.a); s.d = (s.b - s.a) / s.L
        u = A(u, float); u = unit(u - (u @ s.d) * s.d); s.u = u; s.v = np.cross(s.d, u); T = A(table, float); s.p = p
        s.f = spline(T[:, 0], T[:, 1:]); s.t0, s.t1 = T[0, 0], T[-1, 0]
    def __call__(s, P):
        q = P - s.a; t = q @ s.d / s.L; tc = np.clip(t, s.t0, s.t1); h = np.abs(t - tc) * s.L
        w = s.f(tc); u = q @ s.u - w[:, 4]; v = q @ s.v - w[:, 5]
        au = np.where(u < 0, w[:, 0], w[:, 1]); av = np.where(v < 0, w[:, 2], w[:, 3])
        if s.p == 2: r = np.sqrt((u / au) ** 2 + (v / av) ** 2)
        else: r = (np.abs(u / au) ** s.p + np.abs(v / av) ** s.p) ** (1 / s.p)
        q2 = np.hypot(u, v); m = np.minimum(au, av)
        d = np.where(r > 1e-6, q2 * (1 - 1 / np.maximum(r, 1e-6)), -m); d = np.maximum(d, -m)
        return np.where(h > 0, np.hypot(np.maximum(d, 0), h) + np.minimum(d, 0) * (d < 0) * np.exp(-h * 40) * 0, d) if False else \
               np.where(h > 0, np.where(d > 0, np.hypot(d, h), np.maximum(d, h)), d)
    def surf(s, t, ang, off=0.0):
        """points on the loft surface; ang 0=+u, 90=+v"""
        t, ang = np.broadcast_arrays(A(t, float), A(ang, float)); w = s.f(np.clip(t, s.t0, s.t1)); c, n = np.cos(ang), np.sin(ang)
        au = np.where(c < 0, w[..., 0], w[..., 1]); av = np.where(n < 0, w[..., 2], w[..., 3])
        k = (np.abs(c / au) ** s.p + np.abs(n / av) ** s.p) ** (-1 / s.p) + off
        return s.a + (t * s.L)[..., None] * s.d + (w[..., 4] + c * k)[..., None] * s.u + (w[..., 5] + n * k)[..., None] * s.v

# ---- noise
_rng = np.random.RandomState(7); _perm = _rng.permutation(256); _perm = np.concatenate([_perm, _perm, _perm]); _val = _rng.rand(256) * 2 - 1
def noise(P, f=1.0, seed=0):
    P = A(P, float) * f + seed * 17.31; i = np.floor(P).astype(int); t = P - i; t = t * t * t * (t * (t * 6 - 15) + 10); i &= 255
    def h(a, b, c): return _val[_perm[_perm[_perm[(i[:, 0] + a) & 255] + ((i[:, 1] + b) & 255)] + ((i[:, 2] + c) & 255)]]
    x, y, z = t.T; L = lerp
    return L(L(L(h(0,0,0), h(1,0,0), x), L(h(0,1,0), h(1,1,0), x), y), L(L(h(0,0,1), h(1,0,1), x), L(h(0,1,1), h(1,1,1), x), y), z)
def fbm(P, f=1.0, o=4, seed=0):
    s = 0; a = 0.5
    for k in range(o): s = s + a * noise(P, f * 2 ** k, seed + k); a *= 0.5
    return s
def voronoi(P, f=1.0, seed=0):
    """returns F1, F2-F1 (edge distance-ish), cell id value"""
    from scipy.spatial import cKDTree
    Q = A(P, float) * f; r = np.random.RandomState(seed); lo = np.floor(Q.min(0)) - 1; hi = np.ceil(Q.max(0)) + 2
    g = np.stack(np.meshgrid(*[np.arange(lo[k], hi[k]) for k in range(3)], indexing='ij'), -1).reshape(-1, 3); g = g + r.rand(*g.shape)
    d, i = cKDTree(g).query(Q, k=2); return d[:, 0] / f, (d[:, 1] - d[:, 0]) / f, r.rand(len(g))[i[:, 0]]

# ---- meshing
def axis(lo, hi, step, fine=()):
    """non-uniform axis: step may be shrunk near centres. fine = [(centre, halfwidth, step)]"""
    x = [lo]
    while x[-1] < hi:
        s = step
        for c, w, fs in fine: s = min(s, fs + (step - fs) * float(sstep(w, w * 2.0, abs(x[-1] - c))))
        x.append(x[-1] + s)
    return np.array(x)
def symaxis(hi, step, fine=()):
    a = axis(0, hi, step, fine); return np.concatenate([-a[:0:-1], a])
def grad(f, P, e=6e-4):
    k = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], float); g = 0
    for s in k: g = g + s * f(P + s * e)[:, None]
    return g / (4 * e)
def project(f, P, it=4, e=6e-4, maxstep=0.02):
    for _ in range(it):
        g = grad(f, P, e); d = f(P); n2 = (g * g).sum(1).clip(0.05); s = g * (d / n2)[:, None]
        l = np.linalg.norm(s, axis=1, keepdims=True); P = P - s * np.minimum(1, maxstep / np.maximum(l, 1e-9))
    return P
def surface_nets(f, X, Y, Z, frame=None, proj=4, coarse=4, chunk=300000, relax=2):
    """frame=(origin, 3x3 columns): grid is in the local frame. returns V, quads (outward winding), normals"""
    O, R = (np.zeros(3), np.eye(3)) if frame is None else (A(frame[0], float), A(frame[1], float))
    fl = lambda Q: f(Q @ R.T + O)
    n = (len(X), len(Y), len(Z)); sp = max(np.diff(X).max(), np.diff(Y).max(), np.diff(Z).max())
    def ev(I):
        Q = np.stack([X[I[0]], Y[I[1]], Z[I[2]]], 1)
        return np.concatenate([fl(Q[i:i + chunk]) for i in range(0, len(Q), chunk)]) if len(Q) else np.zeros(0)
    ci = [np.unique(np.concatenate([np.arange(0, m, coarse), [m - 1]])) for m in n]
    CG = np.meshgrid(*ci, indexing='ij'); cd = ev([g.ravel() for g in CG]).reshape(CG[0].shape)
    near = np.abs(cd) < sp * coarse * 1.9 + 0.004; near = maximum_filter(near, 3)
    D = np.repeat(np.repeat(np.repeat(cd, coarse, 0), coarse, 1), coarse, 2)[:n[0], :n[1], :n[2]]
    if D.shape != n: D = np.pad(D, [(0, n[k] - D.shape[k]) for k in range(3)], mode='edge')
    M = np.repeat(np.repeat(np.repeat(near, coarse, 0), coarse, 1), coarse, 2)[:n[0], :n[1], :n[2]]
    if M.shape != n: M = np.pad(M, [(0, n[k] - M.shape[k]) for k in range(3)], mode='edge')
    I = np.nonzero(M); D = D.copy(); D[I] = ev(I); D[D == 0] = 1e-9
    for a in range(3):                                # close at bounds
        sl = [slice(None)] * 3; sl[a] = 0; D[tuple(sl)] = np.abs(D[tuple(sl)]) + 1e-6; sl[a] = -1; D[tuple(sl)] = np.abs(D[tuple(sl)]) + 1e-6
    S = D < 0; G = [X, Y, Z]
    cnt = np.zeros(tuple(m - 1 for m in n), np.int16); acc = np.zeros(cnt.shape + (3,))
    quads = []; cid = np.arange(cnt.size).reshape(cnt.shape)
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[a] = slice(0, -1); s1[a] = slice(1, None)
        E = np.argwhere(S[tuple(s0)] != S[tuple(s1)]);
        if not len(E): continue
        E1 = E.copy(); E1[:, a] += 1; d0 = D[tuple(E.T)]; d1 = D[tuple(E1.T)]; t = d0 / (d0 - d1)
        p = np.stack([G[k][E[:, k]] for k in range(3)], 1); p[:, a] = G[a][E[:, a]] * (1 - t) + G[a][E1[:, a]] * t
        ring = []
        for db, dc in ((0, 0), (-1, 0), (-1, -1), (0, -1)):
            C = E.copy(); C[:, b] += db; C[:, c] += dc
            ok = (C[:, b] >= 0) & (C[:, c] >= 0) & (C[:, b] < n[b] - 1) & (C[:, c] < n[c] - 1); ring.append((C, ok))
            np.add.at(cnt, tuple(C[ok].T), 1); np.add.at(acc, tuple(C[ok].T), p[ok])
        ok = ring[0][1] & ring[1][1] & ring[2][1] & ring[3][1]; q = np.stack([cid[tuple(r[0][ok].T)] for r in ring], 1)
        flip = d0[ok] > 0; q[flip] = q[flip][:, ::-1]; quads.append(q)
    Q = np.concatenate(quads); u, inv = np.unique(Q, return_inverse=True); Q = inv.reshape(Q.shape)
    V = acc.reshape(-1, 3)[u] / cnt.reshape(-1)[u][:, None]
    for r in range(relax): V = laplace(V, Q, 1, 0.5); V = project(fl, V, 1, maxstep=sp)
    if proj: V = project(fl, V, proj, maxstep=sp)
    Nn = unit(grad(fl, V, 8e-4)); return V @ R.T + O, Q, Nn @ R.T
def edges_of(F):
    e = []
    for i in range(F.shape[1]):
        a = F[:, i]; b = F[:, (i + 1) % F.shape[1]]; k = (a >= 0) & (b >= 0); e.append(np.stack([a[k], b[k]], 1))
    if F.shape[1] == 4 and (F[:, 3] < 0).any(): k = F[:, 3] < 0; e.append(np.stack([F[k, 2], F[k, 0]], 1))
    return np.concatenate(e)
def laplace(V, F, it=1, lam=0.5, mask=None):
    from scipy.sparse import coo_matrix
    e = edges_of(F); n = len(V); W = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); W.data[:] = 1
    deg = np.asarray(W.sum(1)).ravel().clip(1); sh = (-1,) + (1,) * (V.ndim - 1)
    for _ in range(it):
        d = (W @ V) / deg.reshape(sh) - V; V = V + lam * (d if mask is None else d * mask.reshape(sh))
    return V
