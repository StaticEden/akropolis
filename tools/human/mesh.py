"""Mesh tools for garments and body parts. A Part holds everything per vertex, so cutting, offsetting and joining never loses weights, UVs or shapes."""
import numpy as np
from . import body, mh
from .body import ID
class Part:
    """p (n,3), f (m,3), uv (n,2), w (n,bones), c (n,4: R ao, G wear, B dirt, A 1), m {shape: positions}, keep = smooth key (vertices sharing it share a normal)"""
    def __init__(s, p, f, uv=None, w=None, c=None, m=None, key=None):
        n = len(p); s.p = np.asarray(p, float); s.f = np.asarray(f, int).reshape(-1, 3); s.uv = np.zeros((n, 2)) if uv is None else np.asarray(uv, float); s.w = np.zeros((n, len(body.NAMES))) if w is None else np.asarray(w, float)
        s.c = np.tile([1., 0, 0, 1], (n, 1)) if c is None else np.asarray(c, float); s.m = {k: np.asarray(v, float) for k, v in (m or {}).items()}; s.key = np.arange(n) if key is None else np.asarray(key)
    def _all(s, fn): return Part(fn(s.p), s.f, fn(s.uv), fn(s.w), fn(s.c), {k: fn(v) for k, v in s.m.items()}, s.key)
    def copy(s): return s._all(lambda a: a.copy())
    def compact(s):
        u, inv = np.unique(s.f.reshape(-1), return_inverse=True); o = s._all(lambda a: a[u]); o.f = inv.reshape(-1, 3); o.key = np.unique(s.key[u], return_inverse=True)[1]; return o
    def faces(s, mask): o = s.copy(); o.f = s.f[mask]; return o.compact()
    def cut(s, d):
        """keep where the per-vertex field d >= 0 (array, or function of the Part), splitting triangles exactly along d = 0 (smooth hems and necklines on any mesh)"""
        d = np.asarray(d(s) if callable(d) else d, float).copy(); d[np.abs(d) < 1e-7] = 1e-7; F = s.f; k = (d[F] > 0); n = k.sum(1); out = [F[n == 3]]; E = {}; add = []
        def mid(a, b):
            q = (min(a, b), max(a, b))
            if q not in E: E[q] = len(d) + len(add); add.append((q[0], q[1], d[q[0]] / (d[q[0]] - d[q[1]])))
            return E[q]
        new = []
        for t, kk in zip(F[(n == 1) | (n == 2)], k[(n == 1) | (n == 2)]):
            i = int(np.argmax(kk)) if kk.sum() == 1 else int(np.argmin(kk)); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; ab, ac = mid(a, b), mid(a, c)
            if kk.sum() == 1: new.append((a, ab, ac))
            else: new += [(ab, b, c), (ab, c, ac)]
        if new: out.append(np.array(new))
        o = s.copy()
        if add:
            A = np.array(add); i, j, t = A[:, 0].astype(int), A[:, 1].astype(int), A[:, 2:]; g = lambda a: np.concatenate([a, a[i] * (1 - t) + a[j] * t]); o = s._all(g); q = np.sort(np.stack([s.key[i], s.key[j]], 1), 1); u, inv = np.unique(q, axis=0, return_inverse=True); o.key = np.r_[s.key, s.key.max() + 1 + inv.reshape(-1)]
        o.f = np.concatenate(out); return o.compact()
    def normals(s, p=None):
        p = s.p if p is None else p; n = np.cross(p[s.f[:, 1]] - p[s.f[:, 0]], p[s.f[:, 2]] - p[s.f[:, 0]]); N = np.zeros((s.key.max() + 1, 3))
        for i in range(3): np.add.at(N, s.key[s.f[:, i]], n)
        return (N / np.linalg.norm(N, axis=1, keepdims=True).clip(1e-12))[s.key]
    def offset(s, d):
        """push outwards along the normals (scalar or per vertex), in every shape"""
        d = np.asarray(d, float); d = d[:, None] if d.ndim else d; o = s.copy(); o.p = s.p + s.normals() * d; o.m = {k: v + s.normals(v) * d for k, v in s.m.items()}; return o
    def border(s):
        """open edges as (i, j) in face order"""
        e = np.concatenate([s.f[:, [0, 1]], s.f[:, [1, 2]], s.f[:, [2, 0]]]); k = s.key[e]; q = np.sort(k, 1); _, inv, c = np.unique(q, axis=0, return_inverse=True, return_counts=True); return e[c[inv.reshape(-1)] == 1]
    def smooth(s, it=5, k=.5, pin=None):
        """laplacian smoothing on welded vertices, borders and pinned vertices stay"""
        K = s.key; n = K.max() + 1; e = np.unique(np.sort(np.concatenate([K[s.f[:, [0, 1]]], K[s.f[:, [1, 2]]], K[s.f[:, [2, 0]]]]), 1), axis=0); fix = np.zeros(n, bool); fix[K[s.border().reshape(-1)]] = True
        if pin is not None: fix[K[pin]] = True
        o = s.copy(); deg = np.bincount(e.reshape(-1), minlength=n)[:, None].clip(1)
        def go(p):
            q = np.zeros((n, 3)); q[K] = p
            for _ in range(it): a = np.zeros((n, 3)); np.add.at(a, e[:, 0], q[e[:, 1]]); np.add.at(a, e[:, 1], q[e[:, 0]]); r = q + (a / deg - q) * k; r[fix] = q[fix]; q = r
            return q[K]
        o.p = go(s.p); o.m = {k_: go(v) for k_, v in s.m.items()}; return o
    def thick(s, t, inner=True):
        """give an open sheet a turned edge of thickness t (inwards); inner=False only adds the rim"""
        i = s.offset(-t); n = len(s.p); b = s.border(); rim = np.concatenate([np.stack([b[:, 1], b[:, 0], b[:, 0] + n], 1), np.stack([b[:, 1], b[:, 0] + n, b[:, 1] + n], 1)]); o = join([s, i]); o.key[n:] = s.key + s.key.max() + 1
        o.f = np.concatenate([s.f, rim] + ([s.f[:, ::-1] + n] if inner else [])); o.c[b.reshape(-1), 1] = 1.; return o.compact()
    def prim(s, shapes=('build',)):
        """dict for glbw.mesh"""
        n = s.normals(); return dict(p=s.p, n=n, uv=s.uv, f=s.f, w=s.w, c=s.c, m={k: ((s.m[k] - s.p, s.normals(s.m[k]) - n) if k in s.m else (s.p * 0, s.p * 0)) for k in shapes})
def join(P):
    o = 0; ko = 0; F, K = [], []; ks = set.union(*[set(q.m) for q in P])
    for q in P: F.append(q.f + o); K.append(q.key + ko); o += len(q.p); ko += q.key.max() + 1
    c = lambda f: np.concatenate([f(q) for q in P]); return Part(c(lambda q: q.p), np.concatenate(F), c(lambda q: q.uv), c(lambda q: q.w), c(lambda q: q.c), {k: c(lambda q: q.m.get(k, q.p)) for k in ks}, np.concatenate(K))
_b = {}
def skin(sex):
    """the whole body as one Part (shape 'build' included), region = dominant bone group per face in .reg"""
    if sex not in _b:
        from .build_body import morphs
        P, mo = morphs(sex); b = mh.base(); Fp, Ft = body.tris(b, b.groups['body']); pi, ti, F = body.weld(Fp, Ft); _b[sex] = Part(P[pi], F, b.t[ti], body.weights()[pi], None, {'build': mo['build'][pi]}, pi)
    return _b[sex].copy()
def W(p, *names): return p.w[:, [ID[n] for n in names]].sum(1)
def LR(p, *names): return W(p, *[n + s for n in names for s in ('_L', '_R')])
def garment(path, sex):
    """a CC0 MakeHuman garment (.mhclo) fitted to this body, weights and build shape carried over"""
    from .build_body import morphs
    P, mo = morphs(sex); c = mh.Clo(path); inv = lambda Q: np.stack([Q[:, 0], Q[:, 2], -Q[:, 1]], -1); f = lambda Q: mh.cv(c.fit(inv(Q))); Fp, Ft = body.tris(c.obj); pi, ti, F = body.weld(Fp, Ft); return Part(f(P)[pi], F, c.obj.t[ti], c.follow(body.weights())[pi], None, {'build': f(mo['build'])[pi]}, pi)
