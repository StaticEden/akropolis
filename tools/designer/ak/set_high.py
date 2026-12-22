"""skylander (cloud silk and feathers) and eclipse (boss regalia)"""
from .newlib import *
PAL['skylander'] = dict(Primary=m_('#f4f8ff'), Secondary=m_('#5fb4e8'), Metal=m_('#dfe8f6', .3, 1.), Trim=m_('#ffd464', .3, 1.), Glow=m_('#6ee6ff', .3, emit='#1a6a80', estr=1.))
@piece('skylander', 'body')
def _():
    w = sheet(body, lambda P: .012 + .004 * fold(P, (.5, .1, 1), 9, 1, .5, 8), [neckline(.16, .040, .0, 1.482, 1.7), lambda P: arm_hole(P, .146, .092), lambda P: P[:, 2] - 1.0], dec=.6); ms = hems(w, .0075, 'Secondary', lambda P: P[:, 2] > 1.25) + [w.solidify(.005), skin_torso(lambda c: c[:, 2] > 1.26), skin_arms(-.1)]
    un = shell(.006, [neckline(.10, .045, 0, 1.47, 1.5), lambda P: P[:, 2] - 1.20, lambda P: arm_hole(P, .13, .10)], mat='Secondary', g=(symaxis(.20, .0145), axis(-.19, .20, .0145), axis(1.16, 1.54, .0165))); ms.append(un)
    b = bell(.60, 1.95, .056, .100, .26, 5, .008, nu=36, nv=13, p=1.8, solid=False, back=.12); ms += both(*hems(b, .0060, 'Secondary'), b.solidify(.004)); ms += cuffs(.60, .012, .014, 'Trim')
    for i in range(3): ms.append(tw(ringm(lambda P: body(P) - .012, (0, .004, 1.045 + .034 * i), (0, 0, 1), .019, .012, 'Secondary' if i != 1 else 'Primary', 48, r=.4)))
    ms.append(tw(ringm(lambda P: body(P) - .020, (0, .004, 1.079), (0, 0, 1), .0045, .012, 'Trim', 48, r=.4))); ms += on([disc(.026, .010, 'Trim', 20), disc(.015, .015, 'Glow', 14)], lambda P: body(P) - .026, (0, -.4, 1.079))
    sc = lambda a: -.030 * abs(math.cos(math.radians(a * 4.5))); ms += tails(1.02, .46, -28, 28, .020, .070, 'Primary', 'Secondary', 3, .010, sc, seed=4, nu=26); ms += tails(1.02, .36, 128, 232, .024, .16, 'Primary', 'Secondary', 5, .018, sc, 'Secondary', seed=5, nu=44); ms += tails(1.02, .70, 40, 112, .020, .10, 'Secondary', 'Trim', 3, .012, sc, seed=6, nu=26); ms += tails(1.02, .70, 248, 320, .020, .10, 'Secondary', 'Trim', 3, .012, sc, seed=7, nu=26)
    # feather mantle
    for row, (n, L, r_, z, mm) in enumerate(((18, .125, .150, 1.455, 'Secondary'), (16, .115, .118, 1.480, 'Primary'))):
        for i in range(n):
            a = (i + .5 * row) / n * 2 * np.pi; 
            if abs(math.degrees((a + np.pi) % (2 * np.pi) - np.pi)) < 24: continue
            d = v3(math.sin(a) * 1.15, -math.cos(a) * .80, 0); p = v3(0, .012, z) + d * r_; e = body(p[None])[0]; g = unit(grad(body, p[None], 4e-3))[0]; p = p + g * max(0, .022 + .008 * row - e); m = orient(feather(L, .030, mm, -.30), p, d * .75 + v3(0, 0, -.62), d * .5 + v3(0, 0, 1)); W = wat(p, 'body'); allw([m], W); ms.append(m)
    ms.append(collar(.050, .064, .020, .024, 34, 'Primary', 1.496).solidify(.005))
    # floating halo of long feathers
    c = v3(0, .215, 1.50); L = [tube(c + np.stack([np.cos(a := np.linspace(np.radians(-28), np.radians(208), 34)) * .135, 0 * a, np.sin(a) * .135], 1), .0075, 7, 'Trim'), tube(c + np.stack([np.cos(a) * .118, 0 * a + .004, np.sin(a) * .118], 1), .0042, 6, 'Glow')]
    for i in range(11): t = np.radians(-20 + i * 22); d = v3(math.cos(t), .20, math.sin(t)); Lf = (.30, .36)[i % 2] * (1 + .12 * math.sin(t)); L.append(orient(feather(Lf, .042, 'Primary', -.10, 'Secondary'), c + d * v3(1, 0, 1) * .165, d, (0, 1, 0)))
    ms += stick(L, chest=1); b = bow((0, .150, 1.075), .120, 'Secondary', tails=1.9, spread=.5)
    for m in b: ms.append(clothback(m, 1.06, 'spine') if getattr(m, 'tag', '') == 'tail' else rigid(m, spine=.6, hips=.4))
    return ms
@piece('skylander', 'hands')
def _():
    f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); L = [ringm(f, W_ - FD * .020, FD, .022, .008, 'Secondary', 26, r=.09), ringm(f, W_ - FD * .044, FD, .005, .013, 'Trim', 26, r=.09), ringm(f, W_ + FD * .004, FD, .005, .013, 'Trim', 26, r=.09)]
    for i in range(4): L.append(rigid(orient(feather(.105 - .014 * i, .018, 'Primary', .15, 'Secondary'), W_ - FD * (.030 + .012 * i) - HN * .030 + HF * (.012 - .010 * i), -FD * .8 - HN * .65, -HN), lower_arm_L=1))
    return [skin_hands()] + both(*L)
@piece('skylander', 'legs')
def _():
    fo = lambda P: .016 + .030 * np.exp(-((P[:, 2] - .26) / .09) ** 2) + .014 * sstep(.95, .6, P[:, 2]) + .006 * fold(P, (.1, .1, 1), 8, 1, .7, 4); t = trousers(fo, .165, 1.01, 'Primary', dec=.5); f = lambda P: leg(P); return [t] + belt(1.0, .012, .014, 'Secondary', buck=False) + both(ringm(f, (.107, .02, .160), (0, 0, 1), .016, .012, 'Secondary', 28, r=.13), ringm(f, (.107, .02, .180), (0, 0, 1), .0045, .019, 'Trim', 28, r=.13), ringm(lambda P: leg(P) - fo(P), (.103, 0, .60), (0, .1, 1), .007, .004, 'Secondary', 28, r=.16))
@piece('skylander', 'feet')
def _():
    L = longboot(.185, 'Secondary', 'Primary', .018, .004, 'Trim', 'Primary'); 
    for i in range(7): a = i / 7 * 2 * np.pi; p = v3(.107 + .058 * math.sin(a), .008 - .058 * math.cos(a), .190 + .008 * (i % 2)); L.append(M(*sph_m(p, (.026, .026, .022)), 'Primary'))
    for k in range(3): L.append(orient(feather(.115 - .022 * k, .019, 'Primary', .18, 'Secondary'), v3(.152, .030 - .010 * k, .125 + .018 * k), (.35, 1, .60 - .16 * k), (1, -.3, .1)))
    for m in L: m.w(); m.W[:, R.ID['upper_leg_L']] *= 0
    return both(*L)
@piece('skylander', 'head')
def _():
    f = lambda P: skullf(P, HP0) - .022; q = ring_pts(f, CH[2] + .178, 48, tilt=.012); ms = [ribbon(f, q, .0085, .005, 'Trim', 48, closed=True)]; c = march(f, (CH + v3(0, -.3, .190))[None], v3(0, 1, 0)[None])[0]; ms += [placed(x, c, v3(0, -1, .2)) for x in (disc(.018, .010, 'Trim', 16), disc(.011, .014, 'Glow', 12), plate(outline([(-.010, -.012), (.010, -.012), (0, -.052)], 18), .008, .002, 'Glow', n_in=1))]
    for s in (1, -1):
        for i, (L, e, y) in enumerate(((.165, 62, .010), (.140, 38, .022), (.110, 14, .030))): p = CH + v3(s * .092, .000 + y, .170 - .012 * i); d = v3(s * .42 * math.cos(math.radians(e)) + s * .10, math.cos(math.radians(e)) * .9, math.sin(math.radians(e))); ms.append(orient(feather(L, .026, 'Primary', .10, 'Secondary'), p, d, (s, -.35, 0)))
        ms.append(disc(.018, .010, 'Trim', 14).xf(basis(v3(s, -.2, .1))).move(CH + v3(s * .094, .000, .165)))
    return onhead(ms)
# ------------------------------------------------------------------ ECLIPSE
PAL['eclipse'] = dict(Primary=m_('#24212e'), Secondary=m_('#e8b84a'), Metal=m_('#f3eeff', .3, 1.), Trim=m_('#ffc84a', .3, 1.), Glow=m_('#ff9a1c', .3, emit='#8a3a00', estr=1.))
def blade(L, w, edge=True):
    o = [(-w * .55, 0), (w * .55, 0), (w, L * .22), (w * .72, L * .62), (0, L), (-w * .60, L * .60), (-w * .9, L * .22)]; m = [plate(outline(o, 24), .009, .003, 'Primary', n_in=1)]
    if edge: m.insert(0, plate(outline([(x * 1.16, (y - L * .5) * 1.035 + L * .5) for x, y in o], 24), .0055, .002, 'Trim', n_in=1)); m[1].move((0, 0, .001))
    for x in m: x.solid = True
    return m
def ymodel(ms, p, d, n): d = unit(d); n = A(n, float); n = unit(n - (n @ d) * d); B = np.stack([np.cross(d, n), d, n], 1); return [m.xf(B).move(p) for m in ms]
@piece('eclipse', 'body')
def _():
    c = sheet(body, lambda P: .013 + .004 * np.exp(-((P[:, 2] - 1.33) / .05) ** 2) * (P[:, 1] < 0), [lambda P: 1.500 - P[:, 2] + .4 * np.maximum(0, np.abs(P[:, 0]) - .08), lambda P: P[:, 2] - 1.0, lambda P: .10 - np.where(isarm(P), armt(P), -1)], dec=.65); ms = [c.solidify(.004), sleeve(lambda P, t: .010 + .006 * np.exp(-((t - .1) / .2) ** 2), -.05, 1.90, .004, 'Primary', dec=.5)]
    ms += [collar(.085, .066, .034, .024, 30, 'Primary', 1.492).solidify(.006)]; q = collar(.085, .066, .034, .024, 30, 'Primary', 1.492); ms += hems(q, .0060, 'Trim'); f = lambda P: body(P) - .014
    # gold lines of the corona over chest and ribs
    for sg in (1, -1):
        for a, b_, z in ((.150, .100, 1.455), (.148, .080, 1.385), (.140, .060, 1.300)): ms.append(ribbonw(f, [(sg * .034, -.16, 1.330 + (z - 1.385) * .3), (sg * b_, -.13, (z + 1.330) / 2 + .01), (sg * a, -.06, z)], lambda t: .009 * (1 - t) + .002, .004, 'Trim', 18))
        ms.append(ribbonw(f, [(sg * .012, -.15, 1.250), (sg * .040, -.14, 1.15), (sg * .085, -.12, 1.03)], lambda t: .010 - .006 * t, .004, 'Metal', 18))
    ms += on([disc(.046, .010, 'Trim', 28, rim=.12), disc(.034, .016, 'Primary', 24), moon(.040, .006, 'Glow').move((-.002, 0, .015))], f, (0, -.4, 1.322))
    # layered blades on the left shoulder, a white moon plate on the right
    for i, (L, up, k) in enumerate(((.200, .52, 0), (.190, .16, 1), (.175, -.22, 2))): ms += stick(ymodel(blade(L, .066 - .006 * i), S_ + v3(-.045 + .012 * i, .0, .062 - .022 * i), v3(1, .10, up), v3(-up * .8, 0, 1)), upper_arm_L=.5, shoulder_L=.5)
    ax = unit(v3(-.80, 0, .60)); ms += stick([m.xf(basis(ax, v3(0, -1, 0))).move(mx(S_) + v3(-.012, 0, .010)) for m in (lathe([(.092 * math.cos(t), .062 * math.sin(t)) for t in np.linspace(0, 1.5, 8)] + [(.0002, .062)], 24, 'Metal'), lathe([(.088, -.008), (.099, -.006), (.101, .003), (.094, .010)], 24, 'Trim'), disc(.026, .072, 'Trim', 18), disc(.017, .078, 'Glow', 14))], upper_arm_R=.55, shoulder_R=.45)
    for m in tails(1.03, .30, 30, 330, .018, .185, 'Primary', 'Trim', 8, .018, lambda a: -.09 * math.cos(math.radians(a)) + .045 * abs(math.sin(math.radians(a * 4))), 'Metal', seed=9, nu=88, nv=13, r=.007): ms.append(m)
    ms += [tw(x) for x in belt(1.020, .022, .026, 'Secondary', buck=False)]; ms += on([disc(.034, .012, 'Trim', 24), disc(.022, .017, 'Primary', 20)], lambda P: body(P) - .036, (0, -.4, 1.020))
    # the black sun
    c0 = v3(0, .235, 1.43); D_ = [disc(.170, .016, 'Primary', 44, rim=.06).xf(basis(BACK)).move(c0), disc(.170, .010, 'Primary', 44, rim=.06).xf(basis(FRONT)).move(c0)]; a = np.arange(60) / 60 * 2 * np.pi; D_ += [tube(c0 + np.stack([np.cos(a) * r, 0 * a + .006, np.sin(a) * r], 1), w, 7, mm, closed=True) for r, w, mm in ((.182, .0130, 'Glow'), (.212, .0050, 'Trim'))]
    for i in range(18): t = i / 18 * 2 * np.pi; d = v3(math.cos(t), 0, math.sin(t)); L = (.150, .070, .100)[i % 3]; D_.append(orient(plate(outline([(-.019, 0), (.019, 0), (.007, L * .5), (0, L), (-.007, L * .5)], 12), .008, .0025, 'Trim' if i % 3 else 'Glow', n_in=1), c0 + d * .222, d, BACK))
    for k in range(5): t = np.radians(70 - 35 * k); D_.append(placed(star(.020 if k % 2 == 0 else .013, .004, 'Metal'), c0 + v3(math.cos(t) * .105, .017, math.sin(t) * .105 - .02), BACK))
    for x in D_: x.solid = True
    ms += stick(D_, chest=1)
    # one wing on the left
    for i in range(8):
        t = i / 7; an = np.radians(-14 - 66 * t); L = .60 + .26 * math.sin(np.pi * (.25 + .6 * t)); p = v3(.085 - .02 * t, .150 + .010 * i, 1.450 - .050 * t); d = v3(math.cos(an), .16 + .10 * t, math.sin(an)); pc = ymodel(blade(L, .062), p, d, v3(.1, 1, .1))
        for m in pc: r = np.linalg.norm(m.V - p, axis=1) / L; k = sstep(.25, 1, r) * (.35 + .45 * t); W = np.zeros((len(m.V), len(R.NAMES))); W[:, R.ID['chest']] = 1 - k; W[:, R.ID['cloth_back_1']] = k; m.W = W; ms.append(m)
    return ms
@piece('eclipse', 'hands')
def _():
    g = hand_mesh(.0030, 'Primary', .5); f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); fr = np.stack([HD, HF, HN], 1); L = [g, ringm(f, W_ - FD * .030, FD, .030, .010, 'Metal', 26, r=.09), ringm(f, W_ - FD * .062, FD, .006, .016, 'Trim', 26, r=.09), ringm(f, W_ + FD * .002, FD, .006, .015, 'Trim', 26, r=.09)]
    for i in range(4): q, r = fpts(i); r += .003; d = unit(q[3] - q[2]); L.append(tube([W_ + fr @ (q[3] - d * .016), W_ + fr @ (q[3] + d * .006), W_ + fr @ (q[3] + d * .030 + v3(0, 0, .006))], [r * 1.12, r * 1.0, .0006], 8, 'Trim', n=6))
    L += [disc(.018, .007, 'Trim', 18).xf(basis(-HN)).move(W_ + HD * .042 - HN * .017), disc(.010, .011, 'Glow', 12).xf(basis(-HN)).move(W_ + HD * .042 - HN * .017)]
    L += stick(ymodel(blade(.135, .034), W_ - FD * .030 - HN * .034, -FD * 1. - HN * .35, -HN), lower_arm_L=1); return both(*L)
@piece('eclipse', 'legs')
def _():
    fo = lambda P: .010 + .003 * fold(P, (.1, .1, 1), 9, 1, .7, 4); t = trousers(fo, .12, 1.01, 'Primary', dec=.5); g = lambda P: leg(P) - fo(P); L = []
    for z0, z1, w, m in ((.80, .58, .050, 'Metal'), (.44, .16, .042, 'Metal')): L.append(ribbonw(g, [(.106, -.3, z0), (.106, -.3, (z0 + z1) / 2), (.107, -.3, z1)], lambda t, w=w: w * (1 - .45 * t ** 2) * min(1, .3 + t * 6), .010, m, 16, .008)); L.append(ribbonw(g, [(.106, -.3, z0 + .006), (.106, -.3, (z0 + z1) / 2), (.107, -.3, z1 - .008)], lambda t, w=w: 1.18 * w * (1 - .45 * t ** 2) * min(1, .3 + t * 6), .005, 'Trim', 16))
    p, n = at(g, (.105, -.4, .50), (0, 1, 0)); L += [rigid(placed(x, p + n * .006, v3(0, -1, .1)), upper_leg_L=.5, lower_leg_L=.5) for x in (disc(.040, .018, 'Trim', 22), disc(.026, .026, 'Primary', 18))]; return [t] + both(*L)
@piece('eclipse', 'feet')
def _():
    f = lambda P: smin(shoe(sym(P)), chain(sym(P), [(.112, -.16, .030), (.113, -.225, .026), (.113, -.275, .022)], [.036, .022, .004], .01), .025); b = sheet(f, .003, [lambda P: .285 + .05 * np.cos(np.arctan2(P[:, 0] - .107, -P[:, 1])) - P[:, 2], lambda P: P[:, 0] - .001], (axis(.02, .20, .0100), axis(-.31, .12, .0105), axis(.0, .37, .0125)), 'Primary', .5); L = hems(b, .0070, 'Trim', lambda P: P[:, 2] > .1) + [b.solidify(.005), sole(.016, .004, 'Primary')]
    for i in range(3): y = -.175 + .048 * i; z = (.062, .078, .100)[i]; L.append(ribbonw(f, [(.062, y + .012, .034), (.080, y - .002, z), (.110, y - .008, z + .020), (.140, y - .002, z), (.160, y + .012, .034)], .018, .005, 'Metal' if i % 2 == 0 else 'Trim', 18))
    for m in L: m.V[:, 2] = np.maximum(m.V[:, 2], -.002)
    return both(*L)
@piece('eclipse', 'head')
def _():
    f = lambda P: skullf(P, HP0) - .024; q = ring_pts(f, CH[2] + .185, 48, tilt=.010); ms = [ribbon(f, q, .0090, .005, 'Trim', 48, closed=True), ribbon(f, q - v3(0, 0, .013), .0035, .004, 'Primary', 48, closed=True)]; c = CH + v3(0, .125, .195); a = np.linspace(np.radians(-10), np.radians(190), 36); ms += [tube(c + np.stack([np.cos(a) * r, 0 * a, np.sin(a) * r], 1), w, 7, m) for r, w, m in ((.140, .0085, 'Trim'), (.124, .0045, 'Glow'))]
    for i in range(9): t = np.radians(4 + i * 21.5); d = v3(math.cos(t), .04, math.sin(t)); L = .155 if i % 2 == 0 else .085; ms.append(orient(plate(outline([(-.015, 0), (.015, 0), (.006, L * .5), (0, L), (-.006, L * .5)], 22), .008, .0025, 'Trim' if i % 2 == 0 else 'Metal', n_in=1), c + d * .142, d, FRONT))
    p = march(f, (CH + v3(0, -.3, .200))[None], v3(0, 1, 0)[None])[0]; ms += [placed(x, p, v3(0, -1, .2)) for x in (disc(.021, .008, 'Trim', 20), disc(.014, .013, 'Primary', 16))]; return onhead(ms)
