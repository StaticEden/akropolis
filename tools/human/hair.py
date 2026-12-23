"""python3 -m human.hair [ids] : 16 hair styles grown strand by strand on both heads (guide curves with gravity, partings, collision with skull and shoulders), made of curved cards.
-> characters/hair_XX_<sex>.glb, textures/hair/{strand,fur}.png"""
import sys, os, numpy as np, cv2
from scipy.spatial import cKDTree
from . import body, glbw, mesh
from .body import ID
ROOT = __file__.rsplit('/tools/', 1)[0]; OUT = ROOT + '/assets/models/characters/'; TEX = ROOT + '/assets/textures/hair/'; os.makedirs(TEX, exist_ok=True)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def un(v): return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(1e-9)
COLS = 8
def textures():
    """8 clumps side by side: 0-2 dense, 3-5 medium with broken ends, 6-7 thin wisps. Grey = strand light, alpha = strand cover"""
    import cairocffi as cairo
    rng = np.random.default_rng(7); W, H = 1024, 1024; cw = W // COLS; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sf); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(COLS):
        n = [150, 135, 120, 85, 72, 60, 26, 16][k]; c.save(); c.rectangle(k * cw, 0, cw, H); c.clip()
        for i in range(n):
            u0 = .5 + (rng.random() - .5) * (.80 if k < 6 else .5); conv = .35 + .5 * rng.random(); u1 = .5 + (u0 - .5) * conv + rng.normal() * .06; end = min(.985, (.60 + .39 * rng.random() ** .6) if k < 3 else (.42 + .56 * rng.random() ** .8)); w = rng.uniform(1.2, 3.4) if k < 6 else rng.uniform(1.0, 2.2); g = np.clip(rng.normal(.50, .15), .14, .92); ph, am = rng.random() * 6.3, rng.uniform(.0, .030)
            m = 28; t = np.linspace(0, end, m); s = t / end; u = u0 + (u1 - u0) * s ** 1.4 + am * np.sin(ph + s * rng.uniform(2, 6)); x, y = (k + np.clip(u, .03, .97)) * cw, t * H
            for a in range(m - 1): c.set_source_rgba(g, g, g, 1); c.set_line_width(max(.55, w * (1 - s[a] ** 2.6 * .85))); c.move_to(x[a], y[a]); c.line_to(x[a + 1], y[a + 1]); c.stroke()
        c.restore()
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4).astype(np.float32) / 255; al = a[..., 3]; g = np.where(al > .02, a[..., 0] / np.maximum(al, .02), 0)
    k = (al > .5).astype(np.float32); f = cv2.GaussianBlur(g * k, (0, 0), 7) / np.maximum(cv2.GaussianBlur(k, (0, 0), 7), 1e-3); g = g * al + f * (1 - al); al = np.clip(al * 1.15, 0, 1); q = np.clip(g * 255, 0, 255).astype(np.uint8); cv2.imwrite(TEX + 'strand.png', np.dstack([q, q, q, (al * 255).astype(np.uint8)]))
    # fur: short tapering tufts, 4 across
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 512, 256); c = cairo.Context(sf); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(520):
        x = rng.random() * 512; L = 256 * rng.uniform(.45, .97); b = rng.normal() * 26; g = np.clip(rng.normal(.5, .16), .12, .95); m = 12
        for a in range(m): s = a / m; s2 = (a + 1) / m; c.set_source_rgba(g, g, g, 1); c.set_line_width(max(.5, 4.2 * (1 - s) ** .8)); c.move_to(x + b * s * s, L * s); c.line_to(x + b * s2 * s2, L * s2); c.stroke()
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(256, -1, 4)[:, :512].astype(np.float32) / 255; al = a[..., 3]; g = np.where(al > .02, a[..., 0] / np.maximum(al, .02), .4); g = np.where(al > .3, g, .42); q = (np.clip(g, 0, 1) * 255).astype(np.uint8); cv2.imwrite(TEX + 'fur.png', np.dstack([q, q, q, (al * 255).astype(np.uint8)]))
class Head:
    def __init__(s, sex):
        s.sex = sex; q = mesh.skin(sex); s.J = J = body.joints(sex); s.cen = np.array([0, J['eye'][1] + .083, J['eye'][2] + .030]); s.k = (body.H[sex] - J['jaw'][2]) / .226
        up = q.p[:, 2] > J['shoulder'][2] - .42; f = q.f[up[q.f].all(1)]; P, N = q.p, q.normals(); mid = P[f].mean(1); s.P = np.concatenate([P[up], mid, P[f[:, [0, 1]]].mean(1)]); s.N = un(np.concatenate([N[up], N[f].mean(1), N[f[:, [0, 1]]].mean(1)])); s.T = cKDTree(s.P)
        # candidate roots: random points on scalp triangles
        r = np.random.default_rng(3); hd = q.f[(mesh.W(q, 'head', 'neck')[q.f] > .5).all(1)]; A = np.linalg.norm(np.cross(P[hd[:, 1]] - P[hd[:, 0]], P[hd[:, 2]] - P[hd[:, 0]]), axis=1); i = r.choice(len(hd), 60000, p=A / A.sum()); a, b = r.random((2, 60000)); fl = a + b > 1; a[fl], b[fl] = 1 - a[fl], 1 - b[fl]; t = hd[i]; s.C = P[t[:, 0]] + (P[t[:, 1]] - P[t[:, 0]]) * a[:, None] + (P[t[:, 2]] - P[t[:, 0]]) * b[:, None]; s.CN = un(N[t].mean(1)); k = s.scalp(s.C) > 0; s.C, s.CN = s.C[k], s.CN[k]
    def loc(s, p): return (p - s.cen) / s.k           # head-local, about -.1 .. .1
    def scalp(s, p):
        """> 0 inside the hairline"""
        q = s.loc(p); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; front = .046 - .020 * ss(.02, .055, x) + .010 * ss(.045, .06, x); side = -.012 + .0 * x; back = -.080
        line = np.where(y < -.045, front, np.where(y < .008, front + (side - front) * ss(-.045, .005, y), side + (back - side) * ss(.012, .055, y))); ear = (np.hypot((y - .012) / .022, (z + .018) / .036) < 1) & (x > .055); return np.where(ear, -1, z - line)
    def roots(s, n, where=None, seed=0):
        """n evenly spread roots, where(local p) -> keep"""
        r = np.random.default_rng(seed); ok = np.arange(len(s.C)) if where is None else np.nonzero(where(s.loc(s.C)))[0]; ok = ok[r.permutation(len(ok))][:9000]; P = s.C[ok]; pick = [0]; d = np.linalg.norm(P - P[0], axis=1)
        for _ in range(min(n, len(P)) - 1): i = int(d.argmax()); pick.append(i); d = np.minimum(d, np.linalg.norm(P - P[i], axis=1))
        i = ok[np.array(pick)]; return s.C[i], s.CN[i]
    def push(s, p, off, cling=0.):
        _, i = s.T.query(p, k=3); d = ((p[:, None] - s.P[i]) * s.N[i]).sum(2).mean(1); n = un(s.N[i].mean(1)); up = ss(-.10, -.02, s.loc(p)[:, 2]); return p + n * (np.clip(off - d, 0, .03) - np.clip(d - off, 0, .03) * cling * up)[:, None]
def grow(h, root, nrm, length, flow, lift=.35, grav=1., stiff=.72, off=(.006, .016), steps=10, curl=None, target=None, seed=1, cling=.30, part=None):
    """march guide curves. flow(local p, t) -> wanted direction; grav pulls down; curl=(amp m, turns); off = layer height at root and tip"""
    n = len(root); L = np.broadcast_to(length, n).astype(float); r = np.random.default_rng(seed); p = root + nrm * .001; f0 = flow(h.loc(root), np.zeros(n)); f0 = f0 - (f0 * nrm).sum(1, keepdims=True) * nrm; d = un(un(f0) + nrm * np.broadcast_to(lift, n)[:, None]); out = [p.copy()]; o0, o1 = (np.broadcast_to(o, n) for o in off)
    for i in range(steps):
        t = (i + 1) / steps; w = un(flow(h.loc(p), np.full(n, t))); gg = np.clip(np.broadcast_to(grav, n) * ss(.02, .60, t * L / .16), 0, 1)[:, None]; w = un(w * (1 - gg) + np.array([0, 0, -1.]) * (gg + .15 * t)); d = un(d * stiff + w * (1 - stiff)); p = p + d * (L / steps)[:, None]; q = h.push(p, o0 + (o1 - o0) * t, cling); d = un(d + (q - p) * 14); p = q
        if part is not None:       # drapes to the sides of the face instead of across it
            l = h.loc(p); sg = np.where(h.loc(root)[:, 0] >= part, 1., -1.); k = ss(.050, .015, l[:, 2]) * ss(-.030, -.060, l[:, 1]); gap = np.clip(.064 - l[:, 0] * sg, 0, .08); p = p + np.stack([sg * gap * k * .55, gap * k * .25, 0 * k], 1) * h.k
        if target is not None: k = np.broadcast_to(target[1](t), n)[:, None]; p = p * (1 - k) + target[0] * k
        out.append(p.copy())
    G = np.stack(out, 1)
    if curl is not None:
        am, tu, ph = np.broadcast_to(curl[0], n), np.broadcast_to(curl[1], n), r.random(n) * 6.28; T = un(np.gradient(G, axis=1)); a = un(np.cross(T, un(G - h.cen))); b = np.cross(T, a); t = np.linspace(0, 1, steps + 1)[None]; e = am[:, None] * ss(.05, .5, t); th = ph[:, None] + tu[:, None] * t * 6.283; G = G + a * (e * np.sin(th))[..., None] + b * (e * np.cos(th) * .7)[..., None]
    return G
def cards(h, G, width, col, taper=(.75, 1., .35), bend=.35, layer=0., twist=0., across=3, seed=5, face=None):
    """guides (n, m, 3) -> curved ribbons. col: texture column per card; layer 0 inner .. 1 outer drives shade"""
    n, m, _ = G.shape; r = np.random.default_rng(seed); W = np.broadcast_to(width, n)[:, None]; t = np.linspace(0, 1, m)[None]; wt = np.where(t < .35, taper[0] + (taper[1] - taper[0]) * ss(0, .35, t), taper[1] + (taper[2] - taper[1]) * ss(.45, 1, t)) * W
    T = un(np.gradient(G, axis=1)); R_ = un(G - h.cen) if face is None else np.broadcast_to(face, G.shape); below = ss(-.09, -.16, h.loc(G.reshape(-1, 3))[:, 2]).reshape(n, m, 1); flat = R_ * np.array([1, 1, 0]); R_ = un(R_ * (1 - below) + un(flat) * below); S = un(np.cross(T, R_)); U = np.cross(S, T); tw = (np.broadcast_to(twist, n) * r.choice([-1, 1], n))[:, None, None] * t[..., None]; S2 = S * np.cos(tw) + U * np.sin(tw); U2 = np.cross(S2, T)
    a = np.linspace(-1, 1, across); P = G[:, :, None] + S2[:, :, None] * (a[None, None] * wt[..., None] * .5)[..., None] - U2[:, :, None] * ((a ** 2)[None, None] * wt[..., None] * .5 * bend)[..., None]
    Nn = un(U2[:, :, None] + S2[:, :, None] * (a[None, None, :, None] * .55)); Nn = un(Nn * .55 + R_[:, :, None] * .45); c = np.broadcast_to(col, n); fl = r.choice([0, 1], n)[:, None, None]; uu = (a[None, None] * .5 + .5); uu = np.where(fl > 0, 1 - uu, uu); uv = np.stack([np.broadcast_to((c[:, None, None] + .04 + .92 * uu) / COLS, (n, m, across)), np.broadcast_to(1 - (t[..., None] * .985 + .003), (n, m, across))], -1)
    ao = np.clip(.42 + .30 * np.broadcast_to(layer, n)[:, None] + .32 * ss(0, .4, t) - .10 * (1 - np.broadcast_to(layer, n)[:, None]) * t, .2, 1); C = np.zeros((n, m, across, 4)); C[..., 0] = ao[..., None]; C[..., 1] = t[..., None]; C[..., 3] = 1; C[..., 2] = ss(.000, .050, h.loc(P.reshape(-1, 3))[:, 2]).reshape(n, m, across)      # height on the skull: hats cut the hair above their brim
    i = np.arange(n * m * across).reshape(n, m, across); q = np.stack([i[:, :-1, :-1], i[:, :-1, 1:], i[:, 1:, 1:], i[:, 1:, :-1]], -1).reshape(-1, 4); F = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return dict(p=P.reshape(-1, 3), n=Nn.reshape(-1, 3), uv=uv.reshape(-1, 2), c=C.reshape(-1, 4), f=F)
def tie(h, at, size, dirn, mat='Fixed.leather'):
    """small band around a tail"""
    d = un(np.array(dirn, float)); a = un(np.cross(d, [1, .1, .2])); b = np.cross(d, a); th = np.linspace(0, 2 * np.pi, 17)[:-1]; P, N, F = [], [], []
    for k, (z, r_) in enumerate([(-.5, .86), (-.35, 1), (.35, 1), (.5, .86)]):
        for x in th: v = a * np.cos(x) + b * np.sin(x); P.append(at + v * size * r_ + d * z * size * .9); N.append(v)
    for k in range(3):
        for i in range(16): j = (i + 1) % 16; F += [(k * 16 + i, k * 16 + j, k * 16 + 16 + j), (k * 16 + i, k * 16 + 16 + j, k * 16 + 16 + i)]
    P = np.array(P); return mat, dict(p=P, n=np.array(N), uv=P[:, [0, 2]], c=np.tile([.9, .3, 0, 1], (len(P), 1)), f=np.array(F))
def join(L):
    o = 0; F = []
    for q in L: F.append(q['f'] + o); o += len(q['p'])
    return {**{k: np.concatenate([q[k] for q in L]) for k in ('p', 'n', 'uv', 'c')}, 'f': np.concatenate(F)}
def weights(h, p, loose=1.):
    z = p[:, 2]; b = {q[0]: q for q in body.bones(h.sex)}; z0, z1 = b['hair_1'][2][2], b['hair_2'][2][2]; front = ss(-.02, .05, h.loc(p)[:, 1]); k = ss(z0 + .02, z0 - .12, z) * loose; k2 = ss(z1 + .05, z1 - .12, z); W = np.zeros((len(p), len(body.NAMES))); W[:, ID['head']] = 1 - k; W[:, ID['hair_1']] = k * (1 - k2); W[:, ID['hair_2']] = k * k2; return W
V = lambda x, y, z: np.stack(np.broadcast_arrays(x, y, z), -1).astype(float)
from . import hairstyles
def main(ids):
    if not ids or 'tex' in ids: textures()
    ids = [int(i) for i in ids if i.isdigit()] or sorted(hairstyles.STYLE)
    for sex in 'mf':
        h = Head(sex)
        for i in ids:
            pr = hairstyles.STYLE[i](h); hair = join([q for q in pr if isinstance(q, dict)]); ex = [q for q in pr if isinstance(q, tuple)]; g = glbw.Glb(); g.skeleton(body.rest(sex)); P = [('Hair.strand', hair)] + ex
            for _, d in P: d['w'] = weights(h, d['p'])
            g.mesh('Hair', P); g.save(f'{OUT}hair_{i:02d}_{sex}.glb'); print(i, sex, len(hair['f']))
if __name__ == '__main__': main(sys.argv[1:])
