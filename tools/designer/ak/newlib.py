"""Parts for the anime gear sets: bows, capes, feathers, flames, collars, ties. Flat colours, big shapes."""
from .gearlib import *
from .set_ragged import tw, tassel
from .set_ronin import sph_m
from .set_shadow import star, moon
from .set_hype import chain_links
BACK = v3(0, 1, 0); FRONT = v3(0, -1, 0); UP = v3(0, 0, 1)
def smoothw(m, it=6): m.W = laplace(m.w(), m.F, it, .5); return m
def face(m, d):
    """flip an open sheet so that it faces along d (vector or function of points)"""
    n = m.normals()[0]; q = d(m.V) if callable(d) else A(d, float); return m if (n * q).sum() > 0 else m.flip()
def rigid(m, **b): m.W = None; m.bind(**b); return m
def allw(ms, W): 
    for m in ms: m.W = np.repeat(A(W)[None], len(m.V), 0)
    return ms
def wat(p, mode='trunk'): return R.weights(A(p, float)[None], mode)[0]
def bow(c, s, mat='Primary', n=BACK, up=UP, tails=.55, knot=None, spread=.35, droop=.0, tint=1.):
    """big ribbon. returns list; tails hang on the cloth_back bones"""
    c = A(c, float); n = unit(n); x = unit(np.cross(up, n)); up = np.cross(n, x); out = []
    for g in (1, -1):
        t = np.linspace(0, 1, 15); dx = g * s * np.sin(np.pi * t) ** .75; dy = s * .20 * np.sin(2 * np.pi * t); h = s * (.13 + .40 * np.sin(np.pi * t) ** 1.2); u = np.linspace(-1, 1, 7)
        P = c + dx[:, None, None] * x + (dy[:, None] + .035 * s * np.cos(u * 6)[None] * np.sin(np.pi * t)[:, None])[..., None] * n + (u[None] * h[:, None] + (.12 * s - droop * s) * np.sin(np.pi * t)[:, None])[..., None] * up; m = grid(P, mat=mat); m = m.solidify(.004); m.C *= np.r_[np.repeat(.78 + .22 * np.sin(np.pi * t), 7), np.repeat(.70 + 0 * t, 7)][:, None] * tint; out.append(m)
        if tails:
            t = np.linspace(0, 1, 12); L = s * tails * 3.; w = s * (.10 + .16 * t); u = np.linspace(-1, 1, 5); cx = g * s * (.06 + spread * t ** .9); notch = np.abs(u) * s * .16 - s * .08
            P = c + (cx[:, None] + u[None] * w[:, None])[..., None] * x + (.02 * s + .10 * s * np.sin(t * 5 + g))[:, None, None] * n - (L * t[:, None] + notch[None] * (t[:, None] > .99) - .04 * s)[..., None] * up; m = grid(P, mat=mat); m = face(m, n).solidify(.004); m.tag = 'tail'; m.C *= tint; out.append(m)
    k = M(*sph_m(c + n * .03 * s, (.17 * s, .13 * s, .19 * s)), knot or mat); k.V = c + (k.V - c)[:, [0]] * x + (k.V - c)[:, [1]] * n + (k.V - c)[:, [2]] * up; k = k.fixout(); k.C *= .9 * tint; out.append(k); return out
def clothback(m, z0=1.05, base='hips'):
    """hanging parts behind: base bone at the top, cloth_back below"""
    z = m.V[:, 2]; q = sstep(z0, z0 - .22, z); lo = sstep(.74, .54, z); W = np.zeros((len(z), len(R.NAMES))); W[:, R.ID['cloth_back_1']] = q * (1 - lo); W[:, R.ID['cloth_back_2']] = q * lo; W[:, R.ID[base]] = 1 - q; m.W = W; return m
def cape(z0=1.49, z1=.50, w0=.125, w1=.27, mat='Primary', nu=23, nv=17, wave=.016, nw=11., y0=.085, bulge=.135, x0=0., tail=.05, hem=None, clear=.034, taper=None):
    a = np.linspace(-1, 1, nu); rows = []
    for u in np.linspace(0, 1, nv):
        z = z0 + (z1 - z0) * u; w = w0 + (w1 - w0) * u ** .8; y = y0 + bulge * np.sin(min(u * 2.6, 1.57)) + tail * u + wave * np.sin(a * nw) * (.15 + u) - .055 * a ** 2 * (1 - u * .4); rows.append(np.stack([x0 * u + a * w, y, np.full(nu, z) - .03 * np.abs(a) * (1 - u) + (0 if hem is None else hem(a) * u ** 2)], 1))
    k = face(grid(np.array(rows), mat=mat), BACK); d = body(k.V); k.V += unit(grad(body, k.V, 4e-3)) * np.maximum(clear - d, 0)[:, None]; z = k.V[:, 2]; W = np.zeros((len(k.V), len(R.NAMES))); q = sstep(1.14, .88, z); lo = sstep(.76, .54, z); W[:, R.ID['cloth_back_1']] = q * (1 - lo); W[:, R.ID['cloth_back_2']] = q * lo
    W += R.weights(np.c_[k.V[:, 0] * .55, k.V[:, 1] * .3, np.maximum(z, 1.10)], 'trunk') * (1 - q)[:, None]; k.W = W; k.nu, k.nv = nu, nv; return k
def ribbonw(f, C, w, off, mat, n=24, thick=.0025):
    """strap of varying half width w(t) lying on f"""
    C = snap(f, resample(A(C, float), n)); t = np.linspace(0, 1, n); T = unit(np.gradient(C, axis=0)); N = unit(grad(f, C, 3e-3)); S1 = unit(np.cross(N, T)); W_ = np.array([w(x) for x in t]) if callable(w) else np.full(n, w); rows = [snap(f, C + S1 * (W_ * u)[:, None]) for u in (-1, -.5, 0, .5, 1)]; rows = [r + unit(grad(f, r, 3e-3)) * (off + thick * (1 - u * u)) for r, u in zip(rows, (-1, -.5, 0, .5, 1))]; m = grid(np.stack(rows, 1), mat=mat); m = m if (m.normals()[0].reshape(n, 5, 3)[:, 2] * N).sum() > 0 else m.flip(); m.w(); return m.solidify(.003)
def flame(h=.06, w=.022, mat='Glow', t=.010):
    a = [(0, -.02), (.75, .05), (1., .30), (.70, .52), (.62, .72), (.10, 1.), (.05, .70), (-.22, .80), (-.55, .62), (-.50, .48), (-.95, .34), (-.80, .06)]; return plate(outline([(x * w, y * h) for x, y in a], 26), t, .003, mat, dome=t * .5, n_in=1)
def collar(h=.045, r=.074, flare=.02, back=.024, gap=26, mat='Secondary', z=1.490, lay=0., n=26, pts=.0):
    """standing or folded collar around the neck, open at the front"""
    a = np.radians(np.linspace(gap, 360 - gap, n)); rows = []; e = np.abs(np.linspace(-1, 1, n)); D = np.stack([np.sin(a) * 1.10, -np.cos(a), 0 * a], 1); zz = z - .030 * np.clip(np.cos(a), 0, 1) + .012 * np.clip(-np.cos(a), 0, 1)
    if lay: prof = [(0, 0, 0), (.004, .55, 0), (.010, 1, 0), (.018, .92, 0), (.030 + lay * .4, .30, .5), (.036 + lay, -.35, 1.)]
    else: prof = [(flare * u ** 1.5, u, u) for u in np.linspace(0, 1, 6)]
    for o, v, k in prof: rows.append(D * (r + o + pts * k * e ** 6 * .3)[..., None] * v3(1, 1, 0) + v3(0, back, 0) + np.stack([0 * a, 0 * a, zz + h * v - pts * k * e ** 6], 1))
    m = face(grid(np.array(rows), mat=mat), lambda P: P - v3(0, back, z)); m = tw(m); return m
def on(ms, f, p, d=(0, 1, 0), lift=.0, up=UP):
    """place flat decorations modelled in the XY plane (z out) on a surface point"""
    q, n = at(f, p, d); return [tw(placed(m, q + n * lift, n, up)) for m in (ms if isinstance(ms, list) else [ms])]
def flat(name, c, metal=0.): return m_(c, .8, metal)
def star5_(r, t=.006, mat='Trim'): a = np.arange(10) / 10 * 2 * np.pi + np.pi / 2; q = np.where(np.arange(10) % 2, r * .50, r); return plate(np.stack([np.cos(a) * q, np.sin(a) * q], 1), t, min(.0018, t * .3), mat, dome=t * .7, n_in=1)
def rrect(w, h, r=.25, n=5):
    r = min(w, h) * r; o = []
    for cx, cy, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)): o += [(cx + r * math.cos(math.radians(a0 + 90 * i / (n - 1))), cy + r * math.sin(math.radians(a0 + 90 * i / (n - 1)))) for i in range(n)]
    return o
def shirt(off=.007, mat='Primary', neck=(.03, .03, .0, 1.492, 1.6), sl=1.9, loose=.004, z=.985):
    ms = [shell(off, [lambda P: arm_hole(P, .150, .085), neckline(*neck), lambda P: P[:, 2] - z], mat=mat, dec=.45), skin_torso(lambda c: c[:, 2] > 1.38)]
    if sl: ms.append(sleeve(lambda P, t: off + loose * np.sin(np.clip(t / sl, 0, 1) * np.pi), -.1, sl, .003, mat, dec=.5, r=.12))
    return ms
def coat(off=.017, mat='Primary', gap=.034, vee=.10, slv=1.85, trim='Trim', z=1.045, r=.005, cuff=.0, top=1.505):
    """open front coat body and sleeves with piping"""
    op = lambda P: np.where(P[:, 1] < 0, np.abs(P[:, 0]) - (gap + vee * sstep(1.28, 1.50, P[:, 2])), .05); j = sheet(body, lambda P: off + .003 * fold(P, (.3, .1, 1), 9, 1, .5, 3), [op, lambda P: top - P[:, 2] + .4 * np.maximum(0, np.abs(P[:, 0]) - .08), lambda P: P[:, 2] - z, lambda P: .16 - np.where(isarm(P), armt(P), -1)], dec=.6)
    ms = hems(j, r, trim, lambda P: (P[:, 1] < -.01) & (np.abs(P[:, 0]) < .15)) + [j.solidify(.005)]
    if slv: ms.append(sleeve(lambda P, t: off * .75 + .010 * np.exp(-((t - .15) / .2) ** 2) + cuff * sstep(slv - .5, slv, t), .02, slv, .004, mat, r=.15, inner=False))
    return ms
def cuffs(t, h, off, mat, sr=1, prof='flat'):
    g = lambda P: arm(sym(P)); c, d = (S_ + ADIR * t * LUA, ADIR) if t < 1 else (E_ + FD * (t - 1) * LLA, FD); return both(ringm(g, c, d, h, off, mat, 30, r=.14, prof=prof))
def tails(z0, z1, a0, a1, off=.02, flare=.13, mat='Primary', trim='Trim', pleats=6, amp=.018, hem=None, lining=None, seed=2, r=.006, p=1.0, nu=64, nv=11):
    sk = skirt(z0, z1, off, flare, pleats, amp, a0, a1, nu=nu, nv=nv, hem=hem, mat=mat, solid=False, seed=seed, p=p); ms = (hems(sk, r, trim) if trim else []) + [sk.solidify(.005)]
    if lining: li = skirt(z0 - .01, z1 + .025, off - .012, flare - .022, pleats, amp, a0 + 1.5, a1 - 1.5, nu=nu // 2 + 4, nv=7, hem=hem, mat=lining, seed=seed, p=p); ms.append(li)
    return ms
def stick(L, **b): return [rigid(m, **b) for m in L]
def feather(L, w, mat, bend=.12, tipm=None):
    m = leaf(L, w, mat, bend=bend, fold_=.18, nx=9)
    if tipm: m.mat[m.centers()[:, 1] > L * .66] = tipm
    m.solid = True; return m
def longboot(top=.42, mat='Primary', solem='Secondary', heel=.016, off=.004, cuffm='Trim', toe=None):
    f = lambda P: shoe(sym(P)) - off; b = sheet(f, .002, [lambda P: top + .02 * np.cos(np.arctan2(P[:, 0] - .107, -P[:, 1])) - P[:, 2], lambda P: P[:, 0] - .001], (axis(.02, .20, .0105), axis(-.25, .13, .0110), axis(.0, top + .05, .0130)), mat, .55); c = b.centers()
    if toe: b.setmat(toe, (c[:, 1] < -.155) & (c[:, 2] < .09))
    return hems(b, .0075, cuffm, lambda P: P[:, 2] > .1) + [b.solidify(.005), sole(heel, .008, solem)]
