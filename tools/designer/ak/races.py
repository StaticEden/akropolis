"""The four playable races."""
from .hair import *
RACES = {
 'akropolitan': dict(hp={}, skin='#d9a07c', hair='#5a3620', eyes='#4f8090', accent='#c9973f'),
 'marmoreal': dict(hp=dict(nosel=.88, nosew=.9, cheek=1.02, jaw=.98, lip=.95, open=1.06, browr=1.1), skin='#e6dfd2', hair='#d8cfc0', eyes='#b98a3a', accent='#e0a93a'),
 'fennari': dict(hp=dict(nosel=.66, nosew=.80, jaw=.92, cheek=1.06, open=1.22, tilt=.0021, chin=.88, eyex=.0335, noseup=.0015), skin='#c98f63', hair='#b4501f', eyes='#c7a326', accent='#f0e2c8'),
 'cindral': dict(hp=dict(nosel=.86, nosew=1.06, jaw=1.06, cheek=1.12, browr=1.45, chin=1.16, open=1.0, tilt=.0012, lip=.9), skin='#5a4a4c', hair='#2a1c1e', eyes='#ff9a2e', accent='#ff6a1c')}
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
def fox_ear():
    """big outward ears on top of the head: shell with fur rim and light inner fur"""
    b = CH + v3(.047, .012, .228); R_ = basis(unit(v3(.34, .04, 1)), v3(.62, -1, 0)); 
    def f(P):
        q = (P - b) @ R_; t = np.clip(q[:, 2] / .115, 0, 1); w = .040 * (1 - t ** 1.35) * 1.12 * (1 + .25 * np.sin(t * 3)) + .0015; th = .016 * (1 - t) + .003; y = q[:, 1]; x = q[:, 0]
        d = np.sqrt((x / th) ** 2 + (y / w) ** 2); e = (d - 1) * np.minimum(th, w); h = np.maximum(-q[:, 2] - .03, q[:, 2] - .117); d1 = smax(e, h, .006); inn = np.sqrt(((x - .013 * (1 - t) - .004) / (th * .9)) ** 2 + (y / (w * .74)) ** 2); return ssub(d1, smax((inn - 1) * np.minimum(th, w) * .8, np.maximum(-q[:, 2] + .004, q[:, 2] - .098), .004), .004)
    V, F, _ = surface_nets(f, axis(-.0, .14, .0055), axis(-.055, .075, .0055), axis(CH[2] + .19, CH[2] + .35, .006), relax=1); m = M(V, F, 'Hair'); q = (m.centers() - b) @ R_; t = q[:, 2] / .115; inn = (np.abs(q[:, 1]) < .030 * (1 - np.clip(t, 0, 1) ** 1.35)) & (q[:, 0] > -.004) & (t > .02) & (t < .86); n, fn = m.normals(); inn &= (fn @ R_)[:, 0] > .25; m.setmat('Accent', inn); m.tint(lambda P: (1 - .55 * sstep(.62, .95, ((P - b) @ R_)[:, 2] / .115))[:, None]); m.sharp[:] = 180; ms = [m]
    rs = np.random.RandomState(2)
    for i in range(9): u = rs.uniform(-.8, .8); s = v3(.004, .020 * u, .004); C = b + (np.array([s, s + v3(.012, .002 * u, .022), s + v3(.010, .006 * u, .050 + .012 * rs.rand())]) @ R_.T); ms.append(strand(C, .0055, 5, 4, .45, mat='Accent', col=.8 + .2 * rs.rand()))
    return join([x.bind(head=1) for x in ms])
def fox_tail():
    C = resample([v3(0, .085, .965), v3(0, .15, .945), v3(0, .22, .895), v3(0, .35, .80), v3(0, .49, .745), v3(0, .66, .765)], 60); r = np.interp(np.linspace(0, 1, 60), [0, .12, .35, .62, .85, 1], [.022, .044, .080, .098, .070, .008]); T, a, b = frames(C)
    from scipy.spatial import cKDTree
    kd = cKDTree(C)
    def f(P): d, i = kd.query(P); return d - r[i] - .004 * noise(P * v3(1, .4, 1), 40, 4)
    V, F, _ = surface_nets(f, symaxis(.13, .015), axis(.05, .69, .018), axis(.60, 1.03, .015), relax=2); m = M(V, F, 'Hair'); ms = [m]; rs = np.random.RandomState(5)
    for i in range(84):   # overlapping fur tufts
        k = int(6 + 50 * (i / 84)); an = i * 2.39996; d = np.cos(an) * a[k] + np.sin(an) * b[k]; p = C[k] + d * r[k] * .80; g = T[k] * (.065 + .02 * rs.rand()); q = np.array([p, p + g * .5 + d * r[k] * .30, p + g * 1.15 + d * r[k] * .26 + v3(0, 0, -.004)]); ms.append(strand(q, .024 * (.6 + .5 * r[k] / .07), 4, 4, .38, up=np.cross(T[k], d), tip=.08, col=.78 + .3 * rs.rand(), root=.8))
    m = join(ms); t = kd.query(m.V)[1] / 59; m.mat[(kd.query(m.centers())[1] / 59 > .80)] = 'Accent'; m.C *= (1 - .35 * np.exp(-((t - .74) / .07) ** 2))[:, None]; W = np.zeros((len(m.V), len(R.NAMES))); y = t
    a1, a2 = sstep(.18, .36, y), sstep(.50, .70, y); h = 1 - sstep(-.02, .06, y); W[:, R.ID['hips']] = h; W[:, R.ID['tail_1']] = (1 - a1) * (1 - h); W[:, R.ID['tail_2']] = a1 * (1 - a2); W[:, R.ID['tail_3']] = a1 * a2; m.W = W; m.B = m.V.copy(); m.sharp[:] = 180; return m
def horn():
    P0 = CH + v3(.044, -.028, .212); C = resample([P0 - v3(.012, -.012, .018), P0 + v3(.012, .002, .022), P0 + v3(.038, .040, .050), P0 + v3(.052, .092, .044), P0 + v3(.050, .122, .008), P0 + v3(.050, .118, -.026)], 34); t = np.linspace(0, 1, 34); r = .0185 * (1 - t) ** .72 + .0022; r = r * (1 + .075 * np.abs(np.sin(t * 34)) * (1 - t)); m = tube(C, r, 9, 'Skin', flat=.86); g = np.r_[np.repeat(t, 9), 0, 1]; m.C[:] = (.62 - .30 * g + .10 * np.sin(g * 68))[:, None] * A([1, .92, .88]); m.sharp[:] = 180; return m.bind(head=1)
def spikes(f):
    ms = []
    for a_, e_, l in ((62, -22, .020), (72, -31, .017), (84, -38, .013)): p = root(f, [a_], [e_])[0]; n = unit(grad(f, p[None], 3e-3))[0]; ms.append(tube([p - n * .006, p + n * l * .5 + v3(0, .003, 0), p + n * l + v3(0, .012, -.002)], [.0075, .005, .0008], 7, 'Skin', n=6)); ms[-1].C[:] = .5
    return [m.bind(head=1) for m in ms]
_PARTS = {}
def build_race(r, hairs=True):
    """returns {object name: M}"""
    race_mats(r); hp = dict(HP0); hp.update(RACES[r]['hp']); f = lambda P: head(P, hp); p = body_parts(); p.pop('_torso_full', None); a, b, w = underwear(); hm = head_mesh(hp).remesh_decimate(.21); hm.sharp[:] = 180; Hd = [hm]; Ex = []; ey = eye_meshes(hp); br = brow_mesh(hp, f, thick=dict(cindral=1.35, marmoreal=.9).get(r, 1.05), arch=dict(fennari=.004).get(r, 0)); la = lash_mesh(hp); Hd += ey + [x.mirror() for x in ey] + [br, br.mirror(), la, la.mirror()]
    if r != 'fennari': e = ear_mesh(); Hd += [e, e.mirror()]
    a = a.remesh_decimate(.5); b = b.remesh_decimate(.5); [p.__setitem__(k_, p[k_].remesh_decimate(.76)) for k_ in ("Arms", "Hands", "Legs", "Feet", "Torso")]; [setattr(v_, "sharp", np.full(len(v_.F), 180.)) for v_ in p.values()]; p['Torso'] = p['Torso'].keep(np.array(((lambda c: (c[:, 2] > 1.385 + .5 * np.abs(c[:, 0]) - 1.1 * np.maximum(0, .045 - np.abs(c[:, 0]))) | (arm_hole(c) < .035) | (c[:, 2] < 1.0))(p['Torso'].centers()))))
    p['Legs'] = p['Legs'].keep(p['Legs'].centers()[:, 2] < .775); ex = {k: [] for k in ('Head', 'Torso', 'Arms', 'Legs')}
    if r == 'marmoreal':
        fb = body_neck; ms, L = network(f, [(CH + v3(-.045, -.055, .20), v3(.25, 0, -1)), (CH + v3(.060, -.03, .06), v3(-.6, 0, .55))], .0024, 11, .0095, .5, 2, seed=3); ex['Head'] += [m.bind(head=1) for m in ms]; near_tint(hm, L, [.80, .72, .60], .0035)
        for k, sd, fn in (('Torso', [(v3(-.10, -.08, 1.49), v3(1, 0, -.2)), (v3(.05, .1, 1.50), v3(-.5, 0, -1))], fb), ('Arms', [(J['shoulder'] + v3(.05, -.02, .04), ADIR), (J['elbow'] + v3(0, .04, 0), ADIR + v3(0, -.3, 0)), (mx(J['shoulder']) + v3(-.05, -.03, 0), mx(ADIR) + v3(0, .3, 0)), (mx(J['elbow']) + v3(0, -.04, 0), mx(ADIR))], body), ('Legs', [(v3(.16, -.05, .74), v3(-.2, 0, -1)), (v3(-.10, -.08, .45), v3(.1, 0, -1)), (v3(-.17, .0, .72), v3(.1, .3, -1))], body)):
            ms, L = network(fn, sd, .0040, 14, .019, .45, 2, seed=len(k) * 3); 
            if k == 'Torso': ms = [m for m in ms if m.V[:, 2].min() > 1.42]
            ex[k] += ms; near_tint(p[k], L, [.82, .74, .62], .006)
        g = [torus_ring(CH + v3(.0785, .012, .083), v3(.2, 1, .1), .0085, .0016)]; Ex = [x.bind(head=1) for x in g + [y.mirror() for y in g]]; Ex.append(crest(f))
    if r == 'cindral':
        ms, L = network(f, [(CH + v3(.02, -.07, .20), v3(.35, 0, -1)), (CH + v3(-.055, -.045, .16), v3(.1, 0, -1)), (CH + v3(.055, -.03, .10), v3(-.2, -.3, -1)), (CH + v3(-.02, -.045, -.03), v3(.2, 0, -1)), (CH + v3(.05, .03, .0), v3(-.2, -.2, -1))], .0017, 12, .010, .55, 2, seed=11); ex['Head'] += [m.bind(head=1) if m.V[:, 2].min() > 1.55 else m for m in ms]; near_tint(hm, L, [.55, .36, .30], .006)
        for k, sd, fn in (('Torso', [(v3(.09, -.08, 1.49), v3(-1, 0, -.3)), (v3(-.05, .1, 1.50), v3(.5, 0, -1))], body_neck), ('Arms', [(J['shoulder'] + v3(.05, -.02, .04), ADIR), (J['shoulder'] + v3(.05, .04, 0), ADIR), (J['elbow'] + v3(0, .04, 0), ADIR + v3(0, -.3, 0)), (mx(J['shoulder']) + v3(-.05, -.03, 0), mx(ADIR)), (mx(J['shoulder']) + v3(-.05, .05, 0), mx(ADIR)), (mx(J['elbow']) + v3(0, -.04, 0), mx(ADIR))], body), ('Legs', [(v3(.16, -.05, .74), v3(-.2, 0, -1)), (v3(.10, -.09, .50), v3(.1, 0, -1)), (v3(-.10, -.08, .72), v3(-.1, 0, -1)), (v3(-.15, .0, .5), v3(.1, .3, -1))], body)):
            ms, L = network(fn, sd, .0027, 13, .020, .5, 3, seed=len(k) * 5); 
            if k == 'Torso': ms = [m for m in ms if m.V[:, 2].min() > 1.42]
            ex[k] += ms; near_tint(p[k], L, [.50, .34, .30], .011)
        for k in ('Arms', 'Legs', 'Hands', 'Feet', 'Torso'): p[k].tint(lambda P: 1 - .22 * sstep(-.1, .5, noise(P, 26, 6))[:, None] * A([1, 1, 1]))
        H = R.hand_local(p['Hands'].V, 1); p['Hands'].tint(lambda P: 1 - .5 * np.maximum(sstep(.07, .15, R.hand_local(P, 1)[:, 0]) * (P[:, 0] > 0), sstep(.07, .15, R.hand_local(P, -1)[:, 0]) * (P[:, 0] < 0))[:, None]); h = horn(); Ex = [h, h.mirror()]; s = spikes(f); Ex += s + [x.mirror() for x in s]
    if r == 'fennari':
        hm.tint(lambda P: 1 - (.45 * np.exp(-(((np.abs(P[:, 0]) - .036) / .017) ** 2 + ((P[:, 2] - CH[2] - .126) / .0085) ** 2)) * (P[:, 1] < -.03) + .6 * np.exp(-(np.linalg.norm(P - CH - v3(0, -.1035, .087), axis=1) / .009) ** 2))[:, None] * A([.8, .9, .95]))
        hm.tint(lambda P: 1 + (.22 * np.exp(-(np.linalg.norm((sym(P) - CH - v3(.02, -.08, .035)) / v3(.035, .06, .035), axis=1)) ** 2))[:, None] * A([.6, .9, 1.2]))
        e = fox_ear(); Ex = [e, e.mirror(), fox_tail()]
        q = root(f, [70, 78, 87, 96, 74, 84, 93], [-8, -4, -2, -4, -20, -18, -17]); s = [x.bind(head=1) for x in locks(f, q, lambda P: np.broadcast_to(v3(.35, .75, -.55), P.shape), .058, (.006, .016), .0115, .1, seed=4)]; Ex += s + [x.mirror() for x in s]
    P = {'Head': Hd + ex['Head'], 'Torso': [p['Torso'], a] + ex['Torso'], 'Arms': [p['Arms']] + ex['Arms'], 'Hands': [p['Hands']], 'Legs': [p['Legs'], b, w] + ex['Legs'], 'Feet': [p['Feet']]}
    if Ex: P['Extra'] = Ex
    allm = [m for v in P.values() for m in v if set(m.mat) != {'Accent'}]; bake_ao(allm, rays=14); out = {k: join(v) for k, v in P.items()}
    if hairs:
        for i, s in enumerate(STYLES): h = s(f); h = h.remesh_decimate(min(1, 6200 / h.tris())) if h.tris() > 6200 else h; h.sharp[:] = 180; bake_ao([h], [hm], dist=.05, rays=12); out[f'Hair_{i + 1}'] = h
    return out
def torus_ring(c, n, R_, r, mat='Accent', seg=16): a = np.arange(seg) / seg * 2 * np.pi; B = basis(n); return tube(c + (np.cos(a)[:, None] * B[:, 0] + np.sin(a)[:, None] * B[:, 1]) * R_, r, 6, mat, closed=True)
def crest(f):
    """gold star-shaped mend on the brow"""
    ms = []; c = root(f, [-20.], [24.])[0]
    for i in range(5): a = i * 1.257 + .3; d = v3(np.cos(a), 0, np.sin(a)); C = np.array([snap(f, (c + d * t)[None])[0] for t in (0, .008, .016, .024 + .008 * (i % 2))]); ms.append(seam(f, C, .0026))
    return join(ms).bind(head=1)
