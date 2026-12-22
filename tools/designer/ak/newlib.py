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
