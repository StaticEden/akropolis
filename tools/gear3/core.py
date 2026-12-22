"""The wardrobe workshop, part 1: mesh surgery, the fitted body, cloth, straps, plates, export. Space: metres, Blender axes (Z up, faces -Y, left = +X).
A garment is a Piece: a list of (material, Part, crease angle). Everything is laid over what is already there (Under), so weights and the build shape follow the layer below."""
import numpy as np, functools, os
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import Delaunay
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from human import body, mesh, glbw
from human.mesh import Part, join, W, LR
from human.body import ID, NAMES
from .clib import Tree, cloth, decimate
OUT = os.path.dirname(__file__) + '/../../assets/models/gear/'
A = lambda *a: np.array(a[0] if len(a) == 1 else a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v, axis=-1, keepdims=True).clip(1e-12)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
bump = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
lerp = lambda a, b, t: a * (1 - t) + b * t
smin = lambda *a: functools.reduce(np.minimum, a)
smax = lambda *a: functools.reduce(np.maximum, a)
def rmin(a, b, r=.02): h = np.clip(.5 + .5 * (b - a) / r, 0, 1); return b * (1 - h) + a * h - r * h * (1 - h)      # rounded corner
def h3(i): i = i.astype(np.int64); n = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
def noise(p, f=20., o=2):
    """value noise -1..1"""
    r = 0; a = 1.; s = 0
    for k in range(o):
        q = np.asarray(p, float) * f * 2 ** k + 17.3 * k + 100; i = np.floor(q); t = q - i; t = t * t * (3 - 2 * t); v = 0
        for c in range(8): b = A(c & 1, c >> 1 & 1, c >> 2 & 1); v = v + h3(i + b) * np.prod(np.where(b > 0, t, 1 - t), -1)
        r = r + a * (v * 2 - 1); s += a; a *= .5
    return r / s
# ---------------------------------------------------------------- mesh surgery
def grow(q, i, j, t, key):
    """append vertices lerped between i and j"""
    t = np.asarray(t)[:, None]; o = q._all(lambda a: np.concatenate([a, a[i] * (1 - t) + a[j] * t])); o.key = np.r_[q.key, key]; return o
def split(q, d, snap=.22):
    """insert the line d = 0 into the mesh. Returns (part, d) with vertices exactly on the line; vertices close to it slide onto it, so no slivers"""
    q = q.copy(); d = np.asarray(d, float).copy(); K = q.key; nk = K.max() + 1; dk = np.zeros(nk); dk[K] = d; pk = np.zeros((nk, 3)); pk[K] = q.p; rep = np.zeros(nk, int); rep[K] = np.arange(len(K))
    e = np.concatenate([q.f[:, [0, 1]], q.f[:, [1, 2]], q.f[:, [2, 0]]]); a, b = K[e[:, 0]], K[e[:, 1]]; x = dk[a] * dk[b] < 0; a, b = a[x], b[x]; a, b = np.r_[a, b], np.r_[b, a]; t = dk[a] / (dk[a] - dk[b]); best = np.full(nk, 9.); np.minimum.at(best, a, t); w = (t == best[a]) & (t < snap)
    to = np.full(nk, -1); to[a[w]] = b[w]; mv = to[K] >= 0; r = rep[to[K[mv]]]; t = best[K[mv]][:, None]
    for arr in [q.p, q.w, q.c] + list(q.m.values()): src = arr[rep[K[mv]]]; arr[mv] = src * (1 - t) + arr[r] * t
    if q.uv.shape[1] > 2: src = q.uv[rep[K[mv]], 2:]; q.uv[mv, 2:] = src * (1 - t) + q.uv[r, 2:] * t
    dk[to >= 0] = 0; d = dk[K]; s = np.sign(d)[q.f]; pos = (s > 0).any(1) & (s < 0).any(1); F = q.f[pos]; S = s[pos]; out = [q.f[~pos]]
    if len(F):
        z = (S == 0).any(1); one = np.where(z, np.argmax(S == 0, 1), np.where((S > 0).sum(1) == 1, np.argmax(S > 0, 1), np.argmax(S < 0, 1))); r = np.arange(len(F)); T = np.stack([F[r, (one + k) % 3] for k in range(3)], 1)
        E = np.concatenate([T[~z][:, [0, 1]], T[~z][:, [0, 2]], T[z][:, [1, 2]]]); Es = np.sort(E, 1); u, inv = np.unique(Es, axis=0, return_inverse=True); inv = inv.reshape(-1); ks = np.sort(K[u], 1); _, kinv = np.unique(ks, axis=0, return_inverse=True)
        n = len(d); t = d[u[:, 0]] / (d[u[:, 0]] - d[u[:, 1]]); q = grow(q, u[:, 0], u[:, 1], t, nk + kinv.reshape(-1)); d = np.r_[d, np.zeros(len(u))]; m = (~z).sum(); ab, ac, bc = n + inv[:m], n + inv[m:2 * m], n + inv[2 * m:]; P = T[~z]; Z = T[z]
        out += [np.stack([P[:, 0], ab, ac], 1), np.stack([ab, P[:, 1], P[:, 2]], 1), np.stack([ab, P[:, 2], ac], 1), np.stack([Z[:, 0], Z[:, 1], bc], 1), np.stack([Z[:, 0], bc, Z[:, 2]], 1)]
    q.f = np.concatenate(out); return q, d
def cut(q, d, both=False):
    """keep d >= 0. both=True returns (inside, outside)"""
    q, d = split(q, d(q) if callable(d) else d); m = d[q.f]; m = np.where(np.abs(m).max(1) > 0, m[np.arange(len(m)), np.abs(m).argmax(1)], 1) > 0; return (q.faces(m), q.faces(~m)) if both else q.faces(m)
def refine(q, L, it=5):
    """split long edges until none is longer than about L (scalar or per-vertex function of the part)"""
    for _ in range(it):
        K = q.key; e = np.stack([q.f, np.roll(q.f, -1, 1)], -1); l = np.linalg.norm(q.p[e[..., 0]] - q.p[e[..., 1]], axis=-1); lim = L(q)[e].mean(-1) if callable(L) else L; mk = l > lim * 1.35
        if not mk.any(): break
        E = np.sort(e.reshape(-1, 2), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); ku = np.sort(K[u], 1); _, kinv = np.unique(ku, axis=0, return_inverse=True); kinv = kinv.reshape(-1)
        km = np.zeros(kinv.max() + 1, bool); km[kinv[inv[mk]]] = True; on = km[kinv]; mk = on[inv]; new = np.full(len(u), -1); new[on] = len(K) + np.arange(on.sum()); q2 = grow(q, u[on, 0], u[on, 1], np.full(on.sum(), .5), K.max() + 1 + kinv[on]); n = mk.sum(1); F, M = q.f, new[inv]; out = [F[n == 0]]
        r = np.where(n == 1, np.argmax(mk, 1), np.where(n == 2, (np.argmin(mk, 1) + 1) % 3, 0)); i = np.arange(len(F)); a, b, c = (F[i, (r + k) % 3] for k in range(3)); x, y, z = (M[i, (r + k) % 3] for k in range(3)); s = lambda m, *v: np.stack([k[m] for k in v], 1)
        m = n == 1; out += [s(m, a, x, c), s(m, x, b, c)]; m = n == 2; out += [s(m, x, b, y), s(m, a, x, y), s(m, a, y, c)]; m = n == 3; out += [s(m, a, x, z), s(m, x, b, y), s(m, z, y, c), s(m, x, y, z)]; q2.f = np.concatenate(out); q = q2
    return q.compact()
class Topo:
    """welded view of a part: positions per key, unique edges, border flags"""
    def __init__(s, q):
        s.q = q; s.K = q.key; s.n = s.K.max() + 1; s.F = s.K[q.f]; e = np.sort(np.concatenate([s.F[:, [0, 1]], s.F[:, [1, 2]], s.F[:, [2, 0]]]), 1); s.e, inv, c = np.unique(e, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1); s.border = np.zeros(s.n, bool); s.border[s.e[c == 1].reshape(-1)] = True; s.be = s.e[c == 1]; s.rep = np.zeros(s.n, int); s.rep[s.K] = np.arange(len(s.K))
        op = np.concatenate([s.F[:, 2], s.F[:, 0], s.F[:, 1]]); o = np.argsort(inv, kind='stable'); i = inv[o]; k = np.nonzero(i[1:] == i[:-1])[0]; s.bend = np.stack([op[o[k]], op[o[k + 1]]], 1); d = np.ones(len(s.e)); s.adj = coo_matrix((np.r_[d, d], (np.r_[s.e[:, 0], s.e[:, 1]], np.r_[s.e[:, 1], s.e[:, 0]])), (s.n, s.n)).tocsr(); s.deg = np.asarray(s.adj.sum(1)).clip(1)
    def get(s, a): return np.asarray(a)[s.rep]
    def avg(s, x): return s.adj @ x / (s.deg if x.ndim > 1 else s.deg[:, 0])
    def smooth(s, x, it=5, k=.5, border=True):
        x = np.asarray(x, float)
        for _ in range(it): y = x + (s.avg(x) - x) * k; x = y if border else np.where(s.border[:, None] if x.ndim > 1 else s.border, x, y)
        return x
    def normals(s, x):
        n = np.cross(x[s.F[:, 1]] - x[s.F[:, 0]], x[s.F[:, 2]] - x[s.F[:, 0]]); N = np.zeros_like(x)
        for i in range(3): np.add.at(N, s.F[:, i], n)
        return unit(N)
def repose(q, x, t=None):
    """move a part to new welded positions, the build shape moves along"""
    o = q.copy(); d = x[q.key] - q.p; o.p = q.p + d; o.m = {k: v + d for k, v in q.m.items()}; return o
def soften(q, it=4):
    """smooth weights and the build difference over the mesh, so cloth never tears between two bones"""
    t = Topo(q); o = q.copy(); w = t.smooth(t.get(q.w), it); o.w = (w / w.sum(1, keepdims=True))[q.key]; o.m = {k: o.p + t.smooth(t.get(v - q.p), it)[q.key] for k, v in q.m.items()}; return o
def mirror(q):
    o = q.copy(); f = A(-1, 1, 1); o.p = q.p * f; o.m = {k: v * f for k, v in q.m.items()}; o.f = q.f[:, ::-1].copy(); i = [ID[n[:-2] + {'_L': '_R', '_R': '_L'}[n[-2:]]] if n[-2:] in ('_L', '_R') else ID[n] for n in NAMES]; o.w = q.w[:, i]; return o
def metres(q):
    """scale every UV island so that one unit is one metre of surface"""
    F = q.f; n = len(q.p); g = coo_matrix((np.ones(3 * len(F)), (F.reshape(-1), np.roll(F, -1, 1).reshape(-1))), (n, n)); _, lab = connected_components(g, False); a3 = np.linalg.norm(np.cross(q.p[F[:, 1]] - q.p[F[:, 0]], q.p[F[:, 2]] - q.p[F[:, 0]]), axis=1); e, f = q.uv[F[:, 1]] - q.uv[F[:, 0]], q.uv[F[:, 2]] - q.uv[F[:, 0]]; a2 = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]); l = lab[F[:, 0]]; k = np.sqrt(np.bincount(l, a3, lab.max() + 1) / np.bincount(l, a2, lab.max() + 1).clip(1e-12)); o = q.copy(); o.uv = q.uv * k[lab][:, None]; return o
# ---------------------------------------------------------------- layers below
class Under:
    """what the next layer lies on: nearest point, normal, weights, build difference"""
    def __init__(s, q): s.q = q if isinstance(q, Part) else join([x for x in q]); s.t = Tree(s.q.p, s.q.f); s.n = s.q.normals(); s.d = s.q.m.get('build', s.q.p) - s.q.p
    def near(s, p): k, b = s.t.near(p); f = s.q.f[k]; g = lambda a: (a[f] * b[..., None]).sum(1); return g(s.q.p), unit(g(s.n)), g
    def bind(s, q, at=None, it=0):
        """weights and build difference from the nearest surface point; at = one point (or one per vertex) to take them from"""
        o = q.copy(); p = q.p if at is None else np.broadcast_to(np.asarray(at, float), q.p.shape); _, _, g = s.near(p); o.w = g(s.q.w); o.m = {'build': q.p + g(s.d)}; return soften(o, it) if it else o
    def rigid(s, q, bones=None, spread=.6):
        """stiff piece: one set of weights for all of it, build shape = the best affine move of the layer below (shear reduced)"""
        o = q.copy(); _, _, g = s.near(q.p); w = g(s.q.w).mean(0)
        if bones: w = w * 0; [w.__setitem__(ID[b], v) for b, v in bones.items()]
        o.w = np.tile(w / w.sum(), (len(q.p), 1)); d = g(s.d); c = q.p.mean(0); X = np.c_[q.p - c, np.ones(len(q.p)) * .05]; M = np.linalg.solve(X.T @ X + np.eye(4) * 1e-5 * len(X), X.T @ d); o.m = {'build': q.p + X @ M + unit(q.p - c) * 0}; return o
    def push(s, p, off):
        a, n, _ = s.near(p); h = ((p - a) * n).sum(1); return p + n * np.clip(off - h, 0, None)[:, None], n
class Co:
    """body coordinates of every vertex, the language in which garments are cut"""
    def __init__(s, c, q):
        J = c.J; s.p = q.p; s.x, s.y, s.z = q.p.T; s.ax = np.abs(s.x); s.side = np.sign(s.x); p = q.p * A(1, 1, 1); p = np.c_[s.ax, s.y, s.z]; s.armw = ss(.25, .65, LR(q, 'upper_arm', 'lower_arm', 'hand', 'fingers', 'fingers2', 'ring', 'ring2', 'thumb', 'thumb2')); s.legw = ss(.3, .7, LR(q, 'upper_leg', 'lower_leg', 'foot', 'toe')); s.k = c.k
        s.at = c.along(p, ('shoulder', 'elbow', 'wrist', 'knuckle')); s.arm = s.at - 2.5 * (1 - s.armw); s.leg = c.along(p, ('hip', 'knee', 'ankle')); s.head = W(q, 'head', 'neck'); s.th = np.arctan2(s.x, -(s.y - c.ym)); s.front = -(s.y - c.ym)
class Ctx:
    def __init__(s, sex):
        s.sex = sex; s.f = sex == 'f'; s.J = J = body.joints(sex); s.H = body.H[sex]; s.k = s.H / 1.82; s.skin = mesh.skin(sex); s.ym = J['spine'][1] - .025 * s.k; t = Topo(s.skin); keep = (np.asarray(t.get(s.skin.w))[:, [ID[n + x] for n in ('foot', 'toe', 'hand', 'fingers', 'fingers2', 'ring', 'ring2', 'thumb', 'thumb2') for x in ('_L', '_R')] + [ID['head']]].sum(1) > .3)
        x = t.get(s.skin.p); y = t.smooth(x, 5); m = t.smooth(ss(.35, .75, t.get(W(s.skin, 'spine', 'chest'))) * (x[:, 1] < s.ym), 4)[:, None]; y = y * (1 - m) + t.smooth(y, 22) * m; x = np.where(keep[:, None], x, y); s.form = repose(s.skin, x); s.under = Under(s.form); s.raw = Under(s.skin)
        w = s.skin.w; s.reg = {}
        for n, b in dict(torso=('hips', 'spine', 'chest', 'neck', 'shoulder_L', 'shoulder_R'), arm=('upper_arm_L', 'lower_arm_L', 'shoulder_L', 'hand_L'), leg=('upper_leg_L', 'lower_leg_L', 'foot_L', 'toe_L'), legs=('upper_leg_L', 'lower_leg_L', 'upper_leg_R', 'lower_leg_R', 'hips'), head=('head', 'neck'), foot=('foot_L', 'toe_L', 'lower_leg_L'), body=('hips', 'spine', 'chest', 'neck')).items(): s.reg[n] = s.form.faces((W(s.form, *b)[s.form.f] > .5).all(1))
        s._u = {}; hd = s.skin.p[(W(s.skin, 'head') > .9) & (np.abs(s.skin.p[:, 2] - J['eye'][2] - .05 * s.k) < .02)]; s.hy = (hd[:, 1].min() + hd[:, 1].max()) / 2
    def u(s, region):
        if region not in s._u: s._u[region] = Under(s.reg[region])
        return s._u[region]
    def along(s, p, js):
        """distance along a chain of joints: 0 at the first, 1 at the second ... extrapolated at the ends"""
        D, T = [], []
        for i in range(len(js) - 1):
            a, b = s.J[js[i]], s.J[js[i + 1]]; v = b - a; t = (p - a) @ v / (v @ v); c = np.clip(t, 0 if i else -9, 1 if i < len(js) - 2 else 9); D.append(np.linalg.norm(p - a - c[:, None] * v, axis=1)); T.append(i + np.clip(t, -.35 if i else -9, 1.35 if i < len(js) - 2 else 9))
        D, T = np.array(D), np.array(T); w = np.exp(-(D - D.min(0)) / .010); return (w * T).sum(0) / w.sum(0)
    def co(s, q): return Co(s, q)
    def bare(s, field):
        """a piece of naked skin (texture UVs), sits a hair inside the real one"""
        q = cut(s.skin.copy(), field(s.co(s.skin))); return q.offset(-.0006)
    def shell(s, field, L=.02, off=.008, wrap=14, src=None):
        """cloth cut from the body along a smooth field, refined and drawn tight over the hollows. field(co) >= 0 is kept"""
        q = src or s.skin; q = metres(cut(q, field(s.co(q)))); q = refine(q, L); return s.wrap(q, off, wrap)
    def wrap(s, q, off=.008, it=14, k=.55, u=None):
        u = u or s.under; t = Topo(q); x = t.get(q.p); o = t.get(off(s.co(q)) if callable(off) else np.full(len(q.p), off)); x = x + t.normals(x) * o[:, None]
        for i in range(it):
            y = t.smooth(x, 1, k)
            if t.border.any(): b = t.border; e = t.be; a = np.zeros((t.n, 3)); d = np.zeros(t.n); np.add.at(a, e[:, 0], x[e[:, 1]]); np.add.at(a, e[:, 1], x[e[:, 0]]); np.add.at(d, e.reshape(-1), 1); y[b] = x[b] + (a[b] / d[b][:, None] - x[b]) * .3
            x, _ = u.push(y, o)
        return soften(repose(q, x), 3)
    def axes(s, q):
        """direction a garment runs in: down the arm, down the leg, down the trunk"""
        J = s.J; c = s.co(q); f = lambda a, b: unit(J[b] - J[a]); sd = np.where(c.x < 0, -1., 1.)[:, None] * A(1, 0, 0) + A(0, 1, 1); t = ss(.85, 1.15, c.arm)[:, None]; arm = (f('shoulder', 'elbow') * (1 - t) + f('elbow', 'wrist') * t) * sd; t = ss(.85, 1.15, c.leg)[:, None]; leg = (f('hip', 'knee') * (1 - t) + f('knee', 'ankle') * t) * sd; return unit(arm * c.armw[:, None] + leg * (c.legw * (1 - c.armw))[:, None] + A(0, 0, -1) * ((1 - c.legw) * (1 - c.armw))[:, None])
    def sim(s, q, ease=(1.05, 1.05), off=.008, pin=None, target=None, steps=140, kb=.10, g=.0005, u=None, seed=.002, ks=.9, iters=8, fric=.3, shape=1., D=None):
        """let it hang: rest lengths are ease times the cut, so the surplus buckles into real folds. ease = (along, around), numbers or function of co; pin(co) 0..1 holds it"""
        u = u or s.under; t = Topo(q); c = s.co(q); x = t.get(q.p); o = t.get(np.broadcast_to(np.asarray(off(c) if callable(off) else off, float), (len(q.p),))); al, ar = ease(c) if callable(ease) else ease; al = t.get(np.broadcast_to(al, (len(q.p),))); ar = t.get(np.broadcast_to(ar, (len(q.p),))); D = t.get(s.axes(q) if D is None else np.broadcast_to(np.asarray(D, float), q.p.shape))
        def rest(e): v = x[e[:, 1]] - x[e[:, 0]]; d = unit(D[e].mean(1)); a = (v * d).sum(1); b2 = np.clip((v * v).sum(1) - a * a, 0, None); return np.sqrt((a * al[e].mean(1)) ** 2 + b2 * ar[e].mean(1) ** 2)
        pk = np.zeros(t.n) if pin is None else np.clip(t.get(np.broadcast_to(pin(c), (len(q.p),))), 0, 1); tg = x if target is None else target; N = t.normals(x); x0 = x + N * (noise(x, 22) * seed)[:, None] * (pk < .5)[:, None]; im = np.where(pk > .98, 0., 1.)
        y = cloth(x0, im, t.e, rest(t.e), t.bend, rest(t.bend) * shape, u.t, u.n, o, tg, pk * .5, (0, 0, -g), ks, kb, steps, iters, 4, .9, fric); y = t.smooth(y, 1, .45, False); return repose(q, y)
@functools.lru_cache(None)
def ctx(sex): return Ctx(sex)
# ---------------------------------------------------------------- edges, seams, layers
def rim_of(q, back=1, t=.003):
    """turned edge: a rim of thickness t and, if back, a strip of lining (back = number of face rings, 99 = full lining)"""
    n = len(q.p); i = q.offset(-t); b = q.border(); o = join([q, i]); o.key[n:] = q.key + q.key.max() + 1; o.c[n:, 0] *= .8; F = [q.f, np.stack([b[:, 1], b[:, 0], b[:, 0] + n], 1), np.stack([b[:, 1], b[:, 0] + n, b[:, 1] + n], 1)]
    if back:
        on = np.zeros(q.key.max() + 1, bool); on[q.key[b.reshape(-1)]] = True
        for _ in range(back - 1 if back < 50 else 0): on[q.key[q.f[on[q.key[q.f]].any(1)]].reshape(-1)] = True
        m = on[q.key[q.f]].any(1) if back < 50 else np.ones(len(q.f), bool); F.append(q.f[m][:, ::-1] + n)
    o.f = np.concatenate(F); o.c[b.reshape(-1), 1] = np.maximum(o.c[b.reshape(-1), 1], .8); o.c[n + b.reshape(-1), 1] = np.maximum(o.c[n + b.reshape(-1), 1], .55); return o.compact()
def lining(q, t=.003): i = q.offset(-t); i.f = i.f[:, ::-1].copy(); i.c[:, 0] *= .8; return i
def layer(q, d, off=.004, t=.005, back=0, puff=0.):
    """a second panel on top of q where d(>=0): facings, yokes, pockets, cuffs"""
    o = cut(q, d); 
    if puff: T = Topo(o); h = np.where(T.border, 0, 1.); [h.__setitem__(slice(None), np.where(T.border, 0, T.smooth(h, 1))) for _ in range(3)]; o = o.offset(off + puff * h[o.key])
    else: o = o.offset(off)
    return rim_of(o, back, t)
def seam(q, d, w=.003, depth=.0016, dark=.35):
    """a stitched seam: two lines close together, sunk between them"""
    a = np.asarray(d, float); q, a2 = split(_tag(q, a), a - w); a = _tagged(q); q = _tag(q, a); q, _ = split(q, a + w); a = _tagged(q); q, _ = split(_tag(q, a), a); a = _tagged(q); k = np.clip(1 - np.abs(a) / w, 0, 1); o = q.copy(); o.uv = q.uv[:, :2]; n = o.normals(); o.p = q.p - n * (k * depth)[:, None]; o.m = {i: v - n * (k * depth)[:, None] for i, v in q.m.items()}; o.c[:, 0] *= 1 - (1 - dark) * k; o.c[:, 1] = np.maximum(o.c[:, 1], .42 * (np.abs(np.abs(a) - w) < w * .2)); return o
def _tag(q, a): o = q.copy(); o.uv = np.c_[q.uv[:, :2], a]; return o
def _tagged(q): return q.uv[:, 2]
def chains(e):
    """edge list (key pairs) -> ordered loops and open lines"""
    nb = {}
    for a, b in e: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    seen = set(); out = []
    for s in [k for k in nb if len(nb[k]) != 2] + list(nb):
        for f in nb[s]:
            if (s, f) in seen: continue
            l = [s, f]; seen |= {(s, f), (f, s)}
            while len(nb[l[-1]]) == 2:
                n = [x for x in nb[l[-1]] if (l[-1], x) not in seen]
                if not n: break
                seen |= {(l[-1], n[0]), (n[0], l[-1])}; l.append(n[0])
            out.append(l)
    return out
def lines(q, d=None, sel=None):
    """polylines (points, normals, closed) along d = 0, or along the open border (sel(p) picks part of it)"""
    if d is None: t = Topo(q); e = t.be; x = t.get(q.p); n = t.get(q.normals())
    else: q, d = split(q, d); t = Topo(q); z = t.get(np.abs(d)) == 0; e = t.e[z[t.e].all(1)]; x = t.get(q.p); n = t.get(q.normals())
    if sel is not None: e = e[sel(x[e].mean(1))]
    return [(x[l[:-1]] if l[0] == l[-1] else x[l], n[l[:-1]] if l[0] == l[-1] else n[l], l[0] == l[-1]) for l in chains(e.tolist()) if len(l) > 3]
def resample(P, step, closed=False, *extra):
    P = np.asarray(P, float); Q = np.concatenate([P, P[:1]]) if closed else P; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(int(round(l[-1] / step)), 3 if closed else 1); s = np.linspace(0, l[-1], n + 1); s = s[:-1] if closed else s; f = lambda a: np.stack([np.interp(s, l, np.concatenate([a, a[:1]])[:, i] if closed else a[:, i]) for i in range(a.shape[1])], 1); r = [f(Q[:len(P)])] + [f(np.asarray(e)) for e in extra]; return r if extra else r[0]
def smoothline(P, it=3, closed=False):
    for _ in range(it): Q = (np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 2 if closed else np.r_[P[:1], (P[:-2] + P[2:]) / 2, P[-1:]]; P = P * .5 + Q * .5
    return P
def curve(pts, n=24, closed=False):
    """smooth curve through control points (Catmull-Rom)"""
    P = np.asarray(pts, float); m = len(P); P = np.concatenate([P[-1:], P, P[:2]]) if closed else np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); o = []
    for i in range(m if closed else m - 1): a, b, c, d = P[i:i + 4]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o + ([] if closed else [P[-2:-1]]))
# ---------------------------------------------------------------- lofts and sweeps
def grid(P, closed=False, uv=None, flip=False):
    """rows x columns of points -> part with metre UVs (u along the columns, v along the rows); closed joins last column to first"""
    P = np.asarray(P, float); r, c = P.shape[:2]
    if closed: P = np.concatenate([P, P[:, :1]], 1); c += 1
    du = np.linalg.norm(np.diff(P, axis=1), axis=2); dv = np.linalg.norm(np.diff(P, axis=0), axis=2); U = np.c_[np.zeros(r), np.cumsum(du, 1)]; U = U - U[:, -1:] / 2; V = np.concatenate([np.zeros((1, c)), np.cumsum(dv, 0)]); i = np.arange(r * c).reshape(r, c); a, b, d, e = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(); alt = (np.add.outer(np.arange(r - 1), np.arange(c - 1)) % 2 == 0).ravel()
    F = np.concatenate([np.where(alt[:, None], np.stack([a, d, e], 1), np.stack([a, d, b], 1)), np.where(alt[:, None], np.stack([a, e, b], 1), np.stack([b, d, e], 1))]); K = i.copy()
    if closed: K[:, -1] = K[:, 0]
    q = Part(P.reshape(-1, 3), F[:, ::-1] if flip else F, np.stack([U.ravel(), -V.ravel()], 1), key=np.unique(K.ravel(), return_inverse=True)[1]); x = q.p[q.f]; return q.faces(np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1) > 1e-9)
def frames(P, N, closed=False):
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T = unit(T); N = unit(N - (N * T).sum(1, keepdims=True) * T); return T, N, np.cross(N, T)
def sweep(P, N, sec, closed=False, scale=None, cap=True, ring=False):
    """section (side, height) points carried along a path; ring = closed section (ropes, bars), else open strip (straps, piping)"""
    T, N, S = frames(np.asarray(P, float), np.asarray(N, float), closed); sec = np.asarray(sec, float); k = np.ones((len(P), 2)) if scale is None else np.broadcast_to(np.asarray(scale, float).reshape(len(P), -1), (len(P), 2)); R = P[:, None] + S[:, None] * (sec[None, :, :1] * k[:, None, :1]) + N[:, None] * (sec[None, :, 1:] * k[:, None, 1:]); G = np.concatenate([R, R[:1]]) if closed else R; q = grid(G, ring, flip=False)
    if closed: q.key = _weld(q.p)
    f = q.normals(); c = np.repeat(P, len(sec) + (1 if ring else 0), 0) if not closed else None
    if cap and not closed and len(sec) > 2:
        for e, fl in ((0, 0), (-1, 1)): r = R[e]; i = len(q.p); t = [(0, a, a + 1) for a in range(1, len(sec) - 1)]; t = [x if fl else x[::-1] for x in t]; q = join([q, Part(r, np.array(t), sec)])
    return q
def _weld(p, eps=1e-5): return np.unique(np.round(p / eps).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1)
def orient(q, c=None, n=None):
    """turn the faces outwards: away from point(s) c or along direction n"""
    x = q.p[q.f]; f = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); s = ((x.mean(1) - c) * f).sum() if n is None else (f @ np.asarray(n, float)).sum()
    if s < 0: q = q.copy(); q.f = q.f[:, ::-1].copy()
    return q
def place(q, at, z=(0, 0, 1), up=(0, 0, 1), s=1.):
    """put a small object (built around the origin, front = +Z, up = +Y) somewhere: z = outward direction"""
    z = unit(A(*z)); up = np.asarray(up, float); y = up - (up @ z) * z; y = unit(y) if np.linalg.norm(y) > 1e-3 else unit(np.cross(z, A(1, 0, 0)));  M = np.stack([np.cross(y, z), y, z], 1); o = q.copy(); o.p = (q.p * s) @ M.T + np.asarray(at, float); o.m = {}; return o
__all__ = [n for n in globals() if not n.startswith('__')]
