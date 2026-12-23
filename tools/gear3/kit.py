"""The wardrobe workshop, part 3: whole garments with sensible defaults (jackets, trousers, gloves, boots, collars, pauldrons, capes, belts), to be dressed up by the sets."""
from .plates import *
def Zs(c):
    """landmark heights of this body"""
    J = c.J; k = c.k; return dict(waist=J['spine'][2] - .03 * k, hip=J['hip'][2], neck=J['neck'][2], sh=J['shoulder'][2], chest=J['chest'][2] + .10 * k, knee=J['knee'][2], ankle=J['ankle'][2], elbow=J['elbow'][2])
def neckline(c, o, drop=.012, slope=.60): n = c.J['neck']; return (n[2] - drop * c.k + slope * (o.y - n[1]) - o.z)
def scaled(f, k): return (lambda o: f(o) * k) if callable(f) else f * k
def noarm(q, lim=.4): m = LR(q, 'upper_arm', 'lower_arm', 'hand')[q.f].mean(1) < lim; return q.faces(m)
def wrinkle(q, amp, c=None, fa=26., fr=7., D=None, seed=0.):
    """creases running across the garment: noise stretched round the limb. amp = metres (number or per vertex)"""
    t = Topo(q); x = t.get(q.p); D = t.get(c.axes(q) if D is None else np.broadcast_to(A(*D), q.p.shape)); w = noise(x, 9) * .02; al = (x * D).sum(1) + w; r = noise(np.c_[al * fa, (x - D * al[:, None]) * fr] [:, :3] + seed, 1., 2); r = np.sign(r) * np.abs(r) ** .8; a = t.get(np.broadcast_to(np.asarray(amp, float), (len(q.p),))); return repose(q, x + t.normals(x) * (r * a)[:, None])
def jacket(c, hem, sleeve=1.93, neck=(.012, .60), off=.011, ease=None, L=.02, belt=None, sim=True, wrap=16, extra=None, pin=None, steps=150, kb=.10, g=.0005, stiff=1.9, over=None):
    """trunk and sleeves in one piece. hem = height (number or function of co), sleeve = arm coordinate where it ends (0 shoulder, 1 elbow, 2 wrist; < 0 sleeveless)"""
    def f(o): h = hem(o) if callable(hem) else hem; d = smin(o.z - h + 10 * o.armw, (sleeve - o.arm) * .27, neckline(c, o, *neck)); return smin(d, extra(o)) if extra else d
    q = c.shell(f, L, off, wrap); col = Under(join([Part(c.form.p, c.form.f, w=c.form.w)] + [Part(o_.p, o_.f, w=o_.w) for o_ in over])) if over else None
    if over: q = c.wrap(q, off, 4, u=col)
    if sim:
        z = Zs(c); E = ease or (lambda o: (1.02 + .10 * o.armw * bump(o.arm, 1.05, .45) + .06 * o.armw * bump(o.arm, 1.75, .3) + .01 * (1 - o.armw), 1.03 + .05 * o.armw))
        def P(o): p = np.maximum(ss(.03, .0, neckline(c, o, *neck)), ss(stiff, stiff + .08, o.arm) if sleeve > 0 else 0 * o.x); p = np.maximum(p, bump(o.z, belt, .040 * c.k) * (1 - o.armw)) if belt else p; return np.maximum(p, pin(o)) if pin else p
        q = c.sim(q, E, scaled(off, .75), P, steps=steps, kb=kb, g=g, u=col)
    return thin(q, .55, 6e-10)
def trousers(c, top, bottom=1.97, off=.009, ease=None, L=.024, pin=None, sim=True, wide=0., steps=150, kb=.10):
    """top = waist height, bottom = leg coordinate where they end (1 knee, 2 ankle). wide = extra room below the hip"""
    J = c.J; q = c.shell(lambda o: smin((top(o) if callable(top) else top) - o.z - 10 * o.armw, (bottom - o.leg) * .45, o.z - .0), L, lambda o: (off(o) if callable(off) else off) * (1 - .45 * ss(1.12, 1.4, o.leg) * (bottom > 1.9)) + wide * ss(0, .5, o.leg) * o.legw, 12)
    if not sim: return thin(q, .6, 6e-10)
    E = ease or (lambda o: (1.03 + .10 * bump(o.leg, 1.0, .22) + .02 * ss(1.55, 1.95, o.leg), 1.03 + .05 * o.legw)); P = lambda o: np.maximum(ss(.03, .0, (top(o) if callable(top) else top) - o.z), np.maximum(ss(.05, .01, bottom - o.leg), pin(o) if pin else 0)); return thin(c.sim(q, E, scaled(off, .8), P, steps=steps, kb=kb), .55, 6e-10)
def gloves(c, start=1.86, off=.0028, fingers=1., cuff=.006, L=.018):
    """fingers = how much of them is covered (1 all, .35 fingerless). Both hands"""
    J = c.J; F = J['F']; tip = lambda p: smin(*[_fcut(p, F[i], fingers, 1 if i > 1 else .85) for i in range(1, 6)]) if fingers < 1 else 1.
    def f(o): d = (o.arm - start) * .24; return smin(d, tip(np.c_[o.ax, o.y, o.z])) if fingers < 1 else d
    q = c.shell(f, L, lambda o: off + (cuff - off) * ss(2.12, 1.95, o.arm), 0); return q
def _fcut(p, ch, k, s):
    """positive before the point k along one finger, large elsewhere"""
    L = sum(np.linalg.norm(b - a) for a, b in zip(ch, ch[1:])); d = np.full(len(p), 1e9); t = np.zeros(len(p)); r = 0
    for a, b in zip(ch, ch[1:]): v = b - a; l = np.linalg.norm(v); u = ((p - a) @ v) / l; w = np.clip(u, 0, l); e = np.linalg.norm(p - a - w[:, None] * v / l, axis=1); m = e < d; d[m] = e[m]; t[m] = (r + u)[m]; r += l
    return np.where(d < .017, k * s * L - t, .05)
def boots(c, top=1.35, off=.010, toe=.0, ease=.006, folds=.004, heel=.022, sole='Fixed.leather', width=.004, n=18, flare=.0, point=.35, slouch=0.):
    """one left boot as clean loft: (upper, sole, heel block). top = leg coordinate of the shaft's edge"""
    J = c.J; k = c.k; u = c.u('foot'); an, kn, ba = J['ankle'], J['knee'], J['ball']; zt = an[2] + (kn[2] - an[2]) * (2 - top); zp = an[2] + .035 * k; R = []; low = .010
    fx = u.q.p[u.q.p[:, 2] < .05]; y0, y1 = fx[:, 1].min() - .012 - toe, fx[:, 1].max(); xm = lambda y: np.interp(-y, [-y1, -an[1], -ba[1], -y0], [an[0], an[0], ba[0] - .001, ba[0] - .010 * k]); piv = A(an[0], an[1] - .052 * k, zp)
    def ring(ce, e1, e2, add):
        a = np.arange(n) / n * 2 * np.pi; D = np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2; t, h, _ = u.t.rays(ce + D * .22, -D, .22); r = np.where(h >= 0, .22 - t, np.nan); r = np.where(np.isfinite(r), r, np.nanmean(r) if np.isfinite(r).any() else .02); r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2); return ce + D * (r + add)[:, None]
    e1 = A(0, -1, 0); ex = A(1, 0, 0); m = max(4, int((zt - zp) / (.030 * k)))
    for i, z in enumerate(np.linspace(zt, zp, m, endpoint=False)):
        s = (z - an[2]) / (kn[2] - an[2]); ce = an + (kn - an) * s; ce[2] = z; w = i / m; f = folds * np.sin(i * 2.4 + 1.3 * np.sin(np.arange(n) * .7)) * ss(.2, .9, w) + slouch * (1 if i % 2 else -1) * ss(.05, .4, w); R.append(ring(ce, e1, ex, off + ease * (1 - w) + flare * (1 - w) ** 3 + f))
    for ph in np.radians([0, 22, 44, 66, 88]): d = A(0, np.cos(ph), -np.sin(ph)); ce = piv + d * (.050 * k); R.append(ring(ce, -d, ex, off * .8 + folds * .5 * np.sin(ph * 9)))
    ys = np.linspace(piv[1] - .012, y0, 8)
    for i, y in enumerate(ys):
        w = (i + 1) / 8; hy = max(y, fx[:, 1].min() + .012); ce = A(xm(y), hy, .032 * k); q = ring(ce, A(0, 0, 1), ex, off * .7); q[:, 1] = y; sh = 1 - ss(.55, 1.0, w) * point; sh = sh * (np.sqrt(np.clip(1 - ((w - .72) / .29) ** 2, .0, 1)) if w > .72 else 1); q[:, 0] = xm(y) + (q[:, 0] - xm(y)) * sh; zt = q[:, 2].max(); top_z = zt if w < .4 else lerp(zt0, .034 * k + .004, ss(.35, 1.05, w)); zt0 = zt if w < .4 else zt0; q[:, 2] = low + np.clip(q[:, 2] - low, 0, None) * (top_z - low) / (zt - low); R.append(q)
    P = np.array(R); P[..., 2] = np.maximum(P[..., 2], low); q = grid(P, True); q = orient(q, P.mean((0, 1))) ; cen = P.mean(1)
    x = q.p[q.f]; ff = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); mc = x.mean(1); ne = np.linalg.norm(mc[:, None] - cen, axis=2).argmin(1); q = q if ((mc - cen[ne]) * ff).sum() > 0 else _flip(q); bot = q.p[:, 2] < low + 1e-4; q.c[:, 2] = ss(.10, .01, q.p[:, 2]) * .5; q.c[bot, 0] = .3
    # sole: outline from the widest points of every slice
    yy = np.r_[np.linspace(y1 + .002, y0 + .004, 13)]; W_ = []; low_p = P.reshape(-1, 3); low_p = low_p[low_p[:, 2] < .045]
    for y in yy: s = low_p[np.abs(low_p[:, 1] - y) < .016]; W_.append((s[:, 0].min(), s[:, 0].max()) if len(s) else (np.nan, np.nan))
    W_ = np.array(W_); W_ = np.stack([np.interp(yy[::-1], yy[::-1][np.isfinite(W_[::-1, i])], W_[::-1, i][np.isfinite(W_[::-1, i])])[::-1] for i in (0, 1)], 1); W_ = np.c_[W_[:, 0] - width * .4, W_[:, 1] + width * .4]; md = W_.mean(1); hw = (W_[:, 1] - W_[:, 0]) / 2; hw[0] *= .55; hw[-1] *= .62; hw[-2] *= .95; ol = np.r_[np.c_[md + hw, yy], np.c_[md - hw, yy][::-1]]; ol = curve(np.c_[ol, 0 * ol[:, 0]], 2, True)[:, :2]; ol = ol if area(ol) > 0 else ol[::-1]
    def slab(o, z0, z1): o2 = np.c_[o, np.full(len(o), z1)]; o1 = np.c_[o, np.full(len(o), z0)]; s = orient(grid(np.array([o2, o1]), True), np.r_[o.mean(0), (z0 + z1) / 2]); Q, T = fill(o, .05); t = orient(Part(np.c_[Q, np.full(len(Q), z1)], T, Q), n=(0, 0, 1)); s.c[:, 1] = .5; s.c[:, 2] = .5; t.c[:, 0] = .5; return join([s, t])
    hz = heel; so = slab(ol, 0 if hz < .012 else .0, .014); ho = ol[ol[:, 1] > an[1] - .012]; hb = slab(ho[np.argsort(np.arctan2(*(ho - ho.mean(0)).T[::-1]))], 0, hz) if hz >= .012 else None; sol = join([so, hb]) if hb is not None else so; return q, sol
def bindfoot(c, q): return c.u('foot').bind(q, it=2)
def pair(P, mat, q, **k): P.add(mat, q, **k); P.add(mat, mirror(q), **k)
def loopat(q, c, sel):
    """closed border loop of a part near sel(p) as (P sorted by angle, angle)"""
    L = [l for l in lines(q, sel=sel)]; P = np.concatenate([l[0] for l in L]); th = np.arctan2(P[:, 0], -(P[:, 1] - c.J['neck'][1])); o = np.argsort(th); return P[o], th[o]
def collar(c, q, h=.08, lean=.018, th=(-172, 172), t=.004, rows=4, L=.016, hf=None, top=.7, sink=.012, off=.002, belly=0., curl=0.):
    """standing collar on the neckline of q. h = height, lean = how far it opens at the top, hf(angle) scales the height; open where the angle range ends (0 = front, so (8, 352) opens in front)"""
    n = c.J['neck']; P, a = loopat(q, c, lambda p: (p[:, 2] > n[2] - .16 * c.k) & (np.hypot(p[:, 0], p[:, 1] - n[1]) < .17)); a3 = np.r_[a - 2 * np.pi, a, a + 2 * np.pi]; P3 = np.r_[P, P, P]; m = max(8, int(np.radians(th[1] - th[0]) * .085 / L)); T = np.linspace(*th, m + 1); R = np.radians(T); B = np.stack([np.interp((R + np.pi) % (2 * np.pi) - np.pi, a3, P3[:, i]) for i in range(3)], 1); B = np.r_[B[:1], (B[:-2] + 2 * B[1:-1] + B[2:]) / 4, B[-1:]]; D = np.stack([np.sin(R), -np.cos(R), 0 * R], 1); H = h * c.k * (hf(T) if hf else np.ones(len(T))); G = []
    for i in range(rows + 1): v = i / rows; G.append(B + D * (off - sink * .3 * (i == 0) + lean * v ** 1.2 + belly * np.sin(np.pi * v) + curl * v ** 4)[..., None] * np.ones((len(R), 1)) + np.outer(H * v - sink * (1 - v) ** 3, A(0, .10, 1)))
    g = grid(np.array(G)); g = orient(g, n + A(0, 0, .02)); u = Under(q); r = np.repeat(np.linspace(0, 1, rows + 1), m + 1); b = u.bind(g, np.repeat(B[None], rows + 1, 0).reshape(-1, 3)); w = np.zeros_like(b.w); w[:, ID['neck']] = top; w[:, ID['chest']] = 1 - top; b.w = b.w * (1 - ss(0, .8, r))[:, None] + w * ss(0, .8, r)[:, None]; return b, D, T
def noserig(*a): pass
def armcyl(c, u, a, b, th=(-120, 120), off=.006, extra=None, smooth=2., pad=.06, ref=(1, -.15, .75), far=.3, n=(49, 40)):
    """map round the left arm between two arm coordinates; angle 0 = outside, negative = front"""
    J = c.J; ch = [J['shoulder'], J['elbow'], J['wrist'], J['knuckle']]; P = lambda t: ch[0] + (ch[1] - ch[0]) * t if t < 1 else ch[1] + (ch[2] - ch[1]) * (t - 1) if t < 2 else ch[2] + (ch[3] - ch[2]) * (t - 2); p, q = P(a), P(b); L = np.linalg.norm(q - p); return Cyl(u, p, q, ref, th, (-pad, L + pad), off, smooth, extra, far, n)
def legcyl(c, u, a, b, th=(-130, 130), off=.006, extra=None, smooth=2., pad=.06, ref=(0, -1, 0), far=.3, n=(49, 44)):
    """map round the left leg; angle 0 = front, positive = towards the outside (or inside, see .R)"""
    J = c.J; ch = [J['hip'], J['knee'], J['ankle']]; P = lambda t: ch[0] + (ch[1] - ch[0]) * t if t < 1 else ch[1] + (ch[2] - ch[1]) * (t - 1); p, q = P(a), P(b); L = np.linalg.norm(q - p); return Cyl(u, p, q, ref, th, (-pad, L + pad), off, smooth, extra, far, n)
def lame(w, l, dip=.02, top=0., r=1): 
    """outline of one curved lame: w wide, l long, lower edge bulging by dip; v grows downwards"""
    return shape((-w / 2, 0), (-w / 4, -top, 1), (0, -top * 1.3, 1), (w / 4, -top, 1), (w / 2, 0), (w / 2 * .97, l), (w / 4, l + dip, 1), (0, l + dip * 1.35, 1), (-w / 4, l + dip, 1), (-w / 2 * .97, l))
def pauldron(c, P, u, n=3, w=.27, l=.055, first=.10, at=-.42, flare=.010, over=.016, mat='Metal.dark', rim='Trim.silver', orn=None, puff=.006, dip=.018, bones=None, ref=(1, -.12, .9), rimw=.007, mir=True, L=.024, off=.012, shrink=.94, hi=.0022):
    """shoulder cap plus lames down the upper arm. orn(P, map, i, w, l) decorates lame i (returns [(mat, part)])"""
    J = c.J; k = c.k; La = np.linalg.norm(J['elbow'] - J['shoulder']); v = 0.; bones = bones or {'upper_arm_L': .55, 'shoulder_L': .45}
    for i in range(n):
        ln = (first if i == 0 else l) * k; wi = w * k * shrink ** i; off_i = off + (n - i) * .0042
        M = armcyl(c, u, at, 1., (-118, 118), off_i, lambda U, V, v0=v, ln=ln: flare * np.clip((V - v0) / ln, 0, 1.3) ** 1.6 + (.004 if i == 0 else 0), 2.2, .02, ref); out = tr(lame(wi, ln, dip * k, (.030 if i == 0 else .004) * k), 0, v); pl = plate(M, out, mat, rim, rimw, hi, .004, L * k, puff if i == 0 else puff * .4, back=True); pl += orn(P, M, i, wi, ln, v, pl.h) if orn else []; P.plates(pl, u, bones if i < 2 else {'upper_arm_L': .8, 'shoulder_L': .2}, mir=mir); v += ln - over * k
    return v
def fmap(c, u, z, th=0., size=(.16, .16), off=.004, smooth=2., tilt=0., **k):
    """flat map on the trunk at height z and angle th (degrees, 0 front, 90 left side); u axis = viewer's right, v = up"""
    a = np.radians(th); n = A(np.sin(a), -np.cos(a), tilt); return Flat(u, A(0, c.ym, z) + n * A(1, 1, 0) * .1, n, (0, 0, 1), size, off, smooth, **k)
def stick(st, *qs): return [st.bind(q) for q in qs]
def straps_with_buckle(P, st, x, mat='Secondary.hide', metal='Metal.silver', bw=1.25, bh=1.3, hole=5, ends=(0, 0), r=.0022, keeper=True):
    """a finished strap: leather, buckle at x, punched holes and a keeper loop"""
    P.add(mat, st.bind(st.body(ends))); w = st.w; P.add(metal, st.bind(st.put(buckle(w * bw, w * bh, r), x, h=-.001)), 40)
    if hole: P.add('Fixed.hide', st.bind(st.holes(x + w * 1.1 / st.L, hole, w * .55, .0022)), 30)
    if keeper: P.add(mat, st.bind(st.put(box(w * .28, w * 1.14, .0045, .0015), x + w * 1.0 / st.L * (1 if hole == 0 else -.95), h=-.001)))
def patch(P, u, M, name='Primary.leather', **k): P.plates([(a, b) for a, b in plate(M, k.pop('out'), name, **k)], u)
def hide(q, d, m=.012):
    """drop the faces that a panel on top covers completely"""
    return q.faces(~(d[q.f] > m).all(1))
def panel(P, q, d, mat, off=.0045, t=.006, pipe=None, r=.003, stitch=0., back=0, sel=None, puff=0., wear=None, step=.034):
    """a leather or cloth panel on top of q where d >= 0, with piping on its edge and a stitched line inside. Returns the bare panel surface"""
    o = cut(q, d); T = Topo(o); h = off
    if puff: x = np.where(T.border, 0, 1.); [x.__setitem__(slice(None), np.where(T.border, 0, T.smooth(x, 1))) for _ in range(3)]; h = off + puff * x[o.key]
    o = o.offset(h); P.add(mat, rim_of(o, back, t), wear=wear)
    if pipe: beads(P, o, pipe, sel=sel, r=r, step=step, u=Under(o))
    if stitch: d2 = np.asarray(d, float); q2, dd = split(q, d2 - stitch); m = np.abs(dd) == 0; beads(P, q.offset(off + (0 if np.ndim(h) == 0 else 0)), pipe or mat, d2 - stitch, sel, r * .55, step, h=.3, u=Under(o))
    return o
def beads(P, q, mat, d=None, sel=None, r=.0028, step=.034, h=.4, u=None):
    """piping along a line of a part"""
    u = u or Under(q)
    for p, n, cl in lines(q, d, sel):
        if np.linalg.norm(np.diff(p, axis=0), axis=1).sum() < .04: continue
        p, n = resample(p, step, cl, n); p = smoothline(p, 1, cl); p, n = u.push(p, 0.); b = _out(sweep(p + n * r * h, n, A((-1, -.6), (-.6, .75), (.6, .75), (1, -.6)) * r, cl), p, n); b.c[:, 1] = np.tile([0, .5, .5, 0], len(b.p) // 4 + 1)[:len(b.p)]; b.c[:, 0] = np.tile([.45, 1, 1, .45], len(b.p) // 4 + 1)[:len(b.p)]; k = np.linalg.norm(b.p[:, None] - p, axis=2).argmin(1); P.add(mat, u.bind(b, p[k]), 60)
def wrapstrap(P, c, u, t, w=.022, mat='Secondary.hide', metal='Metal.silver', x=.0, slope=0., bk=True, limb='arm', mir=True, start=0., th=.0035, lift=.0015, studs=0):
    """buckled strap round the left limb at coordinate t; x = where the buckle sits (0..1), slope tilts it"""
    J = c.J; ch = [J[n] for n in (('shoulder', 'elbow', 'wrist', 'knuckle') if limb == 'arm' else ('hip', 'knee', 'ankle'))]; i = min(int(t), len(ch) - 2); a, b = ch[i], ch[i + 1]; ce = a + (b - a) * (t - i); ax = unit(b - a); r = unit(np.cross(ax, A(0, 1, 0)) if limb == 'arm' else A(0, -1, 0) - ax * ax[1] * -1); r = r if limb != 'arm' or r[0] > 0 else -r; s = np.cross(ax, r); th_ = np.arange(20) / 20 * 2 * np.pi + start; D = np.cos(th_)[:, None] * r + np.sin(th_)[:, None] * s; T, k, _ = u.t.rays(ce + D * .2, -D, .2); d = np.where(k >= 0, .2 - T, .05)[:, None]; st = Strap(u, ce + D * d + ax * slope * np.cos(th_)[:, None], w, th, lift, True, step=.022, tight=14); g = [(mat, st.bind(st.body()))]
    if bk: g += [(metal, st.bind(st.put(buckle(w * 1.2, w * 1.32, .002), x, h=-.001))), (mat, st.bind(st.put(box(w * .3, w * 1.12, .0042, .0014), x + w * 1.0 / st.L, h=-.001)))]
    if studs: g.append((metal, st.bind(st.studs(studs, w * .16, w * .11, a=.0, b=1 - 1 / studs))))
    for m, q in g:
        P.add(m, q)
        if mir: P.add(m, mirror(q))
    return st
# ---------------------------------------------------------------- cast ornaments and small helpers
def M_stud(M, u, v, r, h=0.): p, n = M(A([[u, v]]), h); return place(stud(r, r * .6, 6), p[0], n[0])
def P_under(P, c): return Under(noarm(join([q for m, q, *_ in P.I])))
def star4(r): return ornplate([(0, 1), (.24, .24), (1, 0), (.24, -.24), (0, -1), (-.24, -.24), (-1, 0), (-.24, .24)], r, .30)
def lozenge(w, h): return ornplate([(0, 1), (.62, .35), (.62, -.35), (0, -1), (-.62, -.35), (-.62, .35)], h / 2, .22)
def ornplate(pts, r, d=.3):
    """faceted cast ornament: outline pulled up to a raised centre"""
    p = np.array(pts, float) * r; n = len(p); q = Part(np.r_[np.c_[p, p[:, 0] * 0 - .001], np.c_[p * .96, p[:, 0] * 0 + r * .10], [[0, 0, r * d]]], np.array([t for i in range(n) for t in ((i, n + i, (i + 1) % n), ((i + 1) % n, n + i, n + (i + 1) % n), (n + i, 2 * n, n + (i + 1) % n))])); q = orient(q, A(0, 0, 0)); q.c[n:2 * n, 1] = .6; q.c[2 * n, 1] = .7; return q
def arrow(w, h): return ornplate([(0, -1.2), (.55, .25), (.95, .75), (.22, .55), (.18, 1), (-.18, 1), (-.22, .55), (-.95, .75), (-.55, .25)], h / 2.2, .22)
def medal(r):
    o = [lathe([(r * .80, -.001), (r * .80, .003), (r * .72, .0045), (r * .60, .003), (0, .004)], 14)]
    for i in range(8): a = i * 45; o.append(place(ornplate([(0, 1.3 if i % 2 == 0 else 1.0), (.22, .55), (.13, 0), (-.13, 0), (-.22, .55)], r, .16), (0, 0, .0015), (0, 0, 1), (np.sin(np.radians(a)), np.cos(np.radians(a)), 0)))
    return join(o + [place(gem(r * .5, r * .5, r * .22), (0, 0, .003))])
def blade(Q, side, w, t):
    """a flat claw along Q, sharp on both edges and to the tip"""
    n = len(Q); x = np.linspace(0, 1, n); k = (1 - x ** 1.6) * (.75 + .5 * np.sin(np.pi * np.clip(x * 1.1, 0, 1))) + .02; T = unit(np.gradient(Q, axis=0)); S = unit(A(*side) - (T @ A(*side))[:, None] * T); q = sweep(Q, np.cross(T, S), A((-w / 2, 0), (0, t / 2), (w / 2, 0), (0, -t / 2)), False, np.stack([k, k ** .5], 1), ring=True); return _tube(q, Q)
def fingerplate(u, a, b, back, w, mat, rim=None, claw=0., t=.0022, over=.12):
    """half-round plate over one finger bone, optionally drawn out to a claw"""
    d = b - a; L = np.linalg.norm(d); d = d / L; n = unit(back - (back @ d) * d); s = np.cross(n, d); m = 4; th = np.radians(np.linspace(-82, 82, 6)); R = []
    for x in np.linspace(-over, 1.04, m if not claw else m - 1): k = 1.0 + .10 * (x < 0) - .06 * x; R.append([a + d * L * x + (np.sin(h) * s * .98 + np.cos(h) * n * 1.02) * w * k for h in th])
    if claw: R += [[b + d * claw * y + (np.sin(h) * s * .95 * kk + (np.cos(h) * kk) * n) * w - n * w * dr for h in th] for y, kk, dr in ((.35, .72, .06), (.75, .36, .30), (1.15, .04, .75))]
    q = grid(np.array(R)); q = orient(q, (a + b) / 2 - n * w * .5); i = q.offset(-t); i.f = i.f[:, ::-1]; e = rim_of(q, 0, t); e.c[:, 1] = np.maximum(e.c[:, 1], .0); return [(mat, e)]
def sabaton(P, c, u, mat='Metal.dark', rim='Trim.silver', n=4, t=.0035, w=.92, tip=0.):
    """overlapping plates across the instep down to the toe"""
    J = c.J; k = c.k; y1, y0 = J['ankle'][1] - .058 * k, J['toe'][1] - .012 * k; ys = np.linspace(y1, y0, n + 1); O = []
    for i in range(n):
        R = []; b = 'foot_L' if i < n - 1 else 'toe_L'
        for v in (-.22, .3, .75, 1.):
            y = ys[i] + (ys[i + 1] - ys[i]) * v; x0 = np.interp(-y, [-J['ankle'][1], -J['ball'][1]], [J['ankle'][0], J['ball'][0]]); th = np.radians(np.linspace(-72, 72, 9)) * w; D = np.stack([np.sin(th), 0 * th, np.cos(th)], 1); o = A(x0, y, .018 * k); d, h, _ = u.t.rays(o + D * .2, -D, .2); r = np.where(h >= 0, .2 - d, np.nan); r = np.where(np.isfinite(r), r, np.nanmedian(r) if np.isfinite(r).any() else .03); R.append(o + D * (r + .0045 + .0035 * v)[:, None] - A(0, .010 * k, 0) * np.cos(th * 1.1)[:, None] * v)
        q = orient(grid(np.array(R)), A(x0, ys[i], 0)); O = [(mat, rim_of(q, 0, t))]
        if rim: p = q.p.reshape(4, 9, 3)[-1]; N = q.normals().reshape(4, 9, 3)[-1]; O.append((rim, _out(sweep(p + N * .001, N, A((-.0032, -.002), (-.0024, .0016), (.0024, .0016), (.0032, -.002)) * 1.), p, N)))
        P.plates(O, u, {b: 1.}, mir=True, crease=40)

# ---------------------------------------------------------------- whole pieces in one call
def bare_hands(P, c, a=1.90): P.add('Skin', c.bare(lambda o: (o.arm - a) * .24))
def bare_legs(P, c, a=.0, b=2.0): P.add('Skin', c.bare(lambda o: smin((o.leg - a) * .45, (b - o.leg) * .45, c.J['hip'][2] + .02 - o.z)))
def bare_feet(P, c): P.add('Skin', c.bare(lambda o: (o.leg - 1.80) * .45))
def bare_chest(P, c, low): P.add('Skin', c.bare(lambda o: smin(neckline(c, o, -.09, .7), o.z - low, .13 * c.k - o.ax + 9 * (low < c.J['chest'][2]), .1 - o.armw + 9 * (low < c.J['chest'][2]))))
def relief_on(P, M, u, mat, *motifs, **k): P.plates([(mat, join([relief(M, *m[:1], *m[1:], **k) for m in motifs]))], u, rigid=False)
def two(f): return f + [(tr(p, flip=True), w) for p, w in f[1:]]
def throat(P, c, mat='Fixed.cloth', up=.050):
    """fine undershirt that closes the neck inside an open collar"""
    k = c.k; z = Zs(c); q = c.shell(lambda o: smin(neckline(c, o, -up, .45), o.z - z['sh'] + .045 * k, .115 * k - o.ax), .022, .0035, 2); P.add(mat, rim_of(q, 1, .002), 70, 0)
def simple_trousers(c, mat='Primary.cloth', top=.03, bottom=1.97, off=.009, wide=0., side=None, knee=None, belt=None, **k_):
    """trousers with side seam, optional knee patches and waistband. Returns (Piece, surface)"""
    P = Piece(c); k = c.k; z = Zs(c); J = c.J; q = trousers(c, z['waist'] + top * k, bottom, off, wide=wide, **k_); o = c.co(q); f = np.where((o.ax > J['hip'][0] * .9) & (o.legw > .3), o.y - J['hip'][1] - .008 - .02 * ss(.5, 1.5, o.leg), .4); q = seam(q, f, .0028); P.add(mat, rim_of(q, 0, .003), dirt=.5)
    if side: beads(P, q, side, (o_ := c.co(q)).y - J['hip'][1] - .008 - .02 * ss(.5, 1.5, o_.leg) + .3 * (o_.ax < J['hip'][0] + .02 * (o_.leg > .7)), lambda p: (np.abs(p[:, 0]) > J['hip'][0]) & (p[:, 2] < J['hip'][2] - .02 * k), r=.0035)
    if knee: o = c.co(q); y = o.y - np.interp(o.leg, [0, 1, 2], [J['hip'][1], J['knee'][1], J['ankle'][1]]); panel(P, q, rmin(.18 - np.abs(o.leg - 1.02), (-.005 - y) * 6, .05) * .35 * (o.legw > .5) - (o.legw <= .5) * .1, knee, .0035, .005, knee, .0022, .008)
    if belt: u = Under(noarm(q)); b = loop(u, c, z['waist'] + (top - .025) * k, .036 * k, .004, lift=.003); P.add(belt, b.bind(b.body()))
    return P, q
def simple_boots(c, mat='Primary.leather', sole='Fixed.leather', top=1.35, straps=(), smat='Secondary.hide', metal='Metal.steel', cuff=0., cmat=None, cap=None, pipe=None, **k_):
    P = Piece(c); k = c.k; q, s = boots(c, top, **{**dict(off=.0155, toe=.008), **k_}); q = bindfoot(c, q); pair(P, mat, rim_of(q, 1, .004), dirt=.9); pair(P, sole, bindfoot(c, s), dirt=1.); u = Under(q); J = c.J; an, kn = J['ankle'], J['knee']; o = (q.p[:, 2] - an[2]) / (kn[2] - an[2]); t = 2 - top
    PP = _Two(P)
    if cuff: panel(PP, q, (o - (t - cuff)) * .4, cmat or smat, .005, .006, pipe or smat, .0028, back=1)
    if cap: panel(PP, q, smin(J['ball'][1] + .012 * k - q.p[:, 1] + .30 * (q.p[:, 2] - .02), .09 * k - q.p[:, 2]), cap, .0032, .004, None)
    if pipe: beads(PP, q, pipe, sel=lambda p: p[:, 2] > an[2] + .02, r=.003)
    for i, x in enumerate(straps): wrapstrap(P, c, u, x, .021 * k, smat, metal, .27, limb='leg', slope=.004)
    return P, q, u
class _Two:
    """adds everything twice, mirrored"""
    def __init__(s, P): s.P = P
    def add(s, m, q, *a, **k): s.P.add(m, q, *a, **k); s.P.add(m, mirror(q), *a, **k)
def simple_gloves(c, mat='Primary.leather', start=1.84, fingers=1., off=.003, cuff=.008, strap=None, metal='Metal.steel', knuckle=None, back=None):
    P = Piece(c); k = c.k; q = gloves(c, start, off, fingers, cuff); P.add(mat, rim_of(q, 1, .0025)); u = Under(q); J = c.J; HD, HF, HN = body.handframe(J)
    if fingers < 1: P.add('Skin', c.bare(lambda o: (o.arm - 1.93) * .24))
    if strap: wrapstrap(P, c, u, 1.95, .020 * k, strap, metal, .5)
    if knuckle:
        for f in (2, 3, 4, 5): p, n, _ = u.near(J['F'][f][0][None] - HN * .012); P.plates([(knuckle, place(stud(.0075 * k, .005, 7), p[0], n[0]))], u, {'hand_L': 1.}, mir=True)
    if back: M = Flat(u, (J['wrist'] + J['knuckle'] + J['rknuckle']) / 3 - HN * .02, -HN, -HD, (.06 * k, .07 * k), .0025, 1.5); P.plates(back(M, k), u, {'hand_L': 1}, mir=True)
    return P, q, u
def sash(P, c, q, z0, z1, mat, off=.006, folds=.004, knot=None, tails=(), tl=.45, twist=.0, w=16, seed=0., wd=.09):
    """a cloth sash wound round the waist of q between two heights, with a knot at angle `knot` (degrees) and hanging ends"""
    k = c.k; o = c.co(q); u0 = noarm(q); o = c.co(u0); s = cut(u0, smin(o.z - z0 - twist * o.x, z1 - o.z + twist * o.x)); s = refine(s, .024); s = s.offset(off); t = Topo(s); x = t.get(s.p); n = t.normals(x); r = np.sin((x[:, 2] + .012 * noise(x, 6) + .25 * twist * x[:, 0]) / (z1 - z0) * np.pi * 2 * 3.0 + seed); s = repose(s, x + n * (folds * r + .003)[:, None]); P.add(mat, rim_of(s, 0, off + .004), 70); u = Under(s)
    if knot is not None:
        a = np.radians(knot); D = A(np.sin(a), -np.cos(a), 0); zc = (z0 + z1) / 2 - .01 * k; T, h, _ = u.t.rays(A(0, c.ym, zc) + D * .5, -D, .5); p = A(0, c.ym, zc) + D * (.5 - T[0]); m = 9; al = np.linspace(0, 2 * np.pi, m, endpoint=False); sd = np.cross(A(0, 0, 1), D); R = [[p + D * (.012 + .024 * np.sin(np.pi * v)) * k * 1.0 + A(0, 0, 1) * (np.sin(t_) * .034 * (np.sin(np.pi * v) * .8 + .25) * k) + sd * ((v - .5) * .075 * k) + D * np.cos(t_) * .020 * (np.sin(np.pi * v) + .15) * k for t_ in al] for v in np.linspace(0, 1, 6)]; g = grid(np.array(R), True); g = _tube(g, p + sd * np.linspace(-.036, .036, 6)[:, None] * k + D * .02 * k); g = wrinkle(g, .003, c, 60, 20, D=sd); P.add(mat, u.bind(g, p), 70)
        for i, (dx, ln) in enumerate(tails): b = skirt(c, u, zc - .004 * k, zc - ln * k, (knot + dx - wd * 200, knot + dx + wd * 200), .16, .030 + .006 * i, .030, 1.25, steps=120, clear=.066 + .006 * i); P.add(mat, rim_of(b, 0, .002), 70); P.add(mat, lining(b, .002), 70)
    return s, u
def ring_pts(c, u, z, n=28, off=.0, tiltf=None):
    """points round the neck / shoulders at height z(theta degrees), lying on u"""
    th = np.arange(n) / n * 2 * np.pi - np.pi; D = np.stack([np.sin(th), -np.cos(th), 0 * th], 1); o = c.J['neck'] * A(1, 1, 0); Z = z(np.degrees(th)) if callable(z) else np.full(n, z); O = o + A(0, 0, 1) * Z[:, None]; T, h, _ = u.t.rays(O + D * .4, -D, .4); return O + D * (np.where(h >= 0, .4 - T, .07) + off)[:, None], D, th
def scarf(P, c, u, mat, turns=2, r=.030, z=None, tails=(), drop=.03, spread=.012, squash=.8, seed=0.):
    """thick cloth wound round the neck in soft uneven coils, ends hanging over chest or back: tails = [(angle, length)]"""
    k = c.k; n = c.J['neck'][2]; z = z or n - .022 * k; allq = []
    for i in range(turns):
        zz = lambda a, i=i: z + (.032 * i - drop * np.cos(np.radians(a + 25 * i - 10)) * (1 - .35 * i) + .006 * np.sin(np.radians(3 * a) + i * 2)) * k; Q, D, th = ring_pts(c, u, zz, 30, (r * .55 + spread * (turns - 1 - i)) * 1.); Q = smoothline(Q, 3, True); m = 11; a = np.arange(m) / m * 2 * np.pi; rr = r * k * (1 + .16 * np.sin(th * 2.3 + i * 1.7 + seed) + .1 * np.sin(th * 5 + i)); G = Q[:, None] + (D[:, None] * np.cos(a)[None, :, None] * squash + A(0, 0, 1) * np.sin(a)[None, :, None]) * rr[:, None, None] * (1 + .15 * np.sin(a * 3 + th[:, None] * 1.5 + i)[..., None]); g = grid(np.concatenate([G, G[:1]]), True); g.key = _weld(g.p); g = _tube(g, Q); g = wrinkle(g, .0045 * k, c, 55, 6, D=A(0, .3, 1)); b = u.bind(g); w = np.zeros_like(b.w); w[:, ID['neck']] = .55; w[:, ID['chest']] = .45; f = min(.35 + .3 * i, .8); b.w = b.w * (1 - f) + w * f; P.add(mat, b, 80); allq.append(b)
    uu = Under(join(allq + [u.q]))
    for i, (ang, ln, wd) in enumerate(tails):
        a = np.radians(ang); D = A(np.sin(a), -np.cos(a), 0); sd = np.cross(A(0, 0, 1), D); p0 = c.J['neck'] * A(1, 1, 0) + A(0, 0, z - .02 * k); m = 7; rows = int(ln / .035) + 1; R = []
        for t in np.linspace(0, 1, rows):
            zc = p0[2] - ln * k * t; w_ = wd * k * (.55 + .45 * ss(0, .5, t)); x = np.linspace(-.5, .5, m); O = p0 * A(1, 1, 0) + A(0, 0, zc) + sd * (x * w_)[:, None]; T, h, _ = uu.t.rays(O + D * .5, -D, .5); rr = np.where(h >= 0, .5 - T, np.nan); R.append((O, rr))
        rr = np.array([a_[1] for a_ in R]); rr = np.where(np.isfinite(rr), rr, np.nanmax(rr) if np.isfinite(rr).any() else .12); rr = np.maximum(gaussian_filter(rr, 1.5, mode='nearest'), rr) + .019 + .0045 * np.sin(np.linspace(0, 1, m) * 14 + np.arange(rows)[:, None] * .25); g = grid(np.array([o_ + D * r_[:, None] for (o_, _), r_ in zip(R, rr)])); g = _flipto(g, D); b = u.bind(g); h_ = hang(c, g); f = ss(c.J['spine'][2] + .05, c.J['hip'][2] - .05, g.p[:, 2])[:, None]; b.w = b.w * (1 - f) + h_.w * f; b = soften(b, 4); P.add(mat, rim_of(b, 0, .003), 80, dirt=.3); P.add(mat, lining(b, .003), 80); allq.append(b)
    return allq
def cape(P, c, u, mat, lin, length, th=(95, 265), top=None, flare=.12, L=.05, ease=1.35, off=.02, folds=.012, nf=9, hem=None, pipe=None, a0=None, soft=.75, back=True):
    """cloak from the shoulders: folds fall from the neck and open to the hem. th = angles covered (180 = back); length = height of the hem (function of the angle allowed)"""
    k = c.k; J = c.J; z0 = (top or J['neck'][2] - .03 * k); n = max(10, int(np.radians(th[1] - th[0]) * .30 / L)); a = np.linspace(*th, n + 1); R = np.radians(a); D = np.stack([np.sin(R), -np.cos(R), 0 * R], 1); H = length(a) if callable(length) else np.full(n + 1, float(length)); m = int((z0 - H.min()) / L); G = []; o = A(0, J['neck'][1] + .01, 0); prev = None
    for i in range(m + 1):
        t = i / m; Z = z0 + (H - z0) * t ** 1.05; O = o + A(0, 0, 1) * Z[:, None]; T, h, _ = u.t.rays(O + D * .7, -D, .7); r = np.where(h >= 0, .7 - T, 0.) + off; r = np.maximum(r, .075 * k) if i == 0 else np.maximum(r, prev + flare * L * (.3 + t)); prev = r; G.append(r)
    G = np.array(G); S = np.maximum(gaussian_filter(G, (1.5, 2.2), mode='nearest'), G); S = np.maximum.accumulate(S, 0); t = np.linspace(0, 1, m + 1)[:, None]; S = S + folds * k * np.sin(np.radians(a - th[0]) / np.radians(th[1] - th[0]) * nf * 2 * np.pi + .5 * np.sin(a * .13 + t * 2))[None][0] * ss(.02, .55, t) * (.5 + 1. * t) + folds * k * ss(.02, .4, t); Zz = z0 + (H[None] - z0) * t ** 1.05
    g = grid(o + D[None] * S[..., None] + A(0, 0, 1) * Zz[..., None]); g = _flipto(g, D.mean(0)) if th[1] - th[0] < 300 else orient(g, o + A(0, 0, 1.)); b = u.bind(g); hw = hang(c, g, soft); zc, zh = J['chest'][2] + .05 * k, J['hip'][2] - .10 * k; cw = np.zeros_like(b.w); cw[:, ID['chest']] = 1; f1 = ss(z0 - .06 * k, z0 - .22 * k, g.p[:, 2])[:, None]; f2 = ss(zc, zh, g.p[:, 2])[:, None]; hp = np.zeros_like(b.w); hp[:, ID['chest']] = .3; hp[:, ID['hips']] = .7; b.w = (b.w * (1 - f1) + cw * f1) * (1 - f2) + (hw.w * soft + hp * (1 - soft)) * f2; b.m['build'] = g.p + D[None].repeat(m + 1, 0).reshape(-1, 3) * .02 * np.clip(ss(0, .15, z0 - g.p[:, 2]), 0, 1)[:, None]; b = soften(b, 5); P.add(mat, rim_of(b, 0, .004), 80, dirt=.6); P.add(lin, lining(b, .004), 80, dirt=.5)
    if pipe: beads(P, b, pipe, r=.0045, step=.045)
    return b
def headmap(c, u, z0, z1, th=(-120, 120), off=.006, extra=None, smooth=1.5, n=(61, 41)):
    """map round the head between two heights; angle 0 = the face, positive = its left. v runs down from z1"""
    y = c.hy; return Cyl(u, A(0, y, z1), A(0, y, z0), A(0, -1, 0), th, (-.03, z1 - z0 + .03), off, smooth, extra, .4, n)
def headring(c, z, off=.004, n=32, u=None, tilt=0., r0=.08):
    u = u or c.u('head'); th = np.arange(n) / n * 2 * np.pi - np.pi; D = np.stack([np.sin(th), -np.cos(th), 0 * th], 1); Z = (z(np.degrees(th)) if callable(z) else np.full(n, float(z))) + tilt * np.cos(th); O = A(0, c.hy, 0) + A(0, 0, 1) * Z[:, None]; T, h, _ = u.t.rays(O + D * .3, -D, .3); r = np.where(h >= 0, .3 - T, r0) + off; r = np.maximum(r, smoothline(np.c_[r, r, r], 3, True)[:, 0]); return O + D * r[:, None], D, th
def headloft(c, zs, offs, n=32, top=True, tilt=0., u=None, capz=None, f=None):
    """cap or helmet skull: rings at heights zs with offsets offs from the head, closed over the crown"""
    R = [headring(c, z_, o_, n, u, tilt)[0] for z_, o_ in zip(zs, offs)]
    if f: R = [f(r_, i) for i, r_ in enumerate(R)]
    if top: ce = R[-1].mean(0); h = (capz or c.H + .012) - ce[2]; R += [ce + (R[-1] - ce) * np.sqrt(max(1 - x * x, .0004)) + A(0, 0, h * x) for x in (.35, .62, .83, .95, 1.)]
    q = grid(np.array(R), True); return orient(q, A(0, c.hy, np.mean(zs)))
def onhead(q, c=None): o = q.copy(); o.w = np.zeros((len(q.p), len(NAMES))); o.w[:, ID['head']] = 1; o.m = {'build': q.p.copy()}; return o
def hood(P, c, mat, lin, open_=.0, deep=.02, peak=.03, off=.022, cowl=.12, folds=.005, pipe=None, u=None, L=.03):
    """raised hood with a cowl over the shoulders"""
    k = c.k; J = c.J; hz = J['eye'][2] + .018 * k; hy = c.hy; n = 25; m = 10; ph = np.radians(np.linspace(-128, 128, n)); G = []; F, B = hy - (.108 + deep) * k, hy + (.118) * k
    for i in range(m + 1):
        s = i / m; y = F + (B - F) * np.sin(s * np.pi / 2) ** .9; e = np.sqrt(np.clip(1 - ((y - hy) / (B - hy)) ** 2, 0, 1)) if y > hy else 1.; rx = (.082 + off) * k * (e * (.96 + .04 * s) + .02) * (.93 + .07 * ss(0, .4, s)); rz = (.112 + off) * k * (e + .02) + peak * k * (1 - s) ** 2 * .4 + peak * k * bump(s, .75, .3) * .5; x = np.sin(ph) * rx; z = np.cos(ph) * rz; low = np.abs(ph) > np.pi / 2; z = np.where(low, -(np.abs(ph) - np.pi / 2) / (np.radians(38)) * .195 * k * (.85 + .15 * s), z); x = np.where(low, np.sign(ph) * rx * (1 - .52 * (np.abs(ph) - np.pi / 2)), x); yy = y + .016 * k * np.where(low, 1, 0) * (np.abs(ph) - np.pi / 2) * (1 - s) + .010 * k * np.cos(ph) * -(1 - s); G.append(np.stack([x, np.broadcast_to(yy, x.shape), hz + z], 1))
    g = grid(np.array(G)); g = _flipto(g, A(0, .3, 1)); g = orient(g, A(0, hy, hz)); g = wrinkle(refine(g, .034), folds * k, c, 30, 8, D=A(0, .9, -.45)); g = onhead(g); f = ss(hz - .06 * k, hz - .15 * k, g.p[:, 2])[:, None]; w = np.zeros_like(g.w); w[:, ID['neck']] = .7; w[:, ID['chest']] = .3; g.w = g.w * (1 - f) + w * f; P.add(mat, rim_of(g, 0, .004), 80); P.add(lin, lining(g, .004), 80)
    if pipe: beads(P, g, pipe, sel=lambda p: p[:, 1] < hy + .02, r=.0045)
    nz = J['neck'][2]; q = c.shell(lambda o: smin(neckline(c, o, -.050, .30), o.z - nz + cowl * k + .30 * np.clip(o.ax - .08, 0, 1) * k + .05 * (o.y < c.ym) * 0, (.35 - o.at) * .24), .028, .022, 18); q = wrinkle(q, .006 * k, c, 24, 5, D=A(0, .2, 1)); P.add(mat, rim_of(q, 1, .004), 80)
    if pipe: beads(P, q, pipe, sel=lambda p: p[:, 2] < nz - .03, r=.004)
    return g, q
def brimhat(c, ro=.20, rise=.02, droop=.03, tall=.24, bend=(0, .10), r0=.0, band=None, n=36, wob=.012, front=.0, tip=.012, zb=None, crush=.006):
    """wide-brimmed hat: (crown, brim top+underside). tall = height of the cone, bend = how far its tip leans (x, y)"""
    k = c.k; zb = zb or c.J['eye'][2] + .058 * k; R0, D, th = headring(c, zb, .010 + r0, n, tilt=-.012 * k); ce = R0.mean(0); C = []; H_ = np.linspace(0, 1, 11)
    for i, t in enumerate(H_): s = (1 - t) ** .85 * (1 + .18 * np.sin(np.pi * min(t * 1.6, 1)) * (tall < .16)) if tall > .16 else [1, 1.0, .99, .98, .97, .95, .92, .86, .72, .4, .02][i]; s = max(s, tip); cz = tall * k * t; off_ = A(bend[0], bend[1], 0) * k * t ** 2.2; w = crush * k * np.sin(i * 2.1 + th * 2 + np.sin(th * 3)) * np.sin(np.pi * t); C.append(ce + (R0 - ce) * s + D * w[:, None] + off_ + A(0, 0, cz - .35 * bend[1] * k * t ** 4))
    cr = orient(grid(np.array(C), True), ce + A(0, 0, tall * .3)); B = []
    for t in np.linspace(0, 1, 7): rr = lerp(0, ro, t) * k * (1 + front * np.cos(th)); z = (rise * np.sin(np.pi * t * .6) - droop * t ** 2 * (.6 + .4 * np.cos(2 * th)) + wob * t * np.sin(th * 2 + .6) + wob * .5 * t * np.sin(th * 3)) * k; B.append(R0 + D * rr[:, None] + A(0, 0, 1) * z[:, None])
    b = grid(np.array(B), True); b = _flipto(b, A(0, 0, 1)); un = b.offset(-.005); un.f = un.f[:, ::-1]; un.c[:, 0] *= .8; return onhead(cr), onhead(rim_of(b, 0, .005)), onhead(un), R0, D
def lamellar(P, M, u, rows, w, h, mat, lace, z0=0., over=.3, bones=None, cw=.030, mir=False, taper=0., rim=None, gap=.92, hh=.0035):
    """rows of small lacquered plates laced together on a map; row i sits at v = z0 + i * h"""
    a = []; la = []
    for i in range(rows):
        wi = w * (1 + taper * i); n = max(3, int(round(wi / cw))); cwi = wi / n; v0 = z0 + i * h
        for j in range(n):
            x0 = -wi / 2 + j * cwi; g = cwi * gap; H_ = h * (1 + over); m = np.array([(x0, v0), (x0 + g, v0), (x0 + g, v0 + H_ * .86), (x0 + g * .5, v0 + H_), (x0, v0 + H_ * .86)]); lift = .0035 * (rows - i) * 0 + .0012 * (j % 2); q0 = M(m, hh * A(.2, .2, 1.5, 1.6, 1.5) + lift)[0]; q1 = M(m, hh * A(-.9, -.9, .1, .1, .1) + lift)[0]; ce = M(m.mean(0)[None], hh * 1.35 + lift)[0]; p = np.r_[q0, q1, ce]; F = [(k_, (k_ + 1) % 5, 10) for k_ in range(5)] + [t for k_ in (1, 2, 3, 4) for t in ((k_, k_ + 5, (k_ + 1) % 5 + 5), (k_, (k_ + 1) % 5 + 5, (k_ + 1) % 5))]; q = Part(p, np.array(F), np.r_[m, m * 1.01, m.mean(0)[None]]); q.c[:5, 1] = A(0, 0, .55, .6, .55); q.c[5:10, 0] = .5; q.c[0:2, 0] = .55; a.append(_out(q, ce, M(m.mean(0)[None])[1]))
        if lace:
            for v in (.20, .62): U = np.linspace(-wi / 2, wi / 2, n + 1); b = band(M, np.c_[U, np.full(len(U), v0 + h * v + (.5 * h * .06) * np.cos(np.pi * np.arange(n + 1)))], .0062, hh * .9 + .0016, base=hh * .55); b.c[:, 1] = 0; la.append(b)
    P.plates([(mat, join(a))], u, bones, crease=30, wear=.42, mir=mir, rigid=bones is not None); la and P.plates([(lace, join(la))], u, bones, crease=60, wear=0, mir=mir, rigid=bones is not None)
def strips(P, c, u, z0, z1, n, w, mat, tip=None, th=(-180, 180), off=.006, flare=.10, metal=None, t=.004, orn=None, clear=.03, side=.93, ends=.0):
    """a row of hanging leather or cloth strips (pteruges, tassets) moving with the thighs"""
    k = c.k; f = lambda v, a: float(v(a)) if callable(v) else float(v)
    for i in range(n):
        a = th[0] + (i + .5) * (th[1] - th[0]) / n; ha = np.degrees(w * k / 2 / .17); s = skirt(c, u, f(z0, a), f(z1, a), (a - ha, a + ha), flare, off + .0025 * (i % 2), .040, 1.0, sim=False, clear=clear + .002 * (i % 2), side=side); wz = s.w.copy(); m = s.w.reshape(-1, int(round(len(s.w) / len(np.unique(np.round(s.uv[:, 1], 4))))) if 0 else 1, s.w.shape[1]); q = rim_of(s, 0, t); P.add(mat, q, 40, .4); P.add(mat, lining(s, t), 40, .3)
        b = s.p[s.p[:, 2] < s.p[:, 2].min() + .004]; ce = b.mean(0); D = A(np.sin(np.radians(a)), -np.cos(np.radians(a)), 0); us = Under(s)
        if metal: P.add(metal, us.bind(place(orn(w * k) if orn else ornplate([(0, 1.2), (.9, .6), (.9, -.5), (0, -1.1), (-.9, -.5), (-.9, .6)], w * k * .42, .18), ce + D * .001 + A(0, 0, w * k * .55), D), ce), 25)
def fur(P, q, sel, n, L=.05, w=.013, D=(0, 0, -1), mat='Fur.fur', lift=.5, seed=3, u=None, curl=.5):
    """locks of fur over the part of q where sel(p) holds"""
    g = q.faces(sel(q.p[q.f].mean(1))); r = np.random.default_rng(seed); p, n_ = scatter(g, n, r); t = tufts(p, n_, np.broadcast_to(A(*D) if not callable(D) else D(p), p.shape), L * P.c.k, w * P.c.k, lift, r, curl); P.add(mat, (u or Under(q)).bind(t, np.repeat(p, 12, 0)), 75, 0)
def feathers(P, u, pts, nrm, dirs, L, w, mat, rnd=.12, seed=5, lift=.25, bend=.15, bones=None):
    r = np.random.default_rng(seed); L = np.broadcast_to(L, (len(pts),)); w = np.broadcast_to(w, (len(pts),)); o = []; at = []
    for p, n, d, l, ww in zip(pts, nrm, dirs, L, w): y = unit(d - (d @ n) * n + n * lift * r.uniform(.6, 1.4) + r.normal(0, rnd, 3)); f = feather(l * r.uniform(.88, 1.1), ww, bend); z = unit(n - (n @ y) * y); q = place(f, p, z, y); o.append(q); at.append(np.repeat(p[None], len(q.p), 0))
    q = u.bind(join(o), np.concatenate(at)); P.add(mat, q, 60, 0); return q

__all__ = [n for n in globals() if not n.startswith('__')]
