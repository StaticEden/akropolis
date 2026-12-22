"""The four playable races."""
from .hair import *
RACES = {
 'akropolitan': dict(hp=dict(), skin='#d9a07c', hair='#5a3620', eyes='#4f8090', accent='#c9973f'),
 'marmoreal': dict(hp=dict(jaw=.97, chin=.96, nose=1.05, browz=.1445), skin='#e6dfd2', hair='#d8cfc0', eyes='#b98a3a', accent='#e0a93a'),
 'fennari': dict(hp=dict(jaw=.93, chin=.84, cheek=1.02, nose=.72, eyes=1.05, eyex=.0392), skin='#c98f63', hair='#b4501f', eyes='#c7a326', accent='#f0e2c8'),
 'cindral': dict(hp=dict(jaw=1.05, chin=1.14, cheek=.99, nose=1.1, browz=.1415), skin='#5a4a4c', hair='#2a1c1e', eyes='#ff9a2e', accent='#ff6a1c')}
def race_mats(r):
    d = RACES[r]; base_mats(); k = dict(MATS['Skin'])
    mat('Skin', d['skin'], .55, detail='skin', scale=.12); mat('Hair', d['hair'], .52, detail='hair', scale=.10); mat('Eyes', d['eyes'], .12); mat('Accent', d['accent'], .35, .9)
    if r == 'marmoreal': mat('Skin', d['skin'], .28, detail='marble', scale=.34); mat('Accent', d['accent'], .22, 1.); mat('Hair', d['hair'], .4, detail='hair', scale=.1)
    if r == 'fennari': mat('Accent', d['accent'], .8, 0, detail='fur', scale=.10)
    if r == 'cindral': mat('Skin', d['skin'], .62, detail='rock', scale=.16, nstr=.7); mat('Accent', d['accent'], .5, 0, emit='#ff5a14', estr=3.0); mat('Eyes', d['eyes'], .2, 0, emit='#ff7a1a', estr=.8)
def walk(f, p, d, n=16, step=.012, jit=.55, seed=0, dry=.0):
    rs = np.random.RandomState(seed); p = snap(f, A(p, float)[None]); d = unit(A(d, float)[None]); C = [p[0]]; w = 0
    for i in range(n): N = unit(grad(f, p, 3e-3)); w = w * .3 + rs.randn() * jit; d = unit(d + np.cross(N, d) * w); d = unit(d - (d * N).sum() * N); p = snap(f, p + d * step * (.7 + .6 * rs.rand())); C.append(p[0]); d = unit(d * .6 + A([1, 1, 1]) * 0 + d * .4)
    return np.array(C)
def seam(f, C, r=.0017, mat='Accent', off=.0002, seg=5):
    C = resample(C, len(C) * 2 - 1) if False else C; N = unit(grad(f, C, 3e-3)); n = len(C); t = np.linspace(0, 1, n); rr = r * (.55 + .45 * np.sin(np.arange(n) * 1.9) ** 2) * np.where(t > .7, 1.05 - (np.maximum(t - .7, 0) / .3) ** 1.5 * .9, 1); T = unit(np.gradient(C, axis=0)); S_ = unit(np.cross(N, T)); a = np.array([-1, -.55, 0, .55, 1]); h = np.array([-.35, .30, .50, .30, -.35]); P_ = C[:, None] + S_[:, None] * (a[None, :, None] * rr[:, None, None]) + N[:, None] * (h[None, :, None] * rr[:, None, None] + off); m = grid(P_, mat=mat); nn, _ = m.normals()
    if (nn.reshape(n, 5, 3)[:, 2] * N).sum() < 0: m.flip()
    m.sharp[:] = 180; return m
def network(f, seeds, r=.0017, n=16, step=.012, jit=.5, branch=3, mat='Accent', seed=0):
    ms = []; lines = []
    for i, (p, d) in enumerate(seeds):
        C = walk(f, p, d, n, step, jit, seed + i); lines.append(C); rs = np.random.RandomState(seed + 50 + i)
        for b in range(branch): k = rs.randint(2, max(3, n - 3)); dd = C[k + 1] - C[k]; N = unit(grad(f, C[k:k + 1], 3e-3))[0]; q = dd + np.cross(N, dd) * rs.choice([-1.3, 1.3]); lines.append(walk(f, C[k], q, max(4, n // 3), step * .85, jit, seed + 100 + i * 7 + b))
    for j, C in enumerate(lines): ms.append(seam(f, C, r * (1 if j < 1e9 and len(C) > n * .6 else .7), mat))
    return ms, np.concatenate(lines)
def near_tint(m, pts, col, w):
    from scipy.spatial import cKDTree
    d, _ = cKDTree(pts).query(m.V); a = np.exp(-(d / w) ** 2)[:, None]; m.C *= 1 - a * (1 - A(col))
EARB = CH + v3(.046, .010, .222)
def fox_ear():
    """big expressive ears: clean shell, light inner fur in three clumps. Shape keys droop and perk are made by ear_pose"""
    b = EARB; R_ = basis(unit(v3(.40, .04, 1)), v3(.55, -1, 0)); H = .150
    wf = lambda t: .047 * (1 - t ** 1.5) * (1 + .30 * np.sin(t * 3)) + .0012
    def f(P):
        q = (P - b) @ R_; t = np.clip(q[:, 2] / H, 0, 1); w = wf(t); th = .017 * (1 - t) + .003; y = q[:, 1]; x = q[:, 0]; d = np.sqrt((x / th) ** 2 + (y / w) ** 2); e = (d - 1) * np.minimum(th, w); h = np.maximum(-q[:, 2] - .03, q[:, 2] - H - .002); return smax(e, h, .006)
    V, F, _ = surface_nets(f, axis(-.0, .17, .0068), axis(-.065, .085, .0068), axis(CH[2] + .18, CH[2] + .39, .0075), relax=1); m = M(V, F, 'Hair'); m.tint(lambda P: (1 - .60 * sstep(.68, .74, ((P - b) @ R_)[:, 2] / H))[:, None]); m.sharp[:] = 180; ms = [m]
    t = np.linspace(.03, .80, 9); u = np.linspace(-1, 1, 7); w = wf(t) * .74 * (1 - ((t - .03) / .77) ** 3) + .0004; th = .017 * (1 - t) + .003; L_ = np.stack([np.stack([th * np.sqrt(np.clip(1 - (u_ * w / wf(t)) ** 2, 0, 1)) + .0012 - .0022 * (abs(u_) == 1), u_ * w, t * H], 1) for u_ in u], 1); inn = grid(b + L_ @ R_.T, mat='Accent'); nn = (inn.normals()[0] @ R_)[:, 0].mean(); inn = inn if nn > 0 else inn.flip(); inn.C *= np.tile([.8, .9, .78, .72, .78, .9, .8], 9)[:, None]; inn.sharp[:] = 180; ms.append(inn)
    for u, l in ((-.55, .062), (.05, .085), (.6, .058)): p0 = v3(.004, .024 * u, .002); C = b + (np.array([p0, p0 + v3(.016, .004 * u, l * .45), p0 + v3(.010, .012 * u, l)]) @ R_.T); ms.append(strand(C, .0120, 6, 6, .5, mat='Accent', col=1., tip=.04))
    return join([x.bind(head=1) for x in ms])
def ear_pose(V, kind):
    """bend the ears (both sides) around their base; droop = out and down, perk = up and forward"""
    o = V.copy(); sg = np.where(V[:, 0] > 0, 1., -1.); q = V * np.c_[sg, sg * 0 + 1, sg * 0 + 1] - EARB; t = np.clip(q[:, 2] / .15, 0, 1.1); a = np.radians(88) * t ** .7 if kind == 'droop' else -np.radians(20) * t; k = 1. if kind == 'droop' else 1.10
    c, s_ = np.cos(a), np.sin(a); x, z = q[:, 0] * c + q[:, 2] * s_, -q[:, 0] * s_ + q[:, 2] * c; y = q[:, 1] + (.030 * t if kind == 'droop' else -.020 * t); w = sstep(-.01, .03, q[:, 2]); r = np.stack([q[:, 0] + (x * k - q[:, 0]) * w, q[:, 1] + (y - q[:, 1]) * w, q[:, 2] + (z * k - q[:, 2]) * w], 1) + EARB; o[:] = r * np.c_[sg, sg * 0 + 1, sg * 0 + 1]; return o
def fox_tail():
    """one big brush: smooth core and a dozen large tufts, white from the last third"""
    C = resample([v3(0, .085, .965), v3(0, .15, .945), v3(0, .23, .900), v3(0, .36, .82), v3(0, .50, .785), v3(0, .68, .84)], 60); r = np.interp(np.linspace(0, 1, 60), [0, .10, .32, .60, .82, 1], [.020, .044, .088, .116, .086, .004]); r = np.convolve(np.r_[r[:3][::-1], r, r[-3:]], np.ones(7) / 7, 'valid'); r[-1] = .004; T, a, b = frames(C); m = tube(C, r, 22, 'Hair'); m.sharp[:] = 180; ms = [m]; tt = np.linspace(0, 1, 60)
    for ring, k in enumerate((22, 36, 48)):
        n_ = (5, 6, 5)[ring]
        for i in range(n_):
            an = (i + .5 * (ring % 2)) / n_ * 2 * np.pi; d = np.cos(an) * a[k] + np.sin(an) * b[k]; L = (.10, .14, .20)[ring]; k2 = min(59, k + 9); p = C[k] + d * r[k] * .93; q = C[k2] + d * (r[k2] * .98 + .010); ms.append(strand(np.array([C[k] + d * r[k] * .55, p, q, q * .35 + (C[k2] + T[k2] * L * .9 + d * r[k2] * .30) * .65, C[k2] + T[k2] * L * 1.35 + d * r[k2] * .25]), r[k] * .62, 10, 7, .26, up=np.cross(T[k], d), tip=.02, col=1., root=.8))
    from scipy.spatial import cKDTree
    kd = cKDTree(C); m = join(ms); t = kd.query(m.V)[1] / 59; tc = kd.query(m.centers())[1] / 59; cc = m.centers(); m.mat[tc + .035 * np.sin(np.arctan2(cc[:, 0], cc[:, 2] - .8) * 5) > .66] = 'Accent'; m.C[:] = (.80 + .20 * sstep(.1, .5, t))[:, None]; W = np.zeros((len(m.V), len(R.NAMES))); y = t
    a1, a2 = sstep(.18, .36, y), sstep(.50, .70, y); h = 1 - sstep(-.02, .06, y); W[:, R.ID['hips']] = h; W[:, R.ID['tail_1']] = (1 - a1) * (1 - h); W[:, R.ID['tail_2']] = a1 * (1 - a2); W[:, R.ID['tail_3']] = a1 * a2; m.W = W; m.B = m.V.copy(); m.sharp[:] = 180; return m
def horn():
    """swept back ram-like horns with ember tips"""
    P0 = CH + v3(.046, -.030, .208); C = resample([P0 - v3(.012, -.014, .020), P0 + v3(.016, -.004, .026), P0 + v3(.046, .030, .062), P0 + v3(.070, .088, .076), P0 + v3(.078, .142, .058), P0 + v3(.082, .182, .078)], 40); t = np.linspace(0, 1, 40); r = .0230 * (1 - t) ** .75 + .0008; r = r * (1 + .07 * np.sign(np.sin(t * 46)) * (1 - t) * (t < .62)); m = tube(C, r, 10, 'Skin', flat=.86); g = np.r_[np.repeat(t, 10), 0, 1]; m.C[:] = (.50 - .22 * g)[:, None] * A([1, .92, .90]); gc = g[np.where(m.F >= 0, m.F, 0)].mean(1); m.mat[gc > .66] = 'Accent'; m.C[g > .64] = 1.; m.sharp[:] = 180; return m.bind(head=1)
def laurel():
    """akropolitan sprig: gold laurel leaves tucked into the hair over the left ear"""
    ms = []; K = lambda P: skullf(P, HP0) - .030; P_ = [scalp_dir(a, e) for a, e in ((62, 10), (57, 24), (54, 38), (56, 53))]; C = resample([march(K, (C0_ + d * .24)[None], -d[None], 40)[0] for d in P_], 14); ms.append(tube(C, .0022, 5, 'Accent')); T = unit(np.gradient(C, axis=0)); N = unit(C - C0_)
    for i, k in enumerate((1, 3, 5, 7, 9, 11, 13)):
        g = 1 if i % 2 else -1; sd = np.cross(N[k], T[k]) * g; d = unit(T[k] * .8 + sd * (.95 if i < 6 else 0) + N[k] * .12); L = .036 - .0014 * i; t = np.linspace(0, 1, 7); w = .0100 * np.sin(np.pi * t ** .75) ** .85 + .0003; q = unit(np.cross(d, N[k])); X_ = np.stack([C[k] + d * L * tt - N[k] * .006 * tt * tt for tt in t]); rows = np.stack([X_ + q * (w * s_)[:, None] + N[k] * (.0022 * (1 - s_ * s_) + .001) for s_ in (-1, -.5, 0, .5, 1)], 1); m = grid(rows, mat='Accent'); m = m if (m.normals()[0] @ N[k]).mean() > 0 else m.flip(); m.C *= np.tile([1, 1, .72, .9, .9], 7)[:, None]; m = m.solidify(.0012); ms.append(m)
    for i, k in enumerate((2, 6)): ms.append(lathe([(.0002, -.005), (.0042, -.002), (.0048, .001), (.0030, .004), (.0002, .005)], 8, 'Accent').move(C[k] + N[k] * .006))
    o = join_l(ms); o.sharp[:] = 180; return o
def join_l(ms): return join([m.bind(head=1) for m in ms])
C0_ = CH + v3(0, .012, .140)
def dash(f, pts, r, mat='Accent', off=.0010, end=.15):
    """clean painted stroke lying on the surface, tapered at both ends"""
    n = 13; C = resample([hit(f, (CH + v3(x, -.2, z))[None], (0, 1, 0), 80)[0] for x, z in pts], n); N = unit(grad(f, C, 3e-3)); T = unit(np.gradient(C, axis=0)); S_ = unit(np.cross(N, T)); t = np.linspace(0, 1, n); w = r * (end + (1 - end) * np.sin(np.pi * t) ** .6); a = A([-1, -.5, 0, .5, 1]); h = A([-.6, .9, 1.2, .9, -.6]) * .0006
    m = grid(C[:, None] + S_[:, None] * (a[None, :, None] * w[:, None, None]) + N[:, None] * (h[None, :, None] + off), mat=mat); nn, _ = m.normals()
    if (nn.reshape(n, 5, 3)[:, 2] * N).sum() < 0: m.flip()
    m.sharp[:] = 180; return m
def spikes(f):
    ms = []
    for a_, e_, l in ((62, -22, .020), (72, -31, .017), (84, -38, .013)): p = root(f, [a_], [e_])[0]; n = unit(grad(f, p[None], 3e-3))[0]; ms.append(tube([p - n * .006, p + n * l * .5 + v3(0, .003, 0), p + n * l + v3(0, .012, -.002)], [.0075, .005, .0008], 7, 'Skin', n=6)); ms[-1].C[:] = .5
    return [m.bind(head=1) for m in ms]
_PARTS = {}
def build_race(r, hairs=True):
    """returns {object name: M}"""
    race_mats(r); hp = dict(HP0); hp.update(RACES[r]['hp']); f = lambda P: head(P, hp); p = body_parts(); p.pop('_torso_full', None); a, b, w = underwear(); hm = head_mesh(hp); hm = hm.remesh_decimate(min(1, 3400 / hm.tris())); hm.sharp[:] = 180; hm.NN = head_normals(hm.V, hp); paint_head(hm, hp); Hd = [hm]; Ex = []; Ears = []
    if r == 'akropolitan': Ex = [laurel()]
    if r != 'fennari': e = ear_mesh().bind(head=1); Hd += [e, e.mirror()]
    a = a.remesh_decimate(.5); b = b.remesh_decimate(.5); [p.__setitem__(k_, p[k_].remesh_decimate(.76)) for k_ in ("Arms", "Hands", "Legs", "Feet", "Torso")]; [setattr(v_, "sharp", np.full(len(v_.F), 180.)) for v_ in p.values()]; 0 and p['Torso'].keep(np.array(((lambda c: (c[:, 2] > 1.385 + .5 * np.abs(c[:, 0]) - 1.1 * np.maximum(0, .045 - np.abs(c[:, 0]))) | (arm_hole(c) < .035) | (c[:, 2] < 1.0))(p['Torso'].centers()))))
    p['Legs'] = p['Legs'].keep(p['Legs'].centers()[:, 2] < .775); ex = {k: [] for k in ('Head', 'Torso', 'Arms', 'Legs')}
    if r == 'marmoreal':
        fb = body_neck; fs = lambda P: skull_eye(P, hp); ms = [dash(fs, q, w) for q, w in (([(.024, .200), (.034, .180), (.030, .163), (.040, .146)], .0021), ([(.034, .180), (.046, .174), (.052, .160)], .0014), ([(.030, .163), (.018, .158), (.012, .148)], .0012), ([(.046, .070), (.039, .058), (.043, .046), (.035, .032), (.028, .020)], .0021), ([(.043, .046), (.047, .050), (.051, .062)], .0014), ([(.039, .058), (.030, .052), (.025, .044)], .0012))]; ex['Head'] += [m.bind(head=1) for m in ms]
        for k, sd, fn in (('Torso', [(v3(-.10, -.08, 1.49), v3(1, 0, -.2)), (v3(.05, .1, 1.50), v3(-.5, 0, -1))], fb), ('Arms', [(J['shoulder'] + v3(.05, -.02, .04), ADIR), (J['elbow'] + v3(0, .04, 0), ADIR + v3(0, -.3, 0)), (mx(J['shoulder']) + v3(-.05, -.03, 0), mx(ADIR) + v3(0, .3, 0)), (mx(J['elbow']) + v3(0, -.04, 0), mx(ADIR))], body), ('Legs', [(v3(.16, -.05, .74), v3(-.2, 0, -1)), (v3(-.10, -.08, .45), v3(.1, 0, -1)), (v3(-.17, .0, .72), v3(.1, .3, -1))], body)):
            ms, L = network(fn, sd, .0040, 14, .019, .45, 2, seed=len(k) * 3); 
            if k == 'Torso': ms = [m for m in ms if m.V[:, 2].min() > 1.42]
            ex[k] += ms; near_tint(p[k], L, [.82, .74, .62], .006)
        g = [torus_ring(CH + v3(.0785, .012, .083), v3(.2, 1, .1), .0085, .0016)]; Ex = [x.bind(head=1) for x in g + [y.mirror() for y in g]]; 0 and Ex.append(crest(f))
    if r == 'cindral':
        fs = lambda P: skull_eye(P, hp); ms = [dash(fs, q, w) for q, w in (([(.036, .068), (.0385, .055)], .0030), ([(.0460, .072), (.0490, .057)], .0034), ([(.0555, .076), (.0575, .063)], .0030))]; ms += [m.mirror() for m in ms]; ex['Head'] += [m.bind(head=1) for m in ms]
        for k, sd, fn in (('Torso', [(v3(.09, -.08, 1.49), v3(-1, 0, -.3)), (v3(-.05, .1, 1.50), v3(.5, 0, -1))], body_neck), ('Arms', [(J['shoulder'] + v3(.05, -.02, .04), ADIR), (J['shoulder'] + v3(.05, .04, 0), ADIR), (J['elbow'] + v3(0, .04, 0), ADIR + v3(0, -.3, 0)), (mx(J['shoulder']) + v3(-.05, -.03, 0), mx(ADIR)), (mx(J['shoulder']) + v3(-.05, .05, 0), mx(ADIR)), (mx(J['elbow']) + v3(0, -.04, 0), mx(ADIR))], body), ('Legs', [(v3(.16, -.05, .74), v3(-.2, 0, -1)), (v3(.10, -.09, .50), v3(.1, 0, -1)), (v3(-.10, -.08, .72), v3(-.1, 0, -1)), (v3(-.15, .0, .5), v3(.1, .3, -1))], body)):
            ms, L = network(fn, sd, .0027, 13, .020, .5, 3, seed=len(k) * 5); 
            if k == 'Torso': ms = [m for m in ms if m.V[:, 2].min() > 1.42]
            ex[k] += ms; near_tint(p[k], L, [.50, .34, .30], .011)
        for k in ('Arms', 'Legs', 'Hands', 'Feet', 'Torso'): p[k].tint(lambda P: 1 - .22 * sstep(-.1, .5, noise(P, 26, 6))[:, None] * A([1, 1, 1]))
        H = R.hand_local(p['Hands'].V, 1); p['Hands'].tint(lambda P: 1 - .5 * np.maximum(sstep(.07, .15, R.hand_local(P, 1)[:, 0]) * (P[:, 0] > 0), sstep(.07, .15, R.hand_local(P, -1)[:, 0]) * (P[:, 0] < 0))[:, None]); h = horn(); Ex = [h, h.mirror()]; s = spikes(f); Ex += s + [x.mirror() for x in s]
    if r == 'fennari':
        0 and hm.tint(lambda P: 1 - (.45 * np.exp(-(((np.abs(P[:, 0]) - .036) / .017) ** 2 + ((P[:, 2] - CH[2] - .126) / .0085) ** 2)) * (P[:, 1] < -.03) + .6 * np.exp(-(np.linalg.norm(P - CH - v3(0, -.1035, .087), axis=1) / .009) ** 2))[:, None] * A([.8, .9, .95]))
        0 and hm.tint(lambda P: 1 + (.22 * np.exp(-(np.linalg.norm((sym(P) - CH - v3(.02, -.08, .035)) / v3(.035, .06, .035), axis=1)) ** 2))[:, None] * A([.6, .9, 1.2]))
        e = fox_ear(); Ears = [e, e.mirror()]; Ex = [fox_tail()]
    P = {'Head': Hd + ex['Head'], 'Torso': [p['Torso'], a] + ex['Torso'], 'Arms': [p['Arms']] + ex['Arms'], 'Hands': [p['Hands']], 'Legs': [p['Legs'], b, w] + ex['Legs'], 'Feet': [p['Feet']]}
    if Ex: P['Extra'] = Ex
    if Ears: P['Ears'] = Ears
    fl = {id(p[k_]): body_neck if k_ == 'Torso' else body_foot if k_ == 'Legs' else body_hand if k_ == 'Arms' else None for k_ in p}      # clean shading normals straight from the anatomy field
    for k_ in ('Torso', 'Legs', 'Arms'): p[k_].NN = unit(grad(body_neck if k_ == 'Torso' else body_foot if k_ == 'Legs' else body_hand, p[k_].V, 5e-3))
    body_ = [m for k_, v in P.items() if k_ not in ('Head', 'Extra', 'Ears') for m in v if set(m.mat) != {'Accent'}]; bake_ao(body_, rays=12, strength=.35, floor=.72); out = {k: join(v) for k, v in P.items()}; out['Face'] = join(features(hp)); return out
def torus_ring(c, n, R_, r, mat='Accent', seg=16): a = np.arange(seg) / seg * 2 * np.pi; B = basis(n); return tube(c + (np.cos(a)[:, None] * B[:, 0] + np.sin(a)[:, None] * B[:, 1]) * R_, r, 6, mat, closed=True)
def crest(f):
    """gold star-shaped mend on the brow"""
    ms = []; c = root(f, [-20.], [24.])[0]
    for i in range(5): a = i * 1.257 + .3; d = v3(np.cos(a), 0, np.sin(a)); C = np.array([snap(f, (c + d * t)[None])[0] for t in (0, .008, .016, .024 + .008 * (i % 2))]); ms.append(seam(f, C, .0026))
    return join(ms).bind(head=1)
