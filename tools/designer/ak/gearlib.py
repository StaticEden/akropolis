"""Garment and armour building blocks, all fitted on the shared body field."""
from .races import *
import pickle
def parts():
    k = str(sum(os.path.getmtime(os.path.join(HERE, 'ak', x)) for x in ('body.py', 'race.py', 'rig.py', 'sdf.py'))); fn = '/tmp/ak_parts.pkl'
    if os.path.exists(fn):
        with open(fn, 'rb') as h: d = pickle.load(h)
        if d['k'] == k: return d['p']
    p = body_parts()
    with open(fn, 'wb') as h: pickle.dump(dict(k=k, p=p), h)
    return p
S_, E_, W_ = J['shoulder'], J['elbow'], J['wrist']; FD = unit(W_ - E_)
def armt(P):
    """0 at the shoulder joint, 1 at the elbow, 2 at the wrist"""
    q = sym(P); a = (q - S_) @ ADIR / LUA; b = (q - E_) @ FD / LLA; return np.where(a < 1, a, 1 + np.maximum(b, 0))
LUA = np.linalg.norm(E_ - S_); LLA = np.linalg.norm(W_ - E_)
def isarm(P): return arm_cut(P) < 0
def skin_arms(t0=-.5): p = parts()['Arms'].copy(); return p.keep(armt(p.centers()) > t0)
def skin_arm(side, t0=-.5): p = parts()['Arms'].copy(); c = p.centers(); return p.keep((armt(c) > t0) & (c[:, 0] * side > 0))
def skin_torso(fn): p = parts()['Torso'].copy(); return p.keep(fn(p.centers()))
def skin_hands(): return parts()['Hands'].copy()
def skin_legs(z0, z1): p = parts()['Legs'].copy(); c = p.centers()[:, 2]; return p.keep((c > z0) & (c < z1))
def skin_feet(): return parts()['Feet'].copy()
def neckline(depth=.05, width=.05, back=.0, base=1.478, slope=1.7, shift=0.):
    def g(P):
        x = P[:, 0] - shift; fr = sstep(.03, -.03, P[:, 1]) if False else 1 - sstep(-.03, .03, P[:, 1]); lim = base - (depth * fr + back * (1 - fr)) * np.clip(1 - np.abs(x) / (width * 2.4), 0, 1) + slope * np.maximum(0, np.abs(x) - width) ; return lim - P[:, 2]
    return g
TG = (symaxis(.44, .0155), axis(-.20, .21, .0155), axis(.86, 1.60, .0165))
def shell(off, regions, f=body, t=.004, mat='Primary', g=None, dec=.55, **k): return cloth(f, off, regions, g or TG, t=t, mat=mat, dec=dec, **k)
def sleeve_grid(t0=-.35, t1=2.05, r=.10, st=.0125): return dict(g=(axis(-r, r, st), axis(-r, r, st), axis(t0 * LUA, t1 * LUA, .0165)), frame=(S_, basis(ADIR, v3(0, -1, 0))))
def sleeve(off, t0=-.2, t1=1.9, t=.004, mat='Primary', extra=None, dec=.6, r=.105, both=True, f=None, regions=(), inner=True, hemf=None):
    """tube of cloth round the left arm (mirrored); off(P, t) offset"""
    s = sleeve_grid(t0 - .15, t1 + .2, r); fa = f or (lambda P: smin(arm(P), hand(P), .01)); lim = (lambda P: t1 - armt(P)) if hemf is None else (lambda P: t1 + hemf(P) - armt(P))
    m = cloth(fa, (lambda P: off(P, armt(P))) if callable(off) else off, [lambda P: armt(P) - t0, lim] + list(regions), s['g'], t=t, mat=mat, dec=dec, frame=s['frame'], mode='body', inner=inner); m.W = arm_bias(m.V, m.W); return join([m, m.mirror()]) if both else m
def arm_bias(V, W):
    """loose sleeves: vertices hanging below the arm must still belong to the arm chain"""
    W2 = R.weights(V, 'arms'); a = sstep(.02, .25, armt(V))[:, None]; return W * (1 - a) + W2 * a
def ringm(f, c, n, h, off, mat='Trim', k=36, tilt=None, r=.25, prof='round', start=None, twist=0., x=None):
    """band around a limb or the trunk: rays towards c in the plane with normal n"""
    B = basis(n, x); a = np.arange(k) / k * 2 * np.pi; D = np.cos(a)[:, None] * B[:, 0] + np.sin(a)[:, None] * B[:, 1]; pr = dict(round=[(-1, -.3), (-.95, .7), (-.6, 1), (0, 1.08), (.6, 1), (.95, .7), (1, -.3)], flat=[(-1, -.3), (-1, .85), (-.88, 1), (.88, 1), (1, .85), (1, -.3)], ridge=[(-1, -.3), (-1, .6), (-.7, .7), (-.45, .7), (-.3, 1.3), (.3, 1.3), (.45, .7), (.7, .7), (1, .6), (1, -.3)])[prof]; rows = []
    for zz, o in pr: p = march(f, A(c) + B[:, 2] * zz * h + D * r, -D); rows.append(p + D * (off * o - (.003 if o < 0 else 0)))
    return grid(np.array(rows), closed_v=True, mat=mat).fixout()
def ribbon(f, C, w, off, mat='Secondary', n=40, closed=False, k=5, edge=.75, flat=False, th=.0):
    """strap following a path laid on the surface; w half width"""
    C = A(C, float); C = resample(np.r_[C, C[:1]] if closed else C, n + (1 if closed else 0)); C = C[:-1] if closed else C; C = snap(f, C); T = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0)) if closed else unit(np.gradient(C, axis=0)); N = unit(grad(f, C, 3e-3)); S1 = unit(np.cross(N, T)); u = np.linspace(-1, 1, k); rows = [C - S1 * w * .98 - N * .003]
    for v in u: p = snap(f, C + S1 * w * v); rows.append(p + unit(grad(f, p, 3e-3)) * off * (1 if abs(v) < .99 else edge))
    rows.append(C + S1 * w * .98 - N * .003); m = grid(np.stack(rows, 1), closed_u=closed, mat=mat, uv=None); nn, _ = m.normals()
    if (nn.reshape(len(C), -1, 3)[:, k // 2 + 1] * N).sum() < 0: m.flip()
    return m
def spiral(f, a, b, turns, w, off, mat='Secondary', r=.14, seg=22, seed=0, start=0.):
    """bandage wrapped round a limb from a to b"""
    a, b = A(a, float), A(b, float); d = unit(b - a); B = basis(d); n = int(turns * seg); s = np.linspace(0, 1, n); th = s * turns * 2 * np.pi + start; rs = np.random.RandomState(seed); wob = np.interp(s, np.linspace(0, 1, int(turns * 3) + 2), rs.randn(int(turns * 3) + 2) * .004); rows = []
    for v, o in ((-1, .15), (-.8, .9), (0, 1), (.8, .75), (1, -.2)):
        c = a + (b - a) * s[:, None] + d * (v * w + wob)[:, None]; D = np.cos(th)[:, None] * B[:, 0] + np.sin(th)[:, None] * B[:, 1]; p = march(f, c + D * r, -D); rows.append(p + D * off * o)
    m = grid(np.stack(rows, 1), mat=mat); nn, _ = m.normals(); c = a + d * ((m.V - a) @ d)[:, None]
    if (nn * (m.V - c)).sum() < 0: m.flip()
    return m
def skirt(z0, z1, off=.012, flare=.08, pleats=14, amp=.010, a0=0., a1=360., nu=72, nv=10, hem=None, mat='Primary', t=.004, f=body, p=1.2, seed=0, mode='skirt', shape=1., top=None, solid=True, wave=None, dec=None):
    """hanging cloth from the waist: follows the hips, then flares with pleats. angles: 0 front, 90 = own left"""
    full = a1 - a0 >= 359.9; a = np.radians(np.linspace(a0, a1, nu + (1 if full else 0))[:nu] if full else np.linspace(a0, a1, nu)); D = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); q = A([0, 0, 0.]); rs = np.random.RandomState(seed); ph = np.interp(a, np.linspace(a.min(), a.max(), 12), rs.rand(12) * 1.6)
    if full: ph = np.interp(a, np.linspace(0, 2 * np.pi, 13), np.r_[rs.rand(12), 0] * 0 + np.r_[(lambda r_: np.r_[r_, r_[0]])(rs.rand(12) * 1.2)])
    rows = []; prev = None; ts = np.linspace(0, 1, nv); h = np.zeros(nu) if hem is None else np.array([hem(math.degrees(x)) for x in a]); zt = np.full(nu, z0) if top is None else np.array([top(math.degrees(x)) for x in a])
    for i, u in enumerate(ts):
        z = zt + (z1 + h - zt) * u; P0 = D * .5 + np.c_[0 * a, 0 * a, z]; zc = np.maximum(z, .905); P1 = D * .5 + np.c_[0 * a, 0 * a, zc]; r = np.linalg.norm((march(f, P1, -D) - np.c_[0 * a, 0 * a, zc])[:, :2], axis=1) + off; r = r if prev is None else np.maximum(r, prev); prev = r
        w = np.sin(pleats * a + ph * 2) if wave is None else wave(a, u); rr = r + flare * u ** p + amp * w * (.15 + .85 * u) * sstep(0, .15, u + .02); rows.append(D * rr[:, None] * v3(1, shape, 1) + np.c_[0 * a, 0 * a, z])
    m = grid(np.array(rows), closed_v=full, mat=mat, mode=mode); nn, _ = m.normals()
    if (nn * np.tile(D, (nv, 1))).sum() < 0: m.flip()
    m.w(); return m.solidify(t) if solid else m
def placed(m, p, n, up=(0, 0, 1)): B = basis(n, np.cross(up, n)); return m.xf(B).move(p)
def at(f, p, d=None): 
    p = snap(f, A(p, float)[None]) if d is None else march(f, A(p, float)[None], A(d, float)[None]); return p[0], unit(grad(f, p, 3e-3))[0]
def stud(r=.006, h=.004, mat='Metal', seg=8): return lathe([(r * 1.0, -.001), (r, h * .35), (r * .75, h * .8), (r * .3, h), (.0002, h * 1.05)], seg, mat)
def disc(r, h=.004, mat='Metal', seg=24, rim=.25): return lathe([(r * .98, -.001), (r, h * .5), (r * .95, h), (r * (1 - rim * .6), h * 1.05), (r * (1 - rim), h * .55), (r * .4, h * .7), (.0002, h * .8)], seg, mat)
def buckle(w=.022, h=.018, r=.0028, mat='Metal'): 
    a = np.arange(16) / 16 * 2 * np.pi; c, s = np.cos(a), np.sin(a); C = np.stack([np.sign(c) * np.abs(c) ** .5 * w, np.sign(s) * np.abs(s) ** .5 * h, 0 * a + r], 1); return join_raw([tube(C, r, 6, mat, closed=True), tube([v3(-w * .1, -h, r * 1.4), v3(-w * .1, h, r * 1.4)], r * .8, 5, mat, n=3)])
def join_raw(ms):
    W = [m.W for m in ms]; o = 0; Fs = []
    for m in ms: Fs.append(m.F + np.where(m.F >= 0, o, 0)); o += len(m.V)
    r = M(np.concatenate([m.V for m in ms]), np.concatenate(Fs), 'x', np.concatenate([m.C for m in ms])); r.mat = np.concatenate([m.mat for m in ms]); r.sharp = np.concatenate([m.sharp for m in ms])
    if all(w is not None for w in W): r.W = np.concatenate(W)
    if any(m.uv is not None for m in ms): r.uv = np.concatenate([cube_uv(m) if m.uv is None else m.uv for m in ms])
    return r
def rope(C, r, mat='Secondary', n=None, twist=22, seg=8, closed=False):
    C = resample(C, n) if n else A(C); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; T, a, b = frames(C); g = np.arange(seg) / seg * 2 * np.pi; rr = r * (1 + .20 * np.cos(3 * g[None] - (L / r / 5.2 * 2 * np.pi / 2)[:, None])); P_ = C[:, None] + (np.cos(g)[None, :, None] * a[:, None] + np.sin(g)[None, :, None] * b[:, None]) * rr[..., None]; m = grid(P_, closed_v=True, mat=mat).fixout(); m.C = np.repeat((.72 + .28 * (rr / r - .8) / .4).reshape(-1, 1), 3, 1).clip(.4, 1.05); return m
def leaf(L=.06, w=.016, mat='Primary', bend=.25, nx=6, fold_=.25, tip=1., curl=0.):
    t = np.linspace(0, 1, nx); ww = w * np.sin(np.pi * t ** .8) ** .8 * (1 - .15 * t) + .0006; z = bend * L * t ** 2; P_ = np.stack([np.stack([s * ww, L * t, z + np.abs(s) * ww * fold_ - curl * L * s * s * t], 1) for s in (-1, -.5, 0, .5, 1)], 1); m = grid(P_, mat=mat); 
    if m.normals()[0][:, 2].mean() < 0: m.flip()
    m.C *= np.repeat(.7 + .35 * t, 5)[:, None] * np.tile([1, .92, .72, .92, 1], nx)[:, None]; m2 = m.solidify(.0012); m2.sharp[:] = 60; return m2
def orient(m, p, d, n): """model with +Y along d and +Z near n"""; d = unit(d); n = A(n, float); n = unit(n - (n @ d) * d); return m.xf(np.stack([np.cross(d, n), d, n], 1)).move(p)
def fur(f, pts, dirs, L, r, mat='Secondary', lift=.45, seed=0, sides=4, n=4, grav=.25, col=(.7, 1.1)):
    """shaggy tufts rooted on surface pts, combed along dirs"""
    rs = np.random.RandomState(seed); N = unit(grad(f, pts, 3e-3)); ms = []; dirs = np.broadcast_to(dirs, pts.shape)
    for p, d, nn in zip(pts, dirs, N): l = L * (.7 + .6 * rs.rand()); d = unit(d + rs.randn(3) * .22); d = unit(d - (d @ nn) * nn); C = [p - nn * .002, p + d * l * .5 + nn * l * lift * .55, p + d * l + nn * l * lift * .5 - v3(0, 0, l * grav)]; ms.append(strand(C, r * (.8 + .5 * rs.rand()), n, sides, .4, mat=mat, up=np.cross(nn, d), tip=.06, root=.85, col=.86 + .2 * rs.rand()))
    o = join_raw(ms); return o
def scatter(m, n, seed=0, fn=None):
    """n roughly even points on a mesh"""
    c = m.centers(); q = m.F.copy(); q[q[:, 3] < 0, 3] = q[q[:, 3] < 0, 2]; ar = .5 * np.linalg.norm(np.cross(m.V[q[:, 2]] - m.V[q[:, 0]], m.V[q[:, 3]] - m.V[q[:, 1]]), axis=1); ar = ar + 1e-12
    if fn is not None: ar = ar * fn(c)
    rs = np.random.RandomState(seed); k = rs.choice(len(c), min(n * 6, 20000), p=ar / ar.sum()); P_ = c[k]; from scipy.spatial import cKDTree; r = np.sqrt(ar.sum() / n) * .72; keep = []; t = cKDTree(P_); dead = np.zeros(len(P_), bool)
    for i in range(len(P_)):
        if dead[i]: continue
        keep.append(i); dead[t.query_ball_point(P_[i], r)] = True
        if len(keep) >= n: break
    return P_[keep]
FOOT_OUT = [(.108, .088), (.082, .078), (.070, .045), (.074, -.01), (.070, -.07), (.063, -.125), (.066, -.175), (.082, -.210), (.103, -.220), (.127, -.207), (.147, -.175), (.160, -.130), (.156, -.08), (.146, -.03), (.145, .03), (.134, .076)]
def outline(pts, n=40, grow=0.):
    P_ = A(pts, float); C = resample(np.r_[P_, P_[:1]], n + 1)[:-1]; T = np.roll(C, -1, 0) - np.roll(C, 1, 0); N = unit(np.stack([T[:, 1], -T[:, 0]], 1)); s = np.sign(((C - C.mean(0)) * N).sum()); return C + N * s * grow
def sole(t=.016, grow=.004, mat='Secondary', heel=0., z=-.002, toe=0.):
    m = plate(outline(FOOT_OUT, 40, grow), t, .003, mat); m.V[:, 2] += z; y = m.V[:, 1]; m.V[:, 2] += toe * sstep(-.13, -.22, y) if toe else 0; m.w()
    m.W = R.weights(m.V * v3(1, 1, 0) + v3(0, 0, .03)); return m
def shoe(P, fat=.0):
    d = smin(cone(P, (.108, .040, .046), (.108, -.035, .048), .043, .042), ell(P, (.112, -.105, .034), (.050, .085, .040)), .03); d = smin(d, ell(P, (.110, -.155, .030), (.044, .062, .036)), .02); d = smin(d, leg(P) - .009, .028); return smax(d - fat, .008 - P[:, 2], .006)
def boot(top=.30, off=0., mat='Primary', t=.004, dec=.5, extra=None, solemat='Secondary', sole_t=.018, grow=.006, f=None):
    g = f or (lambda P: shoe(sym(P))); V = cloth(g, (lambda P: off + (extra(P) if extra else 0)), [lambda P: top - P[:, 2], lambda P: P[:, 0] - .001], (axis(.02, .20, .0095), axis(-.235, .12, .0105), axis(.0, top + .03, .0115)), t=t, mat=mat, dec=dec); s = sole(sole_t, grow, solemat); return V, s
def both(*ms): 
    r = []
    for m in ms: m.w(); r += [m, m.mirror()]
    return r
def trousers(off, hem=.13, top=1.0, mat='Primary', t=.004, dec=.55, hemf=None, f=body_foot, rx=.24, mode='body'):
    return cloth(f, off, [lambda P: top - P[:, 2], lambda P: P[:, 2] - (hem if hemf is None else hem + hemf(P))], (symaxis(rx, .0140), axis(-.19, .20, .0145), axis(hem - .05, top + .03, .0165, [(.5, .06, .012)])), t=t, mat=mat, dec=dec, mode=mode, post=lambda P, d: smax(d, .008 - np.abs(P[:, 0]) - 3 * np.maximum(0, P[:, 2] - .815), .008))
def belt(z=1.005, h=.022, off=.012, mat='Secondary', f=body, tilt=0., prof='flat', buck=True, bm='Metal'):
    n = unit(v3(0, np.sin(tilt), np.cos(tilt))); m = ringm(f, (0, .004, z), n, h, off, mat, 48, prof=prof, r=.4); ms = [m]
    if buck: p, nn = at(f, (0, -.4, z), (0, 1, 0)); ms.append(placed(buckle(h * 1.15, h * 1.1, .0032, bm), p + nn * off, nn))
    for q in ms: q.W = R.weights(q.V, 'trunk')
    return ms
def headg(st=.0095, zlo=.0, zhi=.30, x=.125, y0=-.14, y1=.16): return (symaxis(x, st), axis(y0, y1, st), axis(CH[2] + zlo, CH[2] + zhi, st))
HF_ = lambda P: head(P, HP0)
def skull(P):
    """smooth head without features, for hats and helms"""
    Q = P - CH; d = ell(Q, (0, .016, .150), (.084, .106, .112)); return smin(d, ell(Q, (0, -.008, .10), (.076, .088, .085)), .02)
def onhead(ms): return [m.bind(head=1) for m in ms]
def loops(m):
    """ordered boundary loops of an open sheet"""
    F = m.F; e = []
    for i in range(4):
        j = np.where((i == 3) | ((i == 2) & (F[:, 3] < 0)), 0, i + 1); ok = F[:, i] >= 0; e.append(np.stack([F[ok, i], F[ok, j[ok]]], 1))
    e = np.concatenate(e); _, inv, cnt = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); b = e[cnt[inv.ravel()] == 1]; nx = {}
    for a_, c in b.tolist(): nx.setdefault(a_, []).append(c)
    out = []
    while nx:
        s0 = next(iter(nx)); L = [s0]; c = nx[s0].pop(); 
        if not nx[s0]: del nx[s0]
        while c != s0 and c in nx: L.append(c); d = nx[c].pop(); nx.pop(c) if not nx[c] else None; c = d
        out.append(np.array(L))
    return [l for l in out if len(l) > 5]
def hems(m, r=.004, mat='Trim', sel=None, step=.016, flat=.8, smooth=2, seg=6, lift=.0, ropey=False):
    """piping along the free edges of a sheet; sel(points)->bool mask of loop points to keep"""
    from scipy.spatial import cKDTree
    ms = []; n = m.normals()[0]; t = cKDTree(m.V); m.w()
    for L in loops(m):
        P_ = m.V[L]
        for _ in range(smooth): P_ = .5 * P_ + .25 * (np.roll(P_, 1, 0) + np.roll(P_, -1, 0))
        P_ = P_ + n[L] * lift; runs = [(P_, True)]
        if sel is not None:
            k = sel(P_)
            if not k.any(): continue
            if not k.all():
                s = np.nonzero(~k)[0][0]; k = np.roll(k, -s); Q = np.roll(P_, -s, 0); runs = []; i = 0
                while i < len(k):
                    if k[i]:
                        j = i
                        while j < len(k) and k[j]: j += 1
                        if j - i > 3: runs.append((Q[i:j], False))
                        i = j
                    else: i += 1
        for Q, cl in runs:
            ln = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); c = max(6, int(ln / step)); C = resample_lin(np.r_[Q, Q[:1]] if cl else Q, c + (1 if cl else 0)); C = C[:-1] if cl else C; q = tube(C, r, seg, mat, closed=cl, flat=flat); d, i = t.query(q.V, k=3); w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); q.W = (m.W[i] * w[..., None]).sum(1); ms.append(q)
    return ms
def resample_lin(C, n): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, C[:, i]) for i in range(3)], 1)
def sheet(f, off, regions, g=None, mat='Primary', dec=.55, **k): return cloth(f, off, regions, g or TG, t=0, mat=mat, dec=dec, **k)
def legtube(z0=1.0, z1=.12, rx=((.0, .10), (1, .12)), ry=((.0, .10), (1, .12)), pleats=9, amp=.008, off=.012, nu=40, nv=15, mat='Primary', t=.004, hem=None, cx=0., cy=0., folds=.004, seed=0, solid=True, phase=0.):
    """one wide trouser leg (left; use both()). radii tables are over 0..1 from crotch to hem"""
    a = np.arange(nu) / nu * 2 * np.pi; rows = []; zs = np.r_[np.linspace(z0, .86, 5)[:-1], np.linspace(.86, z1, nv - 4)]; D = np.stack([np.sin(a), -np.cos(a), 0 * a], 1)
    for z in zs:
        c = J['hip'] + (J['knee'] - J['hip']) * np.clip((.93 - z) / .43, 0, 1) + (J['ankle'] - J['knee']) * np.clip((.50 - z) / .415, 0, 1); u = np.clip((.86 - z) / (.86 - z1), 0, 1); c = v3(c[0] + cx * u, c[1] + cy * u, z); ax_, ay_ = np.interp(u, *zip(*rx)), np.interp(u, *zip(*ry)); w = amp * (.25 + .75 * u) * np.cos(pleats * a + phase + .8 * np.sin(a)) + folds * noise(np.c_[D[:, :2] * 2, np.full(nu, z * 14)], 1, seed); P_ = c + D * (np.stack([ax_ + w, ay_ + w, 0 * w], 1)); 
        if hem is not None: P_[:, 2] += u ** 4 * hem(a)
        k = sstep(.845, .96, z)
        if k > 0: X0 = np.maximum(P_[:, 0], .0) ; an = np.arctan2(X0, -(P_[:, 1])); Dh = np.stack([np.sin(an), -np.cos(an), 0 * an], 1); zz = max(z, .905); H = march(body, Dh * .5 + v3(0, 0, zz), -Dh); H = H + Dh * (off + w * .5 * (H[:, 0] > .01))[:, None]; H[:, 2] = z; inner = (np.sin(a) < -.2); P_ = P_ * (1 - k) + H * k
        P_[:, 0] = np.maximum(P_[:, 0], -.004); rows.append(P_)
    m = grid(np.array(rows), closed_v=True, mat=mat); nn, _ = m.normals()
    if (nn * np.tile(D, (len(zs), 1))).sum() < 0: m.flip()
    q = m.V.copy(); q[:, 0] = np.where(q[:, 2] < .84, np.maximum(q[:, 0], .05), q[:, 0]); m.W = R.weights(q, 'trunk'); m.W[:, R.ID['lower_leg_L']] += m.W[:, R.ID['foot_L']] + m.W[:, R.ID['toe_L']]; m.W[:, R.ID['foot_L']] = 0; m.W[:, R.ID['toe_L']] = 0
    m.B = R.build_deform(m.V, m.W); m.B[:, 0] = np.maximum(m.B[:, 0], -.004); return m.solidify(t) if solid else m
DOWN = unit(v3(-.7071, 0, -.7071))
def bell(t0, t1, r0, r1, drop, pleats=8, amp=.005, nu=36, nv=13, mat='Primary', t=.004, p=1.6, solid=True, hem=None, back=.25, arc=None):
    """wide hanging sleeve (left): opens towards the wrist, deepest on the underside"""
    a = np.arange(nu) / nu * 2 * np.pi; B = basis(ADIR, v3(0, -1, 0)); rows = []; dn = DOWN @ B
    for i, u in enumerate(np.linspace(0, 1, nv)):
        s = t0 + (t1 - t0) * u; c = S_ + (E_ - S_) * s if s < 1 else E_ + (W_ - E_) * (s - 1); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); cd = np.clip(d @ unit(dn * v3(1, 1, 0)), -1, 1); r = r0 + (r1 - r0) * u ** 1.1 + drop * u ** p * np.maximum(cd, 0) ** 1.5 + amp * u * np.cos(pleats * a); P_ = c + (d * r[:, None]) @ B.T; P_ = P_ - ADIR * (back * drop * u ** p * np.maximum(cd, 0))[:, None] * (0 if arc else 1); 
        if hem is not None: P_ = P_ + ADIR * (hem(a) * u ** 3)[:, None]
        rows.append(P_)
    m = grid(np.array(rows), closed_v=True, mat=mat).fixout(); W0 = R.weights(m.V, 'arms'); tt = np.repeat(np.linspace(t0, t1, nv), nu); q = np.repeat(np.array([S_ + (E_ - S_) * s if s < 1 else E_ + (W_ - E_) * (s - 1) for s in np.linspace(t0, t1, nv)]), nu, 0); Wc = R.weights(q + ADIR * .001, 'body'); m.W = Wc
    for b in ('hand_L', 'fingers_L'): m.W[:, R.ID['lower_arm_L']] += m.W[:, R.ID[b]]; m.W[:, R.ID[b]] = 0
    return m.solidify(t) if solid else m
def bent(w, h, rad, bands, depth, mat='Primary', nu=9, taper=0., bow=0., t=.005, lip=.0, sub=4, rowlift=.0055):
    """curved banded armour plate: x across, y down (-y), z out. Each band overlaps the next"""
    rows = []; cs = []
    for b in range(bands):
        for q, (dz, dy) in enumerate(((0, 0), (rowlift * .55, .10), (rowlift, .93), (rowlift * .55, 1.0))): rows.append(((b + dy) / bands, dz + lip * ((b + dy) / bands) ** 2)); cs.append((.72, .95, 1.05, .7)[q])
    u = np.linspace(-1, 1, nu); P_ = []
    for v, z in rows: ww = w * (1 + taper * v); an = u * ww / rad; P_.append(np.stack([np.sin(an) * (rad + z), -v * h + bow * u * u, np.cos(an) * (rad + z) - rad], 1))
    m = grid(np.array(P_), mat=mat); m = m if m.normals()[0][:, 2].mean() > 0 else m.flip(); m.C *= np.repeat(cs, nu)[:, None]; return m
SETS = {}
def piece(st, slot):
    def d(fn): SETS.setdefault(st, {})[slot] = fn; return fn
    return d
PAL = {}
def vivid(h):
    import colorsys
    r, g, b = (int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)); a, s_, v = colorsys.rgb_to_hsv(r, g, b); r, g, b = colorsys.hsv_to_rgb(a, min(1, s_ * 1.12), min(1, v * 1.28)); return '#%02x%02x%02x' % tuple(int(x * 255) for x in (r, g, b))
OLD = ('ronin', 'tweaker', 'hype', 'shadow', 'hoplite', 'grove', 'frost', 'kolossus')
def gear_mats(st):
    base_mats(); 
    for k, a in PAL[st].items(): mat(k, *((vivid(a[0][0]),) + tuple(a[0][1:]) if st in OLD and k in ('Metal', 'Trim') else a[0]), **{q: v for q, v in a[1].items() if not (q == 'detail' and v in ('weave', 'leather', 'hammer', 'scratch', 'fur', 'rock', 'marble', 'denim'))})      # anime: flat colour instead of surface noise
def m_(c, rough=.8, metal=0., **k): return ((c, rough, metal), k)
BUDGET = dict(body=16000, head=7000, hands=4200, legs=5200, feet=4400)
def build_piece(st, slot, ao=True):
    ms = SETS[st][slot](); ms = [m for m in ms if m is not None and len(m.F)]; [m.w() for m in ms]
    keep = [m for m in ms if getattr(m, 'solid', False)]; ms = [m for m in ms if not getattr(m, 'solid', False)]; J_ = join([x for x in ms]); bud = BUDGET[slot]; J_.B = None
    if J_.tris() > bud: J_ = J_.remesh_decimate(max(.25, bud / J_.tris()))
    if keep: J_.uv = None; J_ = join([J_] + keep); J_.B = None
    ms = [J_]
    under = []
    if slot == 'head': under = []
    if ao: C_ = J_.C.copy(); bake_ao(ms, under, rays=12, dist=.09); g = np.unique(J_.F[J_.mat == 'Glow']); g = g[g >= 0]; J_.C[g] = C_[g]
    return join(ms)
