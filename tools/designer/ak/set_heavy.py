"""hoplite, grove, frost, kolossus"""
from .gearlib import *
from .set_ragged import tw, flap, tassel, torn, tear, patch
from .set_ronin import sph_m, rope_ring
from .set_hype import meander, chain_links
def greaves(f, off, top, bot, mat='Metal', t=.005, trim=.0055, crest=.004, front=-.004):
    g = sheet(f, lambda P: off + crest * np.exp(-((P[:, 0] - .107) / .012) ** 2), [lambda P: top + .035 * np.exp(-((P[:, 0] - .107) / .03) ** 2) - P[:, 2], lambda P: P[:, 2] - bot - .30 * np.abs(P[:, 0] - .107), lambda P: front - P[:, 1], lambda P: P[:, 0] - .015], (axis(.02, .20, .0105), axis(-.14, .08, .0105), axis(bot - .03, top + .07, .0125)), mat, .7); g.W = R.weights(g.V * v3(1, 1, 0) + v3(0, 0, 1) * np.minimum(g.V[:, 2:], .40)); return hems(g, trim, 'Trim') + [g.solidify(t)]
def sandal(f, tm='Secondary'):
    L = [sole(.018, .006, 'Secondary')] + [rope_ring(f, c, n, r, tm) if False else ringm(f, c, n, h, .006, tm, 28, r=.13, prof='flat') for c, n, h, r in (((.113, -.115, .025), (.12, 1, .2), .011, 0), ((.110, -.065, .035), (.1, 1, .5), .009, 0), ((.108, -.01, .055), (0, .8, 1), .009, 0), ((.107, .03, .115), (0, .1, 1), .009, 0))]
    L.append(ribbon(f, [(.108, -.155, .045), (.108, -.11, .06), (.108, -.06, .09), (.107, -.03, .13)], .009, .0075, tm, 16))
    for m in L: m.V[:, 2] = np.maximum(m.V[:, 2], -.002)
    return L
# ---------------------------------------------------------------- HOPLITE
PAL['hoplite'] = dict(Primary=m_('#8e2f2a', .85, detail='weave', scale=.10), Secondary=m_('#5a3a28', .7, detail='leather', scale=.10), Metal=m_('#b5803c', .32, 1., detail='hammer', scale=.16), Trim=m_('#e0b557', .25, 1., detail='scratch', scale=.2), Glow=m_('#ffd98a', .4, emit='#ffc04a', estr=2.))
@piece('hoplite', 'body')
def _():
    mus = lambda P: .016 + .010 * np.exp(-(((np.abs(P[:, 0]) - .066) / .046) ** 2 + ((P[:, 2] - 1.352) / .040) ** 2)) * (P[:, 1] < 0) - .007 * np.exp(-((P[:, 2] - 1.298 - .10 * np.abs(P[:, 0])) / .008) ** 2) * (P[:, 1] < 0) - .006 * np.exp(-(P[:, 0] / .007) ** 2) + (P[:, 1] < 0) * (np.abs(P[:, 0]) < .062) * (P[:, 2] < 1.28) * (P[:, 2] > 1.06) * .005 * (np.abs(np.sin((P[:, 2] - 1.06) * np.pi / .062)) ** .6)
    c = sheet(body, mus, [lambda P: arm_hole(P, .138, .098), neckline(.055, .068, .02, 1.462, 1.1), lambda P: P[:, 2] - 1.0 - .035 * np.cos(np.arctan2(P[:, 0], -P[:, 1]) * 1.0) * -1], (symaxis(.22, .0115), axis(-.19, .20, .0115), axis(.94, 1.53, .0115)), 'Metal', .7); c.W = laplace(R.weights(c.V, 'trunk'), c.F, 5, .5); ms = hems(c, .0065, 'Trim') + [c.solidify(.006), skin_arms(.1), skin_torso(lambda q: (q[:, 2] > 1.38) & (np.abs(q[:, 0]) < .13))]
    f = lambda P: body(P) - .017
    for s in (1, -1):
        for y0 in (-1, 1): p, n = at(f, (s * .066, y0 * .4, 1.352 if y0 < 0 else 1.40), (0, -y0, 0)); ms += [tw(placed(disc(.013, .005, 'Trim', 16), p + n * .006, n))] if y0 < 0 else []
        a = np.linspace(0, 2.6 * np.pi, 22); r = .024 * np.exp(-a * .16); p, n = at(f, (s * .040, -.4, 1.412), (0, 1, 0)); q = p + n * .004 + np.stack([s * r * np.cos(a), 0 * a, r * np.sin(a)], 1); q = snap(f, q) + v3(0, -.004, 0); ms.append(tw(tube(q, .0034, 5, 'Trim')))
        ms.append(tw(ribbon(lambda P: body(P) - .022, [(s * .092, .10, 1.40), (s * .095, .03, 1.518), (s * .096, -.055, 1.45), (s * .088, -.10, 1.40)], .026, .010, 'Metal', 18)))
        for y in (-1, 1): p, n = at(lambda P: body(P) - .030, (s * .090, y * .4, 1.405), (0, -y, 0)); ms.append(tw(placed(disc(.016, .006, 'Trim', 14), p, n)))
    # leather strips: shoulders and hips
    for side in (1, -1):
        for i in range(9): an = np.radians(-100 + 25 * i); B = basis(ADIR, v3(0, -1, 0)); o = unit(-DOWN); d = np.cos(an) * o + np.sin(an) * v3(0, -1, 0); fa = lambda P: arm(P) - .012; rows = np.array([march(fa, (S_ + ADIR * s + d * .16)[None], -d[None])[0] + d * (.006 + .03 * max(0, s - .02) * 1.1) for s in (.005, .04, .085, .125)]); m = strip(rows, .0165, d, 'Secondary'); m = m if side > 0 else m.mirror(); ms.append(m); e = disc(.009, .005, 'Trim', 10).xf(basis(d)).move(rows[-1] + d * .003 - ADIR * .010); ms.append(e if side > 0 else e.mirror())
    for layer, (z1, o, k, off) in enumerate(((.70, .030, 20, 0), (.785, .038, 20, 9))):
        for i in range(k): a0 = i * 360 / k + off; st = skirt(1.0, z1, o - .012, .055, 0, 0, a0 - 7.6, a0 + 7.6, nu=4, nv=6, mat='Secondary', wave=lambda a, u: 0 * a, t=.0045); ms.append(st); u = math.radians(a0); V = st.V[np.argsort(st.V[:, 2])[:8]].mean(0); dd = v3(math.sin(u), -math.cos(u), 0); e = plate(outline([(-.012, -.014), (.012, -.014), (.012, .010), (-.012, .010)], 14), .005, .0015, 'Trim', n_in=1).xf(basis(dd, np.cross(v3(0, 0, 1), dd))).move(V + dd * .004 + v3(0, 0, .016)); e.mode = 'skirt'; ms.append(e)
    un = skirt(1.0, .66, .012, .05, 16, .008, 0, 360, nu=84, nv=8, mat='Primary', seed=1); ms.append(un); ms += [tw(x) for x in belt(1.002, .020, .030, 'Secondary', bm='Trim')]
    # cape
    a = np.linspace(-1, 1, 22); rows = []
    for u in np.linspace(0, 1, 15): z = 1.49 - 1.02 * u; w = .125 + .13 * u ** .8; y = .085 + .135 * np.sin(min(u * 2.6, 1.57)) + .05 * u + .016 * np.sin(a * 11) * (.2 + u) - .055 * np.abs(a) ** 2 * (1 - u * .4); rows.append(np.stack([a * w, y, z + .012 * np.cos(a * 11) * (u > .95) - .03 * np.abs(a) * (1 - u)], 1))
    k = grid(np.array(rows), mat='Primary'); k = k if k.normals()[0][:, 1].mean() > 0 else k.flip(); d = body(k.V); k.V += unit(grad(body, k.V, 4e-3)) * np.maximum(.034 - d, 0)[:, None]; z = k.V[:, 2]; W = np.zeros((len(k.V), len(R.NAMES))); q = sstep(1.10, .86, z); lo = sstep(.76, .56, z); W[:, R.ID['cloth_back_1']] = q * (1 - lo); W[:, R.ID['cloth_back_2']] = q * lo; W += R.weights(np.c_[k.V[:, 0] * .6, k.V[:, 1], np.maximum(z, 1.03)], 'trunk') * (1 - q)[:, None]; k.W = W; ms += hems(k, .0055, 'Trim', lambda P: P[:, 2] < 1.4) + [k.solidify(.005)]; return ms
def strip(C, w, n, mat, t=.004):
    """straight leather strap along C with normal n"""
    C = np.array(C); T = unit(np.gradient(C, axis=0)); S1 = unit(np.cross(n, T)); P_ = np.stack([C + S1 * (w * u) + A(n) * (.002 * (1 - u * u)) for u in (-1, -.4, .4, 1)], 1); m = grid(P_, mat=mat); m = m if (m.normals()[0] @ A(n)).mean() > 0 else m.flip(); m.w(); return m.solidify(t)
@piece('hoplite', 'hands')
def _():
    f = lambda P: arm(sym(P)); fa = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); v = sheet(lambda P: arm(P), lambda P: .009 + .004 * np.exp(-((HN_side(P)) / .012) ** 2), [lambda P: armt(P) - 1.22, lambda P: 1.92 - armt(P)], (axis(-.075, .075, .0100), axis(-.075, .075, .0100), axis(.0, .27, .0135)), 'Metal', .8, frame=(E_, basis(FD, v3(0, -1, 0)))); L = hems(v, .0055, 'Trim') + [v.solidify(.005)]
    L += [ringm(f, E_ + FD * z, FD, .005, .013, 'Secondary', 24, r=.1) for z in (.10, .17)] + [ringm(fa, W_ + HD * .030, HD, .012, .004, 'Secondary', 26, r=.09), spiral(fa, W_ - FD * .02, W_ + HD * .02, 2.2, .011, .0035, 'Secondary', r=.09)]; return [skin_hands(), skin_arms(1.75).keep(np.arange(0) if False else np.ones(len(skin_arms(1.75).F), bool))] + both(*L)
def HN_side(P): return (sym(P) - E_) @ v3(0, 1, 0)
@piece('hoplite', 'legs')
def _():
    t = trousers(lambda P: .007 + .004 * fold(P, (.2, 0, 1), 12, 1, .6, 2), .62, 1.0, 'Primary'); f = lambda P: leg(sym(P)); k = [spiral(f, J['knee'] + v3(0, 0, .11), J['knee'] + v3(0, 0, .17), 2, .018, .005, 'Secondary', seed=2)]; return [t, skin_legs(0, .66)] + both(*k) + belt(.99, .016, .010, 'Secondary', buck=False)
@piece('hoplite', 'feet')
def _():
    f = lambda P: foot(sym(P)); L = sandal(f) + greaves(lambda P: leg(sym(P)), .010, .455, .13, crest=.005)
    p, n = at(lambda P: leg(sym(P)) - .012, (.107, -.4, .445), (0, 1, 0)); L += [placed(disc(.022, .007, 'Trim', 20), p, n)] + [ringm(lambda P: leg(sym(P)), (.107, .02, z), (0, 0, 1), .007, .006, 'Secondary', 26, r=.13) for z in (.19, .36)]; return [skin_feet()] + both(*L)
def helm_open(P):
    """>0 = metal. T-shaped face opening"""
    Q = P - CH; x = np.abs(Q[:, 0]); z = Q[:, 2]; fr = Q[:, 1] < -.02; eye = np.maximum(np.abs(z - .122 - .05 * (x - .03)) - .023, x - .066); slot = np.maximum(x - (.013 + .10 * np.maximum(0, .05 - z)), z - .112); nose = np.maximum(x - .0105, np.maximum(.062 - z, z - .16)); o = np.minimum(eye, slot); o = np.maximum(o, -nose); return np.where(fr, o, .05)
@piece('hoplite', 'head')
def _():
    c = CH + v3(0, .010, .135); f = lambda P: smin(ell(P, c, (.098, .122, .140)), cone(P, CH + v3(0, .004, .075), CH + v3(0, .012, -.02), .090, .086), .03); flare = lambda P: .018 * sstep(.02, -.03, P[:, 2] - CH[2]) * (P[:, 1] > .0) + .010 * np.exp(-((P[:, 0]) / .006) ** 2) * (P[:, 2] - CH[2] > .15) - .004 * np.exp(-((P[:, 2] - CH[2] - .178) / .004) ** 2)
    h = sheet(f, flare, [helm_open, lambda P: (P[:, 2] - CH[2]) + .010 + .045 * sstep(.02, -.09, P[:, 1]) - .015 * sstep(0, .1, P[:, 1])], (symaxis(.125, .0066), axis(-.155, .165, .0072), axis(CH[2] - .08, CH[2] + .30, .0070)), 'Metal', .5); ms = hems(h, .0048, 'Trim', step=.010) + [h.solidify(.005)]
    g = lambda P: f(P) - flare(P)                                                              # crest holder and horsehair
    an = np.linspace(-42, 128, 30); D = np.stack([0 * an, -np.sin(np.radians(an * -1 + 0)) * -1 * 0 + np.sin(np.radians(an)), np.cos(np.radians(an))], 1); base = march(g, c + D * .3, -D); ms.append(tube(base + D * .010, .0095, 6, 'Trim', flat=1.0)); rs = np.random.RandomState(5)
    for i in range(29):
        for k in (-1, 0, 1): p = base[i] + D[i] * .014 + v3(k * .0085, 0, 0); l = (.115 - .030 * abs(i / 28 - .35)) * (.93 + .14 * rs.rand()); t = unit(np.gradient(base, axis=0)[i]); ms.append(strand([p, p + D[i] * l * .55 + v3(k * .006, 0, 0) + t * .006, p + D[i] * l + v3(k * .011, 0, 0) + t * .032], .0170, 4, 4, .62, mat='Primary', tip=.75, col=.70 + .4 * rs.rand(), up=v3(1, 0, 0)))
    for s in (1, -1): 
        for i in range(5): p, n = at(g, CH + v3(s * .4, .035 - .018 * i, .190 + .006 * i - .003 * i * i), (-s, 0, 0)); ms.append(orient(leaf(.045, .011, 'Trim', bend=.05), p + n * .002, v3(0, -.8, .45), n))
    return onhead(ms)
# ---------------------------------------------------------------- GROVE
PAL['grove'] = dict(Primary=m_('#5e6b35', .8, detail='leather', scale=.10), Secondary=m_('#6a4a2e', .8, detail='leather', scale=.12), Metal=m_('#9a7a45', .4, .9, detail='hammer'), Trim=m_('#8d9a4e', .75, detail='leather', scale=.05), Glow=m_('#e6f07a', .4, emit='#cfe04a', estr=1.6))
def leaves(f, pts, dirs, L, w, mats=('Primary', 'Trim'), lift=.35, seed=0, bend=.22):
    rs = np.random.RandomState(seed); N = unit(grad(f, pts, 3e-3)); ms = []; dirs = np.broadcast_to(dirs, pts.shape)
    for i, (p, d, n) in enumerate(zip(pts, dirs, N)): d = unit(d + rs.randn(3) * .16); d = unit(d - (d @ n) * n * .9 + n * lift * (.5 + rs.rand() * .7)); l = L * (.8 + .45 * rs.rand()); m = leaf(l, w * (.85 + .3 * rs.rand()), mats[rs.randint(len(mats))], bend=-bend, nx=5); m.C *= .75 + .4 * rs.rand(); m = orient(m, p - n * .002, d, n); m.W = np.repeat(R.weights(p[None]), len(m.V), 0); ms.append(m)
    return ms
def branch(C, r, seed=0, tw_=(), mat='Secondary'): C = resample(C, 18); m = tube(C, r, 7, mat); m.V += .10 * np.max(r) * noise(m.V, 70, seed)[:, None] * m.normals()[0]; return m
@piece('grove', 'body')
def _():
    fo = lambda P: .012 + .004 * fold(P, (.2, .1, 1), 11, 1, .6, 4); j = sheet(body, fo, [lambda P: arm_hole(P, .148, .098), neckline(.075, .05, .01, 1.47, 1.3), lambda P: P[:, 2] - .97], (symaxis(.22, .0135), axis(-.19, .20, .0135), axis(.93, 1.54, .015)), 'Secondary', .6); ms = hems(j, .005, 'Primary') + [j.solidify(.005), skin_arms(.75), skin_torso(lambda c: c[:, 2] > 1.36)]; ms.append(sleeve(lambda P, t: .010 + .008 * fold(P, ADIR, 13, 1, .8, 3), -.05, .92, .004, 'Primary'))
    f = lambda P: body(P) - .015
    for z in np.linspace(1.10, 1.38, 6):
        p = snap(f, np.array([[-.016, -.14, z], [.016, -.14, z + .022]])); ms.append(tw(tube([p[0] + v3(0, -.004, 0), p.mean(0) + v3(0, -.008, 0), p[1] + v3(0, -.004, 0)], .0030, 5, 'Trim'))); q = snap(f, np.array([[.016, -.14, z], [-.016, -.14, z + .022]])); ms.append(tw(tube([q[0] + v3(0, -.004, 0), q.mean(0) + v3(0, -.008, 0), q[1] + v3(0, -.004, 0)], .0030, 5, 'Trim')))
    # leaf mantle in three tiers
    for t, (rx, dz, n) in enumerate(((.205, 0, 34), (.165, .02, 28), (.120, .035, 22))):
        a = (np.arange(n) + .5 * (t % 2)) / n * 2 * np.pi; D = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); P_ = v3(0, .012, 1.52) + D * v3(1.10, .62, 0) * rx + v3(0, 0, -.045 * (2 - t) - .05 * np.abs(np.cos(a)).mean() * 0); P_ = snap(body, P_) + unit(grad(body, snap(body, P_), 3e-3)) * (.018 + .005 * t); ms += leaves(body, P_, unit(D * v3(1, 1, 0) + v3(0, 0, -.9)), .125, .030, lift=.10, seed=t + 1, bend=.30)
    # olive branches growing from the left shoulder
    s0 = S_ + v3(.0, .01, .065)
    for i, C in enumerate(([s0, s0 + v3(.06, .02, .07), s0 + v3(.10, .03, .16), s0 + v3(.09, .02, .25)], [s0 + v3(.03, 0, .03), s0 + v3(.12, -.03, .07), s0 + v3(.19, -.04, .13)], [s0 + v3(.02, .02, .04), s0 + v3(.03, .08, .12), s0 + v3(.07, .11, .19)])):
        g = [branch(C, [.015, .010, .003], i)]; Q = resample(C, 9); rs = np.random.RandomState(i + 3)
        for k in range(2, 9): 
            for sg in (1, -1): d = unit(Q[k] - Q[k - 1]); o = unit(np.cross(d, v3(0, 1, .2))) * sg; g.append(orient(leaf(.062, .012, 'Trim' if rs.rand() < .5 else 'Primary', bend=.12, nx=5), Q[k], d * .7 + o, v3(0, -1, .4)))
        g += [M(*sph_m(Q[k] + v3(.004, -.012, -.012), (.0085, .0085, .0115), 6), 'Glow') for k in (4, 6)]
        for m in g: m.bind(shoulder_L=.7, upper_arm_L=.3); ms.append(m)
    # leaf skirt over leather flaps
    ms.append(skirt(.99, .66, .016, .05, 6, .008, 0, 360, nu=64, nv=8, hem=lambda a: .05 * abs(math.sin(math.radians(a * 2.5))), mat='Secondary', seed=3))
    for t, (z, n, o) in enumerate(((.80, 26, .040), (.88, 26, .034), (.955, 24, .024))): 
        a = (np.arange(n) + .5 * (t % 2)) / n * 360
        for x in a: u = math.radians(x); D = v3(math.sin(u), -math.cos(u), 0); p = march(body, (D * .5 + v3(0, 0, max(z, .905)))[None], -D[None])[0]; p = p + D * o; p[2] = z; m = orient(leaf(.135, .027, 'Primary' if (int(x) + t) % 3 else 'Trim', bend=-.10, nx=5), p, v3(0, 0, -1) + D * .30, D); m.mode = 'skirt'; m.W = np.repeat(R.weights((p - v3(0, 0, .06))[None], 'skirt'), len(m.V), 0); ms.append(m)
    ms += [tw(x) for x in belt(.995, .021, .026, 'Secondary', bm='Metal')]; ms.append(tw(ribbon(lambda P: body(P) - .016, [(.10, .07, 1.44), (.09, -.04, 1.49), (.02, -.13, 1.30), (-.09, -.10, 1.12), (-.13, 0, 1.03), (-.06, .11, 1.10), (.05, .11, 1.32)], .015, .008, 'Secondary', 50, closed=True))); return ms
@piece('grove', 'hands')
def _():
    g = hand_mesh(.0022, 'Secondary', .5); H = R.hand_local(g.centers(), 1); g.keep((H[:, 0] < .112) & ~((H[:, 1] > .050) & (H[:, 0] > .074))); f = lambda P: arm(sym(P)); fa = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); L = [g, spiral(f, E_ + FD * .05, W_ - FD * .02, 5, .021, .006, 'Primary', seed=4), ringm(fa, W_ - FD * .012, FD, .010, .009, 'Secondary', 24, r=.09)]
    B = basis(FD, v3(0, -1, 0)); P_ = np.array([march(f, (E_ + FD * (.06 + .024 * i) + (math.cos(i * 1.1 - 1.9) * B[:, 1] * -1 + math.sin(i * 1.1 - 1.9) * B[:, 0] * .8) * .1)[None], -unit(math.cos(i * 1.1 - 1.9) * B[:, 1] * -1 + math.sin(i * 1.1 - 1.9) * B[:, 0] * .8)[None])[0] for i in range(7)]); L += leaves(f, P_, -FD, .080, .018, lift=.25, seed=8); return [skin_hands()] + both(*L)
@piece('grove', 'legs')
def _():
    fo = lambda P: .009 + .007 * fold(P, (.1, .1, 1), 11, 1, .7, 31) * (.4 + np.exp(-((P[:, 2] - .48) / .09) ** 2)); t = trousers(fo, .13, 1.0, 'Primary'); f = lambda P: leg(sym(P)) - .010; L = [ribbon(lambda P: body_foot(P) - fo(P), [(.20, -.03, .80), (.12, -.11, .70), (.05, -.05, .62), (.12, .08, .56), (.18, .0, .50)], .010, .005, 'Secondary', 30)]
    k = sheet(f, .006, [lambda P: .575 - P[:, 2] - .4 * np.abs(P[:, 0] - .107), lambda P: P[:, 2] - .435 - .4 * np.abs(P[:, 0] - .107), lambda P: -.035 - P[:, 1]], (axis(.03, .19, .0115), axis(-.13, .03, .0115), axis(.40, .61, .012)), 'Secondary', .8); L += hems(k, .0045, 'Trim') + [k.solidify(.006)]; return [t] + both(*L)
@piece('grove', 'feet')
def _():
    b = sheet(lambda P: shoe(sym(P)), lambda P: .003 + .004 * fold(P, (0, .2, 1), 12, 1, .5, 3), [lambda P: .36 + .02 * np.sin(np.arctan2(P[:, 0] - .107, P[:, 1]) * 5) - P[:, 2], lambda P: P[:, 0] - .001], (axis(.02, .20, .0100), axis(-.235, .12, .0110), axis(0, .41, .0125)), 'Secondary', .5); f = lambda P: shoe(sym(P)) - .004; L = hems(b, .006, 'Primary') + [b.solidify(.005), sole(.016, .006, 'Secondary'), spiral(f, v3(.107, .02, .12), v3(.107, .015, .30), 3.4, .010, .005, 'Trim', seed=5)]
    a = np.arange(9) / 9 * 6.283; P_ = np.stack([.107 + .075 * np.sin(a), .015 - .075 * np.cos(a), np.full(9, .355)], 1); P_ = snap(f, P_); L += leaves(f, P_, v3(0, 0, -1), .095, .023, lift=.35, seed=9); return both(*L)
@piece('grove', 'head')
def _():
    c = CH + v3(0, .012, .125); f = lambda P: smin(ell(P, c, (.100, .122, .152)), ell(P, CH + v3(0, .085, .23), (.045, .075, .040)), .05); op = lambda P: np.where(P[:, 1] < .02, np.sqrt(((P[:, 0]) / .070) ** 2 + ((P[:, 2] - CH[2] - .098) / .098) ** 2) - 1, .5) * .07
    h = sheet(f, lambda P: .004 + .005 * fold(P, (0, .7, 1), 9, 1, .5, 6), [op, lambda P: P[:, 2] - CH[2] + .03 + .04 * sstep(0, -.1, P[:, 1])], (symaxis(.13, .0090), axis(-.15, .19, .0095), axis(CH[2] - .11, CH[2] + .31, .0095)), 'Primary', .6); ms = hems(h, .0065, 'Secondary', step=.014) + [h.solidify(.006)]; g = lambda P: f(P) - .008
    a = np.arange(12) / 12 * 6.283; cw = np.stack([.10 * np.sin(a), -.13 * np.cos(a), np.full(12, CH[2] + .215) + .012 * np.cos(a)], 1); cw = snap(g, cw); ms.append(tube(resample(np.r_[cw, cw[:1]], 41)[:-1] + unit(grad(g, resample(np.r_[cw, cw[:1]], 41)[:-1], 3e-3)) * .006, .0075, 7, 'Secondary', closed=True))
    for s in (1, -1):                                         # olive-wood antlers
        p, n = at(g, CH + v3(s * .4, -.012, .235), (-s, 0, 0)); C = [p - n * .01, p + v3(s * .045, .005, .040), p + v3(s * .085, .020, .110), p + v3(s * .075, .030, .185)]; ms.append(branch(C, [.0135, .011, .003], 2)); C2 = [p + v3(s * .055, .008, .055), p + v3(s * .075, -.035, .10), p + v3(s * .080, -.045, .155)]; ms.append(branch(C2, [.009, .006, .002], 4)); C3 = [p + v3(s * .083, .019, .10), p + v3(s * .125, .035, .13), p + v3(s * .14, .035, .17)]; ms.append(branch(C3, [.008, .005, .002], 5)); rs = np.random.RandomState(6)
        for Q in (C, C2, C3):
            q = resample(Q, 7)
            for k in range(3, 7): d = unit(q[k] - q[k - 1]); o = v3(s * (-1) ** k, -.3, .2); ms.append(orient(leaf(.050, .0105, 'Trim' if k % 2 else 'Primary', bend=.1, nx=5), q[k], d * .8 + o * .8, (0, -1, .3)))
    q = resample(np.r_[cw, cw[:1]], 21)[:-1]; ms += leaves(g, q, np.roll(q, -1, 0) - q + v3(0, 0, .01), .070, .015, lift=.45, seed=12); return onhead(ms)
# ---------------------------------------------------------------- FROST
PAL['frost'] = dict(Primary=m_('#5b6f86', .8, detail='leather', scale=.12), Secondary=m_('#f4efe6', .95, detail='fur', scale=.12, nstr=1.2), Metal=m_('#8fa3b5', .3, .95, detail='hammer'), Trim=m_('#3a4458', .75, detail='leather', scale=.10), Glow=m_('#a9ecff', .08, emit='#4ecbff', estr=1.3))
def crystal(p, d, L, r, k=6, mat='Glow', seed=0):
    rs = np.random.RandomState(seed); a = np.arange(k) / k * 6.283; q = 1 + .25 * (rs.rand(k) - .5); B = basis(d); rows = [np.stack([np.cos(a) * r * s * q, np.sin(a) * r * s * q, np.full(k, z * L) + (0 if i < 2 else .12 * L * (rs.rand(k) - .5) * (i == 2))], 1) for i, (s, z) in enumerate(((.62, -.12), (1, .10), (.92, .66), (.04, 1.0)))]; m = grid(np.array(rows), closed_v=True, mat=mat).fixout(); m.xf(B).move(p); m.sharp[:] = 12; m.C *= np.repeat([.55, .75, 1.05, 1.25], k)[:, None]; return m
def cluster(p, n, L, r, k, seed=0, spread=.55): rs = np.random.RandomState(seed); return [crystal(A(p) + (rs.randn(3) * r * (0 if i == 0 else 1.1)), unit(A(n) + (0 if i == 0 else spread) * rs.randn(3)), L * (1 if i == 0 else .4 + .4 * rs.rand()), r * (1 if i == 0 else .6 + .3 * rs.rand()), seed=seed + i) for i in range(k)]
@piece('frost', 'body')
def _():
    fo = lambda P: .016 + .006 * fold(P, (.2, .1, 1), 10, 1, .6, 9); c = sheet(body, fo, [neckline(.05, .05, 0, 1.485, 1.5), lambda P: P[:, 2] - .97, lambda P: .25 - np.where(isarm(P), armt(P), -1)], dec=.55); ms = [c.solidify(.005), skin_torso(lambda q: q[:, 2] > 1.40)]; ms.append(sleeve(lambda P, t: .012 + .012 * np.sin(np.clip(t / 1.8, 0, 1) * 3.14) + .007 * fold(P, ADIR, 12, 1, .8, 3), .05, 1.86, .005, 'Primary'))
    # quilted straps and fur-edged coat skirt
    f = lambda P: body(P) - .022
    for z in (1.10, 1.18, 1.26, 1.34): p = snap(f, np.stack([np.linspace(-.05, .05, 9), np.full(9, -.15), z + .006 * np.cos(np.linspace(-1.5, 1.5, 9))], 1)); ms.append(tw(ribbon(f, p, .008, .004, 'Trim', 12))); ms += [tw(placed(stud(.008, .006, 'Metal'), snap(f, p[[k]])[0] + v3(0, -.004, 0), v3(0, -1, 0))) for k in (0, 8)]
    sk = skirt(1.0, .52, .022, .085, 8, .010, 16, 344, nu=70, nv=11, solid=False, seed=2, hem=lambda a: .04 * math.cos(math.radians(a * 2))); ms.append(sk.solidify(.006)); L = [l for l in loops(sk)][0]; E1 = sk.V[L]; k = E1[:, 2] < .95; E1 = E1[k]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E1, axis=0), axis=1))]; T1 = np.linspace(0, d[-1], 74); E1 = np.stack([np.interp(T1, d, E1[:, i]) for i in range(3)], 1); fs = lambda P: np.linalg.norm(P[:, :2], axis=1) - .1; fr = fur(fs, E1, v3(0, 0, -1) + unit(E1 * v3(1, 1, 0)) * .5, .066, .0165, 'Secondary', .3, 4, 4, 4); fr.mode = 'skirt'; fr.w(); ms.append(fr); ms += [tw(x) for x in belt(1.002, .026, .026, 'Trim', bm='Metal')]
    # pelt mantle: big shaggy shoulders
    g = lambda P: body(P) - .030; mt = sheet(body, lambda P: .024 + .022 * np.exp(-((np.abs(P[:, 0]) - .17) / .06) ** 2) * sstep(1.38, 1.46, P[:, 2]), [neckline(.02, .06, -.02, 1.512, 1.4), lambda P: P[:, 2] - (1.375 - .10 * np.exp(-(P[:, 0] / .05) ** 2) * (P[:, 1] > 0) + .12 * np.maximum(0, .06 - np.abs(P[:, 0])) * (P[:, 1] < 0)), lambda P: .42 - np.where(isarm(P), armt(P), -1)], (symaxis(.36, .0165), axis(-.20, .23, .0165), axis(1.22, 1.62, .0165)), 'Secondary', .5); mt.W = laplace(mt.w(), mt.F, 6, .5); ms.append(mt.solidify(.008)); f3 = lambda P: body(P) - .024; P_ = scatter(mt, 210, 3); D = unit(P_ - v3(0, .02, 1.56)) * v3(1, 1, .4) + v3(0, 0, -.75); fr = fur(f3, P_, D * 1.0 if False else v3(0, 0, -1), .092, .0165, 'Secondary', .60, 7, 4, 4, .15); 
    from scipy.spatial import cKDTree; _, i = cKDTree(mt.V).query(fr.V); fr.W = mt.W[i]; ms.append(fr)
    for s in (1, -1):
        b = S_ * v3(s, 1, 1) + v3(s * .030, .01, .075); q = cluster(b, v3(s * .55, .10, 1), .17, .026, 5, 11 + s) + cluster(b + v3(s * -.045, .055, .0), v3(s * .2, .5, 1), .11, .018, 3, 21 + s); 
        for m in q: m.bind(**{'shoulder_' + ('L' if s > 0 else 'R'): .75, 'upper_arm_' + ('L' if s > 0 else 'R'): .25}); ms.append(m)
    a = np.linspace(-2.2, 2.2, 13); p = np.stack([.088 * np.sin(a), -.075 * np.cos(a) + .01, 1.488 - .045 * np.cos(a)], 1); fz = lambda P: np.linalg.norm(P - v3(0, .01, 1.45), axis=1) - .08; ms.append(tw(fur(fz, p, unit(p - v3(0, .01, 1.50)) + v3(0, 0, .1), .065, .024, 'Secondary', .6, 5, 4, 4)))
    p, n = at(f, (0, -.4, 1.40), (0, 1, 0)); ms += [tw(placed(disc(.030, .008, 'Metal', 20), p + n * .012, n)), tw(crystal(p + n * .020, n, .020, .016))]; return ms
@piece('frost', 'hands')
def _():
    f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); g = hand_mesh(.0050, 'Trim', .45); L = [g, ringm(f, W_ - FD * .030, FD, .030, .020, 'Primary', 26, r=.1)]; B = basis(FD); a = np.arange(16) / 16 * 6.283; q = lambda s: march(f, W_ + FD * s + (np.cos(a)[:, None] * B[:, 0] + np.sin(a)[:, None] * B[:, 1]) * .09, -(np.cos(a)[:, None] * B[:, 0] + np.sin(a)[:, None] * B[:, 1])); L += [fur(f, q(-.058), -FD, .050, .017, 'Secondary', .7, 3, 4, 4, .05), fur(f, q(-.002), FD, .034, .014, 'Secondary', .6, 4, 4, 4, .05)]
    L[-1].bind(hand_L=.5, lower_arm_L=.5); O = -HN; p = W_ + HD * .055 + O * .018; L += [m.bind(hand_L=1) for m in cluster(p, O + HD * .5, .050, .011, 4, 5, .45)]; return both(*L)
@piece('frost', 'legs')
def _():
    fo = lambda P: .013 + .010 * fold(P, (.1, .1, 1), 10, 1, .7, 41) * (.4 + np.exp(-((P[:, 2] - .48) / .09) ** 2)) + .004; t = trousers(fo, .14, 1.0, 'Trim'); f = lambda P: body_foot(P) - fo(P); L = []
    a = np.arange(14) / 14 * 6.283; P_ = np.stack([.106 + .1 * np.sin(a), -.1 * np.cos(a), np.full(14, .56)], 1); P_ = snap(f, P_); L += [ringm(lambda P: f(sym(P)), (.106, -.005, .53), (0, 0, 1), .040, .008, 'Primary', 28, r=.16), fur(f, P_, v3(0, 0, -1), .060, .021, 'Secondary', .5, 2, 4, 4)]; p, n = at(f, (.108, -.4, .515), (0, 1, 0)); L += [placed(disc(.034, .010, 'Metal', 18), p + n * .006, n)]; return [t] + both(*L) + belt(.99, .016, .018, 'Primary', buck=False)
@piece('frost', 'feet')
def _():
    b, s = boot(.36, .006, 'Primary', extra=lambda P: .006 * fold(P, (0, .2, 1), 11, 1, .6, 5), sole_t=.028, grow=.012, solemat='Trim'); f = lambda P: shoe(sym(P)) - .008; L = [b, s]; a = np.arange(16) / 16 * 6.283
    for z, l, r, k in ((.365, .085, .026, 3), (.135, .045, .018, 6)): P_ = np.stack([.107 + .1 * np.sin(a), .02 - .1 * np.cos(a), np.full(16, z)], 1); P_ = snap(f, P_); L.append(fur(f, P_, v3(0, 0, -1), l, r, 'Secondary', .5, k, 4, 4))
    L += [rope_ring(f, (.107, .015, z), (t, .1, 1), .006, 'Trim') for z, t in ((.20, .25), (.24, -.25))]; L += [crystal((x, y, .006), (x * 0 + (x - .11) * 3, -1 if y < 0 else 1, .25), .035, .009, seed=int(x * 1000)) for x, y in ((.095, -.215), (.125, -.212))]; return both(*L)
@piece('frost', 'head')
def _():
    c = CH + v3(0, .014, .130); f = lambda P: ell(P, c, (.100, .120, .150)); op = lambda P: np.where(P[:, 1] < .03, np.sqrt(((P[:, 0]) / .072) ** 2 + ((P[:, 2] - CH[2] - .088) / .092) ** 2) - 1, .5) * .07; h = sheet(f, lambda P: .006 + .004 * fold(P, (0, .6, 1), 9, 1, .5, 6), [op, lambda P: P[:, 2] - CH[2] + .035], (symaxis(.13, .0095), axis(-.15, .17, .0095), axis(CH[2] - .09, CH[2] + .31, .0095)), 'Primary', .5); ms = [h.solidify(.006)]; g = lambda P: f(P) - .008
    a = np.arange(30) / 30 * 6.283; P_ = CH + np.stack([.076 * np.sin(a), np.full(30, -.25), .088 + .098 * np.cos(a)], 1); P_ = march(g, P_, np.tile(v3(0, 1, 0), (30, 1))); C_ = CH + v3(0, 0, .088); ms.append(fur(g, P_, unit((P_ - C_) * v3(1, 0, 1)) + v3(0, -.45, 0), .056, .021, 'Secondary', .75, 2, 4, 4, .05)); ms.append(fur(g, P_ + unit((P_ - C_) * v3(1, 0, 1)) * .012, unit((P_ - C_) * v3(1, 0, 1)) + v3(0, .5, 0), .060, .022, 'Secondary', .4, 12, 4, 4, .05))
    q = ring_pts(g, CH[2] + .218, 40, tilt=.022); ms.append(ribbon(g, q, .013, .006, 'Metal', 44, closed=True))
    for i, (an, L_, r) in enumerate(((0, .135, .0170), (24, .105, .0145), (-24, .105, .0145), (48, .078, .0125), (-48, .078, .0125), (74, .055, .0105), (-74, .055, .0105))): d = v3(math.sin(math.radians(an)), -math.cos(math.radians(an)), 0); p = march(g, (CH + v3(0, .012, .225 + .020 * math.cos(math.radians(an))) + d * .3)[None], -d[None])[0]; ms.append(crystal(p + d * .004, d * .28 + v3(0, 0, 1), L_, r, seed=i))
    for s in (1, -1): C = [c + v3(s * .085, .02, .085), c + v3(s * .150, .035, .100), c + v3(s * .185, -.010, .065), c + v3(s * .180, -.075, .055), c + v3(s * .165, -.105, .095)]; h_ = tube(resample(C, 24), np.interp(np.linspace(0, 1, 24), [0, .5, 1], [.026, .018, .002]) * (1 + .07 * np.sin(np.arange(24) * 1.9)), 8, 'Trim'); ms.append(h_)
    return onhead(ms)
# ---------------------------------------------------------------- KOLOSSUS
PAL['kolossus'] = dict(Primary=m_('#e4ddcf', .45, detail='marble', scale=.40), Secondary=m_('#3b3440', .8, detail='leather', scale=.12), Metal=m_('#c8bfae', .5, detail='rock', scale=.25), Trim=m_('#e2a93a', .22, 1., detail='scratch', scale=.2), Glow=m_('#ffb54a', .4, emit='#ff8a1c', estr=3.2))
def chip(P, f=22, amp=.006, s=0): d1, e, _ = voronoi(P, f, s); return -amp * np.exp(-(e / .0035) ** 2) + amp * .5 * noise(P, f * .7, s + 3)
def slab(f, off, regions, g, dec=.7, mat='Primary', seed=0, seams=(), t=.012, trim=True, r=.0042):
    o = (lambda P: off(P) + chip(P, 17, .005, seed)) if callable(off) else (lambda P: off + chip(P, 17, .005, seed)); m = sheet(f, o, regions, g, mat, dec); h = lambda P: f(P) - o(P) - .0005; ms = (hems(m, .0062, 'Trim') if trim else [])
    if seams: S1, _ = network(h, seams, r, 11, .020, .5, 2, 'Glow', seed); ms += S1
    m.sharp[:] = 45; s = m.solidify(t); s.sharp[:] = 45; return ms + [s]
@piece('kolossus', 'body')
def _():
    ms = [shell(.008, [neckline(.04, .05, 0, 1.485, 1.5), lambda P: P[:, 2] - .98, lambda P: .25 - np.where(isarm(P), armt(P), -1)], mat='Secondary'), sleeve(.008, .1, 1.85, .003, 'Secondary'), skin_torso(lambda q: q[:, 2] > 1.42)]
    ch = lambda P: .028 + .016 * np.exp(-(((np.abs(P[:, 0]) - .065) / .05) ** 2 + ((P[:, 2] - 1.355) / .045) ** 2)) * (P[:, 1] < 0); G1 = (symaxis(.22, .0125), axis(-.20, .21, .0125), axis(.96, 1.54, .0125))
    c = slab(body, ch, [lambda P: arm_hole(P, .142, .100), neckline(.035, .075, .0, 1.468, 1.0), lambda P: P[:, 2] - (1.245 + .06 * np.abs(P[:, 0]) / .15 * -1 + .010 * np.sin(P[:, 0] * 90))], G1, seed=2, seams=[((.10, -.14, 1.42), (-.5, 0, -1)), ((-.03, -.14, 1.30), (-.6, 0, .8)), ((.05, .13, 1.45), (-.5, 0, -1))]); ms += c
    for z0, z1, s in ((1.165, 1.250, 4), (1.085, 1.160, 6), (1.005, 1.080, 8)): ms += slab(body, .017, [lambda P, z=z1: z - P[:, 2] + .006 * np.sin(P[:, 0] * 70 + s), lambda P, z=z0: P[:, 2] - z + .006 * np.sin(P[:, 0] * 55 + s)], (G1[0], G1[1], axis(z0 - .02, z1 + .02, .0125)), seed=s, trim=False)
    f = lambda P: torso(P) - .010; ms += [tw(ringm(f, (0, .004, z), (0, 0, 1), .008, .004, 'Glow', 48, r=.4)) for z in (1.163, 1.083)]; core = at(lambda P: body(P) - .035, (0, -.4, 1.335), (0, 1, 0)); ms += [tw(placed(x, core[0], core[1])) for x in (disc(.036, .010, 'Trim', 26, rim=.3), lathe([(.024, .004), (.020, .014), (.010, .019), (.0002, .020)], 16, 'Glow'))] + [tw(orient(leaf(.045, .009, 'Trim', bend=0), core[0] + core[1] * .003 + v3(math.sin(a), 0, math.cos(a)) * .032, v3(math.sin(a), 0, math.cos(a)), core[1])) for a in np.arange(8) / 8 * 6.283]
    # broken column drums as pauldrons
    for s in (1, -1):
        n = unit(v3(s * .72, 0, .69)); a = np.arange(40) / 40 * 6.283; fl = 1 - .075 * np.abs(np.sin(a * 8)) ** .8; prof = [(.0, .050, 0), (.090, .050, 0), (.112, .042, 0), (.118, .026, 0), (.110, .014, 0), (.100, .006, 1), (.100, -.055, 1), (.098, -.085, 1), (.088, -.086, 1)]; rs = np.random.RandomState(3 + s); br = .016 * np.interp(a, np.linspace(0, 6.283, 14), np.r_[rs.rand(13), 0]); rows = []
        for i, (r, z, q) in enumerate(prof): rr = r * (fl if q else 1); rows.append(np.stack([np.cos(a) * rr, np.sin(a) * rr, z + (br if i >= 7 else 0) + 0 * a], 1))
        d = grid(np.array(rows), closed_v=True, mat='Primary'); d = d if d.normals()[0][:40, 2].mean() > 0 else d.flip(); d.sharp[:] = 40; pos = S_ * v3(s, 1, 1) + v3(s * .040, .005, .052); g = [d] + [tube(np.stack([np.cos(a) * .103, np.sin(a) * .103, np.full(40, .010)], 1), .0055, 6, 'Trim', closed=True), disc(.050, .012, 'Trim', 24).move((0, 0, .046)), lathe([(.030, .055), (.024, .066), (.0002, .070)], 16, 'Glow')]
        h = lambda P: np.hypot(P[:, 0], P[:, 1]) - .0985; S1, _ = network(h, [((.09, .04, .0), (0, .3, -1)), ((-.02, -.10, -.005), (.4, 0, -1)), ((-.09, .05, 0), (0, -.5, -1))], .0045, 7, .013, .5, 1, 'Glow', 5); g += S1; B = basis(n)
        for m in g: m.scale((1.22, 1.22, 1.12)).xf(B).move(pos); m.bind(**{'shoulder_' + ('L' if s > 0 else 'R'): .45, 'upper_arm_' + ('L' if s > 0 else 'R'): .55}); ms.append(m)
        for i in range(3): p = pos + v3(s * (.03 + .05 * i), .04 - .045 * i, .165 + .025 * (i % 2)); ms.append(rubble(p, .017 - .003 * i, i + 4).bind(**{'shoulder_' + ('L' if s > 0 else 'R'): 1}))
    ms += both(*slab(lambda P: arm(P), .014, [lambda P: armt(P) - .55, lambda P: .90 - armt(P)], (axis(-.08, .08, .0115), axis(-.08, .08, .0115), axis(.10, .28, .012)), seed=9, trim=False) if False else [])
    # marble tassets and torn cloth
    for i, (a0, a1, z) in enumerate(((-20, 20, .60), (32, 74, .70), (86, 128, .68), (140, 220, .62), (232, 274, .68), (286, 328, .70))): k = skirt(.985, z, .026, .070, 0, 0, a0, a1, nu=9, nv=8, solid=False, wave=lambda a, u: 0 * a, hem=lambda a, i=i: .035 * abs(math.sin(math.radians(a * 4 + i * 40)))); k.V += chip(k.V, 16, .007, i)[:, None] * unit(k.V * v3(1, 1, 0)); ms += hems(k, .0052, 'Trim', smooth=1); ms.append(k.solidify(.011))
    ms.append(skirt(1.0, .50, .010, .06, 9, .012, 0, 360, nu=64, nv=9, hem=lambda a: torn(a, 1.6), mat='Secondary', seed=9)); ms += [tw(ringm(lambda P: body(P) - .02, (0, .004, .995), (0, 0, 1), .022, .014, 'Trim', 52, r=.4, prof='ridge'))]; return ms
def rubble(p, r, seed): rs = np.random.RandomState(seed); V, F = sph_m((0, 0, 0), 1, 5); V = V * (1 + .35 * noise(V * 1.7, 1, seed)[:, None]) * r * (.8 + .4 * rs.rand(3)); m = M(V, F, 'Primary'); m.sharp[:] = 10; return m.move(p)
@piece('kolossus', 'hands')
def _():
    g = hand_mesh(.0028, 'Secondary', .42); fr = np.stack([HD, HF, HN], 1); L = [g] + slab(lambda P: arm(P), lambda P: .012 + .010 * sstep(.20, .0, (P - E_) @ FD), [lambda P: armt(P) - 1.16, lambda P: 1.90 - armt(P)], (axis(-.085, .085, .0110), axis(-.085, .085, .0110), axis(.0, .27, .0125)), seed=12, seams=[]) if False else [g]
    v = sheet(lambda P: arm(P), lambda P: .013 + .014 * sstep(.16, .02, (P - E_) @ FD) + chip(P, 20, .005, 3), [lambda P: armt(P) - 1.14, lambda P: 1.90 - armt(P)], (axis(-.095, .095, .0110), axis(-.095, .095, .0110), axis(.0, .27, .0125)), 'Primary', .75, frame=(E_, basis(FD, v3(0, -1, 0)))); h = lambda P: arm(P) - .013 - .014 * sstep(.16, .02, (P - E_) @ FD); S1, _ = network(h, [(E_ + FD * .05 - HN * .06, FD + HF * .3), (E_ + FD * .10 + HF * .06, FD)], .0036, 8, .016, .5, 1, 'Glow', 4); L += hems(v, .0060, 'Trim') + S1 + [v.solidify(.009)]
    for i in range(4): q, r = fpts(i); L.append(rubble(W_ + fr @ (q[0] - v3(.002, 0, .013)), .0125, i)); p = (q[1] + q[2]) / 2; L.append(ringm(lambda P: hand(P), W_ + fr @ p, fr @ unit(q[2] - q[1]), .007, .0028, 'Trim', 12, r=.013) if False else rubble(W_ + fr @ (p - v3(0, 0, .0075)), .0088, i + 9))
    b = plate(outline([(-.030, -.03), (.030, -.03), (.034, .028), (-.034, .028)], 20), .012, .004, 'Primary', dome=.004).xf(basis(-HN, HF)).move(W_ + HD * .040 - HN * .010); L += [b, lathe([(.012, .0), (.010, .007), (.0002, .010)], 12, 'Glow').xf(basis(-HN)).move(W_ + HD * .040 - HN * .024)]; return both(*L)
@piece('kolossus', 'legs')
def _():
    t = trousers(lambda P: .008 + .004 * fold(P, (.1, .1, 1), 11, 1, .7, 3), .13, 1.0, 'Secondary'); f = lambda P: body_foot(P); v = sheet(f, lambda P: .018 + chip(P, 16, .006, 5), [lambda P: .84 - P[:, 2] + .5 * (P[:, 0] - .1), lambda P: P[:, 2] - .585 - .3 * np.abs(P[:, 0] - .107), lambda P: .02 - P[:, 1] + .3 * (P[:, 0] - .1), lambda P: P[:, 0] - .045], (axis(.03, .24, .0120), axis(-.15, .12, .0120), axis(.55, .92, .0135)), 'Primary', .75); S1, _ = network(lambda P: f(P) - .018, [((.13, -.12, .80), (-.2, 0, -1)), ((.18, -.03, .74), (0, -.5, -1))], .0042, 9, .018, .5, 2, 'Glow', 7); L = hems(v, .0062, 'Trim') + S1 + [v.solidify(.011)]
    k = sheet(f, lambda P: .024 + .016 * np.exp(-(np.linalg.norm(P - v3(.107, -.07, .51), axis=1) / .035) ** 2), [lambda P: .575 - P[:, 2] - .3 * np.abs(P[:, 0] - .107), lambda P: P[:, 2] - .445 - .3 * np.abs(P[:, 0] - .107), lambda P: -.03 - P[:, 1]], (axis(.02, .20, .0110), axis(-.15, .03, .0110), axis(.41, .61, .0115)), 'Primary', .8); L += hems(k, .0055, 'Trim') + [k.solidify(.010)]; p, n = at(lambda P: f(P) - .038, (.107, -.4, .51), (0, 1, 0)); L.append(placed(disc(.018, .008, 'Glow', 14), p, n)); return [t] + both(*L) + belt(.99, .014, .012, 'Secondary', buck=False)
@piece('kolossus', 'feet')
def _():
    f = lambda P: shoe(sym(P)); b = sheet(f, lambda P: .008 + chip(P, 20, .005, 8), [lambda P: .13 - P[:, 2], lambda P: P[:, 0] - .001], (axis(.02, .20, .0095), axis(-.25, .12, .0100), axis(0, .17, .0105)), 'Primary', .6); S1, _ = network(lambda P: f(P) - .009, [((.11, -.17, .09), (0, 1, .5)), ((.15, .02, .07), (0, -1, .1))], .0036, 7, .014, .5, 1, 'Glow', 3); L = hems(b, .0058, 'Trim', lambda P: P[:, 2] > .1) + S1 + [b.solidify(.008), sole(.030, .014, 'Metal')]; L += greaves(lambda P: leg(sym(P)), .017, .44, .125, 'Primary', .010, .0062, .010, .012)
    for z in (.20, .30): L.append(ringm(lambda P: leg(sym(P)), (.107, .02, z), (0, 0, 1), .010, .010, 'Secondary', 26, r=.13))
    S2, _ = network(lambda P: leg(sym(P)) - .019, [((.09, -.07, .40), (.2, 0, -1))], .0040, 9, .018, .4, 2, 'Glow', 9); return both(*(L + S2), boot(.36, -.002, 'Secondary', dec=.35)[0])
@piece('kolossus', 'head')
def _():
    c = CH + v3(0, .010, .135); f = lambda P: smin(ell(P, c, (.100, .124, .142)), cone(P, CH + v3(0, .000, .07), CH + v3(0, .012, -.01), .092, .086), .03); br = lambda P: helm_open2(P); o = lambda P: .004 + chip(P, 16, .007, 3) + .012 * np.exp(-((P[:, 2] - CH[2] - .152) / .012) ** 2) * (P[:, 1] < -.03); h = sheet(f, o, [br, lambda P: (P[:, 2] - CH[2]) + .012 + .030 * sstep(.02, -.09, P[:, 1])], (symaxis(.13, .0070), axis(-.16, .17, .0075), axis(CH[2] - .07, CH[2] + .31, .0072)), 'Primary', .5); S1, _ = network(lambda P: f(P) - .005, [(CH + v3(.05, -.11, .24), (.3, .4, -1)), (CH + v3(-.06, -.09, .26), (-.3, .6, -.3)), (CH + v3(.03, .14, .20), (-.5, 0, -1)), (CH + v3(-.08, -.05, .06), (.3, .6, .4))], .0036, 9, .016, .5, 2, 'Glow', 6); h.sharp[:] = 45; s = h.solidify(.008); s.sharp[:] = 45; ms = hems(h, .0052, 'Trim', step=.012) + S1 + [s]; g = lambda P: f(P) - .006
    q = ring_pts(g, CH[2] + .196, 44, tilt=.016); ms.append(ribbon(g, q, .013, .008, 'Trim', 46, closed=True))
    for i, (an, L_, w) in enumerate(((0, .150, .024), (22, .115, .020), (-22, .125, .020), (45, .095, .018), (-45, .060, .018), (70, .070, .015), (-70, .080, .015), (100, .050, .014), (-100, .055, .014))):   # crown of broken spikes
        d = v3(math.sin(math.radians(an)), -math.cos(math.radians(an)), 0); p = march(g, (CH + v3(0, .012, .205 + .014 * math.cos(math.radians(an))) + d * .3)[None], -d[None])[0] + d * .004; x = v3(d[1], -d[0], 0) * -1; o_ = [(-w, 0), (w, 0), (w * .80, L_ * .55), (w * .25, L_), (-w * .05, L_ * .92), (-w * .55, L_ * .97 if i % 3 else L_ * .6), (-w * .85, L_ * .5)]; m = plate(outline(o_, 18), .013, .003, 'Primary' if i % 2 == 0 else 'Trim', n_in=1); up = unit(v3(0, 0, 1) + d * .22); ms.append(orient(m, p, up, d))
    ms += [disc(.021, .009, 'Trim', 20).xf(basis(v3(0, -1, .1))).move(q[0] + v3(0, -.010, 0)), lathe([(.013, .005), (.010, .013), (.0002, .016)], 14, 'Glow').xf(basis(v3(0, -1, .1))).move(q[0] + v3(0, -.010, 0))]; return onhead(ms)
def helm_open2(P):
    Q = P - CH; x = np.abs(Q[:, 0]); z = Q[:, 2]; eye = np.maximum(np.abs(z - .120 - .22 * (x - .03)) - .019, np.abs(x - .036) - .030); mouth = np.maximum(x - .030 - .2 * np.maximum(0, .05 - z), z - .064); return np.where(Q[:, 1] < -.02, np.minimum(eye, mouth), .05)
