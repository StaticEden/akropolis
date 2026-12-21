"""Creature toolkit: own rigs, distance weights, FK+IK action baking."""
from .gearlib import *
from .animlib import ik, align, axang, Rx, Ry, Rz, rot
from .animdefs import loopf, bump
from .set_ragged import tassel
from .set_ronin import sph_m
sin, cos, pi = np.sin, np.cos, np.pi
class Rig:
    def __init__(s, bones, chains=None):
        """bones [(name, parent, head, tail)]; chains {name: (upper, lower, end or None, pole)} for IK"""
        s.b = []; seen = {}
        for n, p, h, t in bones: s.b.append((n, p, A(h, float), A(t, float), v3(0, -1, 0) if abs(unit(A(t, float) - A(h, float))[1]) < .8 else v3(0, 0, 1))); seen[n] = 1
        s.names = [x[0] for x in s.b]; s.id = {n: i for i, n in enumerate(s.names)}; s.d = {x[0]: x for x in s.b}; s.chains = chains or {}
    def mirror_of(s, n): return n[:-2] + ('_R' if n.endswith('_L') else '_L') if n[-2:] in ('_L', '_R') else n
    def w(s, V, only=None, p=5, eps=.02, smooth=6, F=None, rad=None):
        W = np.zeros((len(V), len(s.names)))
        for n in (only or s.names):
            _, _, a, b, _ = s.d[n]; ab = b - a; t = np.clip((V - a) @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(V - a - t[:, None] * ab, axis=1); W[:, s.id[n]] = (1 / (d / (rad or {}).get(n, 1) + eps)) ** p
        W /= W.sum(1, keepdims=True)
        if F is not None and smooth: W = laplace(W, F, smooth, .5)
        return W
    def bind(s, m, *names, **mix):
        m.W = np.zeros((len(m.V), len(s.names)))
        if names: m.W[:, s.id[names[0]]] = 1
        for k, v in mix.items(): m.W[:, s.id[k]] = v
        return m
    def skin(s, m, only=None, **k): m.W = s.w(m.V, only, F=m.F, **k); return m
    def near(s, m, ref):
        """copy weights from the nearest vertex of ref"""
        from scipy.spatial import cKDTree
        m.W = ref.W[cKDTree(ref.V).query(m.V)[1]]; return m
    def rigid_near(s, m, ref):
        from scipy.spatial import cKDTree
        m.W = np.repeat(ref.W[cKDTree(ref.V).query(m.V.mean(0)[None])[1]], len(m.V), 0); return m
    def mir(s, m):
        o = m.copy(); o.V = o.V * v3(-1, 1, 1); o.flip()
        if m.W is not None:
            for i, n in enumerate(s.names): o.W[:, i] = m.W[:, s.id[s.mirror_of(n)]]
        return o
    def solve(s, pose):
        """pose: {bone: (pitch, yaw, roll)} relative to parent in creature axes, {'@bone': (x,y,z)} offsets, {'>chain': (dx,dy,dz[,pitch[,yaw]])} foot target offset from rest (world)"""
        G, P, L = {}, {}, {}; done = {}
        for c, (u, l, e, pole) in s.chains.items():
            if '>' + c in pose: done[u] = c
        ikset = {}
        for n, p, h, t, _ in s.b:
            Gp = G[p] if p else np.eye(3); base = (P[p] + Gp @ (h - s.d[p][2])) if p else h; o = A(pose.get('@' + n, (0, 0, 0)), float); L[n] = o; P[n] = base + Gp @ o
            if n in ikset: G[n] = ikset[n]; continue
            r = pose.get(n); G[n] = Gp @ rot(*r) if r is not None else Gp.copy()
            if n in done:
                u, l, e, pole = s.chains[done[n]]; q = pose['>' + done[n]]; lh, lt = s.d[l][2], s.d[l][3]; T = lt + A(q[:3], float); l1, l2 = np.linalg.norm(lh - h), np.linalg.norm(lt - lh); pw = A(pole, float) if not callable(pole) else pole(Gp); k, a_, pp = ik(P[n], T, l1, l2, pw); r1, r2 = unit(lh - h), unit(lt - lh)
                G[n] = align(r1, A(pole, float), unit(k - P[n]), pp); ikset[l] = align(r2, A(pole, float), unit(a_ - k), pp)
                if e: ikset[e] = rot(-(q[3] if len(q) > 3 else 0), q[4] if len(q) > 4 else 0)
        return G, L
    def bake(s, rig, name, frames_):
        par = {x[0]: x[1] for x in s.b}; B = {n: np.array(rig.data.bones[n].matrix_local.to_3x3()) for n in s.names}; act = bpy.data.actions.new(name); act.use_fake_user = True; act.id_root = 'OBJECT'; N = len(frames_); Q = {n: np.zeros((N, 4)) for n in s.names}; T = {n: np.zeros((N, 3)) for n in s.names}
        for i, f in enumerate(frames_):
            G, L = s.solve(f)
            for n in s.names: D = (G[par[n]].T if par[n] else np.eye(3)) @ G[n]; q = np.array(Matrix((B[n].T @ D @ B[n]).tolist()).to_quaternion()); Q[n][i] = q if i == 0 or q @ Q[n][i - 1] >= 0 else -q; T[n][i] = B[n].T @ L[n]
        for n in s.names:
            for path, dat, k in (('rotation_quaternion', Q[n], 4), ('location', T[n], 3)):
                if path == 'location' and np.abs(dat).max() < 1e-6: continue
                for j in range(k): fc = act.fcurves.new(f'pose.bones["{n}"].{path}', index=j); fc.keyframe_points.add(N); fc.keyframe_points.foreach_set('co', np.stack([np.arange(N), dat[:, j]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', [1] * N); fc.update()
        act.use_frame_range = True; act.frame_start = 0; act.frame_end = N - 1
def lerp_pose(a, b, t):
    o = {}
    for k in set(a) | set(b):
        n = max(len(a.get(k, ())), len(b.get(k, ()))); x = np.r_[A(a.get(k, ()), float), np.zeros(n - len(a.get(k, ())))]; y = np.r_[A(b.get(k, ()), float), np.zeros(n - len(b.get(k, ())))]; o[k] = tuple(x + (y - x) * t)
    return o
def keyed(keys, dur, loop=False, fps=30):
    """[(time, pose)] pchip interpolated; missing channels = 0. '>' chains missing in a key are treated as planted (0 offset)"""
    from scipy.interpolate import PchipInterpolator
    ch = sorted({(k, i) for _, p in keys for k in p for i in range(len(p[k]))}); t = [k[0] for k in keys]; Y = np.array([[(k[1].get(c, ()) + (0,) * 9)[i] if isinstance(k[1].get(c, ()), tuple) else 0 for c, i in ch] for k in keys], float); f = PchipInterpolator(t, Y); out = []
    for x in np.arange(int(round(dur * fps)) + 1) / fps:
        v = f(np.clip(x, t[0], t[-1])); p = {}
        for (c, i), q in zip(ch, v): p.setdefault(c, []).append(q)
        out.append({k: tuple(q) for k, q in p.items()})
    return out
def plus(a, **k):
    o = dict(a)
    for n, v in k.items(): n = {'_': '@', 'I': '>'}.get(n[0], '') + n[1:] if n[0] in '_I' and n not in a else n; u = o.get(n, ()); m = max(len(u), len(v)); o[n] = tuple((u[i] if i < len(u) else 0) + (v[i] if i < len(v) else 0) for i in range(m))
    return o
MON = {}
def monster(n):
    def d(fn): MON[n] = fn; return fn
    return d
def sdfmesh(f, X, Y, Z, mat, dec=None, sharp=180., relax=2):
    V, F, _ = surface_nets(f, X, Y, Z, relax=relax); m = M(V, F, mat)
    if dec: m = m.remesh_decimate(dec)
    m.sharp[:] = sharp; return m
def mmat(**k):
    MATS.clear()
    for n, (a, kw) in k.items(): mat(n, *a, **kw)
def eyeball(c, r, d, iris='Eye', slit=False, k=14):
    """simple creature eye: dark ball with coloured iris and pupil, glossy"""
    m = lathe([(.0002, r)] + [(r * sin(a), r * cos(a)) for a in np.radians([10, 22, 36, 48, 70, 100, 140, 178])], k, 'EyeDark').xf(basis(d, (1, 0, 0) if abs(unit(A(d, float))[0]) < .9 else (0, 1, 0))).move(c); dd = unit(d); q = (m.centers() - A(c)) @ dd / r; m.mat[(q < cos(np.radians(20 if not slit else 14))) & (q > cos(np.radians(47)))] = iris; return m
def build_monster(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; rig, parts_, acts, extra = MON[name](); glow = extra.get('noao', set()); bud = extra.get('tris', 18000); ms = [m for m in parts_ if m is not None and len(m.F)]
    for m in ms: assert m.W is not None, (name, m.mat[0]); m.B = None
    tot = sum(m.tris() for m in ms)
    if tot > bud:
        class _N: pass
        old = R.NAMES[:]; R.NAMES[:] = rig.names
        big = [m for m in ms if m.tris() > 400]; bt = sum(m.tris() for m in big); r = max(.25, (bud - (tot - bt)) / bt); ms = [(lambda q, sh: (setattr(q, 'sharp', np.full(len(q.F), sh)), q)[1])(m.remesh_decimate(r), m.sharp.min()) if m.tris() > 400 else m for m in ms]; R.NAMES[:] = old
    oc = [m for m in ms if set(m.mat) & glow == set()]; bake_ao(oc, [m for m in ms if set(m.mat) & glow and extra.get('occl', True)], dist=extra.get('ao', .15), rays=14, strength=.8); arm_ = make_rig(rig.b); 
    by = {}
    for m in ms: by.setdefault(round(float(m.sharp.min())), []).append(m)
    old = R.NAMES[:]; R.NAMES[:] = rig.names
    for i, (sh, g) in enumerate(sorted(by.items(), reverse=True)):
        J_ = join_raw(g); J_.sharp[:] = sh; to_obj('Body' if i == 0 else f'Detail_{i}', J_, arm_, None, bnames=rig.names)
    R.NAMES[:] = old; arm_.animation_data_create()
    for pb in arm_.pose.bones: pb.rotation_mode = 'QUATERNION'
    for n, fr in acts.items(): rig.bake(arm_, n, fr)
    arm_.animation_data.action = bpy.data.actions['idle']; bpy.context.scene.frame_set(0); export(f'monsters/{name}.glb', anims=True)
