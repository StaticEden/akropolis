"""python3 -m human.extras : race features (fennari ears + tail, cindral horns, marmoreal temple plates) and the 8 face marks"""
import numpy as np, cv2, cairocffi as cairo
from . import body, glbw, mesh, mh
from .body import ID
from .hair import Head, un, ss, cards, join, V
ROOT = __file__.rsplit('/tools/', 1)[0]; OUT = ROOT + '/assets/models/characters/'; TEX = ROOT + '/assets/textures/skin/'
def sheet(P, flip=False):
    """grid (n, m, 3) -> dict"""
    n, m, _ = P.shape; i = np.arange(n * m).reshape(n, m); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); F = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); F = F[:, ::-1] if flip else F; p = P.reshape(-1, 3); N = body.normals(p, F); u, v = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n)); return dict(p=p, n=N, uv=np.stack([u * .1, v * .1], -1).reshape(-1, 2), c=np.tile([1., 0, 0, 1], (n * m, 1)), f=F)
def tube(path, rad, k=14, ridge=None, sq=1.):
    T = un(np.gradient(path, axis=0)); u = un(np.cross(T, [.1, 1., .05])); v = np.cross(T, u); a = np.linspace(0, 2 * np.pi, k + 1); r = rad[:, None] * (1 if ridge is None else ridge(np.linspace(0, 1, len(path))[:, None], a[None])); P = path[:, None] + (u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None] * sq) * r[..., None]; d = sheet(P); d['f'] = d['f'][:, ::-1] if (d['n'][k * 3] @ (d['p'][k * 3] - path[3 * len(path) // len(path)]) < 0) else d['f']; d['n'] = body.normals(d['p'], d['f']); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; d['uv'] = np.stack([np.broadcast_to(a[None] * rad.max(), P.shape[:2]), np.broadcast_to(s[:, None], P.shape[:2])], -1).reshape(-1, 2); return d
def bind(d, **w):
    W = np.zeros((len(d['p']), len(body.NAMES)))
    for k, v in w.items(): W[:, ID[k]] = v
    d['w'] = W; return d
def fur(h, P, N, dirn, length, width, seed, face=None, m=5, lift=.5, droop=.15):
    r = np.random.default_rng(seed); n = len(P); t = np.linspace(0, 1, m); d = un(np.asarray(dirn, float) + N * lift + r.normal(size=(n, 3)) * .18); L = length * r.uniform(.7, 1.25, n); G = P[:, None] + d[:, None] * (t[None] * L[:, None])[..., None] + np.array([0, 0, -1.]) * (droop * L[:, None] * t[None] ** 2)[..., None]; q = cards(h, G, width, r.integers(0, 4, n), (1., 1., .8), .2, r.uniform(.3, 1, n), .3, 3, seed)
    q['uv'][:, 0] = (q['uv'][:, 0] * 8 % 1) * .25 + np.repeat(r.integers(0, 4, n), m * 3) * .25; q['n'] = un(np.repeat(N, m * 3, 0) * .7 + q['n'] * .3); return q
def fennari(sex):
    h = Head(sex); k = h.k; g = glbw.Glb(); g.skeleton(body.rest(sex)); r = np.random.default_rng(5)
    for s, sd in ((1, 'L'), (-1, 'R')):      # tall fox ears set on the top corners of the skull
        o = h.cen + np.array([.052 * s, .012, .078]) * k; up = un(np.array([.42 * s, .06, 1.])); fr = un(np.array([.35 * s, -1., .1])); fr = un(fr - (fr @ up) * up); sd_ = np.cross(up, fr); n, m = 12, 11; t = np.linspace(0, 1, n)[:, None]; a = np.linspace(-1, 1, m)[None]; w = .034 * k * (1 - t ** 1.7) ** .8 * (1 + .25 * np.sin(np.pi * t)); L = .098 * k
        cup = .026 * k * (1 - t * .6); P = o + up * (t * L)[..., None] * np.ones((1, m, 1)) + sd_ * (a * w)[..., None] - fr * (cup * (1 - a ** 2) * (1 - t ** 3))[..., None] - fr * (.018 * k * t ** 2)[..., None] - up * .012 * k
        out = sheet(P, s < 0); inn = sheet(P + fr * .0022 * k, s > 0)
        if (out['n'].mean(0) @ fr) > 0: out['f'] = out['f'][:, ::-1]; out['n'] = -out['n']
        if (inn['n'].mean(0) @ fr) < 0: inn['f'] = inn['f'][:, ::-1]; inn['n'] = -inn['n']
        inn['c'][:, 0] = np.repeat(.35 + .5 * t[:, 0], m); inn['uv'] *= .01
        i = r.integers(0, len(out['p']), 190); f1 = fur(h, out['p'][i], out['n'][i], up * .9, .020 * k, .013 * k, 7, lift=.25); e = np.r_[np.arange(n) * m, np.arange(n) * m + m - 1]; e = np.repeat(e, 2); ed = P.reshape(-1, 3)[e]; f2 = fur(h, ed, np.tile(fr, (len(e), 1)), up * .7 - un(ed - o - up * ((ed - o) @ up)[:, None]) * .8, .034 * k, .012 * k, 9, lift=.5); b = r.integers(0, m * 4, 26); f3 = fur(h, P.reshape(-1, 3)[b], np.tile(fr, (26, 1)), up * .8, .040 * k, .012 * k, 11, lift=.6)
        fc = join([f1, f2, f3]); B = {f'ear_{sd}': 1.}; g.mesh('Ears_' + sd, [('Fur.felt', bind(out, **B)), ('Fixed.suede', bind(inn, **B)), ('FurCard', bind(fc, **B))])
    b = {q[0]: q for q in body.bones(sex)}; key = np.array([b['tail_1'][2] + [0, -.05, .0], b['tail_1'][2], b['tail_2'][2], b['tail_3'][2], b['tail_3'][3]]); from scipy.interpolate import CubicSpline; cs = CubicSpline(np.linspace(0, 1, 5), key); t = np.linspace(0, 1, 26); path = cs(t); rad = .012 + .040 * np.sin(np.pi * np.clip(t * .86 + .10, 0, 1)) ** 1.1 * (1 - .15 * t); rad[-1] = .004
    core = tube(path, rad * .72, 12); T = un(cs(t, 1)); N, C, D, S = [], [], [], []
    for i in range(1, 26):
        for a in np.linspace(0, 6.283, 17)[:-1] + r.random() * .4: u = un(np.cross(T[i], [1, .02, 0])); v = np.cross(T[i], u); n_ = u * np.cos(a) + v * np.sin(a); N.append(n_); C.append(path[i] + n_ * rad[i] * .6); D.append(T[i]); S.append(t[i])
    fc = fur(h, np.array(C), np.array(N), np.array(D) * 1.3, .085, .034, 13, lift=.42, droop=.08); fc['c'][:, 1] = np.repeat(np.array(S), 15) ** 2
    def tw(p): z = np.clip(((p[:, None] - path[None]) ** 2).sum(2).argmin(1) / 25, 0, 1); W = np.zeros((len(p), len(body.NAMES))); w1 = ss(.45, .10, z) ; w3 = ss(.50, .85, z); W[:, ID['tail_1']] = w1; W[:, ID['tail_3']] = w3; W[:, ID['tail_2']] = 1 - w1 - w3; W = W.clip(0); return W / W.sum(1, keepdims=True)
    core['w'] = tw(core['p']); fc['w'] = tw(fc['p']); g.mesh('Tail', [('Fur.felt', core), ('FurCard', fc)]); g.save(f'{OUT}extra_fennari_{sex}.glb')
def cindral(sex):
    h = Head(sex); k = h.k; g = glbw.Glb(); g.skeleton(body.rest(sex)); P = []
    for s in (1, -1):       # horns sweep back from the temples and turn up at the end
        t = np.linspace(0, 1, 30); key = np.array([[.050, -.030, .050], [.076, -.020, .070], [.100, .030, .082], [.106, .085, .084], [.092, .125, .116]]) * np.array([s, 1, 1]); from scipy.interpolate import CubicSpline; path = h.cen + CubicSpline(np.linspace(0, 1, 5), key)(t) * k; rad = .0145 * k * (1 - t ** 1.6) ** .75 + .0008
        d = tube(path, rad, 16, lambda q, a: 1 + .07 * np.sin(q * 62) * (1 - q) + .05 * np.cos(a * 5)); d['c'][:, 0] = np.repeat(.45 + .55 * ss(0, .15, t), 17); d['c'][:, 1] = np.clip(np.repeat(.35 + .5 * t, 17) + .12 * np.sin(np.repeat(t, 17) * 62), 0, 1); P.append(bind(d, head=1.))
    def j(L): q = join(L); q['w'] = np.concatenate([a['w'] for a in L]); return q
    g.mesh('Horns', [('Horn.scale', j(P))]); g.save(f'{OUT}extra_cindral_{sex}.glb')
def marks():
    """tattoos, scars and paint drawn in face space and projected onto the skin layout"""
    b = mh.base(); P = body.place('m', body.raw('m')); J = body.joints('m'); Fp, Ft = body.tris(b, b.groups['body']); hd = (body.weights()[Fp][:, :, ID['head']] > .5).all(1); Fp, Ft = Fp[hd], Ft[hd]; S = 1024; e = J['eye']; X = lambda p: np.stack([p[:, 0] / .10 * .5 + .5, .5 - (p[:, 2] - e[2] + .02) / .10 * .5], 1)      # 20 cm window in front of the face
    def draw(k):
        n = 1024; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, n, n); c = cairo.Context(sf); c.scale(n / .2, n / .2); c.translate(.10, .08); c.scale(1, -1); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); ex, ez = e[0], 0.
        def poly(p, fill=True, w=.0008):
            c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; 
            if fill: c.close_path(); c.fill()
            else: c.set_line_width(w); c.stroke()
        if k == 1: a = [(np.cos(i * .6283 + 1.571) * (.0052 if i % 2 == 0 else .0021) + ex + .010, np.sin(i * .6283 + 1.571) * (.0052 if i % 2 == 0 else .0021) - .022) for i in range(10)]; poly(a)        # small star under the eye
        if k == 2: [poly([(ex - .001 + i * .006, -.014), (ex + .0015 + i * .006, -.014), (ex + .0002 + i * .0065, -.036 + abs(i) * .004)]) for i in (-1, 0, 1)]     # three tears
        if k == 3: poly([(ex + .006, .032), (ex + .0075, .031), (ex + .002, -.030), (ex + .0006, -.031)])                                                            # scar across the eye
        if k == 4: [poly([(s * .012, -.012), (s * .062, -.020), (s * .062, -.024), (s * .012, -.018)]) for s in (1, -1)]                                              # war band over the cheeks
        if k == 5:                                                                                                                                                   # meander down the temple
            for s in (1, -1): poly([(s * x, z) for x, z in [(.050, .030), (.058, .030), (.058, .022), (.052, .022), (.052, .014), (.060, .014), (.060, .004), (.052, .004), (.052, -.004), (.060, -.004), (.060, -.014)]], False, .0016)
        if k == 6: c.set_line_width(.0016); [(c.arc(0, .046, r, 0, 6.283), c.stroke()) for r in (.0085, .0050)]; poly([(-.0012, .034), (.0012, .034), (0, .012)]); poly([(-.0010, .056), (.0010, .056), (0, .066)])      # brow sun
        if k == 7: [poly([(s * (ex - .012), -.004), (s * (ex + .020), .002), (s * (ex + .030), .010), (s * (ex + .016), -.007), (s * ex, -.013)]) for s in (1, -1)]; [poly([(s * (ex + .010), -.010), (s * (ex + .013), -.010), (s * (ex + .016), -.040)]) for s in (1, -1)]  # raptor paint
        if k == 8: poly([(-.0018, -.052), (.0018, -.052), (.0010, -.076), (-.0010, -.076)]); [c.arc(s * .010, -.060, .0012, 0, 6.283) or c.fill() for s in (1, -1)]                                                      # chin lines
        a = np.frombuffer(sf.get_data(), np.uint8).reshape(n, n, 4)[..., 3].astype(np.float32); return cv2.GaussianBlur(a, (0, 0), 1.1)
    N = body.normals(P, body.tris(b, b.groups['body'])[0]); nT = 2048; U, Q = b.t[Ft], X(P)
    mapx = np.full((nT, nT), -1, np.float32); mapy = mapx.copy()
    for t, f in zip(U, Fp):
        if N[f][:, 1].mean() > -.05: continue
        px = np.stack([t[:, 0] * nT, (1 - t[:, 1]) * nT], 1); x0, y0 = np.floor(px.min(0)).astype(int) - 1; x1, y1 = np.ceil(px.max(0)).astype(int) + 2; gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); M = np.linalg.pinv(np.c_[px, np.ones(3)].T); B = np.stack([gx, gy, np.ones_like(gx)], -1) @ M.T; k = (B > -.03).all(-1); q = B @ Q[f]; ys, xs = np.nonzero(k); mapx[ys + y0, xs + x0] = q[ys, xs, 0] * 1024; mapy[ys + y0, xs + x0] = q[ys, xs, 1] * 1024
    for k in range(1, 9): a = cv2.remap(draw(k), mapx, mapy, cv2.INTER_LINEAR, borderValue=0); a = cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{TEX}mark_{k}.png', np.dstack([a * 0 + 255] * 3 + [a]).astype(np.uint8))
if __name__ == '__main__':
    for s in 'mf': fennari(s); cindral(s)
    marks()
