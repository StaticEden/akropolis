from .gearlib import *
from .set_ragged import tw, flap, tassel
PAL['ronin'] = dict(Primary=m_('#7a1f28', .38, .15, detail='lamellar', scale=.14, nstr=1.3), Secondary=m_('#2a3048', .85, detail='weave', scale=.09), Metal=m_('#3a3c44', .35, .95, detail='hammer', scale=.14), Trim=m_('#d8a23c', .28, 1., detail='scratch', scale=.2), Glow=m_('#ffcf7a', .4, emit='#ffb347', estr=2.5))
def cord(C, r=.0045, mat='Glow', n=20): return rope(resample(C, n), r, mat, twist=20)
def lace(m, sel=None, r=.0045): return hems(m, r, 'Trim', sel)
@piece('ronin', 'body')
def _():
    ms = []; band_ = lambda z: .0065 * (1 - ((z / .035) % 1)) 
    fo = lambda P: .020 + band_(P[:, 2]) + .006 * np.exp(-((P[:, 1] + .12) / .05) ** 2)
    do = sheet(body, fo, [lambda P: arm_hole(P, .138, .100), neckline(.055, .070, .02, 1.455, 1.0), lambda P: P[:, 2] - .985], (symaxis(.22, .0125), axis(-.20, .20, .013), axis(.96, 1.52, .0117)), dec=.75); do.W = R.weights(do.V, 'trunk'); do.W = laplace(do.W, do.F, 4, .5); ms += lace(do); ms.append(do.solidify(.006))
    # under-kimono: crossed collar and hanging sleeves
    kim = lambda P: .009 + .003 * fold(P, (.3, .1, 1), 12, 1, .5, 4); ms.append(shell(kim, [neckline(.10, .040, .0, 1.482, 1.5, .006), lambda P: P[:, 2] - 1.24, lambda P: .30 - np.where(isarm(P), armt(P), -1)], mat='Secondary')); ms.append(skin_torso(lambda c: (c[:, 2] > 1.37) & (np.abs(c[:, 0]) < .10)))
    for s, o in ((1, .016), (-1, .021)): ms.append(tw(ribbon(lambda P: body(P) - .006, [(s * .020, .090, 1.500), (s * .066, .045, 1.518), (s * .060, -.030, 1.490), (s * .012, -.085, 1.400), (-s * .045, -.115, 1.330)], .016, o, 'Trim' if s < 0 else 'Secondary', 26)))
    sl = bell(.05, 1.50, .078, .088, .145, 7, .006, mat='Secondary', solid=False, nv=12); ms += both(*hems(sl, .005, 'Trim', lambda P: armt(P) > 1.2), sl.solidify(.004)); ms += both(ribbon_sleeve(sl))
    ms.append(skin_arms(.9))
    # o-sode shoulder guards
    so = bent(.105, .255, .135, 6, .0, nu=11, taper=.10, lip=.030); tr = hems(so, .0055, 'Trim', smooth=0); g = [so.solidify(.006)] + tr + [disc(.020, .006, 'Trim', 16).move((0, -.028, .012)), disc(.011, .009, 'Glow', 12).move((0, -.028, .013))]
    N_ = unit(v3(.80, 0, .60)); U_ = unit(v3(-.60, 0, .80)); Q = np.stack([np.cross(U_, N_), U_, N_], 1); pos = S_ + v3(.034, .0, .072); grp = []
    for m in g: m.xf(Q).move(pos); m.bind(shoulder_L=.35, upper_arm_L=.65); m.B = m.V + v3(.018, 0, .006); grp += [m, m.mirror()]
    ms += grp; ms += both(tw(cord([S_ + v3(-.045, -.055, .055), S_ + v3(-.01, -.075, .060), S_ + v3(.04, -.055, .075)])), tw(cord([S_ + v3(-.045, .065, .055), S_ + v3(-.01, .085, .060), S_ + v3(.04, .055, .075)])))
    # shoulder straps, chest knot, obi
    ms += both(tw(ribbon(lambda P: body(P) - .018, [(.095, .085, 1.42), (.092, .03, 1.52), (.095, -.06, 1.44)], .020, .009, 'Metal', 16)))
    p, n = at(lambda P: body(P) - fo(P), (0, -.4, 1.345), (0, 1, 0)); ms += [tw(placed(lathe([(.030, -.002), (.032, .004), (.026, .007), (.024, .004), (.012, .006), (.0002, .009)], 24, 'Trim'), p, n))] + [tw(orient(leaf(.036, .0075, 'Trim', bend=0), p + n * .004 + v3(math.sin(a), 0, math.cos(a)) * .020, v3(math.sin(a), 0, math.cos(a)), n)) for a in np.arange(8) / 8 * 2 * np.pi]
    ob = lambda P: body(P) - .020; ms += [tw(ringm(ob, (0, .004, 1.000), (0, 0, 1), .030, .012, 'Secondary', 52, r=.4, prof='flat')), tw(ringm(ob, (0, .004, 1.000), (0, 0, 1), .006, .018, 'Trim', 52, r=.4))]; p, n = at(ob, (0, -.4, 1.0), (0, 1, 0)); p = p + n * .02
    for s in (1, -1): a = np.linspace(0, 2 * np.pi, 16)[:-1]; ms.append(tw(tube(p + np.stack([s * (.026 + .024 * np.cos(a)), -.006 + 0 * a, .010 * np.sin(a) + .004], 1), .0062, 6, 'Trim', closed=True))); q = cord([p, p + v3(s * .010, -.014, -.05), p + v3(s * .022, -.012, -.12)], .0055, 'Trim', 14); q.mode = 'skirt'; k = tassel(p + v3(s * .022, -.012, -.12), .06, 'Trim'); k.mode = 'skirt'; ms += [q, k]
    # kusazuri tassets
    for i, (a0, a1) in enumerate(((-32, -4), (4, 32), (40, 76), (84, 122), (130, 176), (184, 230), (238, 276), (284, 320))):
        k = skirt(.985, .73 - (.02 if i in (0, 1, 4, 5) else 0), .030, .060, 0, 0, a0, a1, nu=8, nv=13, solid=False, wave=lambda a, u: 0 * a); z = k.V[:, 2]; r = unit(k.V * v3(1, 1, 0)); k.V += r * (.0065 * (((z - .70) / .0365) % 1 < .5))[:, None] * 0 + r * (band_(z))[:, None]; ms += hems(k, .0048, 'Trim', smooth=0); ms.append(k.solidify(.005))
    return ms
def ribbon_sleeve(sl):
    """family mark on the sleeve"""
    c = S_ + ADIR * .20 + v3(0, 0, 0); f = lambda P: np.linalg.norm(P - c, axis=1) - .08; p = sl.V[np.argmin(np.linalg.norm(sl.V - (c + v3(.06, -.02, .06)), axis=1))]; n = unit(v3(.7, -.1, .7)); m = placed(lathe([(.026, -.001), (.027, .002), (.020, .0025), (.019, .001), (.0002, .001)], 20, 'Trim'), p + n * .002, n); i = np.argmin(np.linalg.norm(sl.V - p, axis=1)); m.W = np.repeat(sl.W[i:i + 1], len(m.V), 0); return m
@piece('ronin', 'hands')
def _():
    fr = np.stack([HD, HF, HN], 1); gl = hand_mesh(.0022, 'Secondary', .42); ms = [gl, gl.mirror()]; f = lambda P: arm(sym(P)); L = [spiral(f, W_ - FD * .015, E_ + FD * .03, 4, .034, .006, 'Secondary', seed=1)]
    fa = lambda P: arm(sym(P)); O = -HN     # outer side of the forearm
    for i, y in enumerate((-.030, 0, .030)):   # splints
        d = unit(O + v3(0, y * 26, 0)); C = [march(fa, (E_ + FD * s + d * .1)[None], -d[None])[0] + d * .008 for s in (.045, .10, .16, .215)]; m = tube(C, [.0125, .015, .0145, .012], 8, 'Metal', n=9, flat=.35, up=np.cross(FD, d)); L.append(m)
    L += [ringm(fa, W_ - FD * .018, FD, .011, .011, 'Trim', 24, r=.1, prof='ridge'), ringm(fa, E_ + FD * .040, FD, .011, .011, 'Trim', 24, r=.1, prof='ridge')]
    bk = bent(.036, .070, .06, 3, 0, 'Primary', 7, lip=.004); tr = hems(bk, .003, 'Trim', smooth=0); Q = np.stack([np.cross(-HD, O) * -1 if False else np.cross(-HD, O), -HD, O], 1) if False else np.stack([np.cross(-HD, O), -HD, O], 1); 
    for m in [bk.solidify(.004)] + tr: m.xf(Q); m.move(W_ + HD * .012 + O * .022); m.bind(hand_L=1); L.append(m)
    L.append(M(*(lambda q: (q[0], q[1]))(sph_m(W_ + HD * .045 + O * .031, .008)), 'Glow').bind(hand_L=1)); return ms + both(*L)
def sph_m(c, r, n=7): m = lathe([(math.sin(t) + 1e-4, -math.cos(t)) for t in np.linspace(0, math.pi, n)], n + 4, 'x'); return m.V * A(r) + A(c), m.F
@piece('ronin', 'legs')
def _():
    h = legtube(1.0, .165, ((0, .105), (.5, .125), (1, .140)), ((0, .115), (.5, .135), (1, .150)), 9, .012, mat='Secondary', solid=False, nu=54, cx=.025, folds=.006); ms = both(*hems(h, .005, 'Trim', lambda P: P[:, 2] < .3), h.solidify(.004)); ms.append(tw(ringm(body, (0, .004, .992), (0, 0, 1), .018, .018, 'Trim', 44, r=.4, prof='flat')))
    g = lambda P: np.linalg.norm((P - v3(.110, -.005, 0)) * v3(1, .95, 0), axis=1) - .128      # haidate thigh guard
    k = bent(.078, .20, .13, 5, 0, 'Primary', 9, taper=.12, lip=.02); tr = hems(k, .0045, 'Trim', smooth=0)
    for m in [k.solidify(.005)] + tr: m.xf(np.stack([unit(v3(1, .25, 0)), v3(0, 0, 1), unit(v3(.25, -1, 0))], 1)); m.move(v3(.135, -.128, .79)); m.bind(upper_leg_L=1); ms += [m, m.mirror()]
    return ms
@piece('ronin', 'feet')
def _():
    b, s = boot(.36, .001, 'Secondary', extra=lambda P: .002 * fold(P, (0, .2, 1), 14, 1)); f = lambda P: shoe(sym(P)); L = [b, s]
    gr = sheet(f, lambda P: .012 + .004 * np.exp(-((P[:, 0] - .107) / .012) ** 2), [lambda P: .43 + .035 * np.exp(-((P[:, 0] - .107) / .03) ** 2) - P[:, 2], lambda P: P[:, 2] - .115 - .35 * np.abs(P[:, 0] - .107), lambda P: -.004 - P[:, 1] - .10 * (P[:, 2] - .2) * 0, lambda P: P[:, 0] - .02], (axis(.03, .19, .0105), axis(-.12, .06, .0105), axis(.09, .49, .0125)), 'Metal', .7, mode='body'); gr.W = R.weights(gr.V * v3(1, 1, 0) + v3(0, 0, 1) * np.minimum(gr.V[:, 2:], .40)); L += hems(gr, .005, 'Trim') + [gr.solidify(.005)]
    for z in (.17, .30): L.append(ringm(lambda P: leg(sym(P)) - .009, (.107, .02, z), (0, 0, 1), .009, .005, 'Trim', 28, r=.13))
    p = v3(.107, -.075, .385); L.append(M(*sph_m(p, (.013, .008, .013)), 'Glow'))
    for i, z in enumerate((.16, .215, .27)): L.append(orient(leaf(.045, .009, 'Trim', bend=.02), v3(.107, -.048 - .010 * i, z), (0, -.1, 1), (0, -1, 0)))
    L += [rope_ring(f, (.112, -.11, .03), (.1, 1, .3), .006), rope_ring(f, (.108, -.03, .06), (0, 1, .9), .006)]
    for y in (-.13, .02): L.append(plate([(.07, y - .012), (.15, y - .012), (.15, y + .012), (.07, y + .012)], .01, .002, 'Secondary').move((0, 0, -.004)))
    return both(*L)
def rope_ring(f, c, n, r, mat='Trim', k=26, rr=.13): B = basis(n); a = np.arange(k + 1) / k * 2 * np.pi; D = np.cos(a)[:, None] * B[:, 0] + np.sin(a)[:, None] * B[:, 1]; p = march(f, A(c) + D * rr, -D) + D * r * .7; p[:, 2] = np.maximum(p[:, 2], .004); return rope(p, r, mat)
@piece('ronin', 'head')
def _():
    ms = []; c = CH + v3(0, .012, .142); nu, nv = 48, 12; a = np.arange(nu) / nu * 2 * np.pi; rows = []
    for i, e in enumerate(np.radians(np.linspace(-2, 88, nv))): rib = 1 + .022 * np.abs(np.cos(a * 8)) ** 6 * np.cos(e) ** .5; r = np.stack([.103 * np.cos(e) * np.sin(a) * rib, -.124 * np.cos(e) * np.cos(a) * rib, .132 * np.sin(e) + 0 * a], 1); rows.append(c + r)
    d = grid(np.array(rows), closed_v=True, mat='Metal').fixout(); ms += [d.solidify(.004)] + [lathe([(.022, -.004), (.024, .002), (.016, .006), (.012, .003), (.009, .010), (.0002, .012)], 16, 'Trim').move(c + v3(0, 0, .130))]
    f = lambda P: ell(P, c, (.103, .124, .132)); ms.append(tw(ringm(f, c + v3(0, 0, .006), (0, 0, 1), .012, .006, 'Trim', 48, r=.25, prof='ridge')))
    u = np.linspace(-58, 58, 17); rows = []                                          # visor
    for t in np.linspace(0, 1, 5): an = np.radians(u); L_ = 1 + (.34 * t) * np.cos(an * 1.45).clip(0); rows.append(c + np.stack([.108 * np.sin(an) * (1 + .10 * t), -.129 * np.cos(an) * L_, np.full(17, .004) - .022 * t * np.cos(an * 1.4) + .006 * t * t], 1))
    v = grid(np.array(rows), mat='Metal'); v = v if v.normals()[0][:, 2].mean() > 0 else v.flip(); ms += hems(v, .0042, 'Trim', smooth=0) + [v.solidify(.004)]
    for b in range(4):                                                             # neck guard
        u = np.linspace(68 + b * 2, 292 - b * 2, 30); an = np.radians(u); r0 = .112 + .017 * b; r1 = r0 + .026; z0, z1 = .004 - .036 * b, -.038 - .036 * b; k = grid(np.array([c + np.stack([r * np.sin(an), -r * 1.13 * np.cos(an), np.full(30, z)], 1) for r, z in ((r0, z0), (r0 + .012, (z0 + z1) / 2), (r1, z1))]), mat='Primary'); k = k if (k.normals()[0] * (k.V - c) * v3(1, 1, 0)).sum() > 0 else k.flip(); ms += hems(k, .0036, 'Trim', lambda P, z=z1 + c[2]: np.abs(P[:, 2] - z) < .01, smooth=0); ms.append(k.solidify(.0045))
    for s in (1, -1):                                                              # turned-back wings
        w = np.array([[c + v3(s * (.106 + .010 * q + .028 * t), -.052 - .058 * t - .010 * q, .006 - .058 * q + .012 * t) for q in np.linspace(0, 1, 6)] for t in np.linspace(0, 1, 5)]); w = grid(w, mat='Primary'); w = w if (w.normals()[0][:, 1].mean() < 0) else w.flip(); ms += hems(w, .004, 'Trim', smooth=0) + [w.solidify(.005)]; ms.append(disc(.010, .004, 'Trim', 14).xf(basis(v3(s * .55, -.83, 0))).move(c + v3(s * .128, -.092, -.022)))
        t = np.linspace(0, 1, 18); C = c + np.stack([s * (.012 + .115 * np.sin(t * 1.9) ** 1.0), -.130 - .018 * np.sin(t * 3), .030 + .235 * t ** 1.15], 1); ms.append(tube(C, np.interp(t, [0, .25, .7, 1], [.010, .016, .017, .002]), 8, 'Trim', flat=.22, up=v3(1, 0, 0)))   # crest blades
    q = c + v3(0, -.138, .052); ms += [disc(.030, .008, 'Trim', 28).xf(basis(v3(0, -1, .1))).move(q), disc(.020, .011, 'Glow', 20).xf(basis(v3(0, -1, .1))).move(q)]
    for i in range(11): an = np.radians(-90 + 18 * i); dd = v3(math.sin(an), 0, math.cos(an)); ms.append(orient(leaf(.030 if i % 2 else .042, .0055, 'Trim', bend=0), q + dd * .026, dd, (0, -1, 0)))
    f2 = lambda P: smin(HF_(P), ell(P, CH + v3(0, -.045, .035), (.052, .058, .045)), .02)            # half mask
    mk = sheet(f2, .0085, [lambda P: CH[2] + .083 - 1.1 * np.maximum(0, np.abs(P[:, 0]) - .018) + .7 * np.maximum(0, np.abs(P[:, 0]) - .040) - P[:, 2], lambda P: P[:, 2] - CH[2] + .006 - .25 * np.maximum(0, P[:, 1] + .02), lambda P: .008 - P[:, 1]], (symaxis(.09, .0075), axis(-.15, .04, .0075), axis(CH[2] - .04, CH[2] + .10, .0072)), 'Metal', .7); ms += hems(mk, .0030, 'Trim') + [mk.solidify(.003)]
    for i in range(-3, 4): q = snap(f2, (CH + v3(i * .0065, -.10, .052))[None])[0]; ms.append(tube([q + v3(0, -.0075, .008 - abs(i) * .001), q + v3(0, -.0100, 0), q + v3(0, -.0075, -.008 + abs(i) * .001)], .0019, 4, 'Trim', n=4))
    for s in (1, -1):
        for j in range(3): p = snap(f2, (CH + v3(s * (.020 + .012 * j), -.10, .064 - .003 * j))[None])[0]; ms.append(tube([p + v3(0, -.007, 0), p + v3(s * .012, -.013, .004), p + v3(s * .028, -.006, .015 + .002 * j)], [.0028, .0024, .0005], 5, 'Trim', n=7))
    ms += [cord([CH + v3(s * .075, -.010, .10), CH + v3(s * .060, -.030, .012), CH + v3(s * .008, -.070, -.020)], .0045, 'Secondary', 16) for s in (1, -1)] + [tassel(CH + v3(0, -.074, -.020), .055, 'Trim')]; return onhead(ms)
