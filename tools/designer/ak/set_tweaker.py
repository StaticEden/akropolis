from .gearlib import *
from .set_ragged import tw, flap, tassel, torn, tear, patch
from .set_ronin import sph_m
PAL['tweaker'] = dict(Primary=m_('#c4602a', .55, detail='quilt', scale=.17, nstr=1.5), Secondary=m_('#4d6078', .9, detail='denim', scale=.10), Metal=m_('#8d8a84', .4, .9, detail='scratch', scale=.12), Trim=m_('#cfc2a4', .95, detail='weave', scale=.07, nstr=1.3), Glow=m_('#c6ff5e', .3, emit='#9dff2e', estr=2.8))
def vial(L=.055, r=.0095, mat='Glow'): return [lathe([(.0, 0), (r * .8, .001), (r, .006), (r, L * .62), (r * .5, L * .76), (r * .5, L * .86), (.0, L * .87)], 9, mat), lathe([(r * .62, L * .82), (r * .66, L * .84), (r * .66, L * 1.02), (.0, L * 1.04)], 8, 'Metal')]
def hang(ms, p, tilt=(0, 0, -1), n=(0, -1, 0)): z = unit(-A(tilt, float)); return [m.xf(basis(z)).move(A(p) - z * .05) for m in ms]
@piece('tweaker', 'body')
def _():
    ms = [skin_arms(-.4), skin_torso(lambda c: (c[:, 2] > 1.30))]
    tank = lambda P: .006 + .0035 * fold(P, (.35, .1, 1), 10, 1, .8, 6); t = sheet(body, tank, [lambda P: arm_hole(P, .118, .105), neckline(.135, .060, .05, 1.452, 1.2, .010), lambda P: P[:, 2] - (.90 + .05 * noise(P * v3(1, 1, 0), 14, 2) - .045 * (P[:, 0] > .03))], (symaxis(.22, .0145), axis(-.19, .20, .0145), axis(.84, 1.52, .0165)), 'Trim', .6); t.tint(lambda P: 1 - np.clip(sstep(.12, .45, fbm(P, 9, 3, 8)) * .55 + .3 * sstep(1.1, .95, P[:, 2]), 0, .7)[:, None] * A([.35, .55, .9])); ms.append(t.solidify(.003))
    # puffer vest: fat horizontal baffles, open front, one side torn with stuffing
    pf = lambda P: .024 + .030 * np.abs(np.sin((P[:, 2] - .985 + .012 * noise(P, 9, 1)) * np.pi / .072)) ** .62 + .005 * noise(P, 26, 3)
    op = lambda P: np.where(P[:, 1] < 0, np.abs(P[:, 0] + .004) - (.040 + .16 * np.maximum(0, P[:, 2] - 1.30) + .12 * np.maximum(0, 1.20 - P[:, 2])), .05)
    v = sheet(body, pf, [lambda P: arm_hole(P, .165, .100), op, lambda P: 1.505 - P[:, 2] + .3 * np.maximum(0, .07 - np.abs(P[:, 0])) * 0, lambda P: P[:, 2] - (1.02 + .03 * (P[:, 0] < 0))], (symaxis(.27, .0135), axis(-.24, .24, .0135), axis(.97, 1.57, .0125)), 'Primary', .7); v.W = laplace(R.weights(v.V, 'trunk'), v.F, 5, .5); ms += hems(v, .0075, 'Secondary') + [v.solidify(.007)]
    a = np.linspace(np.radians(38), np.radians(322), 26); col = [];                                                     # high floppy collar
    for u in np.linspace(0, 1, 7): r = .092 + .020 * u + .012 * np.abs(np.sin(u * np.pi * 2)) ; col.append(np.stack([np.sin(a) * r * 1.08, -np.cos(a) * r * .95 + .022, 1.488 + .085 * u + .012 * np.sin(a * 3) * u + .022 * (1 + np.cos(a)) * -1 * u], 1))
    c = grid(np.array(col), mat='Primary'); c = c if (c.normals()[0] * (c.V - v3(0, .02, 1.5)) * v3(1, 1, 0)).sum() > 0 else c.flip(); ms += [tw(x) for x in hems(c, .008, 'Secondary') + [c.solidify(.012)]]
    pv = lambda P: body(P) - pf(P); 
    for i, (x, z) in enumerate(((-.115, 1.13), (-.135, 1.155), (-.12, 1.175))): p, n = at(pv, (x, -.4, z), (0, 1, 0)); ms.append(tw(strand([p - n * .01, p + n * .018 + v3(.012 * (i - 1), 0, .006), p + n * .026 + v3(.02 * (i - 1), 0, -.018)], .013, 6, 6, .9, mat='Trim', tip=.5)))
    ms.append(tw(patch(pv, (.100, -.4, 1.12), (0, 1, 0), .032, .3, 'Secondary')))
    # bandolier of mystery vials
    path = [(-.120, .075, 1.45), (-.105, -.02, 1.525), (-.070, -.12, 1.40), (.02, -.14, 1.24), (.120, -.09, 1.09), (.145, .02, 1.04), (.06, .13, 1.12), (-.06, .13, 1.30)]; fv = lambda P: np.minimum(body(P) - .040, pv(P)) ; r = ribbon(fv, path, .017, .006, 'Secondary', 56, closed=True); ms.append(tw(r))
    C = resample(np.r_[path, path[:1]], 60)
    for i, k in enumerate((15, 18, 21, 24, 27, 30)): p, n = at(fv, C[k]); d = unit(C[k + 1] - C[k - 1]); up = unit(np.cross(n, d)); up = up if up[2] > 0 else -up; g = vial(.062 - .004 * (i % 2), .0105, 'Glow' if i % 3 else 'Primary'); B = np.stack([np.cross(up, n), n, up], 1); ms += [tw(m.xf(B if np.linalg.det(B) > 0 else B * v3(-1, 1, 1)).move(p + n * .016 - up * .026)) for m in g]; ms.append(tw(ribbon(lambda P: fv(P), [p - d * .012, p, p + d * .012], .008, .026, 'Trim', 6)))
    for x, z, rr in ((-.10, 1.36, .015), (.105, 1.395, .012), (.085, 1.375, .009)): p, n = at(pv, (x, -.4, z), (0, 1, 0)); ms.append(tw(placed(disc(rr, .005, 'Metal' if x < 0 else 'Glow', 14), p, n)))
    ms += [spiral(lambda P: arm(sym(P)), mx(S_ + ADIR * .13), mx(S_ + ADIR * .20), 2.6, .017, .0045, 'Trim', seed=4), ringm(lambda P: arm(sym(P)), E_ + FD * .10, FD, .006, .005, 'Glow', 20, r=.1), ringm(lambda P: arm(sym(P)), E_ + FD * .125, FD, .004, .005, 'Metal', 20, r=.1)]; return ms
@piece('tweaker', 'hands')
def _():
    g = hand_mesh(.0022, 'Secondary', .5); H = R.hand_local(g.centers(), 1); cut_ = (H[:, 0] < .108) & ~((H[:, 1] > .050) & (H[:, 0] > .070)); g.keep(cut_); h = skin_hands(); ms = [h, g, g.mirror()]; fr = np.stack([HD, HF, HN], 1)
    f = lambda P: smin(hand(sym(P)), arm(sym(P)), .01); ms += both(ringm(f, W_ - FD * .012, FD, .012, .006, 'Trim', 24, r=.08)); ms.append(spiral(f, mx(W_ - FD * .02), mx(W_ - FD * .10), 3.2, .017, .005, 'Trim', r=.09, seed=8))
    ms += [ringm(f, W_ - FD * z, FD, .004, .006, m, 22, r=.08) for z, m in ((.035, 'Glow'), (.047, 'Metal'), (.060, 'Primary'))]
    for i, m in ((0, 'Glow'), (2, 'Metal')): q = fpts(i)[0]; c = W_ + fr @ ((q[0] + q[1]) / 2 + (q[1] - q[0]) * .12); d = fr @ unit(q[1] - q[0]); a = np.arange(12) / 12 * 6.283; B = basis(d); k = tube(c + (np.cos(a)[:, None] * B[:, 0] + np.sin(a)[:, None] * B[:, 1]) * .0112, .0030, 5, m, closed=True); ms += [k, k.mirror()]
    return ms
@piece('tweaker', 'legs')
def _():
    f0 = lambda P: .018 + .030 * sstep(.90, .35, P[:, 2]) + .009 * fold(P, (.15, .1, 1), 10, 1, .8, 9) * (.4 + 1.0 * np.exp(-((P[:, 2] - .47) / .09) ** 2) + 1.1 * np.exp(-((P[:, 2] - .20) / .08) ** 2)); knee = lambda P: np.linalg.norm((P - v3(.108, -.075, .50)) * v3(1, .8, 1.35), axis=1) - .042 - .008 * noise(P, 60, 3)
    t = trousers(f0, .115, .975, 'Secondary', t=0, hemf=lambda P: .27 * (P[:, 0] < 0) + .02 * noise(P, 40, 1)); t.cut(knee); e = hems(t, .0045, 'Trim', lambda P: P[:, 2] < .7); ms = e + [t.solidify(.004), skin_legs(.0, .60)]
    c = ringm(lambda P: leg(sym(P)), mx(v3(.106, .0, .385)), (0, 0, 1), .024, .046, 'Secondary', 30, r=.2, prof='round'); ms.append(c)
    for i in range(7): z = .47 + i * .011; x = .108 + np.linspace(-.034, .034, 7); p = march(lambda P: leg(P) - .012, np.stack([x, np.full(7, -.3), z + .004 * np.sin(np.arange(7) * 2 + i)], 1), np.tile(v3(0, 1, 0), (7, 1))); ms.append(tube(p, .0014, 4, 'Trim'))
    for s, z in ((1, .72), (-1, .66)):      # cargo pockets
        q = lambda P: body(P) - f0(P); p, n = at(q, (s * .4, -.01, z), (-s, 0, 0)); m = plate(outline([(-.045, -.05), (.045, -.05), (.048, .05), (-.048, .05)], 24), .024, .006, 'Secondary', dome=.006); k = plate(outline([(-.049, .020), (.049, .020), (.050, .056), (-.050, .056)], 24), .031, .004, 'Primary' if s > 0 else 'Trim'); b = stud(.007, .005).move((0, .030, .031)); g = [m, k, b] + ([x.xf(basis((0, .12, 1)) ).xf(np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T).move((dx, .062, .012)) for dx in (-.02, .012) for x in vial(.05, .009)] if s > 0 else [])
        for x in g: placed(x, p - n * .008, n); x.bind(**{'upper_leg_' + ('L' if s > 0 else 'R'): 1}); ms.append(x)
    ms.append(ribbon(lambda P: body(P) - f0(P), [(-.085, -.12, .70), (-.13, -.05, .66), (-.10, -.11, .60)], .016, .003, 'Trim', 10)); f = lambda P: body(P) - .010
    for dz in (0, .017): q = ring_pts(f, .950 + dz, 56, tilt=.010); n = unit(grad(f, q, 3e-3)); ms.append(tw(rope(np.r_[q, q[:1]] + np.r_[n, n[:1]] * .008, .0088, 'Trim')))
    p, n = at(f, (-.06, -.4, .955), (0, 1, 0)); r = rope(resample([p + n * .014, p + v3(-.02, -.018, -.06), p + v3(-.012, -.016, -.16)], 16), .008, 'Trim'); r.mode = 'skirt'; ms.append(r); return ms
@piece('tweaker', 'feet')
def _():
    b, s = boot(.27, .003, 'Primary', extra=lambda P: .006 * np.abs(np.sin(P[:, 2] * 60)) * sstep(.10, .14, P[:, 2]), sole_t=.026); f = lambda P: shoe(sym(P)); L = [b, s, ringm(f, (.107, .03, .262), (0, .15, 1), .014, .010, 'Trim', 26, r=.13)]
    for i in range(5): z = .075 + i * .034; y = np.interp(z, [.07, .12, .25], [-.075, -.035, -.022]); L.append(tube([v3(.085, y + .004, z), v3(.107, y - .018, z + .008 * (-1) ** i), v3(.131, y + .004, z + .004)], .0042, 5, 'Trim', n=7))
    ms = [m for m in L]; [m.w() for m in ms]
    # right foot: sock and a stolen sandal
    g = lambda P: foot(P * v3(-1, 1, 1)); sk = cloth(lambda P: smin(foot(P * v3(-1, 1, 1)), ell(P, (-.114, -.165, .020), (.045, .045, .017)), .02), lambda P: .004 + .0028 * np.abs(np.sin(P[:, 2] * 110)) * sstep(.10, .13, P[:, 2]), [lambda P: .235 - P[:, 2], lambda P: -P[:, 0] - .001], (axis(-.20, -.02, .0095), axis(-.235, .12, .0100), axis(-.01, .27, .0115)), t=.0025, mat='Trim', dec=.5); sk.tint(lambda P: 1 - .45 * sstep(.05, .0, P[:, 2])[:, None] * A([.6, .8, 1])); so = sole(.022, .008, 'Secondary').mirror(); ms += [sk, so]
    for c, n, m in (((-.115, -.085, .03), (-.2, 1, .3), 'Secondary'), ((-.108, .02, .055), (0, .9, -.6), 'Secondary')): r = ringm(g, c, n, .013, .0085, m, 26, r=.13); r.V[:, 2] = np.maximum(r.V[:, 2], .0); ms.append(r)
    ms += [skin_legs(.0, .36).keep(np.ones(1, bool)[[0] * 0]) if False else None]; toe = M(*sph_m(v3(-.090, -.212, .024), (.013, .016, .011)), 'Skin'); ms.append(toe); return [m for m in ms if m is not None]
@piece('tweaker', 'head')
def _():
    f = skull; rib = lambda P: np.abs(np.sin(np.arctan2(P[:, 0], P[:, 1] - .02) * 22)); o = lambda P: .011 + .0035 * rib(P) + .022 * sstep(.20, .27, P[:, 2] - CH[2]) + .010 * noise(P, 16, 4) * sstep(.17, .22, P[:, 2] - CH[2]); ln = lambda P: (P[:, 2] - CH[2]) - (.160 + .12 * P[:, 0] + .02 * sstep(.02, -.07, P[:, 1]) - .040 * sstep(.0, .09, P[:, 1])); b = cloth(f, o, ln, headg(zlo=.06, zhi=.33, st=.0085), t=.005, mat='Trim', dec=.65); b.setmat('Primary', b.centers()[:, 2] - CH[2] > .222); ms = [b]
    a = np.arange(44) / 44 * 2 * np.pi; D = np.stack([np.sin(a), -np.cos(a), 0 * a], 1)                      # cuff
    rows = []
    for dz, w in ((-.004, .010), (-.006, .019), (.010, .023), (.026, .021), (.030, .012)): z = CH[2] + .164 + .12 * .085 * np.sin(a) + .010 * (np.cos(a)) - .020 * (1 - np.cos(a)) * .5 + dz; p = march(f, D * .3 + v3(0, .01, 0) + np.c_[0 * a, 0 * a, z], -D); rows.append(p + D * (w + .002 * np.abs(np.sin(a * 22)))[:, None])
    ms.append(grid(np.array(rows), closed_v=True, mat='Trim').fixout())
    # crinkled foil lining sticking out, and a foil antenna
    ms.append(fold_foil(f)); ms.append(tube([CH + v3(.02, .02, .265), CH + v3(.035, .03, .31), CH + v3(.015, .035, .345), CH + v3(.045, .03, .385)], [.006, .005, .004, .002], 6, 'Metal', n=14)); ms.append(M(*sph_m(CH + v3(.046, .03, .392), .012), 'Glow'))
    # mismatched goggles pushed up on the brow
    g = lambda P: f(P) - .024; q = ring_pts(g, CH[2] + .205, 40, tilt=.020); ms.append(ribbon(g, q, .010, .003, 'Secondary', 44, closed=True))
    for s, r, m in ((1, .031, 'Glow'), (-1, .025, 'Primary')): p, n = at(g, CH + v3(s * .034, -.4, .212), (0, 1, 0)); n = unit(n + v3(0, -.5, -.05)); ms += [placed(x, p + n * .004, n) for x in (lathe([(r * .9, -.012), (r * 1.08, .0), (r * 1.12, .016), (r * 1.02, .020), (r * .90, .018), (r * .88, .012)], 18, 'Metal'), lathe([(r * .92, .010), (r * .6, .0165), (.0002, .019)], 18, m))]
    ms.append(tube([CH + v3(-.012, -.128, .222), CH + v3(0, -.138, .222), CH + v3(.012, -.128, .222)], .005, 6, 'Metal', n=6))
    for i, (x, an) in enumerate(((-.034, .5), (-.030, -.7))): p = CH + v3(x, -.1435, .213); d = v3(math.cos(an), 0, math.sin(an)); ms.append(tube([p - d * .012, p + d * .012], .0011, 4, 'Metal', n=3))
    return onhead(ms)
def fold_foil(f):
    a = np.linspace(np.radians(-75), np.radians(48), 34); D = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); rs = np.random.RandomState(4); rows = []
    for dz, w, j in ((.004, .009, 0), (-.008, .013, .004), (-.018, .012, .010)): z = CH[2] + .160 + .0102 * np.sin(a) + .010 * np.cos(a) + dz + j * (rs.rand(34) - .5) * 1.6; p = march(f, D * .3 + v3(0, .01, 0) + np.c_[0 * a, 0 * a, z], -D); rows.append(p + D * (w + j * rs.rand(34))[:, None])
    m = grid(np.array(rows), mat='Metal'); m = m if (m.normals()[0] * np.tile(D, (3, 1))).sum() > 0 else m.flip(); m.sharp[:] = 15; return m.solidify(.0015)
