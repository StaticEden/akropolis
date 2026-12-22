from .gearlib import *
from .set_ragged import tw, flap, tassel
from .set_ronin import sph_m
from .set_hype import chain_links
PAL['shadow'] = dict(Primary=m_('#2f2358', .72, detail='brocade', scale=.24, nstr=1.0), Secondary=m_('#17141f', .8, detail='weave', scale=.10), Metal=m_('#e3ad3d', .22, 1., detail='scratch', scale=.2), Trim=m_('#d9a035', .3, 1., detail='scratch', scale=.2), Glow=m_('#c79bff', .3, emit='#8d45ff', estr=3.2))
def star(r, t=.004, mat='Trim', k=4): a = np.arange(k * 2) / (k * 2) * 6.283 + 1.5708; q = np.where(np.arange(k * 2) % 2, r * .30, r); return plate(np.stack([np.cos(a) * q, np.sin(a) * q], 1), t, min(.0012, t * .3), mat, dome=t * .8, n_in=1)
def moon(r, t=.005, mat='Trim'): a = np.linspace(np.radians(50), np.radians(310), 18); b = np.linspace(np.radians(292), np.radians(68), 14); return plate(np.r_[np.stack([np.cos(a), np.sin(a)], 1) * r, np.stack([np.cos(b) * .80 + .36, np.sin(b) * .80], 1) * r], t, .001, mat, n_in=1)
@piece('shadow', 'body')
def _():
    ro = lambda P: .014 + .007 * fold(P, (.35, .1, 1), 10, 1, .6, 15) * (1 - .5 * sstep(1.2, 1.4, P[:, 2])); r = sheet(body, ro, [neckline(.12, .045, .0, 1.480, 1.6), lambda P: P[:, 2] - 1.0, lambda P: .32 - np.where(isarm(P), armt(P), -1)]); ms = hems(r, .005, 'Trim', lambda P: P[:, 2] > 1.3) + [r.solidify(.004), skin_torso(lambda c: c[:, 2] > 1.34)]
    inn = shell(.007, [neckline(.055, .05, 0, 1.475, 1.4), lambda P: P[:, 2] - 1.20, lambda P: arm_hole(P, .13, .10)], mat='Secondary', g=(symaxis(.20, .0145), axis(-.19, .20, .0145), axis(1.16, 1.54, .0165))); ms.append(inn)
    sk = skirt(1.02, .075, .014, .175, 10, .020, 14, 346, nu=88, nv=16, solid=False, seed=3, p=1.15, hem=lambda a: .012 * math.sin(math.radians(a * 5))); ms += hems(sk, .006, 'Trim', step=.022) + [sk.solidify(.005)]; un = skirt(1.0, .13, .008, .115, 7, .014, -46, 46, nu=24, nv=12, mat='Secondary', seed=6, p=1.1); ms.append(un)
    for a_ in (14.5, 345.5): pass
    b = bell(-.02, 1.90, .082, .125, .30, 7, .010, nu=40, nv=15, p=2.0, solid=False, back=.10); ms += both(*hems(b, .0065, 'Trim', lambda P: armt(P) > 1.3), b.solidify(.004)); il = bell(.9, 1.80, .060, .105, .24, 7, .008, nu=30, nv=8, mat='Secondary', p=2.0, back=.1); ms += both(il)
    ms.append(sleeve(lambda P, t: .005 + .002 * fold(P, ADIR, 14, 1), .2, 1.93, .003, 'Secondary'))
    # tall flared collar
    a = np.linspace(np.radians(40), np.radians(320), 30); rows = []
    for u in np.linspace(0, 1, 8): bk = np.clip(-np.cos(a) * .6 + .55, 0, 1); rr = .080 + .062 * u ** 1.5; rows.append(np.stack([np.sin(a) * rr * 1.12, -np.cos(a) * rr * .95 + .024, 1.482 + (.165 * bk + .02) * u], 1))
    c = grid(np.array(rows), mat='Primary'); c = c if (c.normals()[0] * (c.V - v3(0, .024, 1.5)) * v3(1, 1, 0)).sum() > 0 else c.flip(); ms += [tw(x) for x in hems(c, .0055, 'Trim') + [c.solidify(.006)]]
    # shoulder mantle with points
    a = np.arange(64) / 64 * 2 * np.pi; D = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); rows = []
    for j, u in enumerate(np.linspace(0, 1, 9)): L = (.13 + .075 * np.abs(np.cos(a * 4)) ** .8 * u) * u; P_ = v3(0, .012, 1.512) + D * v3(1.18, .84, 0) * (.070 + np.minimum(L, .16))[:, None]; P_[:, 2] -= .015 * u + np.maximum(0, L - .055) * 1.15; d = body(P_); P_ = P_ + unit(grad(body, P_, 4e-3)) * np.maximum(.026 - d, 0)[:, None]; rows.append(P_)
    q = np.array(rows); k = grid(q, closed_v=True, mat='Secondary'); k.V = laplace(k.V, k.F, 2, .4); k = k if k.normals()[0][:64, 2].mean() > 0 else k.flip(); k.W = laplace(R.weights(k.V), k.F, 8, .5); ms += hems(k, .0050, 'Trim', lambda P: P[:, 2] < 1.485) + [k.solidify(.005)]
    for i in range(8): a_ = (i + .0) / 8 * 2 * np.pi; j = np.argmin(np.linalg.norm(k.V[-64:] - (k.V[-64:].mean(0) + v3(math.sin(a_) * .3, -math.cos(a_) * .3, -.05)), axis=1)) + len(k.V) - 64; m = lathe([(.0, -.030), (.0065, -.020), (.0075, -.012), (.003, .0)], 8, 'Glow' if i % 2 else 'Trim').move(k.V[j] - v3(0, 0, .004)); m.W = np.repeat(k.W[j:j + 1], len(m.V), 0); ms.append(m)
    # the chain. the CHAIN.
    fc = lambda P: np.minimum(body(P) - .030, 1e3); L = resample([(-.080, .07, 1.525), (-.100, -.02, 1.512), (-.090, -.10, 1.42), (-.055, -.155, 1.30), (0, -.17, 1.225), (.055, -.155, 1.30), (.090, -.10, 1.42), (.100, -.02, 1.512), (.080, .07, 1.525)], 40); L = snap(fc, L) + unit(grad(fc, snap(fc, L), 3e-3)) * .014; ms += [tw(x) for x in chain_links(L, .0250, .0088, 'Metal')]
    p, n = at(fc, (0, -.4, 1.185), (0, 1, 0)); n = v3(0, -1, 0); p = p + n * .016; md = [disc(.056, .012, 'Metal', 32, rim=.16), moon(.030, .007, 'Glow').move((-.004, 0, .010)), star(.013, .004, 'Metal').move((.018, .002, .010))] + [stud(.0032, .0035, 'Glow', 6).move((math.cos(t) * .0465, math.sin(t) * .0465, .012)) for t in np.arange(12) / 12 * 6.283]; ms += [tw(placed(x, p, n)) for x in md]
    ms += [tw(x) for x in belt(1.018, .026, .020, 'Secondary', bm='Metal')]; f = lambda P: body(P) - .03
    for x, l in ((-.085, .14), (-.105, .10), (.10, .16)): p, n = at(f, (x, -.4, 1.00), (0, 1, 0)); q = tube([p + n * .012, p + n * .02 - v3(0, 0, l)], .0022, 4, 'Metal', n=5); s = star(.016, .005, 'Glow' if l < .15 else 'Metal').xf(basis(v3(0, -1, 0))).move(p + n * .02 - v3(0, 0, l + .012)); q.mode = s.mode = 'skirt'; ms += [q, s]
    return ms
@piece('shadow', 'hands')
def _():
    g = hand_mesh(.0018, 'Secondary', .45); f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); fr = np.stack([HD, HF, HN], 1); L = [g, ringm(f, W_ - FD * .020, FD, .014, .006, 'Trim', 26, r=.08, prof='ridge')]
    for i in range(4): q, r = fpts(i); d = unit(q[3] - q[2]); L.append(tube([W_ + fr @ (q[3] - d * .012), W_ + fr @ (q[3] + d * .004), W_ + fr @ (q[3] + d * .016 + v3(0, 0, .004))], [r * 1.12, r * 1.0, .0007], 7, 'Metal', n=5))
    for i, m, k in ((0, 'Metal', .5), (1, 'Metal', .5), (2, 'Metal', .45), (3, 'Metal', .5)): q, r = fpts(i); c = W_ + fr @ (q[0] + (q[1] - q[0]) * k); d = fr @ unit(q[1] - q[0]); a = np.arange(12) / 12 * 6.283; B = basis(d); L.append(tube(c + (np.cos(a)[:, None] * B[:, 0] + np.sin(a)[:, None] * B[:, 1]) * r * 1.2, .0034, 5, m, closed=True)); L.append(M(*sph_m(c - HN * (r * 1.4 + .003), .0062), 'Glow' if i % 2 else 'Metal'))
    L += [disc(.015, .005, 'Metal', 16).xf(basis(-HN)).move(W_ + HD * .038 - HN * .016), M(*sph_m(W_ + HD * .038 - HN * .022, .007), 'Glow')]; return both(*L)
@piece('shadow', 'legs')
def _():
    fo = lambda P: .008 + .008 * fold(P, (.1, .1, 1), 11, 1, .7, 22) * (.3 + np.exp(-((P[:, 2] - .47) / .09) ** 2) + np.exp(-((P[:, 2] - .22) / .09) ** 2)) + .006; t = trousers(fo, .13, 1.0, 'Secondary'); ms = [t] + belt(.99, .012, .012, 'Primary', buck=False); g = lambda P: body_foot(P) - fo(P)
    for i, z in enumerate((.30, .42, .54, .66)): p, n = at(g, (.35, -.02, z), (-1, 0, 0)); ms += both(placed(star(.016 if i % 2 else .011, .003, 'Trim'), p, n))
    ms += both(ringm(lambda P: leg(sym(P)), (.107, .02, .20), (0, 0, 1), .010, .016, 'Trim', 28, r=.13)); return ms
@piece('shadow', 'feet')
def _():
    f = lambda P: smin(shoe(sym(P)), chain(sym(P), [(.112, -.17, .030), (.113, -.225, .032), (.113, -.268, .058), (.113, -.262, .092), (.113, -.238, .098)], [.034, .023, .0145, .009, .006], .01), .025); b = sheet(f, lambda P: .003 + .002 * fold(P, (0, .2, 1), 13, 1, .5, 2), [lambda P: .245 - .10 * np.abs(np.sin(np.arctan2(P[:, 0] - .107, P[:, 1] - .02) * 2)) * .45 - P[:, 2], lambda P: P[:, 0] - .001], (axis(.02, .20, .0095), axis(-.30, .12, .0100), axis(-.0, .29, .0110)), 'Primary', .5)
    L = hems(b, .0045, 'Trim') + [b.solidify(.004), sole(.016, .003, 'Secondary'), M(*sph_m(v3(.113, -.232, .100), .0135), 'Metal'), ringm(lambda P: shoe(sym(P)), (.107, -.02, .115), (0, .55, 1), .010, .010, 'Secondary', 28, r=.14)]; p, n = at(lambda P: shoe(sym(P)), (.107, -.4, .115), (0, 1, 0)); L += [placed(moon(.020, .005, 'Trim'), p + n * .010, unit(n + v3(0, 0, .5)))]; return both(*L)
UP_ = v3(0, 0, 1)
@piece('shadow', 'head')
def _():
    ms = []; nu = 56; a = np.arange(nu) / nu * 2 * np.pi; c = CH + v3(0, .012, .165); T_ = -.10      # brim tilts up at the front
    br = lambda r, t: (.012 * np.sin(a * 3 + .6) + .020 * np.sin(a * 2 - .5)) * t - .055 * t ** 2 + .030 * t ** 4 + .10 * r * np.cos(a) * .75
    rows = [];
    for t in np.linspace(0, 1, 9): rx = .092 + (.225 * t); ry = .112 + (.225 * t); r = (rx + ry) / 2; rows.append(c + np.stack([np.sin(a) * rx, -np.cos(a) * ry, br(r, t)], 1))
    b = grid(np.array(rows), closed_v=True, mat='Primary'); b = b if b.normals()[0][:, 2].mean() > 0 else b.flip(); ms += hems(b, .0065, 'Trim', lambda P: np.hypot(P[:, 0], P[:, 1]) > .2, step=.022); sb = b.solidify(.006); ci = sb.normals()[1][:, 2] < -.2; sb.setmat('Secondary', ci); ms.append(sb)
    ax_ = resample([c, c + v3(0, .008, .07), c + v3(.010, .020, .16), c + v3(.020, .055, .25), c + v3(.010, .125, .315), c + v3(-.010, .200, .320), c + v3(-.030, .255, .275)], 30); T, u, w = frames(ax_, up=v3(1, 0, 0)); t = np.linspace(0, 1, 30); R0 = np.interp(t, [0, .10, .25, .45, .65, .85, 1], [.098, .096, .083, .062, .042, .022, .005]); crn = 1 + .10 * np.maximum(0, np.sin(t * 38)) * sstep(.12, .3, t) * (1 - t)
    rows = [ax_[i] + (np.cos(a)[:, None] * u[i] + np.sin(a)[:, None] * w[i] * np.interp(t[i], [0, .3], [1.20, 1.0])) * (R0[i] * crn[i] * (1 + .035 * np.sin(a * 3 + t[i] * 9) * sstep(0, .2, t[i])))[:, None] for i in range(30)]; rows[0] = rows[0] + 0; k = grid(np.array(rows), closed_v=True, mat='Primary').fixout(); ms.append(k)
    rb = []
    for z, o in ((.004, .002), (.006, .008), (.040, .009), (.043, .001)): i = z / .30; q = c + v3(0, .004, z); rb.append(q + np.stack([np.sin(a) * (.099 + o), -np.cos(a) * (.119 + o), .010 * np.cos(a)], 1))
    ms.append(grid(np.array(rb), closed_v=True, mat='Secondary').fixout()); q = c + v3(0, -.128, .036); ms += [x.xf(basis(v3(0, -1, .12))).move(q) for x in (buckle(.034, .028, .0050, 'Metal'), moon(.018, .006, 'Glow'))]
    for sg in (1, -1): d = unit(v3(sg * .50, -.87, .16)); e = c + v3(sg * .066, -.108, .078); ms.append(plate(np.array([(-.034 * sg, .004), (-.012 * sg, -.013), (.016 * sg, -.010), (.034 * sg, .016), (.010 * sg, .009)])[::sg], .012, .002, 'Glow', n_in=1).xf(basis(d, np.cross(UP_, d))).move(e))      # the hat has opinions
    for i, (an, z, r) in enumerate(((35, .10, .016), (-40, .125, .012), (100, .09, .013), (-110, .11, .016), (160, .14, .013), (5, .165, .011), (-75, .19, .010), (70, .19, .010))): d = v3(math.sin(math.radians(an)), -math.cos(math.radians(an)), 0); j = np.argmin(np.linalg.norm(k.V - (c + d * .08 + v3(0, .01, z)), axis=1)); n = k.normals()[0][j]; ms.append(placed(star(r, .003, 'Trim' if i % 3 else 'Glow'), k.V[j] + n * .0005, n))
    e = ax_[-1]; ms += [tube([e, e + v3(-.004, .006, -.03), e + v3(-.004, .004, -.055)], .0020, 5, 'Metal', n=6), moon(.024, .006, 'Metal').xf(basis(v3(1, 0, 0))).move(e + v3(-.007, .004, -.078)), M(*sph_m(e + v3(-.004, .004, -.078), .008), 'Glow')]
    return onhead(ms)
