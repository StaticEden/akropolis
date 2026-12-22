from .gearlib import *
PAL['ragged'] = dict(Primary=m_('#c98a4b', .95), Secondary=m_('#3f8f86', .95), Metal=m_('#8a6a44', .6, .7), Trim=m_('#f3dcae', .9), Glow=m_('#ffe08a', .7), Scarf=m_('#e2372f', .9), Straw=m_('#f0c050', .9))
def torn(a, k=1., s=0): return k * (.030 * math.sin(a * .19 + s) + .022 * abs(math.sin(a * .33 + 1.3 + s)) + .035 * (math.sin(a * .071 + s * 2) > .72))
def tear(P, f=30, amp=.03, s=0): return amp * (noise(P * v3(1, 1, .25), f, s) + .6 * np.abs(noise(P * v3(1, 1, .3), f * 2.1, s + 3)))
@piece('ragged', 'body')
def _():
    fo = lambda P: .010 + .007 * sstep(1.12, 1.0, P[:, 2]) * 0 + .0055 * fold(P, (.25, .2, 1), 13, 1, .6, 2) * (1 - .4 * sstep(1.2, 1.4, P[:, 2])) + .010 * np.exp(-((P[:, 2] - 1.05) / .03) ** 2)
    a = shell(fo, [neckline(.085, .055, .01), lambda P: P[:, 2] - .985, lambda P: .52 + tear(P, 26, .16, 3) - np.where(isarm(P), armt(P), -1)], mat='Primary'); ms = [a, skin_arms(.12), skin_torso(lambda c: (c[:, 2] > 1.37) & (np.abs(c[:, 0]) < .12))]
    sk = skirt(1.0, .70, .013, .045, 9, .012, hem=lambda a: torn(a, 1.5) - .03 * math.cos(math.radians(a)), seed=1); sk2 = skirt(1.0, .60, .009, .035, 7, .012, 150, 262, nu=30, hem=lambda a: torn(a, 2.0, 2), mat='Secondary', seed=4); ms += [sk, sk2]
    ms += [ringm(body, (0, .004, 1.012), (0, .05, 1), .010, .020, 'Trim', 48, r=.4)] and []
    for dz, ph in ((0, 0), (.020, 1)): c = ring_pts(body, 1.000 + dz, 64, tilt=.006 * (1 - 2 * ph)); n = unit(grad(body, c, 3e-3)); ms.append(tw(rope(np.r_[c, c[:1]] + np.r_[n, n[:1]] * .019, .0105, 'Trim')))
    p, n = at(body, (.05, -.4, 1.01), (0, 1, 0)); p = p + n * .028; ms += [tw(rope(resample([p + v3(.0, 0, .012), p + v3(.014, -.012, 0), p + v3(0, -.008, -.014), p + v3(-.012, -.012, .0), p + v3(.002, -.006, .012)], 22), .0095, 'Trim'))]
    for dx, l in ((.012, .17), (-.012, .13)): r = rope(resample([p + v3(0, -.004, -.006), p + v3(dx, -.012, -.05), p + v3(dx * 1.7, -.012, -l)], 16), .0085, 'Trim'); r.mode = 'skirt'; ms.append(r); k = tassel(p + v3(dx * 1.7, -.012, -l), .045, 'Trim'); k.mode = 'skirt'; ms.append(k)
    # asymmetric travelling cloak: covers the left shoulder, knotted on the right collarbone
    C0_ = v3(.03, .0, 1.44); nu, nv = 60, 13; ang = np.linspace(0, 2 * np.pi, nu + 1)[:-1]; rows = []
    g = lambda P: smin(body(P) - .012, 1e3, 0)
    for j, u in enumerate(np.linspace(0, 1, nv)):
        L = .11 + (.30 + .13 * np.cos(ang - 1.75)) * u * (1 + .09 * np.sin(ang * 5 + 1) * u) + .025 * u * np.abs(np.sin(ang * 11)) * (u > .92); D = np.stack([np.sin(ang), -np.cos(ang), 0 * ang], 1); top = C0_ + v3(0, .015, .055); 
        P_ = top + D * (np.minimum(L, .215 + .10 * u * np.maximum(np.cos(ang - 1.6), 0)) * v3(1, .82, 0)[None, :].T).T * 1.0 if False else top + D * np.minimum(L, .20 + .055 * u)[:, None] * v3(1.12, .74, 0); P_[:, 2] -= .02 * u + np.maximum(0, L - .15) * 1.05; P_ = P_ + D * (.012 * np.sin(ang * 9 + 2) * u)[:, None]
        d = body(P_) ; push = np.maximum(.020 + .006 * np.sin(ang * 9 + 2) * u - d, 0); P_ = P_ + unit(grad(body, P_, 4e-3)) * push[:, None]; rows.append(P_)
    rows = np.array(rows); s = laplace(rows.reshape(-1, 3), grid(rows, closed_v=True).F, 2, .4).reshape(rows.shape); s = s.reshape(-1, 3); d = body(s); s = s + unit(grad(body, s, 4e-3)) * np.maximum(.016 - d, 0)[:, None]; k = grid(s.reshape(rows.shape), closed_v=True, mat='Secondary'); nn, _ = k.normals()
    if nn[:nu, 2].mean() < 0: k.flip()
    W = R.weights(k.V, 'body'); k.W = laplace(W, k.F, 10, .5); k.tint(lambda P: (.78 + .3 * noise(P, 14, 2))[:, None]); ms.append(k.solidify(.004))
    # the scarf: two fat loops and two long torn ends that trail behind
    for i, (z, r, rr) in enumerate(((1.488, .090, .034), (1.528, .078, .030))): a = np.linspace(0, 2 * np.pi, 34)[:-1]; c = np.stack([np.sin(a) * r * 1.05, -np.cos(a) * r * .98 + .012, z - .022 * np.cos(a) + .006 * np.sin(a * 3 + i)], 1); w = tube(c, rr * (1 + .12 * np.sin(a * 4 + i)), 9, 'Scarf', closed=True, flat=.80); w.C *= .88 + .12 * i; ms.append(tw(w))
    for g, L_, w0, x0, ph in ((1, 1.02, .062, .038, 0.), (-1, .84, .054, -.045, 1.6)):
        nv, nu = 17, 7; t = np.linspace(0, 1, nv); u = np.linspace(-1, 1, nu); wd = w0 * (.55 + .75 * t ** .7); cx = x0 + g * .075 * t + .018 * np.sin(t * 7 + ph); cy = .100 + .085 * np.sin(np.minimum(t * 3.2, 1.57)) + .045 * t + .020 * np.sin(t * 8 + ph); cz = 1.520 - L_ * t; jag = np.array([0, .055, -.03, .075, .0, .06, -.02]) * (1 if g > 0 else .8)
        P_ = np.stack([np.stack([cx[k] + u * wd[k], cy[k] + .014 * np.cos(u * 3.4 + t[k] * 5), cz[k] - jag * (t[k] > .99) + 0 * u], 1) for k in range(nv)]); m = grid(P_, mat='Scarf'); m = m if m.normals()[0][:, 1].mean() > 0 else m.flip(); d = body(m.V); m.V += unit(grad(body, m.V, 4e-3)) * np.maximum(.034 + .040 * sstep(1.10, 1.22, m.V[:, 2]) - d, 0)[:, None]; z = m.V[:, 2]; q = sstep(1.36, 1.0, z); lo = sstep(.86, .60, z); W = np.zeros((len(z), len(R.NAMES))); W[:, R.ID['cloth_back_1']] = q * (1 - lo); W[:, R.ID['cloth_back_2']] = q * lo; W[:, R.ID['chest']] = 1 - q; m.W = W; m.C *= np.repeat(.90 + .10 * np.cos(u * 3.4), nv).reshape(nu, nv).T.reshape(-1, 1); m = m.solidify(.004); m.solid = True; ms.append(m)
    # patches with stitches
    for q, r, an in (((-.055, -.3, 1.13), .034, .2), ((.03, .3, 1.24), .040, -.3)): ms.append(patch(lambda P: body(P) - fo(P), q, (0, 1, 0) if q[1] < 0 else (0, -1, 0), r, an, 'Trim'))
    ms.append(spiral(lambda P: arm(sym(P)), E_ + FD * .03, E_ + FD * .15, 4.2, .019, .004, 'Trim', seed=2)); return ms
def tw(m): m.W = R.weights(m.V, 'trunk'); return m
def sph_mesh(c, r, n=8):
    m = lathe([(math.sin(t) + 1e-4, -math.cos(t)) for t in np.linspace(0, math.pi, n)], n + 4, 'x'); return m.V * A(r) + A(c), m.F
def flap(C, w, mat='Secondary', n=8, th=.003, up=(0, 0, 1), jag=.3):
    """loose cloth end"""
    C = resample(C, n); T, a, b = frames(C, up=v3(1, 0, 0)); u = np.linspace(-1, 1, 5); P_ = C[:, None] + a[:, None] * (u * w)[None, :, None] * (1 + .25 * np.linspace(0, 1, n))[:, None, None] + b[:, None] * (.25 * w * np.cos(u * 4))[None, :, None] * np.linspace(.3, 1, n)[:, None, None]; P_[-1] += T[-1] * (np.array([0, .4, -.2, .5, .1]) * w * jag * 2)[:, None]; return grid(P_, mat=mat).solidify(th)
def tassel(p, L, mat='Trim', r=.011):
    ms = [lathe([(.001, .006), (r * .7, .004), (r * .8, -.004), (r * .55, -.010)], 8, mat).move(p)]
    for i in range(7): a = i * .9; d = v3(math.cos(a), math.sin(a), 0); ms.append(strand([p + d * r * .4 - v3(0, 0, .006), p + d * r * .9 - v3(0, 0, L * .5), p + d * r * 1.1 - v3(0, 0, L)], r * .42, 4, 4, .8, mat=mat, tip=.6))
    return join_raw([M(m.V, m.F, mat, m.C) for m in ms])
def patch(f, q, d, r, an, mat, th=.0035):
    u = np.linspace(-1, 1, 6); d = A(d, float); X_, Z_ = v3(math.cos(an), 0, math.sin(an)), v3(-math.sin(an), 0, math.cos(an)); P_ = A(q) + (u[:, None, None] * X_ + u[None, :, None] * Z_ * .9) * r; P_ = P_ + (np.random.RandomState(1).rand(6, 6, 1) - .5) * .006 * X_; P_ = march(f, P_.reshape(-1, 3), np.broadcast_to(d, (36, 3)).astype(float)); N = unit(grad(f, P_, 3e-3)); e = np.maximum(np.abs(np.repeat(u, 6)), np.abs(np.tile(u, 6))) > .99; m = grid((P_ + N * np.where(e, -.001, th)[:, None]).reshape(6, 6, 3), mat=mat); nn, _ = m.normals()
    if (nn * N).sum() < 0: m.flip()
    ms = [m]
    for i in range(12): t = i / 12 * 4; k = int(t); s = (t - k) * 2 - 1; c = [(s, -1), (1, s), (-s, 1), (-1, -s)][k]; o = [(0, -1), (1, 0), (0, 1), (-1, 0)][k]; a = A(q) + (X_ * c[0] + Z_ * c[1] * .9) * r; st = [march(f, (a + (X_ * o[0] + Z_ * o[1]) * w)[None], d[None])[0] for w in (-.007, .006)]; n = N.mean(0); ms.append(tube([st[0] + n * .003, (st[0] + st[1]) / 2 + n * .0055, st[1] + n * .002], .0013, 4, 'Secondary', caps=False))
    return join_raw([M(m.V, m.F, m.mat, m.C) for m in ms])
@piece('ragged', 'hands')
def _():
    fr = np.stack([HD, HF, HN], 1); h = skin_hands(); f = lambda P: hand_l((sym(P) - W_) @ fr); ms = [h]
    g = lambda P: smin(hand(P), arm(P), .01); ms += both(spiral(g, W_ - FD * .05, W_ + HD * .072, 4.6, .014, .0032, 'Trim', r=.09, seed=1), spiral(g, W_ - FD * .11, W_ - FD * .03, 2.6, .017, .0045, 'Secondary', r=.09, seed=5, start=1)); p, n = at(g, W_ - FD * .06 + v3(0, 0, .1), (0, 0, -1)); ms += both(flap([p, p + v3(.01, .01, .014), p + v3(.0, .035, -.02), p + v3(-.012, .045, -.06)], .009, 'Trim', 7)); return ms
@piece('ragged', 'legs')
def _():
    fo = lambda P: .010 + .012 * sstep(.75, .35, P[:, 2]) + .008 * fold(P, (.1, .15, 1), 11, 1, .7, 5) * (.4 + .9 * np.exp(-((P[:, 2] - .48) / .10) ** 2) + .9 * np.exp(-((P[:, 2] - .24) / .08) ** 2)); t = trousers(fo, .20, 1.0, 'Primary', hemf=lambda P: .045 * noise(P * v3(1, 1, .2), 40, 2) + .07 * (P[:, 0] < 0)); ms = [t, skin_legs(.0, .36)]
    ms.append(patch(lambda P: body(P) - fo(P), (.108, -.3, .505), (0, 1, 0), .042, .15, 'Secondary')); f = lambda P: leg(sym(P)); ms += [spiral(lambda P: leg(sym(P)), mx(J['ankle']) + v3(0, 0, .05), mx(J['knee']) - v3(0, 0, .13), 5, .022, .006, 'Trim', seed=3)]; ms += belt(1.0, .014, .012, 'Secondary', buck=False); return ms
@piece('ragged', 'feet')
def _():
    f = lambda P: foot(sym(P)); ms = [skin_feet()]; L = [sole(.013, .005, 'Secondary')]; c = v3(.108, .022, .13); L += [spiral(f, v3(.107, .035, .085), v3(.106, .028, .185), 3.2, .017, .005, 'Trim', seed=6)]
    L += [ringm(f, (.113, -.095, .022), (.15, 1, .25), .013, .0055, 'Trim', 28, r=.12), ringm(f, (.108, -.045, .036), (0, 1, .55), .014, .0055, 'Primary', 28, r=.12)]; L += [ribbon(f, [(.082, -.13, .04), (.10, -.075, .07), (.135, -.02, .07), (.142, .03, .055)], .007, .005, 'Secondary', 16), ribbon(f, [(.142, -.115, .035), (.118, -.075, .06), (.080, -.02, .07), (.074, .03, .055)], .007, .0055, 'Secondary', 16)]
    for m in L: m.V[:, 2] = np.maximum(m.V[:, 2], -.002)
    return ms + both(*L)
@piece('ragged', 'head')
def _():
    """wide sagging travel hat of straw with a bent peak, teal cloth band, a few stalks that gave up"""
    c = CH + v3(0, .012, .176); nu = 56; a = np.arange(nu) / nu * 2 * np.pi; rs = np.random.RandomState(4); rows = []; ax = basis(unit(v3(0, .16, 1)), v3(1, 0, 0))
    for t in np.linspace(0, 1, 9): r = .100 + .175 * t; rows.append(np.stack([np.sin(a) * r, -np.cos(a) * r * 1.04, .012 * np.sin(a * 3 + 1) * t - .070 * t ** 1.5 + .006 * np.sin(t * 25), ], 1))
    rows[-1] += np.stack([np.sin(a), -np.cos(a), 0 * a], 1) * (rs.rand(nu) * .016)[:, None]; b = grid(np.array(rows), closed_v=True, mat='Straw'); b = b if b.normals()[0][:, 2].mean() > 0 else b.flip(); b.C *= np.repeat(np.tile([1., .90], 5)[:9], nu)[:, None]; ms = [b.solidify(.006)]
    pr = [(.104, -.006), (.102, .030), (.088, .070), (.066, .110), (.044, .146), (.022, .172), (.0002, .184)]; k = lathe(pr, 40, 'Straw').scale((1, 1.06, 1)); zz = k.V[:, 2]; k.V[:, 1] += 5.5 * np.maximum(zz - .07, 0) ** 2; k.V[:, 2] -= .30 * np.maximum(zz - .12, 0); k.C *= (.90 + .10 * np.sign(np.sin(zz * 210)))[:, None]; ms += [k, lathe([(.103, .002), (.1085, .004), (.1080, .030), (.101, .034)], 40, 'Secondary').scale((1, 1.06, 1))]
    for i in range(11): t = rs.rand() * 6.28; d = v3(math.sin(t), -math.cos(t), 0); p = d * .262 - v3(0, 0, .062); ms.append(strand([p, p + d * .030 + v3(0, 0, .004), p + d * (.05 + .03 * rs.rand()) + v3(0, 0, .012 * (rs.rand() - .3))], .0046, 5, 4, .7, mat='Straw', tip=.2))
    ms.append(orient(leaf(.085, .015, 'Secondary', bend=.15), v3(-.100, -.030, .024), (-.35, .35, .9), (-1, -.3, 0))); ms = [m.xf(ax).move(c) for m in ms]; return onhead(ms)
