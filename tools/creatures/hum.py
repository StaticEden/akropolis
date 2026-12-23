"""Humanoid creatures on the CC0 MakeHuman body: any build and height, own small skeleton, IK feet, cloth simulated by Blender."""
from beast import *
sys.path.insert(0, os.path.dirname(HERE))
from human import mh, body as HB
HN = ['root', 'hips', 'spine', 'chest', 'neck', 'head', 'jaw'] + [n + s for s in ('_L', '_R') for n in ('shoulder', 'upper_arm', 'lower_arm', 'hand', 'fingers', 'fingers2', 'thumb', 'upper_leg', 'lower_leg', 'foot', 'toe')]
MAPB = dict(ring='fingers', ring2='fingers2', thumb2='thumb', weapon='hand', ear='head', hair_1='head', hair_2='head', cloth_front_1='hips', cloth_front_2='hips', cloth_back_1='hips', cloth_back_2='hips', tail_1='hips', tail_2='hips', tail_3='hips')
class Human:
    """sex, muscle, weight, H height; loc: local MakeHuman shapes; .g = skin surface, .J joints (left side), .bones ready for Rig3"""
    def __init__(s, sex='m', muscle=.8, weight=.5, H=1.8, prop=.9, loc=None, base=True, race=None, height=0., tw=None):
        V = mh.macro(sex, muscle, weight, prop, height, race or dict(caucasian=1.)); mh.local(V, {**(HB.FACE[sex] if base else {}), **(loc or {})}); z0 = V[:HB.NB, 1].min(); k = H / (V[:HB.NB, 1].max() - z0); P = V.copy(); P[:, 1] -= z0; P = mh.cv(P) * k; j = lambda n: mh.cv(mh.joint(V, n) - A([0, z0, 0])) * k; s.j = j; s.k = H / 1.8
        b = mh.base(); Fp, Ft = HB.tris(b, b.groups['body']); u, inv = np.unique(Fp, return_inverse=True); F = inv.reshape(-1, 3); W0 = HB.weights(); W = np.zeros((len(W0), len(HN)))
        for i, n in enumerate(HB.NAMES): c, sd = (n[:-2], n[-2:]) if n[-2:] in ('_L', '_R') else (n, ''); q = MAPB.get(c, c); W[:, HN.index(q if q in HN else q + sd)] += W0[:, i]
        s.g = G(P[u], F, 'Skin', w=W[u]); s.P, s.W = P, W; F_ = {f: [j(f'l-finger-{f}-{i}') for i in (1, 2, 3, 4)] for f in range(1, 6)}; J = dict(hips=j('pelvis'), spine=j('spine-3'), chest=j('spine-2'), neck=j('neck'), head=j('head'), crown=A([0, j('head-2')[1], H]), jaw=j('jaw'), clav=j('l-clavicle'), shoulder=j('l-shoulder'), elbow=j('l-elbow'), wrist=j('l-hand'), hip=j('l-upper-leg'), knee=j('l-knee'), ankle=j('l-ankle'), ball=j('l-foot-1'), eye=j('l-eye'), knuckle=(F_[2][0] + F_[3][0] + F_[4][0]) / 3, pip=(F_[2][1] + F_[3][1] + F_[4][1]) / 3, ftip=(F_[2][3] + F_[3][3] + F_[4][3]) / 3, th1=F_[1][0], th2=F_[1][3]); s.F = F_
        J['ball'][2] = max(.02 * s.k, J['ball'][2]); s.J = J; s.H = H; J['toe'] = J['ball'] + A([0, -.07 * s.k, 0]); hd = unit(J['knuckle'] - J['wrist']); hf = unit((F_[2][0] - F_[5][0]) - ((F_[2][0] - F_[5][0]) @ hd) * hd); hn = np.cross(hf, hd); hn = hn if hn @ (F_[3][3] - F_[3][0]) > 0 else -hn; s.hand = (hd, hf, hn); s.grip = J['wrist'] + hd * np.linalg.norm(J['knuckle'] - J['wrist']) * .95 + hn * .032 * s.k
        s.bones = [('root', None, (0, 0, 0), (0, 0, .1)), ('hips', 'root', J['hips'], J['spine']), ('spine', 'hips', J['spine'], J['chest']), ('chest', 'spine', J['chest'], J['neck']), ('neck', 'chest', J['neck'], J['head']), ('head', 'neck', J['head'], J['crown']), ('jaw', 'head', J['jaw'], J['jaw'] + A([0, -.09, -.05]) * s.k)]
        for sd, q in (('_L', 1), ('_R', -1)):
            m = lambda p: A(p, float) * v3(q, 1, 1); s.bones += [('shoulder' + sd, 'chest', m(J['clav']), m(J['shoulder'])), ('upper_arm' + sd, 'shoulder' + sd, m(J['shoulder']), m(J['elbow'])), ('lower_arm' + sd, 'upper_arm' + sd, m(J['elbow']), m(J['wrist'])), ('hand' + sd, 'lower_arm' + sd, m(J['wrist']), m(J['knuckle'])), ('fingers' + sd, 'hand' + sd, m(J['knuckle']), m(J['pip'])), ('fingers2' + sd, 'fingers' + sd, m(J['pip']), m(J['ftip'])), ('thumb' + sd, 'hand' + sd, m(J['th1']), m(J['th2'])),
                ('upper_leg' + sd, 'hips', m(J['hip']), m(J['knee'])), ('lower_leg' + sd, 'upper_leg' + sd, m(J['knee']), m(J['ankle'])), ('foot' + sd, 'lower_leg' + sd, m(J['ankle']), m(J['ball'])), ('toe' + sd, 'foot' + sd, m(J['ball']), m(J['toe']))]
        s.chains = {'f' + sd: ('upper_leg_' + sd, 'lower_leg_' + sd, 'foot_' + sd, (.12 * q, -1, 0)) for sd, q in (('L', 1), ('R', -1))}
    def rig(s, extra=(), springs=None, chains=None): return Rig3(s.bones + list(extra), {**s.chains, **(chains or {})}, springs, paws=('fL', 'fR'))
    def W1(s, g, rg): g.w = np.concatenate([g.w, np.zeros((len(g.v), len(rg.names) - g.w.shape[1]))], 1) if g.w.shape[1] < len(rg.names) else g.w; return g
    def weigh(s, g, rg, sharp=1., only=None):
        """weights of the nearest skin point"""
        W = s.g.w.copy(); 
        if only: k = [i for i, n in enumerate(HN) if n not in only]; W[:, k] = 0
        ok = W.sum(1) > .3; t = cKDTree(s.g.v[ok]); d, i = t.query(g.v, k=4); w = 1 / (d + .004 * s.k); o = (W[ok][i] * w[..., None]).sum(1); o = o / o.sum(1, keepdims=True); o = o ** sharp; o /= o.sum(1, keepdims=True); g.w = np.zeros((len(g.v), len(rg.names))); g.w[:, [rg.id[n] for n in HN]] = o; return g
    def part(s, *names, thr=.5):
        """piece of skin mainly ruled by these bones"""
        w = s.g.w[:, [HN.index(n) for n in names]].sum(1); return s.g.keep(w[s.g.f].mean(1) > thr)
    def surf(s, g, sub=1):
        """smooth subdivision (loop-like)"""
        for _ in range(sub): g = subdiv(g)
        return g
def subdiv(g):
    k = g.key; e = np.concatenate([g.f[:, [0, 1]], g.f[:, [1, 2]], g.f[:, [2, 0]]]); q = np.sort(e, 1); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); n = len(g.v); m = len(g.f); a, b, c = [n + inv[i * m:(i + 1) * m] for i in range(3)]; F = np.concatenate([np.stack([g.f[:, 0], a, c], 1), np.stack([g.f[:, 1], b, a], 1), np.stack([g.f[:, 2], c, b], 1), np.stack([a, b, c], 1)]); f = lambda x: np.concatenate([x, (x[u[:, 0]] + x[u[:, 1]]) / 2]); o = G(f(g.v), F, g.mat, uv=f(g.uv), c=f(g.c), w=None if g.w is None else f(g.w))
    d = g.v[u[:, 1]] - g.v[u[:, 0]]; off = ((d * g.n[u[:, 0]]).sum(1, keepdims=True) * g.n[u[:, 0]] - (d * g.n[u[:, 1]]).sum(1, keepdims=True) * g.n[u[:, 1]]) * -.125; o.v[n:] += off; ks = np.sort(k[u], 1); o.key = np.r_[k, k.max() + 1 + np.unique(ks, axis=0, return_inverse=True)[1].ravel()]; return o.renorm()
def bmesh_of(name, v, f):
    me = bpy.data.meshes.new(name); me.from_pydata(A(v).tolist(), [], A(f).tolist()); me.update(); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob
def drape(P, coll, pin=None, frames=40, thick=.008, mass=.35, stiff=12, bend=.6, grav=1., wind=None, sub=1, shrink=0., closed=False, steps=6, moves=None, sew=None, selfc=False):
    """cloth simulation. P (nu, nv, 3) grid, coll list of G, pin bool grid. returns grid after the simulation"""
    nu, nv = P.shape[:2]; I = np.arange(nu * nv).reshape(nu, nv); a = np.c_[I, I[:, :1]] if closed else I; F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4); ob = bmesh_of('cloth', P.reshape(-1, 3), F); C_ = []
    for g in coll: c = bmesh_of('coll', g.v, g.f); md = c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = thick; c.collision.cloth_friction = 12; C_.append(c)
    md = ob.modifiers.new('cl', 'CLOTH'); st = md.settings; st.quality = steps; st.mass = mass; st.tension_stiffness = st.compression_stiffness = stiff; st.shear_stiffness = stiff * .4; st.bending_stiffness = bend; st.air_damping = 1.5; st.shrink_min = shrink; md.collision_settings.distance_min = thick; md.collision_settings.collision_quality = 3; md.collision_settings.use_self_collision = selfc; md.collision_settings.self_distance_min = thick
    if pin is not None: vg = ob.vertex_groups.new(name='pin'); [vg.add([int(i)], float(w), 'REPLACE') for i, w in enumerate(A(pin, float).ravel()) if w > 0]; st.vertex_group_mass = 'pin'
    sc = bpy.context.scene; sc.gravity = (0, 0, -9.8 * grav)
    if wind is not None: bpy.ops.object.effector_add(type='WIND', location=(0, 0, 0)); w = bpy.context.object; w.rotation_mode = 'QUATERNION'; w.rotation_quaternion = Vector(wind).to_track_quat('Z', 'Y'); w.field.strength = float(np.linalg.norm(wind)); w.field.noise = 1.5
    md.point_cache.frame_start = 1; md.point_cache.frame_end = frames + 1; sc.frame_end = frames + 1
    for f in range(1, frames + 1): sc.frame_set(f)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.zeros(len(e.vertices) * 3); e.vertices.foreach_get('co', V)
    for o in [ob] + C_ + [x for x in bpy.data.objects if x.type == 'EMPTY' and x.field.type == 'WIND']: bpy.data.objects.remove(o)
    sc.frame_set(1); return V.reshape(nu, nv, 3)
def clothg(P, mat, closed=False, tile=1., thick=.0, smooth_=1, hole=None):
    """grid -> surface with UVs along the weave (metres / tile); thick > 0 gives it a back and an edge"""
    nu, nv = P.shape[:2]; Q = np.concatenate([P, P[:, :1]], 1) if closed else P; du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2).mean(0))]; g = gm(gridm(Q), mat); n = Q.shape[1]; g.uv = np.stack([np.tile(dv, nu), np.repeat(du, n)], 1) / tile
    if closed: k = np.arange(nu * n).reshape(nu, n).copy(); k[:, -1] = k[:, 0]; g.key = np.unique(k.ravel(), return_inverse=True)[1]
    if hole is not None:
        g = g.keep(~hole(g.cen(), g.uv[g.f].mean(1))); c = comps(np.zeros((g.key.max() + 1, 3)), g.key[g.f])[g.key[g.f[:, 0]]]; n_ = np.bincount(c); g = g.keep(n_[c] > .05 * len(g.f))      # no floating scraps
    g.renorm()
    if not thick: return g
    e = np.concatenate([g.f[:, [0, 1]], g.f[:, [1, 2]], g.f[:, [2, 0]]]); q = np.sort(g.key[e], 1); _, inv, c = np.unique(q, axis=0, return_inverse=True, return_counts=True); b = e[c[inv.ravel()] == 1]; m = len(g.v); V = np.r_[g.v, g.v - g.n * thick]; bi = np.unique(b); bm = np.full(m, -1); bm[bi] = np.arange(len(bi)); o = G(V, np.r_[g.f, g.f[:, ::-1] + m], mat, np.r_[g.n, -g.n], np.r_[g.uv, g.uv]); o.key = np.r_[g.key, g.key + g.key.max() + 1]; rim = G(np.r_[g.v[bi], g.v[bi] - g.n[bi] * thick], np.r_[np.stack([bm[b[:, 1]], bm[b[:, 0]], bm[b[:, 0]] + len(bi)], 1), np.stack([bm[b[:, 1]], bm[b[:, 0]] + len(bi), bm[b[:, 1]] + len(bi)], 1)], mat, uv=np.r_[g.uv[bi], g.uv[bi] + .01]); return cat([o, rim])
# ------------------------------------------------------------------ poses
F2 = {'>fL': (0, 0, 0, 0), '>fR': (0, 0, 0, 0)}
def ARM(s, fwd=0., out=0., tw=0., el=0., wr=(0, 0, 0), sh=0.):
    """arm pose from the A-pose: fwd = swing forward, out = degrees away from the side (0 hangs down, 90 level), el = elbow bend"""
    q = 1 if s == 'L' else -1; return {'shoulder_' + s: (0, 0, -q * sh), 'upper_arm_' + s: ('arm', fwd, out, tw), 'lower_arm_' + s: ('elb', el), 'hand_' + s: tuple(wr)}
def FIST(s, a=62., th=20.): q = 1 if s == 'L' else -1; return {'fingers_' + s: ('curl', a), 'fingers2_' + s: ('curl', a * 1.15), 'thumb_' + s: ('curl', th)}
def euler(R):
    """inverse of E(p, y, r) = Rz(y) Rx(p) Ry(r)"""
    p = math.asin(np.clip(R[2, 1], -1, 1)); return tuple(np.degrees([p, math.atan2(-R[0, 1], R[1, 1]), math.atan2(-R[2, 0], R[2, 2])]))
def axrot(ax, deg): from scipy.spatial.transform import Rotation; return Rotation.from_rotvec(unit(ax) * rad(deg)).as_matrix()
class Poser:
    """turns the symbolic arm entries into angles for one Human"""
    def __init__(s, h, rg=None, aims=None): s.h = h; s.rg = rg; s.aims = aims or {}; J = h.J; s.dirs = unit(J['elbow'] - J['shoulder']); s.fa = unit(J['wrist'] - J['elbow'])
    def __call__(s, *ds):
        o = pose(*[{k: v for k, v in d.items() if not (len(v) and isinstance(v[0], str))} for d in ds]); sy = {}
        for d in ds: sy.update({k: v for k, v in d.items() if len(v) and isinstance(v[0], str)})
        for k, v in sy.items():
            q = 1 if k.endswith('_L') else -1; m = v3(q, 1, 1)
            if v[0] == 'arm':
                f, a, tw = rad(v[1]), rad(v[2]), v[3]; d = v3(sin(a), 0, -cos(a)); d = v3(d[0], -sin(f) * cos(a), -cos(f) * cos(a)) if abs(v[1]) < 180 else d; R = axrot(d, tw) @ arc(s.dirs, unit(d))
                R = np.diag([q, 1, 1]) @ R @ np.diag([q, 1, 1]); o[k] = euler(R)
            elif v[0] == 'elb': ax = np.cross(s.dirs, v3(0, -1, 0)); R = axrot(ax, v[1]); R = np.diag([q, 1, 1]) @ R @ np.diag([q, 1, 1]); o[k] = euler(R)
            elif v[0] == 'curl':
                hd, hf, hn = s.h.hand; ax = np.cross(hd, hn) if not k.startswith('thumb') else np.cross(unit(s.h.J['th2'] - s.h.J['th1']), hn * .7 - hf * .5); R = axrot(ax, v[1]); R = np.diag([q, 1, 1]) @ R @ np.diag([q, 1, 1]); o[k] = euler(R)
        for k, d in s.aims.items():                       # weapon bones: ('aim', x, y, z) = where the shaft points in the world
            if k in sy: Gg, _ = s.rg.solve(o); o[k] = euler(Gg[s.rg.d[k][1]].T @ arc(unit(d), unit(sy[k][1:])))
        return o
def hwalk(PS, base, H, T, stride, lift=.05, arms=1., bob=1., lean=4, extra=None, duty=.62, hip=1., toe=34, wide=0.):
    L = H * .5
    def f(t):
        a = 2 * pi * t; o = {'@hips': (.012 * H * cos(a) * hip, 0, (.010 * H * cos(2 * a + .4) - .014 * H) * bob), 'hips': (0, -6 * cos(a) * hip * -1, 3.4 * cos(a) * hip), 'spine': (lean * .5, -2 * cos(a), -2 * cos(a)), 'chest': (lean * .5 + 1.2 * sin(2 * a), -9 * cos(a) * arms, -1.8 * cos(a)), 'neck': (-lean * .3, 3 * cos(a), 0), 'head': (-lean * .4 - 1.2 * sin(2 * a - .4), 6 * cos(a), .8 * cos(a))}
        for s, p0 in (('L', 0.), ('R', .5)):
            p = (t + p0) % 1; x = list(step(p, stride, lift * H, duty, toe)); u = p / duty; q = 1 if s == 'L' else -1
            if p < duty: x[3] = 16 * (1 - ssm(0, .16, u)) - 26 * ssm(.62, 1., u)
            else: v = (p - duty) / (1 - duty); x[3] = -26 * (1 - ssm(0, .35, v)) - toe * .5 * sin(pi * min(1, v * 1.5)) * (v < .67) + 16 * ssm(.6, 1, v)
            x[0] = wide * q; o['>f' + s] = tuple(x)
        sw = lambda s, k: {'upper_arm_' + s: (k * 17 * arms, 0, 0), 'lower_arm_' + s: (-6 * arms * max(0, -k), 0, 0)}; return PS(base, o, sw('L', cos(a)), sw('R', -cos(a)), extra(t) if extra else {})
    return loop(T, f)
def hdie(PS, base, H, T=2., back=False, extra=None, drop=None):
    """knees, then chest, then still"""
    k = H / 1.8; ex = extra or (lambda q: {}); J = PS.h.J; hz = J['hips'][2]; kn = {'>fL': (.03 * k, .10 * k, .0, -38), '>fR': (-.03 * k, .34 * k, .02 * k, -60)}; dn = {'>fL': (.05 * k, .42 * k, .03 * k, -78), '>fR': (-.06 * k, .50 * k, .03 * k, -80)}; ly = {'>fL': (.10 * k, .62 * k, .03 * k, -84), '>fR': (-.10 * k, .78 * k, .02 * k, -84)}
    return keys([(0, PS(base)), (.22, PS(base, {'chest': (-14, 6, 5), 'head': (-18, 4, 8), '@hips': (0, .06 * k, -.03 * k), 'spine': (-6, 0, 0)}, ex(.2))), (.70, PS(base, kn, {'@hips': (0, .06 * k, -hz * .30), 'hips': (6, 0, 0), 'spine': (12, 0, 4), 'chest': (16, 0, 4), 'head': (14, 0, -6)}, ex(.6))), (1.02, PS(base, dn, {'@hips': (0, .06 * k, -hz * .50), 'hips': (4, 0, 0), 'spine': (10, 0, 4), 'chest': (10, 0, 4), 'head': (10, 0, -8)}, ex(.8))), (1.18, PS(base, dn, {'@hips': (0, .06 * k, -hz * .47), 'hips': (6, 0, 2), 'spine': (14, 0, 5), 'chest': (16, 0, 5), 'head': (20, 0, -8)}, ex(.85))), (1.55, PS(base, ly, {'@hips': (0, -.10 * k, -hz * .86), 'hips': (74, 4, 6), 'spine': (4, 0, 2), 'chest': (2, 0, 2), 'head': (-10, 24, 0)}, ex(1.))), (1.64, PS(base, ly, {'@hips': (0, -.12 * k, -hz * .835), 'hips': (78, 4, 6), 'spine': (4, 0, 2), 'chest': (0, 0, 2), 'head': (-14, 28, 0)}, ex(1.))), (1.80, PS(base, ly, {'@hips': (0, -.12 * k, -hz * .87), 'hips': (82, 4, 6), 'spine': (3, 0, 2), 'chest': (2, 0, 2), 'head': (-8, 30, 0)}, ex(1.))), (T, PS(base, ly, {'@hips': (0, -.12 * k, -hz * .87), 'hips': (82, 4, 6), 'spine': (3, 0, 2), 'chest': (2, 0, 2), 'head': (-8, 30, 0)}, ex(1.)))])
def hhit(PS, base, H, T=.5): k = H / 1.8; return keys([(0, PS(base)), (.08, PS(base, {'@hips': (0, .06 * k, -.03 * k), 'spine': (-8, 6, 0), 'chest': (-10, 10, 4), 'neck': (-4, 0, 0), 'head': (-14, 8, 8), 'upper_arm_L': (8, 0, -8), 'upper_arm_R': (8, 0, 8)})), (.22, PS(base, {'@hips': (0, .03 * k, -.03 * k), 'spine': (4, 2, 0), 'chest': (4, 2, 0), 'head': (6, 2, 0)})), (T, PS(base))])
def ring_on(f, z, n, off, c=(0, 0), far=.40):
    """points round a body at height z, off metres outside the surface f"""
    a = np.arange(n) / n * 2 * pi; D = -np.stack([cos(a), sin(a), 0 * a], 1); Q = march(f, v3(c[0], c[1], z) - D * far, D, 50); r = np.linalg.norm(Q[:, :2] - A(c), axis=1); r = np.minimum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2 + .03); from scipy.ndimage import gaussian_filter1d; r = gaussian_filter1d(r, n / 30, mode='wrap') + off; return np.stack([c[0] + r * cos(a), c[1] + r * sin(a), 0 * a + z], 1), a, r
def cloak_grid(f, half, nu, nv, length, front=-.05, z0=2.2, flare=.25, wave=.04, k=1., yb=None):
    """cloth laid over both shoulders and hanging down the back: starts at y = front, follows the body surface, then falls"""
    v = np.linspace(-1, 1, nv); n0 = max(4, int(nu * .25)); ys = np.linspace(front, .12 * k, n0); R_ = []
    for y in ys: P = np.stack([v * half, 0 * v + y, 0 * v + z0], 1); Q = march(f, P, v3(0, 0, -1) * np.ones((nv, 1)), 60, z0 * .45); R_.append(Q + [0, 0, .025 * k])
    b = R_[-1].copy()
    for i in range(1, nu - n0 + 1): u = i / (nu - n0); q = b.copy(); q[:, 0] *= 1 + flare * u; q[:, 0] += .02 * k * np.sin(v * 7 + 1) * u; q[:, 1] = (b[:, 1] + .05 * k + wave * np.sin(v * 11 + .5) * min(1, u * 3) + .04 * u); q[:, 2] = b[:, 2] * (1 - min(1, u * 2.5)) + min(1, u * 2.5) * b[:, 2].max() - length * u; R_.append(q)
    return np.array(R_)
def face_scan(name, dec=None): return scan_load(name, dec)
def skirt_bones(z0, z1, rx, ry, cy, n=6, root='hips', grow=1.35):
    o = []
    for i in range(n): a = (i + .5) / n * 2 * pi; d = v3(sin(a) * rx, -cos(a) * ry, 0); c = v3(0, cy, 0); zm = (z0 + z1) / 2; o += [(f'sk{i}_1', root, c + d + [0, 0, z0], c + d * (1 + grow) / 2 + [0, 0, zm]), (f'sk{i}_2', f'sk{i}_1', c + d * (1 + grow) / 2 + [0, 0, zm], c + d * grow + [0, 0, z1])]
    return o
def skirt_springs(n=6, k=70, c=8, g=10): return {f'sk{i}_{j}': (k * (1 if j == 1 else .7), c * (1 if j == 1 else .85), g) for i in range(n) for j in (1, 2)}
def skirt_w(g, rg, h, z0, z1, cy, n=6, leg=.45, hold=.10):
    """hips at the top, then swinging bones, partly carried by the legs"""
    h.weigh(g, rg, 1., ['hips', 'upper_leg_L', 'upper_leg_R', 'lower_leg_L', 'lower_leg_R']); u = np.clip((z0 - g.v[:, 2]) / (z0 - z1), 0, 1); a = (np.arctan2(g.v[:, 0], -(g.v[:, 1] - cy)) / (2 * pi) * n - .5) % n; i = a.astype(int) % n; f = a - np.floor(a); W = np.zeros_like(g.w); r = np.arange(len(u)); k2 = ssm(.35, .75, u)
    for j, wt in ((i, 1 - f), ((i + 1) % n, f)): W[r, [rg.id[f'sk{q}_1'] for q in j]] += wt * (1 - k2); W[r, [rg.id[f'sk{q}_2'] for q in j]] += wt * k2
    t = ssm(0, .30, u)[:, None]; H_ = np.zeros_like(W); H_[:, rg.id['hips']] = 1; lg = leg * (1 - .3 * u[:, None]); g.w = H_ * (1 - t) + t * (W * (1 - lg) + g.w * lg); return g
def skirt_grid(f, cy, z0, z1, nu, nv, off=.012, folds=11, amp=.25, flare=.55, k=1., rmin=(.15, .11)):
    w = np.linspace(0, 1, nu); R0, th, r0 = ring_on(f, z0, nv, off, (0, cy)); pl = 1 + amp * sin(folds * th + 1.5 * sin(2 * th)); rr = r0[None] * (1 + .08 * np.outer(np.minimum(1, w * 5), pl * 2 - 1.6)); m = np.hypot(rmin[0] * cos(th), rmin[1] * sin(th)) * k; rr[1:] = np.maximum(rr[1:], m[None]) * (1 + flare * w[1:, None] ** .9 * pl[None]); return np.stack([rr * cos(th), rr * sin(th) + cy, np.repeat((z0 + (z1 - z0) * w)[:, None], nv, 1)], -1), R0
