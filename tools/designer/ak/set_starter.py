"""intern (Magical Intern) and grill (Grillmaster)"""
from .newlib import *
PAL['intern'] = dict(Primary=m_('#ff9ec4', .8), Secondary=m_('#ffffff', .8), Metal=m_('#ffd76a', .3, 1.), Trim=m_('#ffcf4a', .3, 1.), Glow=m_('#fff2a8', .3, emit='#ffe070', estr=2.))
INK = A([.36, .34, .52])       # office slate, as tint on white
def star5(r, t=.006, mat='Trim'): a = np.arange(10) / 10 * 2 * np.pi + np.pi / 2; q = np.where(np.arange(10) % 2, r * .50, r); return plate(np.stack([np.cos(a) * q, np.sin(a) * q], 1), t, min(.0018, t * .3), mat, dome=t * .7, n_in=1)
@piece('intern', 'body')
def _():
    sh = shell(.006, [lambda P: arm_hole(P, .150, .085), neckline(.030, .030, .0, 1.492, 1.6), lambda P: P[:, 2] - .985], mat='Secondary', dec=.45); ms = [sh, sleeve(lambda P, t: .006 + .004 * np.sin(np.clip(t / 1.9, 0, 1) * np.pi), -.1, 1.90, .003, 'Secondary', dec=.5), skin_torso(lambda c: c[:, 2] > 1.42)]
    f = lambda P: body(P) - .008; ms.append(collar(.026, .054, 0, .024, 12, 'Secondary', 1.492, .016, pts=.030).solidify(.003))
    # tie, a little too long
    ms.append(ribbonw(f, [(0, -.12, 1.452), (0, -.16, 1.36), (.002, -.15, 1.24), (.006, -.14, 1.115)], lambda t: .0095 + .017 * t if t < .90 else .0253 * max(0, (1 - t) / .10), .006, 'Primary', 26)); ms[-1].C *= A([.62, .42, .62]); kn = plate(outline([(-.017, .012), (.017, .012), (.010, -.018), (-.010, -.018)], 16), .012, .003, 'Primary', dome=.004); kn.C *= A([.62, .42, .62]); ms += on(kn, f, (0, -.4, 1.462)); ms += on([star5(.010, .004)], f, (.001, -.4, 1.30), lift=.010)
    # coat: fitted, open front, elbow sleeves with wide cuffs, flared tails
    op = lambda P: np.where(P[:, 1] < 0, np.abs(P[:, 0]) - (.034 + .034 * sstep(1.10, 1.20, P[:, 2]) + .10 * sstep(1.30, 1.50, P[:, 2])), .05); co = lambda P: .017 + .003 * fold(P, (.3, .1, 1), 9, 1, .5, 3)
    j = sheet(body, co, [op, lambda P: 1.505 - P[:, 2] + .4 * np.maximum(0, np.abs(P[:, 0]) - .08), lambda P: P[:, 2] - 1.045, lambda P: .16 - np.where(isarm(P), armt(P), -1)], dec=.6); ms += hems(j, .0050, 'Trim', lambda P: (P[:, 1] < -.01) & (np.abs(P[:, 0]) < .15)) + [j.solidify(.005)]
    s = sleeve(lambda P, t: .012 + .040 * np.exp(-((t - .22) / .24) ** 2) + .012 * sstep(.6, 1., t), .02, .98, .004, 'Primary', r=.15, inner=False); ms.append(s); g = lambda P: arm(sym(P))
    ms += both(ringm(lambda P: g(P) - .018, S_ + ADIR * .262, ADIR, .020, .012, 'Secondary', 30, r=.15, prof='flat'), ringm(lambda P: g(P) - .018, S_ + ADIR * .240, ADIR, .0045, .016, 'Trim', 30, r=.15))
    p, n = at(lambda P: g(P) - .030, S_ + ADIR * .264 + v3(.3, -.10, .3), v3(-.7, .3, -.7)); ms += both(placed(star5(.020, .006), p + n * .003, n))
    # lapels
    for sg in (1, -1): ms.append(ribbonw(lambda P: body(P) - .022, [(sg * .072, .010, 1.512), (sg * .078, -.06, 1.47), (sg * .070, -.13, 1.36), (sg * .044, -.15, 1.24)], lambda t: .010 + .022 * np.sin(np.pi * min(t * 1.15 + .10, 1)) ** .8, .004, 'Secondary', 18))
    sk = skirt(1.055, .66, .020, .135, 7, .020, 24, 336, nu=72, nv=11, hem=lambda a: -.10 * math.cos(math.radians(a)) - .012 * math.cos(math.radians(a * 7)), mat='Primary', solid=False, seed=2, p=1.0); ms += hems(sk, .0060, 'Trim') + [sk.solidify(.005)]; V = sk.V.reshape(11, 72, 3); N = sk.normals()[0].reshape(11, 72, 3)
    for i in range(6, 72, 10): m = placed(star5(.021 if (i // 10) % 2 else .015, .005), V[8, i] + N[8, i] * .004, N[8, i] * v3(1, 1, .3)); m.mode = 'skirt'; m.w(); m.stiffen(); ms.append(m)
    li = skirt(1.045, .70, .010, .115, 7, .018, 26, 334, nu=48, nv=7, hem=lambda a: -.10 * math.cos(math.radians(a)), mat='Secondary', seed=2, p=1.0); ms.append(li); ms += [tw(x) for x in belt(1.050, .016, .027, 'Secondary', bm='Trim')]
    # giant ribbon at the back
    b = bow((0, .150, 1.085), .185, 'Primary', tails=.95, spread=.42)
    for m in b: ms.append(clothback(m, 1.07, 'spine') if getattr(m, 'tag', '') == 'tail' else rigid(m, spine=.6, hips=.4))
    for g_ in (1, -1): ms.append(clothback(placed(star5(.020, .006), v3(g_ * .012 + g_ * .062, .185, .70), BACK), 1.07))
    # lanyard badge flying behind the left shoulder
    bd = [tube([v3(-.050, -.06, 1.500), v3(-.062, .02, 1.530), v3(.0, .072, 1.520), v3(.055, .10, 1.46), v3(.085, .155, 1.395)], .0042, 5, 'Primary', n=16), tube([v3(.052, -.06, 1.500), v3(.066, .02, 1.530), v3(.075, .085, 1.475), v3(.085, .155, 1.395)], .0042, 5, 'Primary', n=14)]; q = v3(.088, .165, 1.385); nb = unit(v3(.25, .8, .55)); card = [plate(outline([(-.028, -.080), (.028, -.080), (.028, 0), (-.028, 0)], 20), .005, .0015, 'Secondary'), plate(outline([(-.028, -.024), (.028, -.024), (.028, 0), (-.028, 0)], 16), .0065, .0012, 'Primary'), star5(.011, .003).move((0, -.050, .005)), disc(.007, .008, 'Metal', 10)]
    for m in bd + [placed(x, q, nb, v3(.2, -.55, .8)) for x in card]: ms.append(rigid(m, chest=1))
    return ms
@piece('intern', 'hands')
def _():
    f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); g = hand_mesh(.0022, 'Secondary', .5); L = [g, sheet(f, lambda P: .004 + .010 * sstep(1.72, 1.45, armt(P)), [lambda P: armt(P) - 1.45, lambda P: 2.03 - armt(P), lambda P: P[:, 0]], (axis(.30, .60, .0110), axis(-.12, .10, .0110), axis(.92, 1.20, .0110)), 'Secondary', .7).solidify(.003), ringm(f, W_ - FD * .100, FD, .005, .013, 'Trim', 26, r=.09), ringm(f, W_ - FD * .012, FD, .007, .0045, 'Primary', 26, r=.08), star5(.017, .006).xf(basis(-HN)).move(W_ + HD * .042 - HN * .016)]
    r = [m.mirror() for m in L if m.w() is not None]; w = ringm(f, W_ - FD * .018, FD, .0085, .005, 'Primary', 24, r=.08, prof='flat'); d = disc(.015, .007, 'Trim', 16).xf(basis(-HN)).move(W_ - FD * .018 - HN * .026); return [skin_hands()] + r + [w, d]          # one glove (right), one sports watch (left)
@piece('intern', 'legs')
def _():
    fo = lambda P: .011 + .012 * sstep(.55, .2, P[:, 2]) + .007 * np.exp(-((np.abs(np.abs(P[:, 0]) - .107)) / .007) ** 2) * (P[:, 1] < 0) * sstep(.92, .8, P[:, 2]); t = trousers(fo, .105, 1.01, 'Secondary', dec=.5); t.C *= INK; ms = [t] + belt(1.0, .012, .013, 'Primary', bm='Trim'); g = lambda P: body_foot(P) - fo(P)
    ms += both(ribbon(g, [(.24, .0, .97), (.24, .0, .72), (.22, -.002, .50), (.20, .014, .32), (.19, .016, .13)], .0065, .0022, 'Primary', 24, k=3)); return ms
@piece('intern', 'feet')
def _():
    f = lambda P: shoe(sym(P)) - .004; b = sheet(f, .002, [lambda P: .245 - P[:, 2], lambda P: P[:, 0] - .001], (axis(.02, .20, .0100), axis(-.25, .13, .0105), axis(.0, .28, .0115)), 'Primary', .5); c = b.centers(); b.setmat('Secondary', (c[:, 1] < -.150) | ((c[:, 1] > .045) & (c[:, 2] < .10)))
    return both(*(hems(b, .0070, 'Secondary', lambda P: P[:, 2] > .1) + [b.solidify(.005), sole(.020, .009, 'Secondary'), ringm(f, (.107, -.01, .175), (0, .12, 1), .007, .006, 'Trim', 26, r=.14), placed(star5(.020, .007), at(f, (.107, -.4, .150), (0, 1, 0))[0], v3(0, -1, .45))]))
@piece('intern', 'head')
def _():
    ms = []; a = np.linspace(-1.50, 1.50, 24); C = CH + np.stack([.101 * np.sin(a), 0 * a + .020, .088 + .200 * np.cos(a)], 1); ms += [tube(C, .0085, 7, 'Secondary', flat=.55, up=v3(0, 1, 0))]
    for s in (1, -1): B = basis(v3(s, 0, .04)); p = CH + v3(s * .093, .018, .095); ms += [x.xf(B).move(p) for x in (lathe([(.024, -.006), (.031, -.002), (.032, .012), (.024, .020), (.0002, .021)], 18, 'Secondary'), star5(.022, .006).move((0, 0, .019)))]
    ms += [tube([CH + v3(.100, .010, .085), CH + v3(.104, -.040, .045), CH + v3(.070, -.095, .030)], .0032, 6, 'Secondary', n=12), M(*sph_m(CH + v3(.066, -.099, .030), .0085), 'Primary')]
    ms += [placed(star5(.034, .010), CH + v3(-.070, -.082, .182), v3(-.55, -.80, .30), v3(.25, 0, 1)), placed(star5(.017, .007), CH + v3(-.094, -.050, .158), v3(-.80, -.55, .15), v3(-.2, 0, 1))]; ms += bow(CH + v3(0, .085, .262), .085, 'Primary', n=unit(v3(0, .55, .83)), up=unit(v3(0, -.83, .55)), tails=0); return onhead(ms)
# ------------------------------------------------------------------ GRILL
PAL['grill'] = dict(Primary=m_('#c8402f', .8), Secondary=m_('#3a3a44', .8), Metal=m_('#c4cad6', .3, 1.), Trim=m_('#fff1d8', .7), Glow=m_('#ff7a1c', .3, emit='#8a3000', estr=1.))
def lid(r):
    """kettle grill lid: dome, rim, vent, wooden handle"""
    d = [lathe([(r * math.cos(t), r * .72 * math.sin(t)) for t in np.linspace(0, 1.5, 9)] + [(.0002, r * .72)], 24, 'Primary'), lathe([(r * .96, -.010), (r * 1.06, -.008), (r * 1.08, .002), (r * 1.02, .010), (r * .96, .008)], 24, 'Metal'), lathe([(r * .93, -.004), (r * .5, .012), (.0002, .015)], 20, 'Secondary').flip()]
    d += [tube([v3(-r * .34, 0, r * .66), v3(-r * .30, 0, r * .98), v3(r * .30, 0, r * .98), v3(r * .34, 0, r * .66)], [.006, .008, .008, .006], 8, 'Trim', n=14), disc(r * .16, .010, 'Metal', 14).move((0, -r * .50, r * .60))]; return d
@piece('grill', 'body')
def _():
    t = shell(lambda P: .008 + .003 * fold(P, (.3, .1, 1), 9, 1, .5, 5), [lambda P: .55 - np.where(isarm(P), armt(P), -1), neckline(.035, .05, .0, 1.482, 1.5), lambda P: P[:, 2] - .98], mat='Secondary', dec=.5); ms = [t, skin_arms(.45), skin_torso(lambda c: c[:, 2] > 1.42)]; fa = lambda P: arm(sym(P)); ms += both(ringm(lambda P: fa(P) - .008, S_ + ADIR * .150, ADIR, .008, .006, 'Primary', 28, r=.13))
    # apron: chest plate in enamel red with a real grate on it
    ap = lambda P: .020 + .004 * np.exp(-((P[:, 2] - 1.02) / .03) ** 2); fr = lambda P: np.minimum(.118 + .040 * sstep(1.32, 1.10, P[:, 2]) - np.abs(P[:, 0]), -.0 - P[:, 1]); a = sheet(body, ap, [fr, lambda P: 1.415 - P[:, 2] - .9 * np.maximum(0, np.abs(P[:, 0]) - .085), lambda P: P[:, 2] - 1.0], dec=.6); smoothw(a); ms += hems(a, .0075, 'Metal') + [a.solidify(.008)]
    g = lambda P: body(P) - .030
    for i, z in enumerate((1.375, 1.340, 1.305, 1.270, 1.235, 1.200)): w = .078 + .010 * i; m = tube(snap(g, resample([(-w, -.10, z), (0, -.16, z), (w, -.10, z)], 14)) + v3(0, -.004, 0), .0055, 6, 'Metal'); ms.append(tw(m))
    for x in (-.052, .052): ms.append(tw(tube(snap(g, resample([(x, -.13, 1.40), (x, -.15, 1.29), (x, -.13, 1.185)], 12)) + v3(0, -.001, 0), .0062, 6, 'Metal')))
    ms += on([disc(.050, .010, 'Secondary', 24, rim=.14), flame(.070, .030, 'Glow', .012).move((0, -.034, .008))], g, (0, -.4, 1.290), lift=.010)
    for sg in (1, -1): ms.append(ribbonw(lambda P: body(P) - .016, [(sg * .078, -.12, 1.40), (sg * .078, -.05, 1.485), (sg * .072, .03, 1.512), (sg * .060, .12, 1.38), (sg * .02, .13, 1.12)], .015, .004, 'Primary', 26))
    # lids as pauldrons
    ax = unit(v3(.80, 0, .60)); L = [m.xf(basis(ax, v3(0, -1, 0))).move(S_ + v3(.012, 0, .012)) for m in lid(.098)]
    for m in L: rigid(m, upper_arm_L=.55, shoulder_L=.45)
    ms += L + [m.mirror() for m in L]
    # apron skirt with a pocket, two long back panels
    f1 = skirt(1.02, .56, .026, .060, 3, .006, -52, 52, nu=26, nv=10, mat='Primary', solid=False, seed=4, hem=lambda a: .05 * (abs(a) / 52) ** 3); ms += hems(f1, .0065, 'Trim') + [f1.solidify(.006)]; po = skirt(.92, .77, .052, .020, 0, 0, -26, 26, nu=12, nv=5, mat='Primary', solid=False, wave=lambda a, u: 0 * a); po.C *= .85; ms += hems(po, .0045, 'Trim', smooth=1) + [po.solidify(.005)]
    ms += [tw(x) for x in belt(1.012, .024, .032, 'Secondary', bm='Metal')]
    # belt gear: sauce bottles and tongs
    fb = lambda P: body(P) - .040
    for x, mm in ((.115, 'Glow'), (.146, 'Primary')): p, n = at(fb, (x, -.4, 1.0), (0, 1, 0)); b = lathe([(.0002, -.052), (.017, -.050), (.019, -.044), (.019, .010), (.013, .022), (.009, .026), (.0045, .046), (.0002, .050)], 14, mm).move(p + n * .020 - v3(0, 0, .012)); ms.append(rigid(b, hips=.7, upper_leg_L=.3))
    for k in (-.012, .012): p, n = at(fb, (-.145, -.4, 1.0), (0, 1, 0)); q = p + n * .014; ms.append(rigid(tube([q + v3(k * .3, 0, .03), q + v3(k * 1.4, -.004, -.08), q + v3(k * .7, -.002, -.20)], [.0055, .005, .008], 6, 'Metal', n=10, flat=.6), hips=.7, upper_leg_R=.3))
    # heroic picnic cloth
    c = cape(1.495, .40, .135, .33, 'Primary', 25, 21, .020, 9., clear=.040); i = np.arange(len(c.F)); cu, cv = i % 24, i // 24; c.F.shape
    q = c.centers(); nu, nv = 25, 21; idx = np.arange((nv - 1) * (nu - 1)); rr, cc = idx // (nu - 1), idx % (nu - 1); order = grid(c.V.reshape(nv, nu, 3)).F; key = {tuple(sorted(f)): k for k, f in enumerate(order.tolist())}; w_ = np.array([key[tuple(sorted(f))] for f in c.F.tolist()]); rr, cc = w_ // (nu - 1), w_ % (nu - 1); c.mat[((rr // 2) + (cc // 2)) % 2 == 0] = 'Trim'; mid = ((rr // 2) % 2) != ((cc // 2) % 2); ms += hems(c, .0060, 'Trim'); c = c.solidify(.005); c.solid = True; ms.append(c)
    for sg in (1, -1): p = v3(sg * .090, -.050, 1.480); ms += [tw(M(*sph_m(p, .015), 'Metal')), tw(tube([p, v3(sg * .108, .02, 1.505), v3(sg * .118, .075, 1.490)], [.013, .015, .013], 7, 'Trim', n=8, flat=.6))]
    ms.append(tw(tube(snap(lambda P: body(P) - .022, resample([(-.090, -.06, 1.475), (0, -.13, 1.435), (.090, -.06, 1.475)], 14)), .0065, 6, 'Metal'))); return ms
@piece('grill', 'hands')
def _():
    fr = np.stack([HD, HF, HN], 1)
    def mitt(P):
        Q = (P - W_) @ fr; d = box(Q, (.075, -.002, .012), (.088, .050, .030), .028); d = smin(d, chain(Q, [v3(.030, .040, .014), v3(.062, .072, .024), v3(.092, .080, .030)], [.022, .022, .018], .01), .016); return smin(d, cone(Q, (-.055, 0, 0), (.02, 0, .004), .052, .044), .02)
    zz = np.linalg.det(fr); fr2 = fr if zz > 0 else np.stack([HD, HF, -HN], 1); sg = 1 if zz > 0 else -1; lo, hi = sorted([sg * -.075, sg * .085]); V, F, _ = surface_nets(mitt, axis(-.09, .185, .0095), axis(-.075, .115, .0085), axis(lo, hi, .0085), (W_, fr2), relax=1); m = M(V, F, 'Primary'); m.cut(lambda P: (P - W_) @ HD + .045); m.W = R.weights(m.V, 'arms'); H = (m.V - W_) @ fr; k = sstep(.09, .12, H[:, 0]) * .9; W = m.W; b = W[:, R.ID['hand_L']] + W[:, R.ID['fingers_L']]; W[:, R.ID['fingers_L']] = b * k * (H[:, 1] < .05); W[:, R.ID['hand_L']] = b - W[:, R.ID['fingers_L']]; m.setmat('Trim', ((m.centers() - W_) @ HD) < -.005)
    fm = lambda P: mitt(np.abs(P) * 0 + P); L = [m, ringm(mitt, W_ - HD * .040, HD, .010, .010, 'Metal', 30, r=.12), ringm(mitt, W_ - HD * .004, HD, .0055, .007, 'Primary', 30, r=.12)]
    for i in range(9): a = i / 9 * 2 * np.pi; B = basis(HD); d = np.cos(a) * B[:, 0] + np.sin(a) * B[:, 1]; p = march(mitt, (W_ - HD * .046 + d * .13)[None], -d[None])[0]; q = flame(.085 if i % 2 else .060, .022, 'Glow', .008); x_ = unit(np.cross(-HD + d * .5, d)); up_ = unit(-HD + d * .55); q.xf(np.stack([np.cross(up_, d), up_, d], 1)).move(p + d * .004); q = q if np.linalg.det(np.stack([np.cross(up_, d), up_, d], 1)) > 0 else q; L.append(rigid(q, lower_arm_L=.5, hand_L=.5))
    p = W_ + HD * .075 - HN * .020; s = flame(.050, .021, 'Trim', .006); s.xf(np.stack([np.cross(HD, -HN), HD, -HN], 1)).move(p - HD * .024 - HN * .004); L.append(rigid(s, hand_L=1)); return both(*L)
@piece('grill', 'legs')
def _():
    fo = lambda P: .016 + .016 * np.exp(-((P[:, 2] - .27) / .09) ** 2) + .010 * sstep(.95, .6, P[:, 2]) + .006 * fold(P, (.1, .1, 1), 9, 1, .7, 4); t = trousers(fo, .15, 1.01, 'Secondary', dec=.5); ms = [t] + belt(1.0, .012, .016, 'Primary', bm='Metal'); g = lambda P: body_foot(P) - fo(P); gl = lambda P: leg(P) - fo(P)
    for z, w in ((.66, .040),): p, n = at(g, (.4, .01, z), (-1, 0, 0)); L = [placed(plate(outline([(-w, -.055), (w, -.055), (w, .055), (-w, .055)], 24), .022, .006, 'Secondary'), p - n * .004, n), placed(plate(outline([(-w * 1.05, .020), (w * 1.05, .020), (w * 1.05, .062), (-w * 1.05, .062)], 20), .028, .005, 'Primary'), p - n * .004, n), placed(stud(.008, .005, 'Metal', 10).move((0, .034, .028)), p - n * .004, n)]; ms += both(*[rigid(m, upper_leg_L=1) for m in L])
    kn = [placed(lathe([(.060 * math.cos(t_), .034 * math.sin(t_)) for t_ in np.linspace(0, 1.5, 7)] + [(.0002, .034)], 18, 'Metal').scale((.86, 1.15, 1)), at(g, (.105, -.4, .50), (0, 1, 0))[0] + v3(0, .014, 0), v3(0, -1, .05)), ringm(gl, (.106, 0, .555), (0, 0, 1), .008, .004, 'Primary', 28, r=.13), ringm(gl, (.106, 0, .445), (0, 0, 1), .008, .004, 'Primary', 28, r=.13)]; ms += both(rigid(kn[0], upper_leg_L=.5, lower_leg_L=.5), *kn[1:]); return ms
@piece('grill', 'feet')
def _():
    f = lambda P: shoe(sym(P)) - .010; b = sheet(f, .003, [lambda P: .235 - P[:, 2], lambda P: P[:, 0] - .001], (axis(.015, .21, .0105), axis(-.26, .14, .0110), axis(.0, .27, .0115)), 'Secondary', .5); c = b.centers(); b.setmat('Metal', (c[:, 1] < -.150) & (c[:, 2] < .095)); L = hems(b, .0085, 'Primary', lambda P: P[:, 2] > .1) + [b.solidify(.006), sole(.030, .016, 'Primary')]
    for i in range(3): y, z = -.095 + i * .030, .092 + i * .030; L.append(tube([v3(.076, y + .016, z - .008), v3(.107, y - .010, z + .004), v3(.138, y + .016, z - .008)], .0058, 6, 'Trim', n=7))
    return both(*L)
@piece('grill', 'head')
def _():
    f = lambda P: skullf(P, HP0) - .020; q = ring_pts(f, CH[2] + .172, 48, tilt=.022); bd = ribbon(f, q, .026, .006, 'Primary', 48, closed=True); ms = [bd, ribbon(f, q + v3(0, 0, .024), .0045, .010, 'Trim', 48, closed=True), ribbon(f, q - v3(0, 0, .022), .0045, .010, 'Trim', 48, closed=True)]
    a = np.radians(np.linspace(-74, 74, 25)); rows = []
    for t in np.linspace(0, 1, 6): e = np.cos(a * 1.18).clip(0) ** .6; rx, ry = .102 + .016 * t, .106 + .085 * t * e; rows.append(np.stack([np.sin(a) * rx, -np.cos(a) * ry + .006, CH[2] + .176 + .012 * np.cos(a) - .030 * t * e - .020 * (a / 1.3) ** 2 * t], 1))
    b = face(grid(np.array(rows), mat='Primary'), UP); b.C *= .92; ms += hems(b, .0050, 'Trim', smooth=0) + [b.solidify(.007)]; ms += [placed(x, CH + v3(0, -.112, .200), v3(0, -1, .22)) for x in (disc(.030, .008, 'Metal', 22), flame(.044, .019, 'Glow', .008).move((0, -.021, .007)))]
    for s, r_ in ((1, .3), (-1, -.3)): c = CH + v3(s * .098, .010, .185); ms += [x.xf(basis(unit(v3(s, .1, .25)), v3(0, r_, 1))).move(c) for x in (disc(.014, .010, 'Metal', 12),)]
    return onhead(ms)
