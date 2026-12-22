"""cosmetic outfits: royal, yukata, techwear, cafe"""
from .newlib import *
PAL['royal'] = dict(Primary=m_('#7a1f3d'), Secondary=m_('#f5efe0'), Metal=m_('#e8ecf6', .3, 1.), Trim=m_('#ffc84a', .3, 1.), Glow=m_('#ff5a7a', .3, emit='#80203a', estr=1.))
@piece('royal', 'body')
def _():
    f = lambda P: body(P) - .016; c = sheet(body, lambda P: .015 + .002 * fold(P, (.3, .1, 1), 8, 1, .5, 3), [lambda P: 1.500 - P[:, 2] + .4 * np.maximum(0, np.abs(P[:, 0]) - .08), lambda P: P[:, 2] - 1.03, lambda P: .12 - np.where(isarm(P), armt(P), -1)], dec=.6); ms = [c.solidify(.005), sleeve(lambda P, t: .012 + .012 * np.exp(-((t - .12) / .2) ** 2) + .012 * sstep(1.3, 1.8, t), -.05, 1.86, .004, 'Primary', dec=.5, r=.12)]
    q = collar(.058, .066, .014, .024, 14, 'Primary', 1.492); ms += hems(q, .0050, 'Trim') + [q.solidify(.005)]; ms.append(ribbonw(f, [(0, -.15, 1.47), (0, -.16, 1.32), (0, -.15, 1.17), (0, -.14, 1.05)], lambda t: .070 - .030 * t, .005, 'Secondary', 22))      # cream plastron
    for sg in (1, -1):
        ms.append(ribbonw(f, [(sg * .070, -.12, 1.478), (sg * .066, -.15, 1.32), (sg * .054, -.15, 1.17), (sg * .040, -.13, 1.045)], .0045, .009, 'Trim', 24))
        for i in range(5): ms += on(lathe([(.0095, -.002), (.0105, .003), (.007, .007), (.0002, .008)], 12, 'Trim'), f, (sg * (.052 - .005 * i), -.4, 1.430 - .078 * i), lift=.007)
        for i in range(4): ms.append(tw(tube(snap(f, resample([(sg * (.044 - .005 * i), -.15, 1.430 - .078 * i), (0, -.17, 1.418 - .078 * i)], 8)) + v3(0, -.008, 0), .0030, 5, 'Trim')))
    # epaulettes with fringe
    for sg in (1, -1):
        ax = unit(v3(sg * .55, 0, .84)); p = S_ * v3(sg, 1, 1) + v3(sg * .000, 0, .040); L = [placed(plate(outline([(math.cos(t) * .052, math.sin(t) * .060) for t in np.linspace(0, 6.283, 20)[:-1]], 26), .014, .005, 'Trim'), p, ax, (0, 1, 0)), placed(disc(.022, .020, 'Primary', 16), p, ax, (0, 1, 0))]
        for i in range(13): t = np.radians(-95 + i * 190 / 12); d = v3(sg * math.cos(t) * .84, math.sin(t), -math.cos(t) * .50); q0 = p + d * .054 + ax * .004; L.append(tube([q0, q0 + d * .012 - v3(0, 0, .018), q0 + d * .012 - v3(0, 0, .058)], [.0060, .0062, .0045], 6, 'Trim', n=6))
        ms += stick(L, **({'upper_arm_L': .45, 'shoulder_L': .55} if sg > 0 else {'upper_arm_R': .45, 'shoulder_R': .55}))
    ms += cuffs(1.70, .030, .030, 'Secondary') + cuffs(1.565, .005, .034, 'Trim') + tails(1.045, .52, 44, 316, .020, .14, 'Primary', 'Trim', 6, .016, lambda a: -.13 * math.cos(math.radians(a)), 'Secondary', seed=3, nu=70)
    ms.append(ribbonw(lambda P: body(P) - .024, [(.092, -.02, 1.500), (.055, -.14, 1.38), (-.02, -.16, 1.22), (-.110, -.09, 1.06), (-.13, .0, 1.03)], .024, .005, 'Secondary', 34)); ms[-1].C *= A([.62, .78, 1.0]); ms += [tw(x) for x in belt(1.040, .016, .028, 'Secondary', bm='Trim')]
    ms += on([star(.030, .008, 'Trim', 8), disc(.013, .013, 'Glow', 12)], f, (.075, -.4, 1.335), lift=.004)
    k = cape(1.500, .46, .110, .25, 'Primary', 21, 19, .018, 8., x0=.06, clear=.034); ms += hems(k, .0070, 'Trim'); q = k.copy().flip(); q.V = q.V - k.normals()[0] * .004; q.setmat('Secondary'); ms += [k, q]
    a = np.linspace(-2.9, .3, 22); C = np.stack([np.cos(a) * .150, .014 + np.sin(a) * .118, 1.488 - .018 * np.cos(a * 2)], 1); d = body(C); C += unit(grad(body, C, 4e-3)) * np.maximum(.030 - d, 0)[:, None]; ms.append(tw(tube(C, .024, 8, 'Secondary', flat=.8))); return ms
@piece('royal', 'hands')
def _():
    f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); return both(hand_mesh(.0022, 'Secondary', .5), ringm(f, W_ - FD * .012, FD, .006, .006, 'Trim', 26, r=.08))
@piece('royal', 'legs')
def _():
    fo = lambda P: .009; t = trousers(fo, .30, 1.01, 'Secondary', dec=.5); g = lambda P: body_foot(P) - .009; return [t] + belt(1.0, .012, .012, 'Primary', bm='Trim') + both(ribbon(g, [(.24, .0, .97), (.24, .0, .72), (.22, -.002, .50), (.21, .005, .36)], .010, .002, 'Primary', 22, k=3))
@piece('royal', 'feet')
def _(): return both(*longboot(.445, 'Primary', 'Primary', .022, .005, 'Trim'))
@piece('royal', 'head')
def _():
    n = unit(v3(.22, .10, 1)); B = basis(n, v3(0, -1, 0)); c = CH + v3(.026, .010, .262); k = 40; a = np.arange(k) / k * 2 * np.pi; h = np.array([.026 + .034 * abs(math.cos(t * 2.5)) ** 3 for t in a]); rows = [np.stack([np.cos(a) * (.058 + .010 * u), np.sin(a) * (.058 + .010 * u), h * u - .012], 1) for u in np.linspace(0, 1, 5)]; m = grid(np.array(rows), closed_v=True, mat='Trim'); m = face(m, lambda P: P * v3(1, 1, 0)).solidify(.005); ms = [m, lathe([(.057, -.016), (.063, -.013), (.063, -.004), (.057, -.001)], 32, 'Metal')]
    ms += [M(*sph_m(v3(math.cos(t) * .071, math.sin(t) * .071, .054), .0085), 'Glow') for t in np.arange(5) * 2 * np.pi / 5]; ms.append(lathe([(.054, -.008), (.050, .016), (.030, .030), (.0002, .034)], 20, 'Primary')); return onhead([x.xf(B).move(c) for x in ms])
# ------------------------------------------------------------------ YUKATA
PAL['yukata'] = dict(Primary=m_('#3a4fb8'), Secondary=m_('#ff7a9c'), Metal=m_('#f8f4ff', .6), Trim=m_('#ffe28a', .5), Glow=m_('#ffd24a', .3, emit='#7a4a00', estr=1.))
def burst(r, m1='Trim', m2='Secondary'):
    L = []
    for i in range(8): t = i / 8 * 2 * np.pi; d = v3(math.cos(t), math.sin(t), 0); L += [plate(outline([tuple((d * r * a + np.cross(d, UP) * w)[:2]) for a, w in ((.30, .03 * r), (.95, .11 * r), (1.05, 0), (.95, -.11 * r), (.30, -.03 * r))], 14), .0022, .0006, m1 if i % 2 else m2, n_in=1)]
    L.append(disc(r * .16, .0028, m1, 10))
    for x in L: x.solid = True
    return L
@piece('yukata', 'body')
def _():
    c = sheet(body, lambda P: .013 + .004 * fold(P, (.5, .1, 1), 8, 1, .5, 8), [neckline(.10, .040, .0, 1.488, 1.5), lambda P: P[:, 2] - 1.0, lambda P: .55 - np.where(isarm(P), armt(P), -1)], dec=.6); ms = [c.solidify(.004), skin_torso(lambda c: c[:, 2] > 1.34), skin_arms(1.0)]; f = lambda P: body(P) - .014
    for sg, o in ((1, .010), (-1, .005)): ms.append(ribbonw(f, [(sg * .055, .06, 1.505), (sg * .066, -.03, 1.485), (sg * .046, -.12, 1.40), (-sg * .010, -.16, 1.27), (-sg * .060, -.13, 1.13)], .017, o, 'Metal' if sg > 0 else 'Secondary', 34))
    b = bell(.36, 1.72, .064, .098, .30, 4, .005, nu=38, nv=14, p=1.3, solid=False, back=.10); ms += both(*hems(b, .0060, 'Secondary', lambda P: armt(P) > 1.2), b.solidify(.004))
    sk = tails(1.04, .115, -8, 368, .016, .060, 'Primary', 'Secondary', 5, .008, None, seed=4, nu=84, nv=14, p=.8); ms += sk; S0 = skirt(1.04, .115, .016, .060, 5, .008, -8, 368, nu=84, nv=14, solid=False, seed=4, p=.8); V = S0.V.reshape(14, 84, 3); N = S0.normals()[0].reshape(14, 84, 3)
    for i, j, r in ((9, 10, .070), (6, 22, .050), (10, 34, .080), (5, 44, .055), (9, 54, .065), (11, 68, .060), (4, 72, .045), (12, 20, .040)):
        P0 = V[i, j]; s_ = 1 if (N[i, j] * (P0 * v3(1, 1, 0))).sum() > 0 else -1; w = R.weights(P0[None], 'skirt')[0]; ms += allw([placed(x, P0 + s_ * N[i, j] * .0055, s_ * N[i, j]) for x in burst(r)], w)
    for i in range(3): ms.append(tw(ringm(lambda P: body(P) - .014, (0, .004, 1.050 + .036 * i), (0, 0, 1), .020, .012, 'Secondary', 48, r=.4)))
    ms += [tw(ringm(lambda P: body(P) - .022, (0, .004, 1.086), (0, 0, 1), .0060, .012, 'Trim', 48, r=.4))] + [tw(x) for x in bow((0, .160, 1.100), .150, 'Secondary', tails=.62, spread=.30)]
    # paper fan tucked into the sash
    p = v3(.105, -.135, 1.125); fan = [placed(plate([(0, -.02)] + [(math.sin(t) * .100, math.cos(t) * .100) for t in np.linspace(-.75, .75, 12)], .004, .001, 'Metal', n_in=1), p, v3(.35, -1, .1), v3(.35, .1, 1)), placed(disc(.026, .0055, 'Secondary', 16), p + v3(.018, -.004, .062), v3(.35, -1, .1))]; ms += [tw(x) for x in fan]; return ms
@piece('yukata', 'hands')
def _():
    f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); q = tube(W_ - FD * .010 + (lambda a, B: np.cos(a)[:, None] * B[:, 0] * .034 + np.sin(a)[:, None] * B[:, 1] * .030)(np.arange(24) / 24 * 2 * np.pi, basis(FD)), .0055, 7, 'Secondary', closed=True); return [skin_hands(), q]
@piece('yukata', 'legs')
def _(): t = trousers(.008, .56, 1.0, 'Metal', dec=.5); return [t, skin_legs(-.1, .62)]
@piece('yukata', 'feet')
def _():
    f = lambda P: foot(sym(P)); s = sole(.020, .010, 'Trim', z=-.022 + .022); L = [ribbon(f, [(.090, -.150, .045), (.106, -.118, .062), (.140, -.060, .060), (.148, -.02, .040)], .0075, .006, 'Secondary', 16), ribbon(f, [(.100, -.155, .045), (.106, -.118, .062), (.078, -.060, .066), (.070, -.02, .040)], .0075, .006, 'Secondary', 16), s]
    for m in L: m.V[:, 2] = np.maximum(m.V[:, 2], -.002)
    return [skin_feet()] + both(*L)
# ------------------------------------------------------------------ TECHWEAR
PAL['techwear'] = dict(Primary=m_('#2c2f3a'), Secondary=m_('#7af0c8'), Metal=m_('#aab4c8', .3, 1.), Trim=m_('#59617a', .6), Glow=m_('#5affc8', .3, emit='#1a8060', estr=1.))
def pouch(w, h, t=.026): return [plate(rrect(w, h, .3), t, .006, 'Primary'), plate(rrect(w * 1.05, h * .34, .4), t + .006, .004, 'Trim').move((0, h * .66, 0)), plate(rrect(w * .22, h * .20, .4), t + .012, .002, 'Glow', n_in=1).move((0, h * .36, 0))]
@piece('techwear', 'body')
def _():
    ms = shirt(.007, 'Trim', (.02, .03, 0, 1.495, 1.6), 0); ms += coat(.022, 'Primary', .010, .055, 1.80, 'Glow', 1.05, .0045, .012, 1.500); f = lambda P: body(P) - .027
    a = np.radians(np.linspace(24, 336, 30)); D = np.stack([np.sin(a) * 1.1, -np.cos(a), 0 * a], 1); rows = [D * (.078 + .030 * math.sin(u * 2.6)) + v3(0, .024, 1.480 + .100 * u) - np.outer(np.cos(a).clip(0), v3(0, 0, .020)) for u in np.linspace(0, 1, 7)]; h = tw(face(grid(np.array(rows), mat='Primary'), lambda P: P - v3(0, .024, 1.5))); ms += hems(h, .0060, 'Glow') + [h.solidify(.007)]       # tall funnel collar
    a = np.radians(np.linspace(95, 265, 22)); rows = []
    for u in np.linspace(0, 1, 9): b_ = np.clip(-np.cos(a), 0, 1); r = .108 + .080 * np.sin(u * 2.5) * (.3 + .7 * b_); rows.append(np.stack([np.sin(a) * r * 1.05, -np.cos(a) * r + .024, 1.530 - .02 * u + .040 * np.sin(u * 3.1) - .130 * u * u * b_], 1))
    h = tw(face(grid(np.array(rows), mat='Primary'), lambda P: P - v3(0, .06, 1.45))); ms.append(h.solidify(.008))
    for sg in (1, -1):
        ms.append(ribbonw(f, [(sg * .092, .10, 1.42), (sg * .098, .02, 1.515), (sg * .096, -.07, 1.45), (sg * .085, -.14, 1.32), (sg * .080, -.13, 1.16)], .015, .005, 'Trim', 30)); ms += on(pouch(.034, .044), f, (sg * .080, -.4, 1.265), lift=.006); ms += on(plate(rrect(.013, .010, .4), .008, .002, 'Metal', n_in=1), f, (sg * .088, -.4, 1.385), lift=.010)
    ms.append(ribbonw(f, [(-.13, -.10, 1.17), (0, -.17, 1.17), (.13, -.10, 1.17)], .012, .005, 'Trim', 24)); ms += on([plate(rrect(.024, .016, .3), .010, .003, 'Metal')], f, (0, -.4, 1.17), lift=.007)
    g = lambda P: arm(sym(P)) - .018; ms += both(ribbon(g, [S_ + ADIR * .05 + v3(.1, -.0, .1), S_ + ADIR * .15 + v3(.1, 0, .1), S_ + ADIR * .24 + v3(.1, 0, .1)], .006, .003, 'Glow', 14, k=3)); ms += cuffs(1.72, .020, .032, 'Trim') + cuffs(1.62, .0045, .034, 'Glow')
    ms += tails(1.065, .62, 118, 242, .026, .10, 'Primary', 'Glow', 3, .008, lambda a: .10 * abs((a - 180) / 62) ** 2, seed=3, nu=40, r=.0045) + [tw(x) for x in belt(1.055, .020, .032, 'Trim', bm='Metal')]
    for y, x in ((.22, .03), (.22, -.05)): 
        z1 = .56 if x > 0 else .66; m = grid(np.stack([np.stack([np.full(9, x + w), .150 + .02 * np.linspace(0, 1, 9), np.linspace(1.05, z1, 9)], 1) for w in (-.011, 0, .011)], 1), mat='Secondary'); ms.append(clothback(face(m, BACK).solidify(.003), 1.05))
    return ms
@piece('techwear', 'hands')
def _():
    g = hand_mesh(.0024, 'Primary', .5); H = R.hand_local(g.centers(), 1); g.keep((H[:, 0] < .102) & ~((H[:, 1] > .050) & (H[:, 0] > .068))); f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); return [skin_hands()] + both(g, ringm(f, W_ - FD * .012, FD, .013, .007, 'Trim', 26, r=.08), placed(plate(rrect(.017, .012, .3), .007, .002, 'Glow', n_in=1), W_ + HD * .045 - HN * .015, -HN, HD))
@piece('techwear', 'legs')
def _():
    fo = lambda P: .018 + .018 * np.exp(-((P[:, 2] - .30) / .10) ** 2) + .012 * sstep(.95, .6, P[:, 2]) + .006 * fold(P, (.1, .1, 1), 9, 1, .7, 4); t = trousers(fo, .17, 1.01, 'Primary', dec=.5); g = lambda P: body_foot(P) - fo(P); gl = lambda P: leg(P) - fo(P); L = []
    p, n = at(g, (.4, .01, .70), (-1, 0, 0)); L += [rigid(placed(x, p - n * .004, n), upper_leg_L=1) for x in pouch(.044, .062, .024)]; L += [ringm(gl, (.105, 0, z), (0, .12, 1), .010, .005, 'Trim', 28, r=.16, prof='flat') for z in (.58, .36)] + [ringm(lambda P: leg(P), (.107, .02, .165), (0, 0, 1), .016, .012, 'Trim', 28, r=.13)]
    L.append(ribbon(g, [(.24, .03, .52), (.22, .03, .40), (.21, .03, .26)], .005, .003, 'Glow', 14, k=3)); return [t] + belt(1.0, .012, .016, 'Trim', bm='Metal') + both(*L)
@piece('techwear', 'feet')
def _():
    f = lambda P: shoe(sym(P)) - .010; L = longboot(.225, 'Primary', 'Trim', .030, .010, 'Trim', 'Trim') + [sole(.007, .012, 'Glow', z=.026)] + [ringm(f, (.107, y, z), (0, b, 1), .010, .006, 'Trim', 28, r=.15, prof='flat') for y, z, b in ((-.02, .110, .6), (0, .165, .15))]; return both(*L)
# ------------------------------------------------------------------ CAFE
PAL['cafe'] = dict(Primary=m_('#6f4a36'), Secondary=m_('#fff4e2'), Metal=m_('#e8c06a', .3, 1.), Trim=m_('#3fa78f', .7), Glow=m_('#ffb0b8', .5))
@piece('cafe', 'body')
def _():
    ms = shirt(.008, 'Secondary', (.028, .030, 0, 1.494, 1.6), 1.08, .012) + [skin_arms(.95)] + cuffs(1.06, .020, .020, 'Secondary') + [collar(.026, .054, 0, .024, 12, 'Secondary', 1.492, .016, pts=.028).solidify(.003)]; f = lambda P: body(P) - .012
    v = sheet(body, .015, [lambda P: np.minimum(arm_hole(P, .128, .100), 1), neckline(.165, .040, .02, 1.475, 1.9), lambda P: P[:, 2] - 1.02], dec=.6); smoothw(v); ms += hems(v, .0045, 'Metal', lambda P: P[:, 2] > 1.2) + [v.solidify(.005)]
    for i in range(3): ms += on(lathe([(.0085, -.002), (.0095, .003), (.006, .006), (.0002, .007)], 12, 'Metal'), lambda P: body(P) - .019, (0, -.4, 1.255 - .070 * i))
    ms += [tw(x) for x in bow(at(f, (0, -.4, 1.462), (0, 1, 0))[0] + v3(0, -.012, 0), .046, 'Trim', n=v3(0, -1, 0), tails=0)]; ap = tails(1.035, .44, -66, 66, .022, .055, 'Trim', 'Secondary', 4, .008, lambda a: .05 * (abs(a) / 66) ** 3, seed=4, nu=34, r=.005); ms += ap; po = skirt(.90, .76, .052, .016, 0, 0, -24, 24, nu=12, nv=5, mat='Trim', solid=False, wave=lambda a, u: 0 * a); po.C *= .82; ms += hems(po, .0040, 'Secondary', smooth=1) + [po.solidify(.004)]
    ms.append(tw(ringm(lambda P: body(P) - .016, (0, .004, 1.030), (0, 0, 1), .014, .014, 'Trim', 48, r=.4))); ms += [clothback(m, 1.03) if getattr(m, 'tag', '') == 'tail' else tw(m) for m in bow((0, .140, 1.035), .090, 'Trim', tails=1.1, spread=.4)]
    p = v3(-.085, -.105, .985); ms += [rigid(m, hips=.6, upper_leg_R=.4) for m in (tube([p, p + v3(-.004, -.020, -.06), p + v3(-.006, -.016, -.13)], [.026, .030, .022], 8, 'Secondary', n=8, flat=.35),)]; return ms
@piece('cafe', 'hands')
def _(): return [skin_hands()]
@piece('cafe', 'legs')
def _(): t = trousers(lambda P: .010 + .008 * sstep(.55, .2, P[:, 2]), .110, 1.01, 'Primary', dec=.5); t.C *= A([.72, .74, .86]); return [t] + belt(1.0, .010, .012, 'Primary', buck=False)
@piece('cafe', 'feet')
def _():
    f = lambda P: shoe(sym(P)) - .002; L = longboot(.120, 'Primary', 'Secondary', .016, .002, 'Primary'); return both(*L, ringm(f, (.110, -.055, .055), (0, 1, .7), .012, .004, 'Trim', 28, r=.14, prof='flat'), skin_leg())
def skin_leg(): p = parts()['Legs'].copy(); c = p.centers(); return p.keep((c[:, 2] < .15) & (c[:, 0] > 0))
