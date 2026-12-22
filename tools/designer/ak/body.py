"""Anatomy as signed distance fields: body shared by all races, race-dependent heads, hands, feet."""
import numpy as np
from .core import *
from .rig import J, HD, HF, HN, ADIR, mx
X = v3(1, 0, 0)
def sym(P): return np.abs(P[:, 0])[:, None] * v3(1, 0, 0) + P * v3(0, 1, 1)
# ---- lofts. rows: t, uNeg, uPos, vNeg(front), vPos(back), cu, cv
_z0, _z1 = .84, 1.50
def _T(rows): return [[(z - _z0) / (_z1 - _z0), a, a, f, b, 0, cy] for z, a, f, b, cy in rows]
TORSO = Loft((0, 0, _z0), (0, 0, _z1), X, _T([(.84, .126, .078, .083, .01), (.90, .145, .090, .099, .008), (.96, .146, .091, .098, .006), (1.02, .133, .086, .084, .004), (1.09, .115, .079, .073, .002), (1.16, .112, .080, .076, .002), (1.24, .126, .089, .088, .004), (1.32, .143, .097, .097, .006), (1.39, .148, .090, .098, .010), (1.44, .126, .066, .082, .014), (1.475, .084, .047, .058, .018), (1.50, .050, .040, .044, .02)]), 2.35)
UARM = Loft(J['shoulder'], J['elbow'], (0, -1, 0), [[-0.1, 0.042, 0.042, 0.0386, 0.0386, 0, 0], [0, 0.047, 0.0454, 0.042, 0.0437, 0, 0], [0.22, 0.042, 0.042, 0.037, 0.0386, 0, 0.003], [0.5, 0.0412, 0.037, 0.0336, 0.0353, 0, 0.002], [0.8, 0.0344, 0.0311, 0.0294, 0.0311, 0, 0], [1, 0.0336, 0.0302, 0.0286, 0.0311, 0, 0], [1.06, 0.0302, 0.0286, 0.0269, 0.0286, 0, 0]])
FARM = Loft(J['elbow'], J['wrist'], (0, -1, 0), [[-0.06, 0.0317, 0.0299, 0.0299, 0.0299, 0, 0], [0, 0.0343, 0.0317, 0.0317, 0.0326, 0, 0], [0.2, 0.0378, 0.0361, 0.0326, 0.037, 0, 0.002], [0.45, 0.0334, 0.0317, 0.029, 0.0317, 0, 0.001], [0.75, 0.0264, 0.0246, 0.022, 0.0229, 0, 0], [1, 0.0262, 0.0253, 0.0193, 0.0193, 0, 0], [1.08, 0.0267, 0.0267, 0.0184, 0.0184, 0, 0]])
THIGH = Loft(J['hip'] + v3(0, 0, .03), J['knee'], X, [[0, 0.076, 0.0627, 0.0817, 0.0874, 0, 0.004], [0.18, 0.0753, 0.0668, 0.0819, 0.0847, 0, 0.002], [0.42, 0.0678, 0.0669, 0.0743, 0.0743, 0, 0], [0.7, 0.0549, 0.0549, 0.0604, 0.0586, 0, 0], [0.9, 0.0471, 0.048, 0.0507, 0.0507, 0, 0], [1, 0.045, 0.0468, 0.0486, 0.0486, 0, 0], [1.06, 0.0431, 0.0449, 0.0449, 0.0449, 0, 0]])
SHIN = Loft(J['knee'], J['ankle'], X, [[-0.05, 0.0441, 0.045, 0.0468, 0.045, 0, 0], [0.05, 0.0423, 0.0441, 0.045, 0.0468, 0, 0], [0.24, 0.0477, 0.0477, 0.0405, 0.0594, 0, 0.004], [0.42, 0.0441, 0.0441, 0.0369, 0.0549, 0, 0.003], [0.65, 0.0333, 0.0333, 0.0306, 0.0387, 0, 0], [0.85, 0.0279, 0.0279, 0.0288, 0.0306, 0, 0], [1, 0.0297, 0.0288, 0.0306, 0.0306, 0, 0], [1.08, 0.0297, 0.0288, 0.0306, 0.0324, 0, 0]])
def torso(P):
    q = sym(P); d = TORSO(P)
    d = smin(d, cone(P, (0, .026, 1.44), (0, .016, 1.60), .0425, .0405), .028)
    d = smin(d, cone(q, (.022, .032, 1.525), (.146, .018, 1.467), .020, .026), .045)                 # traps
    d = smin(d, ell(q, (.066, -.058, 1.345), (.074, .036, .062)), .035)                               # pecs
    d = smin(d, ell(q, (.104, .040, 1.290), (.042, .046, .100)), .035)                                 # lats
    d = smin(d, ell(q, (.080, .062, .925), (.080, .080, .088)), .03)                                  # glutes
    d = smin(d, cone(q, (.018, -.042, 1.448), (.146, -.010, 1.474), .007, .008), .018)               # clavicle
    d = smin(d, cone(q, (.015, -.022, 1.462), (.044, .026, 1.600), .007, .009), .022)
    d = ssub(d, cone(P, (0, .122, 1.02), (0, .134, 1.38), .010), .022)                               # spine groove
    d = ssub(d, ell(P, (0, -.060, 1.462), (.014, .016, .018)), .012)                                  # sternal notch
    return d
def arm(P):
    q = P; S = J['shoulder']; d = UARM(q)
    d = smin(d, ell(q, S + v3(.006, 0, -.008), (.046, .051, .056)), .026)                             # deltoid
    d = smin(d, ell(q, S + ADIR * .145 + v3(.006, -.020, .006), (.031, .022, .050), basis(ADIR)), .025)# biceps
    d = smin(d, ell(q, S + ADIR * .13 + v3(-.004, .026, 0), (.028, .022, .070), basis(ADIR)), .025)     # triceps
    d = smin(d, FARM(q), .016); d = smin(d, sph(q, J['elbow'] + v3(-.006, .022, -.006), .021), .016)  # olecranon
    return d
def leg(P):
    d = smin(THIGH(P), SHIN(P), .018)
    d = smin(d, ell(P, J['knee'] + v3(0, -.034, .004), (.026, .018, .032)), .022)                     # patella
    d = smin(d, ell(P, (.098, -.045, .66), (.052, .040, .13)), .025)
    d = smin(d, sph(P, J['ankle'] + v3(.026, .006, 0), .012), .014); d = smin(d, sph(P, J['ankle'] + v3(-.026, 0, .005), .012), .014)
    d = smin(d, cone(P, (.108, .044, .11), (.106, .048, .22), .012, .013), .03)                       # achilles
    return d
TOES = [(.088, -.196, .0155), (.108, -.200, .0115), (.123, -.193, .0108), (.136, -.183, .0100), (.148, -.169, .0092)]
def foot(P):
    d = smin(cone(P, (.108, .046, .034), (.106, -.02, .046), .033, .031), cone(P, (.104, -.03, .044), (.104, -.105, .026), .031, .024), .02)
    d = smin(d, cone(P, (.118, .03, .024), (.130, -.105, .020), .024, .019), .02); d = smin(d, leg(P), .02)
    d = smin(d, cone(P, (.108, .05, .10), (.108, .055, .04), .020, .024), .02); d = smin(d, sph(P, J['ankle'] + v3(.028, .004, 0), .012), .012); d = smin(d, sph(P, J['ankle'] + v3(-.028, -.004, .006), .012), .012)
    t = None
    for i, (x, y, r) in enumerate(TOES):
        e = chain(P, [(x * .5 + .058 + i * .001, -.105, .019), (x, y + .028, r + .006), (x, y, r)], [.013, r * .95, r], .004); t = e if t is None else smin(t, e, .002)
    d = smin(d, t, .012); return smax(d, .001 - P[:, 2], .006)
# ---- hand in local frame (d along hand, f thumb side, n palm normal)
FING = [(.030, .076, .0092, .10), (.0095, .086, .0095, .02), (-.0110, .080, .0091, -.05), (-.0300, .062, .0080, -.13)]
def fpts(i, curl=.36):
    f0, L, r, sp = FING[i]; p = v3(.084 - abs(f0 - .005) * .18, f0, 0); a = curl * .45 + i * .03; pts = [p]
    for l, da in ((.44, 0), (.31, curl), (.25, curl * .8)):
        a += da; p = p + L * l * v3(np.cos(a) * np.cos(sp), np.cos(a) * np.sin(sp), np.sin(a)); pts.append(p)
    return pts, r
def hand_l(Q, fat=0.0):
    c = lambda a, b, r1, r2: cone(Q, a, b, r1 + fat, r2 + fat)
    d = c((-.02, 0, 0), (.015, 0, 0), .023, .024); w = Q * v3(1, 1, 1.0)
    d = smin(d, box(Q, (.050, .000, .000), (.043 + fat, .039 + fat, .0135 + fat), .0125 + fat), .018)
    d = smin(d, ell(Q, (.040, .026, .010), (.034 + fat, .018 + fat, .015 + fat)), .014)                                # thenar
    d = smin(d, ell(Q, (.040, -.024, .008), (.034 + fat, .014 + fat, .013 + fat)), .012)
    F = None
    for i in range(4):
        pts, r = fpts(i); r += fat; k0 = pts[0] - v3(.010, 0, -.001); e = chain(Q, [k0] + pts, [r * 1.06, r * 1.06, r, r * .93, r * .80], .003)
        e = smin(e, sph(Q, pts[1] - v3(0, 0, .0012), r * .98), .004); F = e if F is None else np.minimum(F, e)
        d = smin(d, sph(Q, pts[0] - v3(0, 0, .004), r * .9), .008)
    d = smin(d, F, .006)
    T = [v3(.012, .024, .008), v3(.040, .046, .016), v3(.070, .056, .021), v3(.093, .055, .025)]
    return smin(d, chain(Q, T, [.0135 + fat, .0118 + fat, .0100 + fat, .0082 + fat], .004), .010)
def hand(P):
    q = P - J['wrist']; return hand_l(np.stack([q @ HD, q @ HF, q @ HN], 1))
def body(P):
    """whole body without head, hands, toes: base surface for clothing"""
    q = sym(P); d = torso(P); d = smin(d, arm(q), .030); L = leg(q); d2 = smin(torso(P), 1e3, 0) if False else None
    d = smin(d, L, .035); return smax(d, -1, 0) if False else d
def body_foot(P): q = sym(P); return np.where(P[:, 2] < .40, foot(q), body(P))
def body_hand(P): q = sym(P); return smin(body(P), hand(q), .010)

# ---------------------------------------------------------------- heads
CH = v3(0, 0, 1.545); MZ = .0565
HP0 = dict(jaw=.97, jawh=0., cheek=1., nosew=.94, nosel=.84, noseup=0., browr=1., eyez=.124, eyex=.0325, tilt=.0008, open=1.12, lip=1., chin=1., eyey=-.0685, muzzle=0.)
def eye_open(ex, dz, h):
    """almond, >0 outside; ex measured from eye centre outward"""
    ex = ex / .0170; w = np.clip(1 - ex ** 2, 0, 1); up = (.0078 * w ** .62 * (1 - .10 * ex)) * h['open']; lo = -(.0052 * w ** .75) * h['open']; c = ex * h['tilt'] * 1.6
    return np.maximum(np.maximum(dz - c - up, lo - dz + c), (np.abs(ex) - 1) * .013)
ER = .0160
def head(P, h=HP0):
    Q = P - CH; q = sym(Q); x, y, z = q.T; ez, ex, ey = h['eyez'], h['eyex'], h['eyey']
    d = ell(Q, (0, .020, .163), (.077, .098, .094)); d = smin(d, ell(Q, (0, -.016, .168), (.064, .064, .060)), .03)
    jw = h['jaw']; f = Loft((0, 0, 0), (0, 0, .15), X, [[t / .15, w * (jw if t < .09 else 1), w * (jw if t < .09 else 1), fr, bk, 0, -.02] for t, w, fr, bk in [(0, .012, .050, .03), (.012, .021, .058, .035), (.030, .034, .0575, .05), (.050, .047, .060, .06), (.075, .056, .061, .07), (.100, .063, .058, .07), (.125, .067, .054, .07), (.150, .067, .056, .07)]], 2.2)
    d = smin(d, f(Q), .022)
    d = smin(d, chain(q, [(.011, -.056, .012), (.043 * jw, .000, .042 + h['jawh']), (.060, .022, .085)], [.012, .013, .012], .01), .020)
    d = smin(d, ell(q, (.043 * h['cheek'], -.049, .098), (.026, .024, .015)), .030)
    d = smin(d, ell(Q, (0, -.070, .013), (.018 * h['chin'], .014 * h['chin'], .014)), .014)
    m_ = P[:, 2] < 1.62
    if m_.any(): d = d.copy(); d[m_] = smin(d[m_], torso(P[m_]), .022)
    d = ssub(d, ell(q, (ex + .001, -.098, ez - .001), (.026, .020, .0165)), .016)                                                         # sockets
    d = smin(d, chain(q, [(.010, -.078, ez + .0165), (.030, -.0775, ez + .0225), (.054, -.058, ez + .0165)], [.0062 * h['browr'], .0066 * h['browr'], .006], .006), .013)
    d = ssub(d, ell(q, (.062, -.075, ez + .02), (.012, .02, .02)), .016)                                                                    # temples
    d = smin(d, ell(q, (.034, -.046, .064), (.026, .026, .030)), .028)
    nl, nw, nu = h['nosel'], h['nosew'], h['noseup']
    tip = v3(0, -.079 - .0275 * nl, .0855 + nu)
    d = smin(d, chain(Q, [(0, -.0755, ez + .013), (0, -.082 - .004 * nl, ez - .010), tip + v3(0, .004, .005)], [.0070, .0072 * nw, .0088 * nw], .01), .010)
    d = smin(d, chain(Q, [(0, -.066, ez + .004), (0, -.074, .098), (0, -.080, .084 + nu)], [.0085, .0125 * nw, .0145 * nw], .01), .010)
    d = smin(d, ell(Q, tip, (.0095 * nw, .0090, .0085)), .006); d = smin(d, ell(q, (.0120 * nw, -.0880, .0815 + nu * .6), (.0068, .0095, .0072)), .0045)
    d = ssub(d, ell(q, (.0060 * nw, -.0950, .0752 + nu * .8), (.0028, .0052, .0034)), .002)
    m = MZ
    d = smin(d, ell(Q, (0, -.064, m), (.031, .0225 + h['muzzle'], .025)), .018)
    d = ssub(d, cone(Q, (0, -.0945, .073), (0, -.0945, .065), .0018, .0024), .005)
    l = h['lip']; zz = q
    d = smin(d, chain(zz, [(0, -.0862, m + .0032 * l), (.0060, -.0872, m + .0040 * l), (.0235, -.0745, m + .0012)], [.0042 * l, .0046 * l, .0014], .003), .0035)
    d = smin(d, chain(zz, [(0, -.0856, m - .0050 * l), (.0080, -.0846, m - .0046 * l), (.0215, -.0745, m + .0004)], [.0056 * l, .0052 * l, .0016], .003), .0040)
    d = ssub(d, chain(zz, [(0, -.0935, m - .0002), (.0070, -.0925, m + .0004), (.0160, -.0855, m + .0004), (.0262, -.0745, m + .0022)], [.0012, .0012, .0012, .0008], .001), .0022)
    d = ssub(d, ell(Q, (0, -.0885, m - .0185), (.014, .006, .0055)), .008)
    # eyelids + opening
    E = v3(ex, ey, ez); r = np.linalg.norm(q - E, axis=1); lid = r - (ER + .0021); d = smin(d, lid, .0045)
    op = eye_open(x - ex, z - ez, h); d = ssub(d, smax(op, y - ey + .002, .001), .0012); d = np.where((op < .004) & (y < ey), np.maximum(d, -(r - ER + .0012) * 1.0 * (op < 0) - 1e3 * (op >= 0)), d) if False else d
    # crease above the lid
    cz = z - ez - .0118 * h['open'] - (x - ex) * h['tilt'] * 100 * 0; cr = np.hypot(cz + ((x - ex) / .02) ** 2 * .006, np.minimum(0, 0) + (r - ER - .0036)); d = ssub(d, np.maximum(cr - .0008, np.abs(x - ex) - .015), .0022)
    return d
def ear(P, long=0.):
    c = CH + v3(.0725, .020, .108); R = np.array(basis(unit(v3(.12, .22, 1)), v3(.82, -.52, 0))); q = (P - c) @ R    # local x outwards-front, z up
    d = ell(q, (0, 0, .002), (.0075, .0185, .030)); d = smin(d, ell(q, (.001, -.002, -.022), (.006, .011, .012)), .006)
    d = ssub(d, ell(q, (.0085, -.001, .003), (.0065, .0115, .019)), .003); d = smin(d, chain(q, [(.004, .004, -.006), (.004, .008, .008), (.003, .004, .018)], [.0025, .003, .002], .002), .003)
    d = ssub(d, ell(q, (.0070, -.006, -.004), (.006, .006, .009)), .003); return smin(d, ell(q, (.004, -.0145, -.003), (.004, .003, .006)), .003)
def neck_seam(P): d = np.abs(P[:, 0]) - .045; return P[:, 2] - 1.474 - .25 * (P[:, 1] - .02) - 1.1 * (d + np.sqrt(d * d + .0009))
def head_mesh(h=HP0, extra=None, step=.0066, zlo=1.462):
    f = (lambda P: head(P, h)) if extra is None else (lambda P: extra(P, head(P, h)))
    ex, ez, ey = h['eyex'], h['eyez'], h['eyey']
    xs = symaxis(.092, step, [(ex, .017, .0021), (.0, .016, .0030)]); ys = axis(-.128, .135, step * 1.12, [(ey - .016, .013, .0027), (-.1, .012, .0033)]); zs = axis(zlo - .02, 1.822, step * 1.05, [(CH[2] + ez, .011, .0017), (CH[2] + MZ, .009, .0021), (CH[2] + .078, .010, .0028)])
    V, F, N = surface_nets(f, xs, ys, zs, relax=1); m = M(V, F, 'Skin'); m.cut(neck_seam); m.sharp[:] = 180
    Q = m.V - CH; q = sym(Q); mz = MZ; w = q[:, 0]; lz = Q[:, 2] - mz; k = np.clip(1 - (w / .0245) ** 2, 0, 1)
    lips = (sstep(-.0118, -.0095, lz + (1 - k ** .6) * .009) * (1 - sstep(.0072, .0090, lz + (1 - k ** .7) * .007 + .0012 * np.exp(-(w / .0025) ** 2)))) * (Q[:, 1] < -.066) * (1 - sstep(.017, .0235, w))
    m.C *= 1 - lips[:, None] * A([.18, .46, .42]); line = np.exp(-(lz / .0011) ** 2) * (w < .024) * (Q[:, 1] < -.066); m.C *= 1 - line[:, None] * A([.35, .45, .45])
    ch = np.exp(-(((w - .046) / .018) ** 2 + ((Q[:, 2] - .082) / .018) ** 2)) * (Q[:, 1] < -.02); m.C *= 1 - ch[:, None] * A([.02, .15, .14])
    no = np.exp(-(np.linalg.norm(Q - v3(0, -.107, .082), axis=1) / .013) ** 2); m.C *= 1 - no[:, None] * A([.02, .13, .12])
    op = eye_open(w - ex, Q[:, 2] - ez, h); ed = np.exp(-(np.maximum(op, 0) / .0024) ** 2) * (Q[:, 1] < -.06) * (np.abs(Q[:, 2] - ez) < .015) * (w > .01); m.C *= 1 - ed[:, None] * A([.30, .42, .42])
    sk = np.exp(-(((w - ex) / .018) ** 2 + ((Q[:, 2] - ez - .008) / .010) ** 2)) * (Q[:, 1] < -.05); m.C *= 1 - sk[:, None] * A([.06, .14, .10])
    return m
def ear_mesh(step=.0040):
    V, F, _ = surface_nets(ear, axis(.050, .108, step), axis(-.01, .056, step), axis(CH[2] + .068, CH[2] + .148, step), relax=1, coarse=3); m = M(V, F, 'Skin'); m.sharp[:] = 180
    m.tint(lambda P: 1 - .5 * np.exp(-(np.linalg.norm(P - CH - v3(.078, .012, .106), axis=1) / .009) ** 2)[:, None] * A([.5, .8, .8])); m.tint((1, .93, .92)); return m
def eye_meshes(h=HP0):
    c = CH + v3(h['eyex'], h['eyey'], h['eyez']); r = ER - .0004; out = []
    seg = 20; def_ = [0, 6, 11, 14.5]; iris = [14.5, 17, 24, 30, 33]; wh = [33, 40, 55, 75, 100]
    for nm, an, cols in (('Pupil', def_, None), ('Eyes', iris, [.45, .95, 1.25, .95, .30]), ('EyeWhite', wh, [.72, .97, 1, .9, .7])):
        a = np.radians(an)[:, None]; g = np.arange(seg) / seg * 2 * np.pi; P = np.stack([np.sin(a) * np.cos(g), -np.cos(a) * np.ones(seg), np.sin(a) * np.sin(g)], -1) * r; bulge = np.where(np.degrees(a) < 33, .0004, 0) * 1.; P[..., 1] -= bulge
        m = grid(P, closed_v=True, mat=nm); 
        if cols: m.C = np.repeat(A(cols)[:, None], seg, 1).reshape(-1, 1) * np.ones(3)
        n, _ = m.normals(); 
        if (n * m.V).sum() < 0: m.flip()
        # look slightly inward so both eyes converge
        t = np.radians(1.5); m.V = m.V @ np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]]).T; m.sharp[:] = 180; out.append(m.move(c).bind(head=1))
    hl = lathe([(.0001, .0004), (.0012, .0003), (.0016, 0)], 10, 'EyeWhite').xf(basis(v3(-.25, -.93, .27))).move(c + unit(v3(-.25, -.93, .27)) * (r + .0004)).bind(head=1); n, _ = hl.normals(); 
    if n[:, 1].mean() > 0: hl.flip()
    return out + [hl]
def lash_mesh(h=HP0):
    t = np.linspace(-1, 1, 15); w = np.clip(1 - t ** 2, 0, 1); ex = t * .0170; up = (.0078 * w ** .62 * (1 - .10 * t)) * h['open'] + t * h['tilt'] * 1.6; c = v3(h['eyex'], h['eyey'], h['eyez'])
    def on(px, pz, R): py = -np.sqrt(np.clip(R ** 2 - px ** 2 - pz ** 2, 1e-9, None)); return np.stack([px, py, pz], 1) + c + CH
    th = .0009 + .0016 * sstep(-1, .7, t); a = on(ex, up - .0004, ER + .0018); b = on(ex * 1.03, up + th, ER + .0030 + .0012 * sstep(-.5, 1, t)); m = grid(np.stack([a, b]), mat='Lash'); n, _ = m.normals()
    if n[:, 1].mean() > 0: m.flip()
    return m.bind(head=1)
def hit(f, P, d, it=40):
    """sphere-trace points along d onto the surface"""
    P = A(P, float).copy(); d = unit(d); best = P.copy(); bd = np.full(len(P), 1e9)
    for _ in range(it + 1): e = f(P); k = np.abs(e) < bd; best[k] = P[k]; bd[k] = np.abs(e)[k]; P = P + d * (e * .75)[:, None]
    return best
def snap(f, P, off=0.): return project(f, P, 5) + unit(grad(f, P)) * off
def strand(C, r, n=7, seg=5, flat=.45, up=None, mat='Hair', tip=.12, col=1., root=.6, uvl=None):
    """hair clump: tapered lens-section lock along C"""
    C = resample(C, n); t = np.linspace(0, 1, n); prof = r * np.minimum(root + (1 - root) * sstep(0, .25, t), 1) * np.where(t > .55, 1 - (1 - tip) * (np.maximum(t - .55, 0) / .45) ** 1.7, 1); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
    g = np.arange(seg) / seg * 2 * np.pi; m = tube(C, prof, mat=mat, up=up, flat=flat, prof=np.stack([np.cos(g), np.sin(g)], 1), uv=(L / .20, .5)); m.sharp[:] = 180; m.C *= col; return m
def brow_mesh(h=HP0, f=None, thick=1.0, arch=.0, lift=0., mat='Hair'):
    f = f or (lambda P: head(P, h)); ez = h['eyez'] + lift; n = 16; t = np.linspace(0, 1, n); x = .0115 + .0440 * t; z = ez + .0185 + .0065 * np.sin(np.pi * np.clip(t * .80 + .06, 0, 1)) + arch * t - .004 * t ** 3
    w = .0040 * thick * np.clip(1.15 - .95 * t ** 1.4, .1, 1) * np.where(t < .12, .55 + t * 3.7, 1) ; hh = .0011
    rows = []
    for v, o in ((-1, -.0006), (-.55, .7 * hh), (.1, hh), (.6, .8 * hh), (1, -.0006)):
        jag = .0007 * np.sin(np.arange(n) * 2.4) * (abs(v) == 1); p = hit(f, np.stack([x + .0022 * v, np.full(n, -.115), z + v * w + jag], 1) + CH, (0, 1, 0)); rows.append(p + unit(grad(f, p, 3e-3)) * o)
    m = grid(np.array(rows), mat=mat, uv=(.1, .3)); nn, _ = m.normals()
    if nn[:, 1].mean() > 0: m.flip()
    m.sharp[:] = 180; m.C *= .85; return m.bind(head=1)
