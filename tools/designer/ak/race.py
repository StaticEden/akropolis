"""Builds the shared body parts, split for the contract's mesh names."""
from .face import *
SEAM_Z = 1.470
def hem(m, t=.003, rim=None): return m.solidify(t, rim)
def body_parts(underwear=True, hp=HP0, skin='Skin', tex_f=None):
    """returns dict Torso, Arms, Hands, Legs, Feet (skin meshes)"""
    p = {}
    xs = symaxis(.30, .0150); V, F, _ = surface_nets(body_neck, symaxis(.27, .0145), axis(-.17, .175, .0145), axis(.80, 1.60, .0165), relax=1)
    t = M(V, F, 'Skin'); p['_torso_full'] = t.copy(); t.cut(lambda P: arm_cut(P) + .006); t.cut(lambda P: .014 - neck_seam(P)); t.cut(lambda P: P[:, 2] - .925); t.sharp[:] = 180; p['Torso'] = t
    # arms: grid aligned to the arm
    fr = basis(ADIR, v3(0, -1, 0)); O = J['shoulder']; f = lambda P: body_hand(P)
    V, F, _ = surface_nets(f, axis(-.085, .075, .0105), axis(-.095, .085, .0105), axis(-.09, .60, .0155, [(.275, .03, .011)]), (O, fr), relax=1); a = M(V, F, 'Skin'); a.cut(lambda P: .006 - arm_cut(P)); a.cut(lambda P: .008 - (P - J['wrist']) @ HD); a.sharp[:] = 180; p['Arms'] = a
    p['Hands'] = hand_mesh(); 
    V, F, _ = surface_nets(body_foot, axis(.0, .215, .0135), axis(-.135, .175, .0135), axis(.10, 1.0, .0185, [(.5, .04, .013), (.1, .04, .013)]), relax=1); l = M(V, F, 'Skin'); l.cut(lambda P: P[:, 0] - .0005); l.cut(lambda P: P[:, 2] - .120); l.cut(lambda P: .94 - P[:, 2]); l.sharp[:] = 180; p['Legs'] = l
    V, F, _ = surface_nets(foot, axis(.055, .175, .0070), axis(-.225, .095, .0075, [(-.19, .025, .0060)]), axis(-.012, .17, .0078), relax=1); g = M(V, F, 'Skin'); g.cut(lambda P: .126 - P[:, 2]); g = g.remesh_decimate(.45); g.sharp[:] = 180; p['Feet'] = g
    p['Arms'] = p['Arms'].largest().remesh_decimate(.6); p['Legs'] = p['Legs'].remesh_decimate(.6)
    for k in ('Arms', 'Hands', 'Legs', 'Feet'): p[k].sharp[:] = 180; p[k] = join([p[k], p[k].mirror()])
    nail(p); return p
def arm_cut(P):
    q = sym(P); d1 = (q - J['shoulder']) @ ADIR; d2 = (q - R.AP) @ R.SEPN; return -np.minimum(d1 + .012, d2 + .004)
def body_neck(P): return body(P)
def hand_mesh(fat=0., mat='Skin', dec=.40, cutw=.0, step=1.):
    fr = np.stack([HD, HF, HN], 1); f = lambda P: smin(hand_l((P - J['wrist']) @ fr, fat), FARM(P) - fat, .012)
    fr2 = fr if np.linalg.det(fr) > 0 else np.stack([HD, HF, -HN], 1); s = 1 if np.linalg.det(fr) > 0 else -1; zz = sorted([s * -.030, s * .100])
    V, F, _ = surface_nets(f, axis(-.03, .185, .0050 * step), axis(-.052, .078, .0034 * step), axis(zz[0], zz[1], .0038 * step), (J['wrist'], fr2), relax=1); h = M(V, F, mat); h.cut(lambda P: (P - J['wrist']) @ HD - cutw); h = h.remesh_decimate(dec); h.sharp[:] = 180
    return h
def nail(p):
    """finger/toe tint"""
    for k in ('Hands',):
        for sd in (1, -1):
            H = R.hand_local(p[k].V, sd); m = p[k].V[:, 0] * sd > 0; t = sstep(.12, .17, H[:, 0]) * m; p[k].C *= 1 - t[:, None] * A([.02, .12, .11])
            q = np.exp(-(np.min([np.linalg.norm(H - fpts(i)[0][1], axis=1) for i in range(4)], 0) / .008) ** 2) * m; p[k].C *= 1 - q[:, None] * A([.04, .13, .12])
def cloth(f, off, region, grid_, t=.004, mat='Cloth', dec=None, mode='body', frame=None, relax=1, rim=None, inner=True, bend=0, post=None):
    """garment shell: offset of field f by off(P) metres, trimmed by region(P)>0 (list ok), given thickness t"""
    g = (lambda P: f(P) - off(P)) if callable(off) else (lambda P: f(P) - off)
    g0 = g; g = g0 if post is None else (lambda P: post(P, g0(P)))
    V, F, _ = surface_nets(g, *grid_, frame=frame, relax=relax); m = M(V, F, mat, mode=mode)
    for r in (region if isinstance(region, (list, tuple)) else [region]): m.cut(r)
    m.largest(.04)
    if dec: m = m.remesh_decimate(dec); m.mode = mode
    m.w(); return m.solidify(t, rim, inner) if t else m
def fold(P, d, freq, amp, warp=.35, seed=0, sharp=1.5, wf=6.):
    """cloth folds: ridged waves travelling along direction d with domain warp"""
    s = A(P, float) @ unit(d); n = noise(P, wf, seed) + .5 * noise(P, wf * 2.1, seed + 5); w = np.sin((s + warp * .1 * n) * freq * 2 * np.pi); return amp * (np.sign(w) * np.abs(w) ** sharp * .5 + .5 * n)
def underwear():
    a = cloth(body_neck, lambda P: .0055, [lambda P: arm_hole(P) - .004, lambda P: .108 - np.abs(P[:, 0]) + 12 * np.maximum(0, 1.40 - P[:, 2]), lambda P: 1.418 + .55 * np.abs(P[:, 0]) - 1.1 * np.maximum(0, .045 - np.abs(P[:, 0])) + .25 * np.maximum(P[:, 1], 0) - P[:, 2], lambda P: P[:, 2] - .985],
              (symaxis(.24, .0145), axis(-.17, .175, .0145), axis(.96, 1.52, .0165)), inner=False)
    b = cloth(body, lambda P: .0055 + .0022 * fold(P, (.3, 0, 1), 16, 1, seed=4), [lambda P: 1.005 - P[:, 2], lambda P: P[:, 2] - (.735 - .02 * np.abs(P[:, 0]) / .1)], (symaxis(.22, .0145), axis(-.16, .185, .0145), axis(.70, 1.03, .0165)), inner=False)
    w = band(body, .998, .015, .0085, 'Cloth'); w.C[:] = A([1.6, 1.5, 1.3]) * .6; b.C *= A([.72, .70, .78])
    return a, b, w
def arm_hole(P, x=.150, r=.086):
    """>0 on the torso side of a sleeveless arm opening"""
    q = sym(P); d2 = (q - R.AP) @ R.SEPN; cy = np.hypot(P[:, 1] * .95, P[:, 2] - 1.428) - r; return np.minimum(np.maximum(np.minimum(cy, .176 - q[:, 0]), x - q[:, 0]), .024 - d2 + 10 * np.maximum(0, P[:, 2] - 1.36))
def ring_pts(f, z, n=48, c=(0, 0), r=.4, tilt=0.):
    a = np.arange(n) / n * 2 * np.pi; d = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); P = d * r + v3(c[0], c[1], 0); P[:, 2] = z + tilt * -np.cos(a); return hit(f, P, -d if False else d * -1) if False else march(f, P, -d)
def march(f, P, D, it=60):
    P = P.copy()
    for _ in range(it): P = P + D * (f(P) * .8)[:, None]
    return P
def band(f, z, h, off, mat='Trim', n=44, t=None, tilt=0., c=(0, 0), wob=0.):
    """belt / strap wrapped round the surface at height z, rounded section"""
    prof = [(-1, 0), (-.96, .75), (-.7, 1), (0, 1.06), (.7, 1), (.96, .75), (1, 0)]; rows = []; g = lambda P: f(P)
    for zz, o in prof: p = ring_pts(g, z + zz * h, n, c, tilt=tilt); nrm = unit(grad(f, p) * v3(1, 1, .15)); rows.append(p + nrm * (off * o + (0 if o else -.004)))
    return grid(np.array(rows), closed_v=True, mat=mat).fixout()
