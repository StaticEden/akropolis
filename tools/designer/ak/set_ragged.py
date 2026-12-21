from .gearlib import *
PAL['ragged'] = dict(Primary=m_('#8a6f4e', .95, detail='weave', scale=.10, nstr=1.4), Secondary=m_('#5d6670', .95, detail='weave', scale=.12), Metal=m_('#6d5a44', .6, .7, detail='hammer'), Trim=m_('#b39a6c', .9, detail='weave', scale=.06), Glow=m_('#c9b98a', .7))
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
    # rolled scarf collar
    for i, (z, r, rr) in enumerate(((1.492, .083, .022), (1.518, .076, .020))): a = np.linspace(0, 2 * np.pi, 34)[:-1]; c = np.stack([np.sin(a) * r * 1.02, -np.cos(a) * r * .98 + .008, z - .020 * np.cos(a) + .006 * np.sin(a * 3 + i)], 1); w = tube(c, rr * (1 + .16 * np.sin(a * 5 + i)), 8, 'Secondary' if i == 0 else 'Primary', closed=True, flat=.8); ms.append(tw(w))
    p = v3(-.075, -.085, 1.475); ms.append(tw(M(*sph_mesh(p, (.021, .018, .019)), 'Secondary')))
    for dx, l in ((-.018, .16), (.012, .11)): ms.append(tw(flap([p, p + v3(dx, -.022, -l * .5), p + v3(dx * 1.6, -.012, -l)], .020, 'Secondary')))
    # patches with stitches
    for q, r, an in (((-.085, -.3, 1.16), .034, .2), ((.06, .3, 1.24), .040, -.3)): ms.append(patch(lambda P: body(P) - fo(P), q, (0, 1, 0) if q[1] < 0 else (0, -1, 0), r, an, 'Trim'))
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
    f = lambda P: skull(P) ; o = lambda P: .012 + .004 * fold(P, (.25, .3, 1), 24, 1, .5, 3); line = lambda P: (P[:, 2] - CH[2]) - (.158 + .022 * sstep(.04, -.07, P[:, 1]) * 1 - .055 * sstep(.0, .09, P[:, 1])); c = cloth(f, o, line, headg(zlo=.05), t=.004, mat='Secondary', dec=.6); ms = [c]
    for k, (dz, r) in enumerate(((0, .0125), (.017, .011))):
        a = np.linspace(0, 2 * np.pi, 40)[:-1]; D = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); z = CH[2] + .160 + dz + .020 * np.cos(a) - .032 * (1 - np.cos(a)) * .5; p = march(f, D * .3 + v3(0, .01, 0) + np.c_[0 * a, 0 * a, z], -D); ms.append(tube(p + D * .012, r * (1 + .15 * np.sin(a * 7 + k)), 8, 'Secondary' if k else 'Trim', closed=True, flat=.75))
    p = CH + v3(.012, .128, .135); ms.append(M(*sph_mesh(p, (.020, .017, .018)), 'Trim')); ms += [flap([p, p + v3(.02, .03, -.03), p + v3(.028, .035, -.10), p + v3(.04, .03, -.17)], .018, 'Trim', 9), flap([p, p + v3(-.012, .035, -.02), p + v3(-.03, .045, -.08), p + v3(-.03, .035, -.125)], .015, 'Secondary', 8)]
    for i in range(5): pp, n = at(f, CH + scalp_dir(-38 + i * 9, 14 - i * 1.5) * .3 + v3(0, 0, .1), -scalp_dir(-38 + i * 9, 14 - i * 1.5)); 
    return onhead(ms)
