"""Anime head shared by all races: a clean lofted skull and jaw, drawn features on patches that follow the surface (see toon_face.gdshader)."""
from .body import *
def march(f, P, D, it=60):
    """walk points along D onto the surface; rays that miss stay at their closest approach instead of flying away"""
    P = A(P, float).copy(); best = P.copy(); bd = np.full(len(P), 1e9)
    for _ in range(it):
        d = f(P); k = np.abs(d) < bd; best[k] = P[k]; bd[k] = np.abs(d)[k]; P = P + D * (d * .8)[:, None]
    d = np.abs(f(P)); k = d <= bd; best[k] = P[k]; return best
HP0 = dict(jaw=1., chin=1., cheek=1., nose=1., eyex=.0385, eyez=.1010, eyes=1., browz=.1430, mouthz=.0345, crown=1.)
_HR = [  # z, half width, front (-y), back (+y), y where the slice is widest
 (.000, .0060, .0640, -.0480, -.056), (.005, .0160, .0690, -.0400, -.054), (.012, .0245, .0715, -.0290, -.050), (.022, .0360, .0722, -.0130, -.044), (.034, .0468, .0728, .0060, -.034), (.048, .0565, .0738, .0300, -.022), (.062, .0638, .0748, .0520, -.010),
 (.078, .0695, .0752, .0720, .000), (.095, .0732, .0752, .0880, .006), (.115, .0760, .0772, .0990, .010), (.138, .0790, .0815, .1060, .012), (.162, .0802, .0842, .1080, .012), (.184, .0788, .0830, .1050, .012), (.203, .0735, .0775, .0965, .012), (.219, .0645, .0675, .0835, .012), (.233, .0505, .0520, .0650, .011), (.243, .0330, .0335, .0430, .010), (.250, .0100, .0100, .0150, .010)]
def _loft(h):
    rows = []
    for z, w, f, b, c in _HR:
        lo = 1 - sstep(.03, .085, z); mid = np.exp(-((z - .070) / .030) ** 2); w2 = w * (1 + (h['jaw'] - 1) * (1 - sstep(.045, .10, z))) * (1 + (h['chin'] - 1) * (1 - sstep(.0, .03, z))) * (1 + (h['cheek'] - 1) * mid); rows.append([z / .250, w2, w2, f + c, b - c, 0, c])
    return Loft((0, 0, 0), (0, 0, .250), X, rows, 2.12)
_LC = {}
def skullf(P, h=HP0):
    """head without nose, in armature space; also the source of the shading normals"""
    k = (h['jaw'], h['chin'], h['cheek'])
    if k not in _LC: _LC[k] = _loft(h)
    return _LC[k](P - CH)
def necky(P, d):
    m_ = P[:, 2] < 1.63
    if m_.any(): d = d.copy(); d[m_] = smin(d[m_], torso(P[m_]), .012)
    return d
def head(P, h=HP0):
    Q = P - CH; q = sym(Q); d = skullf(P, h); ez = h['eyez']
    d = ssub(d, ell(q, (.036, -.0885, ez - .002), (.026, .0100, .020)), .016)                                   # flat, slightly sunk eye plane
    n = h['nose']; tip = v3(0, -.0778 - .0044 * n, .0665); d = smin(d, chain(Q, [(0, -.0690, ez + .012), (0, -.0735, .080), tip], [.0050, .0046, .0038], .006), .014)
    d = smin(d, ell(Q, (0, -.0700, h['mouthz'] - .009), (.013, .0065, .0055)), .010)                                    # soft lower lip and chin plane
    return necky(P, d)
def head_smooth(P, h=HP0): return necky(P, skullf(P, h))
def head_normals(V, h):
    """shading normals: ignore nose and sockets, a bit rounder than the real surface so the shadow edge stays one clean curve"""
    n = unit(grad(lambda P: head_smooth(P, h), V, 6e-3)); Q = V - CH - v3(0, .012, .115); e = unit(Q / v3(.080, .100, .125) ** 2); z = V[:, 2] - CH[2]; w = (sstep(.012, .06, z) * .45 * sstep(.07, .0, V[:, 1]))[:, None]; n2 = unit(grad(lambda P: head(P, h), V, 3e-3)); k = (1 - sstep(-.02, .02, z))[:, None]
    n = unit(n * (1 - w) + e * w); return unit(n * (1 - k) + n2 * k)
def head_mesh(h=HP0, extra=None, step=.0085, zlo=1.462):
    f = (lambda P: head(P, h)) if extra is None else (lambda P: extra(P, head(P, h)))
    xs = symaxis(.092, step, [(.0, .012, .0036)]); ys = axis(-.128, .135, step, [(-.080, .012, .0040)]); zs = axis(zlo - .02, 1.830, step, [(CH[2] + .066, .012, .0036), (CH[2] + .006, .012, .0050)])
    V, F, N = surface_nets(f, xs, ys, zs, relax=1); m = M(V, F, 'Skin'); m.cut(neck_seam); m.sharp[:] = 180; return m
def paint_head(m, h):
    Q = m.V - CH; w = np.abs(Q[:, 0]); z = Q[:, 2]; fr = 1 - sstep(-.055, -.02, Q[:, 1])
    ch = np.exp(-(((w - .047) / .020) ** 2 + ((z - .070) / .017) ** 2)) * fr; m.C *= 1 - ch[:, None] * A([.00, .10, .09])
    m.C *= 1 - (np.exp(-(((z - .004) / .012) ** 2)) * sstep(-.062, -.03, Q[:, 1]) * .10)[:, None] * A([.3, 1, .9]); return m
def ear(P):
    c = CH + v3(.0775, .018, .092); R_ = np.array(basis(unit(v3(.16, .20, 1)), v3(.86, -.46, 0))); q = (P - c) @ R_
    d = ell(q, (0, 0, .004), (.0070, .0165, .0265)); d = smin(d, ell(q, (.000, -.003, -.018), (.0055, .010, .011)), .008)
    return ssub(d, ell(q, (.0090, -.002, .005), (.0060, .0100, .0165)), .003)
def ear_mesh(step=.0044):
    V, F, _ = surface_nets(ear, axis(.050, .112, step), axis(-.02, .056, step), axis(CH[2] + .055, CH[2] + .135, step), relax=1, coarse=3); m = M(V, F, 'Skin'); m.sharp[:] = 180
    m.tint(lambda P: 1 - np.exp(-(np.linalg.norm(P - CH - v3(.083, .012, .096), axis=1) / .012) ** 2)[:, None] * A([.10, .34, .30])); return m
KIND = dict(eye=0, brow=2, mouth=4, nose=5, blush=6, sweat=8, vein=9)
def patch(f, kind, cx, cz, hw, hh, off, nu=13, nv=11, mirror=False, wrap=.55, rot_=0.):
    """grid lying on the face. uv.x = 2 * kind + 1 + .9 * local x, uv.y = local y; local x points to the character's left (outwards on the left side)"""
    s = np.linspace(-1, 1, nu); t = np.linspace(-1, 1, nv); S, T_ = np.meshgrid(s, t, indexing='ij'); lx, lz = S * hw, T_ * hh; c, sn = np.cos(rot_), np.sin(rot_); px, pz = cx + lx * c - lz * sn, cz + lx * sn + lz * c
    if cx > .01:          # follow the curve of the cheek so the outer half of the eye is not squeezed when seen from the front quarter
        xs = np.linspace(-.02, .079, 160); p = march(f, np.stack([xs + CH[0], np.full(160, -.2), np.full(160, CH[2] + cz)], 1), np.tile(v3(0, 1, 0), (160, 1))); p[:, 1] = np.minimum(p[:, 1], -.005); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; L -= np.interp(cx, xs, L); px = px * (1 - wrap) + np.interp(px - cx, L, xs) * wrap
    P_ = np.stack([px.ravel(), np.full(px.size, -.20), pz.ravel()], 1) + v3(0, 0, 0) + CH * v3(1, 0, 1); P_ = march(f, P_, np.tile(v3(0, 1, 0), (len(P_), 1)), 80); P_[:, 1] = np.minimum(P_[:, 1], .0); N = unit(grad(f, P_, 3e-3)); P_ = P_ + N * off
    m = grid(P_.reshape(nu, nv, 3), mat='Face'); I = m.F; k = KIND[kind]; u = (2 * k + 1 + .9 * S).ravel(); v = (.5 + .5 * T_).ravel(); m.uv = np.stack([u[I], v[I]], -1)
    if m.normals()[0][:, 1].mean() > 0: m.flip()
    m.sharp[:] = 180; m.bind(head=1); m.NN = np.tile(v3(0, -1, 0), (len(m.V), 1)); o = [m]
    if mirror: q = m.mirror(); q.NN = m.NN.copy(); q.uv = q.uv + A([2, 0]); o.append(q)
    return o
def features(h=HP0):
    f = lambda P: skull_eye(P, h); e = h['eyes']; ex, ez = h['eyex'], h['eyez']; r = []
    r += patch(f, 'blush', .0475, ez - .033, .0190, .0115, .0009, 9, 7, True); r += patch(lambda P: head(P, h), 'nose', 0, .0640, .0100, .0100, .0008, 7, 7); r += patch(f, 'mouth', 0, h['mouthz'], .0290, .0290, .0010, 13, 11)
    r += patch(f, 'eye', ex, ez, .0350 * e, .0375 * e, .0012, 15, 11, True); r += patch(f, 'brow', ex + .002, h['browz'], .0300, .0165, .0016, 13, 7, True); r += patch(f, 'sweat', .058, .150, .0110, .0150, .0030, 7, 7); r += patch(f, 'vein', .046, .190, .0170, .0170, .0030, 7, 7); return r
def skull_eye(P, h):
    """surface the drawings lie on: the head without its nose"""
    q = sym(P - CH); d = skullf(P, h); d = ssub(d, ell(q, (.036, -.0885, h['eyez'] - .002), (.026, .0100, .020)), .016); return smin(d, ell(P - CH, (0, -.0700, h['mouthz'] - .009), (.013, .0065, .0055)), .010)
