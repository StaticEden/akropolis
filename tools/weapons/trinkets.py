"""python3 -m weapons.trinkets [id ...] : things worn on the head and back -> assets/models/cosmetics. Origin = the head or chest bone, +Y up, +Z front, metres, fitted on the skull itself."""
import sys, numpy as np
from . import forge
from .forge import *
from human import body, mesh
T_ = {}
def trinket(n):
    def d(f): T_[n] = f; return f
    return d
L = np.linspace; J = body.joints('m'); g3 = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)
_q = mesh.skin('m'); _hd = mesh.W(_q, 'head', 'neck') > .5; HP = g3(_q.p[_hd] - J['head']); EYE = g3(J['eye'] - J['head']); CP = g3(_q.p - J['chest']); TOP = HP[:, 1].max(); C0 = np.array([0, 0, EYE[2] - .083])
def band(y, off, tilt=0., n=72, a0=-180, a1=180):
    """closed path round the skull at height y (from the eyes), tilt = how much lower the back sits; 0 deg = front"""
    a = np.radians(L(a0, a1, n)); ah = np.arctan2(HP[:, 0], HP[:, 2] - C0[2]); rh = np.hypot(HP[:, 0], HP[:, 2] - C0[2]); o = []
    for x in a: yy = EYE[1] + y - tilt * (1 - np.cos(x)) / 2; k = (np.abs(HP[:, 1] - yy) < .014) & (np.abs((ah - x + pi) % (2 * pi) - pi) < .16); o.append([x, yy, (np.sort(rh[k])[-4:].mean() if k.sum() > 3 else np.nan)])
    o = A(o); b = np.isnan(o[:, 2]); o[b, 2] = np.interp(o[b, 0], o[~b, 0], o[~b, 2]); r = o[:, 2]; ker = np.ones(7) / 7; r = np.convolve(np.r_[r[-4:-1], r, r[1:4]], ker, 'valid') if a1 - a0 >= 360 else r; r = r + off; return np.stack([np.sin(o[:, 0]) * r, o[:, 1], C0[2] + np.cos(o[:, 0]) * r], -1)
def outn(P): return un(P - C0 - np.array([0, EYE[1], 0]) * np.array([0, 1, 0]))
def leaf(l, w, bend=.2, k=10): Y = L(0, l, k); s = Y / l; h = w * np.sin(pi * np.clip(s * .94 + .04, 0, 1)) ** .8; return edge(Y, -h, h, .0010 * (1.2 - s), .5, .8, z0=bend * l * s ** 2)
@trinket('glasses_round')
def _():
    q = []; z = EYE[2] + .021; y = EYE[1] - .001
    for s in (1, -1):
        c = np.array([s * EYE[0], y, z]); q.append(('Trim.brass', ring(.0195, .0012, 44, 8, .4).at(*c, r=rot((0, 1, 0), s * 8)))); q.append(('Glow.gem', lathe([(0, 0), (.0187, 0), (.0187, .0006), (0, .0006)], 36).at(*c, r=rot((0, 1, 0), s * 8) @ rot((1, 0, 0), 90)))) if 0 else None
        t = path([c + [s * .0195, .004, -.002], [s * .073, y + .006, EYE[2] - .018], [s * .078, y + .004, EYE[2] - .075], [s * .074, y - .022, EYE[2] - .100]], 26); q.append(('Trim.brass', tube(t, .0010, 6, .4)))
    q.append(('Trim.brass', tube(path([[-EYE[0] + .0185, y + .004, z + .001], [0, y + .010, z + .009], [EYE[0] - .0185, y + .004, z + .001]], 14), .0012, 6, .4))); q.append(('Trim.brass', chainlinks(path([[.076, y - .02, EYE[2] - .095], [.080, y - .09, EYE[2] - .085], [.055, y - .150, EYE[2] - .06]], 34), .0022, .0005))); return q
@trinket('shades_star')
def _():      # slim smoked lenses, dark steel
    q = []; y = EYE[1] + .002; z = EYE[2] + .022
    for s in (1, -1):
        O = A([(-.024, .002), (-.020, -.009), (.004, -.013), (.021, -.006), (.030, .012), (.010, .013), (-.018, .011)]) * [s, 1]; O = O if s > 0 else O[::-1]; c = [s * (EYE[0] + .001), y, z]; R = rot((0, 1, 0), s * 14)
        q.append(('Metal.dark', slab(O, .0016, .0012).at(*c, r=R))); q.append(('Trim.silver', tube(path([[c[0] + s * .027, y + .009, z - .009], [s * .075, y + .008, EYE[2] - .02], [s * .078, y + .004, EYE[2] - .078], [s * .074, y - .018, EYE[2] - .100]], 24), .0014, 6, .5)))
    q.append(('Trim.silver', tube(path([[-.012, y + .009, z + .003], [0, y + .011, z + .007], [.012, y + .009, z + .003]], 10), .0015, 6, .5))); return q
@trinket('cat_ears')
def _():      # open silver filigree on a thin band
    P = band(.072, .012, -.02, 40, -98, 98); P[:, 1] += .035 * np.cos(np.radians(L(-98, 98, 40))) ** 2; q = [('Metal.silver', tube(P, .0024, 8, .4, flat=.6))]
    for s in (1, -1):
        c = np.array([s * .052, TOP - .012, C0[2] + .018]); R = rot((0, 0, 1), -s * 20) @ rot((1, 0, 0), -6)
        o = path([[-.030, 0, 0], [-.027, .034, .004], [-.003, .074, .002], [.026, .032, .004], [.030, 0, 0]], 40); i = path([[-.017, .004, 0], [-.014, .028, .006], [-.002, .050, .004], [.013, .026, .006], [.016, .004, 0]], 30)
        q.append(('Metal.silver', plus(tube(o, .0021, 8, .5), tube(i, .0012, 6, .5), curl((-.004, .016), .010, .002, 200, 560, .0011, 1), curl((.004, .030), .006, .0015, 20, 380, .0010, 1)).at(*c, r=R))); q.append(('Glow.gem', gem(.0032, .006).at(*(c + R @ [0, .063, .003]))))
    return q
@trinket('flower_crown')
def _():      # dark laurel with small bone-white blossoms
    rng = np.random.default_rng(3); P = band(.066, .018, .012, 120); q = [('Fixed.wood', tube(P[:-1], .0022, 6, .2))]; lf = []; fl = []; cn = []
    for i in range(0, 119, 2):
        p = P[i]; n = un(p - [0, p[1], C0[2]]); t = un(P[(i + 1) % 119] - p); sg = 1 if i < 60 else -1; d = un(t * sg * 1.0 + n * rng.uniform(.15, .5) + np.array([0, rng.uniform(-.7, .8), 0])); lf.append(leaf(rng.uniform(.026, .038), rng.uniform(.0055, .008), .25).at(*p, r=frame(d, n)))
    for i in list(range(44, 78, 5)) + [8, 24, 96, 112]:
        p = P[i] + rng.normal(size=3) * .003; n = un(p - [0, p[1], C0[2]] + rng.normal(size=3) * .25); R = frame(n, (0, 1, 0)); k = rng.uniform(.8, 1.25)
        for j in range(5): fl.append(leaf(.013 * k, .0055 * k, .35, 7).at(0, .003, 0, r=rot((0, 1, 0), j * 72) @ rot((1, 0, 0), 62)).at(*p, r=R))
        cn.append(lathe([(.003, 0), (.0035, .003), (0, .0045)], 8, .6).at(*(p + n * .002), r=R))
    return q + [('Fixed.leaf', plus(*lf)), ('Fixed.bone', plus(*fl)), ('Trim.gold', plus(*cn))]
@trinket('headphones')
def _():      # brass listening horns: the Akropolis answer
    P = band(.0, .014, 0, 3, -90, 90); a = L(-90, 90, 40); P = np.stack([np.sin(np.radians(a)) * .088, EYE[1] - .005 + np.cos(np.radians(a)) * (TOP - EYE[1] + .022), C0[2] + 0 * a + .002], -1); q = [('Primary.leather', tube(P, .0075, 10, .3, flat=.35, up=(0, 0, 1))), ('Trim.brass', tube(P + [0, .0035, 0], .0022, 6, .4))]
    for s in (1, -1):
        c = np.array([s * .084, EYE[1] - .012, C0[2]]); R = frame((s, 0, 0)); q += [('Fixed.hide', lathe([(0, -.004), (.030, -.004), (.034, .002), (.030, .010), (0, .010)], 28, .2).at(*c, r=R)), ('Trim.brass', plus(lathe([(.029, .009), (.027, .016), (.016, .022), (.010, .030), (.0095, .036), (0, .036)], 28, .35), ring(.0225, .0016, 32, 6).at(0, .017, 0, r=rot((1, 0, 0), 90))).at(*c, r=R)), ('Glow.gem', gem(.006, .005).at(*(c + [s * .038, 0, 0]), r=R))]
    return q
@trinket('mask_fox')
def _():      # lacquered half mask pushed to the side of the head
    n, m = 26, 26; u, v = np.meshgrid(L(-1, 1, m), L(0, 1, n)); w = .072 * (1 - .55 * (1 - v) ** 2.2); x = u * w; y = -.062 + .125 * v; nose = np.exp(-(u / .33) ** 2) * ss(.62, .10, v) * .034; brow = .006 * np.exp(-((v - .62) / .07) ** 2) * (np.abs(u) > .15); z = -.052 * u ** 2 + nose + brow - .010 * ((v - .5) * 2) ** 2
    e = np.hypot((np.abs(u) - .48) / .26, (v - .52 - .10 * (np.abs(u) - .48)) / .055) < 1; z = z - .010 * e; P = np.stack([x, y, z], -1); sh = grid(P, P[..., :2], .10 + .5 * (np.abs(u) > .96)); bk = grid(P - [0, 0, .003], P[..., :2], .1, flip=True); q = [('Fixed.bone', plus(sh, bk))]
    for s in (1, -1): q.append(('Fixed.bone', edge(L(0, .058, 12), -.017 * (1 - L(0, 1, 12)) ** .8, .017 * (1 - L(0, 1, 12)) ** .8, .004, .5, .6).at(s * .046, .050, -.018, r=rot((0, 0, 1), -s * 14)))); q.append(('Fixed.silk', edge(L(0, .040, 10), -.009 * (1 - L(0, 1, 10)), .009 * (1 - L(0, 1, 10)), .002, .5, 0).at(s * .046, .054, -.0125, r=rot((0, 0, 1), -s * 14)))); q.append(('Fixed.silk', tube(path([[s * .020, .012, .008], [s * .040, .016, -.006], [s * .064, .030, -.034]], 16), L(.0022, .0006, 16), 6, 0))); q += [('Fixed.silk', tube(path([[s * .024, -.028, .012 - k * .004], [s * .056, -.026 + k * .007, -.030]], 10), L(.0013, .0004, 10), 5)) for k in (0, 1, 2)]
    q.append(('Metal.dark', lathe([(.007, 0), (.006, .006), (0, .008)], 12).at(0, -.050, .036, r=rot((1, 0, 0), 90)))); R = rot((0, 1, 0), 64) @ rot((1, 0, 0), -24) @ rot((0, 0, 1), -8); o = [(k, M_.at(.076, EYE[1] + .052, C0[2] + .034, r=R)) for k, M_ in q]; return o + [('Fixed.cord', tube(band(.045, .012, .03, 80)[:-1], .0016, 6))]
@trinket('crown_tiny')
def _():      # a small, very real crown, worn at an angle
    n = 56; a = L(0, 2 * pi, n + 1); pk = np.abs(((a * 8 / (2 * pi)) % 1) - .5) * 2; h = .018 + .022 * pk ** 1.6; r = .047; P = np.stack([np.stack([np.sin(a) * (r + .004 * t), h * t, np.cos(a) * (r + .004 * t)], -1) for t in L(0, 1, 6)], 0); w = grid(P, np.stack([np.broadcast_to(a * r, P.shape[:2]), P[..., 1]], -1), A([.5, .1, .1, .2, .4, .9])[:, None]); i = grid(P * [.965, 1, .965], P[..., :2], .2, flip=True)
    q = [('Trim.gold', plus(w, i, ring(r + .001, .0028, 60, 8).at(r=rot((1, 0, 0), 90)), ring(r + .001, .0016, 60, 8).at(0, .012, 0, r=rot((1, 0, 0), 90)), *[lathe([(0, -.004), (.004, 0), (0, .004)], 10, .7).at(np.sin(x) * (r + .004), .041, np.cos(x) * (r + .004)) for x in np.arange(8) * pi / 4])), ('Glow.gem', plus(*[gem(.0042, .003, 8).at(np.sin(x) * (r + .003), .0065, np.cos(x) * (r + .003), r=frame((np.sin(x), 0, np.cos(x)))) for x in np.arange(8) * pi / 4 + pi / 8]))]
    return [(k, m.at(.022, TOP + .006, C0[2] + .012, r=rot((0, 0, 1), -17) @ rot((1, 0, 0), -4))) for k, m in q]
@trinket('horns_neon')
def _():      # black horns with a molten seam
    q = []
    for s in (1, -1):
        P = path(A([[.042, .062, .040], [.066, .098, .044], [.078, .150, .020], [.062, .205, -.010], [.040, .232, .004]]) * [s, 1, 1] + [0, EYE[1], C0[2]], 60); t = L(0, 1, 60); r = .0165 * (1 - t ** 1.5) ** .8 * (1 + .07 * np.sin(t * 70) * (1 - t)) + .0006; q.append(('Metal.dark', tube(P, r, 16, np.clip(.25 + .6 * t, 0, 1)))); k = slice(6, 52); d = un(np.gradient(P, axis=0)); o = un(np.cross(d, [0, 0, 1.])) * s; q.append(('Glow.gem', tube((P + o * (r * .93)[:, None])[k], (.0022 * (1 - t) + .0004)[k], 6)))
        q.append(('Trim.silver', plus(ring(.0185, .0024, 28, 8).at(*P[3], r=frame(d[3]) @ rot((1, 0, 0), 90)), ring(.0155, .0018, 28, 8).at(*P[10], r=frame(d[10]) @ rot((1, 0, 0), 90)))))
    return q
@trinket('halo_gold')
def _():      # a thin ring of gold and light behind the head
    q = [('Trim.gold', plus(ring(.150, .0024, 96, 8), ring(.122, .0014, 96, 8), *[edge(L(0, .046 if i % 3 == 0 else .024, 8), -.0045 * L(1, .05, 8), .0045 * L(1, .05, 8), .0016 * L(1, .2, 8), .5).at(0, .153, 0).at(r=rot((0, 0, 1), i * 10)) for i in range(36)])), ('Glow.gem', ring(.136, .0010, 96, 6)), ('Trim.gold', plus(*[lathe([(0, -.005), (.0035, 0), (0, .005)], 8, .6).at(0, .136, 0).at(r=rot((0, 0, 1), i * 30 + 15)) for i in range(12)]))]
    return [(k, m.at(0, EYE[1] + .055, C0[2] - .125, r=rot((1, 0, 0), 6))) for k, m in q]
# ---------- back
BY, BZ = .22, CP[(np.abs(CP[:, 0]) < .1) & (np.abs(CP[:, 1] - .22) < .05), 2].min()
def feather(l, w, bend=.12): Y = L(0, l, 16); s = Y / l; h = w * np.minimum(ss(-.05, .25, s), np.sqrt(np.clip(1 - s ** 3.2, 0, 1))); return edge(Y, -h * .62, h, .0022 * (1.15 - s), .38, .45, z0=-bend * l * s ** 2)
def wing(s, span, rows, mat, bone=None, fold=1.):
    """a wing held half open: arm bones, rows of blades fanned from the arm"""
    B = path(A([[.045, 0, 0], [.17, .16, -.10], [.40, .30, -.16], [.62, .20, -.18]]) * span, 40); q = [(bone, tube(B, L(.014, .004, 40) * span, 10, .4))] if bone else []; f = []
    for l0, l1, n, w, z, lo, hi in rows:
        for i in range(n): t = lo + (hi - lo) * i / (n - 1); p = B[int(t * 39)]; an = 200 - 118 * t ** 1.25 * fold; l = l0 + (l1 - l0) * ss(0, .85, t); f.append(feather(l * span, w * span, .10).at(*(p + [0, 0, z + .0012 * i]), r=rot((0, 1, 0), 14) @ rot((0, 0, 1), -an)))
    q.append((mat, plus(*f))); return [(k, m.at(k=np.array([s, 1, 1.])).at(s * .03, BY, BZ - .035)) for k, m in q]
def harness(): return [('Fixed.leather', plus(slab([(-.045, -.07), (.045, -.07), (.055, .05), (0, .09), (-.055, .05)], .008, .004).at(0, BY - .02, BZ - .012))), ('Trim.silver', plus(ring(.028, .003, 36, 8).at(0, BY, BZ - .024), gem(.012, .006, 8).at(0, BY, BZ - .024, r=rot((1, 0, 0), 90))))]
@trinket('wings_feather')
def _(): o = harness(); [o.extend(wing(s, 1.25, [(.30, .62, 17, .030, -.030, .10, 1.), (.20, .40, 17, .030, -.014, .06, .97), (.12, .22, 18, .028, .0, .02, .94), (.07, .11, 18, .022, .012, .0, .92)], 'Fixed.felt', 'Fixed.hide')) for s in (1, -1)]; return o
@trinket('wings_paper')
def _():      # clockwork: brass vanes, dark arms, gears at the root
    o = harness(); gear = lambda r, n: plus(ring(r, r * .16, 48, 8), *[box(r * .18, r * .22, r * .16, .001).at(0, r * 1.18, 0).at(r=rot((0, 0, 1), 360 * i / n)) for i in range(n)], *[box(r * .10, r * 1.8, r * .10, .001).at(r=rot((0, 0, 1), 60 * i)) for i in range(3)])
    for s in (1, -1): o += wing(s, 1.12, [(.26, .56, 11, .030, -.020, .12, 1.), (.15, .27, 11, .030, .004, .06, .95)], 'Trim.brass', 'Metal.dark'); o.append(('Metal.dark', gear(.040, 14).at(s * .085, BY + .03, BZ - .05))); o.append(('Trim.brass', gear(.024, 10).at(s * .130, BY + .085, BZ - .06)))
    return o
@trinket('wings_neon')
def _():      # torn membranes between black finger bones
    o = harness(); rng = np.random.default_rng(2)
    for s in (1, -1):
        R0 = A([.05, 0, 0]); el = A([.24, .30, -.10]); wr = A([.46, .42, -.16]); tips = [A([1.02, .40, -.30]), A([.98, .02, -.34]), A([.74, -.28, -.30]), A([.42, -.36, -.22]), A([.10, -.26, -.08])]; bn = [tube(path([R0, (R0 + el) / 2 + [-.02, .03, 0], el], 16), L(.016, .013, 16), 10, .4), tube(path([el, (el + wr) / 2 + [0, .02, 0], wr], 14), L(.013, .010, 14), 10, .4), edge(L(0, .09, 10), -.008 * L(1, .05, 10), .008 * L(1, .05, 10), .006 * L(1, .1, 10), .5).at(*wr, r=rot((0, 0, 1), -8))]; F = [path([wr if i < 4 else el * .5 + R0 * .5, (wr + t) / 2 + [.02, .05 - .02 * i, .02] if i < 4 else (el + t) / 2 - [.05, .02, 0], t], 26) for i, t in enumerate(tips)]; bn += [tube(f, L(.009, .0015, 26), 8, .5) for f in F]; mb = []
        for f, g in zip(F[:-1], F[1:]):
            v = L(0, 1, 15)[None, :, None]; m_ = f[:, None] * (1 - v) + g[:, None] * v; u = L(0, 1, 26)[:, None]; sc = 1 - (.24 * np.sin(pi * v[0, :, 0])[None] + .05 * np.abs(np.sin(v[0, :, 0] * 19))[None]) * u ** 2; base = (f[0] + g[0]) / 2; m_ = base + (m_ - base) * sc[..., None]; m_[..., 2] -= .035 * np.sin(pi * v[0, :, 0])[None] * u; mb += [grid(m_, m_[..., :2]), grid(m_ - [0, 0, .0015], m_[..., :2], flip=True)]
        o += [('Metal.dark', plus(*bn).at(k=np.array([s, 1, 1.])).at(s * .02, BY, BZ - .03)), ('Glow.membrane', plus(*mb).at(k=np.array([s, 1, 1.])).at(s * .02, BY, BZ - .03))]
    return o
def sheet(w0, w1, h, folds, depth, seed, n=46, m=54, curve=.10):
    """hanging cloth: straight at the top, deepening folds below"""
    r = np.random.default_rng(seed); u, v = np.meshgrid(L(-1, 1, m), L(0, 1, n)); w = w0 + (w1 - w0) * ss(0, 1, v); ph = r.random(4) * 6; z = -curve * (1 - u ** 2) * (1 - v * .4) - depth * ss(.02, .7, v) * (np.sin(u * folds * pi + ph[0] + .5 * np.sin(v * 3 + ph[1])) + .4 * np.sin(u * folds * 2.3 * pi + ph[2])); P = np.stack([u * w, -h * v - .02 * np.cos(u * 9) * v, z - .06 * v], -1); g = (.9 * (v > .985) + .7 * (np.abs(u) > .985)); return grid(P, P[..., :2], g, flip=True), grid(P + [0, 0, .005], P[..., :2], g)
@trinket('cape_star')
def _():      # heavy night-blue wool over one shoulder, silver clasp and stars of thread
    a, b = sheet(.19, .30, .92, 4.2, .020, 4); q = [('Primary.wool', a.at(-.03, BY + .16, BZ - .012, r=rot((0, 0, 1), 5))), ('Secondary.silk', b.at(-.03, BY + .16, BZ - .012, r=rot((0, 0, 1), 5)))]
    n, m = 14, 40; u, v = np.meshgrid(L(-1, 1, m), L(0, 1, n)); an = u * 1.25; r_ = .17 + .10 * v + .008 * np.sin(u * 17 + v * 2) * v; P = np.stack([np.sin(an) * r_ * 1.15 + .02, .200 + BY - .135 * v ** 1.2 - .02 * np.abs(u), -np.cos(an) * r_ * .75 - .005], -1); q.append(('Primary.wool', plus(grid(P, P[..., :2] * 1., .9 * (v > .98), flip=True), grid(P - [0, .004, 0], P[..., :2], 0)))); q.append(('Trim.silver', plus(*[ring(.020, .003, 30, 8).at(s * .165 + .02, BY + .185, .055, r=rot((0, 1, 0), s * 30)) for s in (1, -1)], *[star_(.012, (s * .165 + .02, BY + .185, .058)) for s in (1, -1)], chainlinks(path([[-.145, BY + .180, .062], [.02, BY + .135, .115], [.185, BY + .180, .062]], 26), .0055, .0013)))); return q
def star_(R, c): O = np.stack([[np.sin(i * pi / 4) * (R if i % 2 == 0 else R * .4), np.cos(i * pi / 4) * (R if i % 2 == 0 else R * .4)] for i in range(8)])[::-1]; return slab(O, .003, .002).at(*c)
@trinket('frog_pack')
def _():      # traveller's pack: worn leather, bedroll, lantern
    y, z = BY - .10, BZ - .085; q = [('Fixed.leather', plus(box(.30, .34, .13, .022).at(0, y, z), box(.31, .15, .145, .018).at(0, y + .115, z - .002))), ('Fixed.suede', plus(box(.12, .13, .05, .014).at(-.075, y - .07, z - .085), box(.12, .13, .05, .014).at(.075, y - .07, z - .085), box(.055, .17, .10, .014).at(.175, y - .04, z), box(.055, .17, .10, .014).at(-.175, y - .04, z)))]
    rl = lathe([(0, -.23), (.055, -.23), (.062, -.222), (.062, .222), (.055, .23), (0, .23)], 30, .15).at(0, y + .245, z, r=rot((0, 0, 1), 90)); q.append(('Fixed.wool', rl)); q.append(('Fixed.hide', plus(*[ring(.0635, .006, 34, 6).at(x, y + .245, z, r=rot((0, 1, 0), 90)) for x in (-.13, .13)], *[box(.022, .40, .006, .002).at(x, y - .0, z - .077) for x in (-.075, .075)])))
    q.append(('Trim.brass', plus(*[ring(.012, .002, 20, 6).at(x, y + .035, z - .083) for x in (-.075, .075)], *[lathe([(0, 0), (.006, .001), (0, .004)], 10).at(x, y - .03, z - .112, r=rot((1, 0, 0), -90)) for x in (-.075, .075)]))); c = (.225, y - .16, z); q += [('Trim.brass', plus(lathe([(0, -.045), (.026, -.045), (.028, -.038), (.022, -.034), (0, -.034)], 16, .4), lathe([(0, .055), (.010, .050), (.026, .034), (.028, .028), (0, .028)], 16, .4), ring(.013, .0018, 20, 6).at(0, .066, 0), *[tube(path([[np.cos(a) * .023, -.036, np.sin(a) * .023], [np.cos(a) * .023, .030, np.sin(a) * .023]], 4), .0016, 6) for a in np.arange(6) * pi / 3]).at(*c)), ('Glow.gem', lathe([(0, -.028), (.013, -.020), (.016, 0), (.011, .018), (0, .026)], 14).at(*c))]; return q
@trinket('balloon_bunch')
def _():      # a folded glider: ash spars, waxed canvas, brass fittings
    q = harness(); sp = []; cv = []
    for s in (1, -1):
        for i, (a, l) in enumerate([(10, .86), (22, .78), (34, .66)]): d = rot((0, 0, 1), s * a) @ A([0, -1, 0]); p0 = A([s * .035, BY + .26, BZ - .05 - .012 * i]); sp.append(tube(np.stack([p0 - d * .26, p0 + d * l * .5, p0 + d * l], 0) if 0 else path([p0 - d * .20, p0 + d * l * .5, p0 + d * l], 12), L(.0085, .006, 12), 10, .4))
        n, m = 18, 26; u, v = np.meshgrid(L(8, 36, m), L(0, 1, n)); an = np.radians(u) * s; l = -.16 + .92 * v - .10 * ((u - 8) / 28) * v; P = np.stack([s * .035 + np.sin(an) * l, BY + .26 - np.cos(an) * l, BZ - .075 + .014 * np.sin(u * 1.35) * (.3 + v)], -1); cv += [grid(P, P[..., :2], .8 * (v > .97), flip=s < 0), grid(P - [0, 0, .003], P[..., :2], .8 * (v > .97), flip=s > 0)]
    q += [('Fixed.wood', plus(*sp)), ('Primary.linen', plus(*cv)), ('Trim.brass', plus(lathe([(0, -.03), (.026, -.026), (.030, 0), (.026, .026), (0, .03)], 24, .3).at(0, BY + .27, BZ - .06, r=rot((1, 0, 0), 90)), ring(.034, .003, 36, 8).at(0, BY + .27, BZ - .06))), ('Fixed.cord', plus(tube(path([[-.30, BY - .33, BZ - .085], [0, BY - .36, BZ - .06], [.30, BY - .33, BZ - .085]], 20), .003, 6)))]; return q
if __name__ == '__main__':
    forge.OUT = forge.OUT.replace('/weapons/', '/cosmetics/')
    for n in sys.argv[1:] or T_: forge.save(n, T_[n]())
