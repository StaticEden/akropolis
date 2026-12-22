"""All weapons. Modelled along Blender +Z (blade/head), front = -Y, grip at the origin."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ak.gearlib import *
W_ = {}
def weapon(n):
    def d(fn): W_[n] = fn; return fn
    return d
def mats():
    base_mats(); mat('Wood', '#6b4a2f', .75, detail='wood', scale=.16, nstr=1.2); mat('Steel', '#c9ced6', .22, 1., detail='scratch', scale=.25); mat('Iron', '#6f7278', .45, .9, detail='hammer', scale=.10); mat('Bronze', '#b27a3a', .35, 1., detail='hammer', scale=.12); mat('Gold', '#e2ae45', .25, 1., detail='scratch', scale=.2)
    mat('Leather', '#4a2e22', .7, detail='leather', scale=.10); mat('Wrap', '#2c3550', .85, detail='weave', scale=.04); mat('Bone', '#ded2b6', .55, detail='rock', scale=.2, nstr=.5); mat('Paint', '#c8443a', .5, detail='scratch', scale=.2); mat('Dark', '#1f1d24', .6, detail='leather', scale=.1); mat('Paper', '#e6d8b8', .9, detail='wood', scale=.05)
    mat('Glass', '#9fd8d0', .05, .0, alpha=.45); mat('Glow', '#ffd27a', .4, emit='#ffb040', estr=4.); mat('GlowViolet', '#b07aff', .4, emit='#8b45ff', estr=4.); mat('GlowGreen', '#a8ff6a', .4, emit='#7dff3a', estr=3.); mat('Rust', '#8a4f30', .85, .5, detail='rock', scale=.12); mat('Leaf', '#7c8a4a', .75, detail='leather', scale=.05); mat('Ribbon', '#2f8f8c', .7, detail='weave', scale=.05); mat('Skin2', '#7b4a5a', .8)
def Z(*p): return v3(*p)
def wrapgrip(r, z0, z1, mat='Leather', w=.011, th=.0022): 
    n = int((z1 - z0) / w / 1.35); a = np.linspace(0, n * 2 * np.pi, n * 14); z = np.linspace(z0, z1, len(a)); rows = [np.stack([np.cos(a) * (r + o), np.sin(a) * (r + o), z + v * w * .7], 1) for v, o in ((-1, 0), (-.7, th), (.7, th * .9), (1, 0))]; m = grid(np.stack(rows, 1), mat=mat); nn, _ = m.normals()
    if (nn[:, :2] * m.V[:, :2]).sum() < 0: m.flip()
    return m
def ltube(prof, mat, seg=14, **k): return lathe(prof, seg, mat, **k)
@weapon('staff_branch')
def _():
    C = [(-.012, .004, -.62), (.006, -.004, -.3), (0, 0, 0), (-.006, .006, .3), (.010, -.004, .6), (-.012, .004, .86), (.004, .0, 1.0)]; m = tube(C, [.012, .0155, .0165, .0165, .019, .022, .018], 9, 'Wood', n=34); m.V += .0035 * noise(m.V * v3(1, 1, .4), 34, 1)[:, None] * m.normals()[0]; ms = [m, wrapgrip(.0175, -.11, .10)]
    B = [([(.004, 0, .97), (.045, -.01, 1.05), (.085, .0, 1.13), (.06, .01, 1.22), (.015, .0, 1.24)], [.016, .013, .010, .007, .003]), ([(.0, 0, .96), (-.045, .01, 1.03), (-.07, .0, 1.13), (-.045, -.012, 1.22), (-.052, -.014, 1.29)], [.015, .012, .010, .006, .002]), ([(.012, 0, .62), (.05, .02, .68), (.058, .03, .75)], [.011, .008, .002]), ([(-.01, 0, .40), (-.035, -.02, .44), (-.04, -.022, .48)], [.010, .007, .003])]
    for c, r in B: b = tube(c, r, 7, 'Wood', n=14); b.V += .002 * noise(b.V, 50, 2)[:, None] * b.normals()[0]; ms.append(b)
    for i, (p, d) in enumerate([((.06, .03, .75), (.4, .2, 1)), ((.055, .025, .73), (1, 0, .2)), ((-.05, -.014, 1.28), (-.5, 0, 1)), ((-.052, -.014, 1.27), (.6, -.3, .9)), ((-.07, 0, 1.12), (-1, .2, .5)), ((.085, 0, 1.13), (1, -.2, .6)), ((.03, .005, 1.24), (-.8, .1, .6))]): ms.append(orient(leaf(.065, .014, 'Leaf'), v3(*p), d, (0, -1, .3)))
    a = np.linspace(0, 7 * np.pi, 60); ms.append(rope(np.stack([np.cos(a) * .0235, np.sin(a) * .0235, np.linspace(.83, .92, 60)], 1), .0042, 'Paper')); ms += [strand([v3(.022, -.012, .85), v3(.04, -.03, .80), v3(.045, -.03, .72)], .006, 6, 4, .6, mat='Paper'), M(*sph_(v3(.012, 0, 1.135), .023), 'Bronze')]; ms.append(tube([v3(.012, 0, 1.155), v3(.012, 0, 1.24)], .0016, 5, 'Leather')); return ms
def sph_(c, r, n=9): m = lathe([(math.sin(t) + 1e-4, -math.cos(t)) for t in np.linspace(0, math.pi, n)], n + 5, 'x'); return m.V * A(r) + A(c), m.F
@weapon('staff_bronze')
def _():
    ms = [ltube([(.0, -.72), (.010, -.70), (.016, -.62), (.0175, -.60), (.0145, -.585)], 'Bronze'), ltube([(.0145, -.60), (.0155, 0), (.015, .78)], 'Wood', 12), wrapgrip(.0158, -.13, .12)]
    for z in (-.15, .14, .42, .76): ms.append(ltube([(.015, z - .012), (.0215, z - .008), (.0185, z), (.0215, z + .008), (.015, z + .012)], 'Bronze'))
    ms.append(ltube([(.015, .76), (.024, .79), (.020, .83), (.030, .86), (.034, .885), (.026, .905), (.018, .915)], 'Bronze', 16))   # capital
    for s in (1, -1):    # volutes
        a = np.linspace(0, 3.4 * np.pi, 34); r = .034 * np.exp(-a * .13); c = v3(s * .046, 0, .925); C = np.stack([c[0] - s * r * np.cos(a), 0 * a, c[2] + r * np.sin(a) * .95], 1); C = np.r_[[v3(s * .004, 0, .90)], C]; ms.append(tube(C, np.linspace(.0085, .0045, len(C)), 7, 'Bronze', flat=1.5)); ms.append(disc(.010, .012, 'Gold', 12).xf(basis(v3(0, -1, 0))).move(c + v3(0, .0, 0)))
    ms.append(ltube([(.018, .91), (.026, .95), (.052, .985), (.056, 1.0), (.050, 1.012), (.02, 1.02)], 'Bronze', 20)); 
    for i in range(10): a = i / 10 * 2 * np.pi; d = v3(math.cos(a), math.sin(a), 0); ms.append(orient(leaf(.085, .013, 'Bronze', bend=-.25), v3(0, 0, 1.0) + d * .036, d * .45 + v3(0, 0, 1), d))
    ms.append(M(*sph_(v3(0, 0, 1.065), .034, 11), 'Glow')); return ms
def katana(steel, edge, fit, wrap, glow=False):
    L, H = .74, .255; n = 26; t = np.linspace(0, 1, n); z = .035 + L * t; y = .050 * (t ** 2) * 1.0 + .0; w = .0165 - .0045 * t; th = .0036 - .0008 * t; rows = []; tipk = np.clip((t - .945) / .055, 0, 1); w = w * (1 - tipk ** 1.6 * .98); 
    for yy, xx in ((-1, 0), (-.50, .78), (.12, 1.0), (.72, .80), (1, .28), (1, -.28), (.72, -.80), (.12, -1.0), (-.50, -.78)): rows.append(np.stack([xx * th * (1 - tipk * .7), y + yy * w + (tipk ** 1.6) * w * 0 + tipk ** 2 * .012 * (yy < 0) * 1 + .0, z], 1))
    b = grid(np.stack(rows, 1), closed_v=True, mat=steel).fixout(); c = b.centers(); fi = np.arange(len(b.F)) % 9; b.mat[(fi == 0) | (fi == 8)] = edge; b.sharp[:] = 28; ms = [b]
    ms.append(ltube([(.0, .012), (.0165, .013), (.0165, .036), (.013, .040), (.0, .041)], fit, 16).scale((.52, 1.05, 1)))                                        # habaki
    g = np.arange(48) / 48 * 2 * np.pi; rr = .037 * (1 + .07 * np.cos(4 * g)); ms.append(plate(np.stack([rr * np.cos(g) * .92, rr * np.sin(g)], 1), .0062, .0016, fit, n_in=1).move((0, 0, .006)))
    for i in range(8): a = i / 8 * 2 * np.pi + .39; ms.append(orient(leaf(.022, .0055, 'Gold', bend=.05), v3(math.cos(a) * .012, math.sin(a) * .012, .0125), v3(math.cos(a), math.sin(a), 0), (0, 0, 1)))
    h = ltube([(.0, -H + .008), (.0145, -H + .008), (.0150, -H + .02), (.0138, -H * .55), (.0148, .002), (.0, .003)], 'Paper', 14).scale((.72, 1.12, 1)); ms.append(h)
    nd = 9
    for s in (0, 1, 2, 3):   # diamond wrap
        a = np.linspace(0, 1, 70); th_ = (a * nd * np.pi * (1 if s < 2 else -1) + (s % 2) * np.pi); C = np.stack([np.cos(th_) * .0118, np.sin(th_) * .0178, -.004 - (H - .02) * a], 1); ms.append(tube(C, .0042, 5, wrap, flat=.42, up=v3(1, 0, 0)))
    ms.append(ltube([(.0, -H - .006), (.012, -H - .005), (.0168, -H + .004), (.0165, -H + .018), (.0148, -H + .020)], fit, 14).scale((.74, 1.12, 1))); ms.append(ltube([(.0150, -.012), (.0172, -.010), (.0172, .004), (.0150, .006)], fit, 14).scale((.76, 1.12, 1)))
    if glow:
        for i in range(5): zz = .12 + i * .115; ms.append(orient(leaf(.075, .0045, 'Glow', bend=0, fold_=0), v3(.0036, .05 * ((zz - .035) / L) ** 2 + .002, zz), (0, .06, 1), (1, 0, 0))); ms.append(orient(leaf(.075, .0045, 'Glow', bend=0, fold_=0), v3(-.0036, .05 * ((zz - .035) / L) ** 2 + .002, zz), (0, .06, 1), (-1, 0, 0)))
        ms.append(tassel_(v3(0, .012, -H - .004), .10, 'Paint')); 
        for i in range(9): a = np.radians(-80 + i * 20); d = v3(math.sin(a), 0, math.cos(a)); ms.append(orient(leaf(.034 if i % 2 == 0 else .024, .0045, 'Gold', bend=0), v3(0, -.034, .009) + d * .004, d * v3(1, 1, .0) + v3(0, -abs(math.cos(a)), .0) , (0, 0, 1)))
    return ms
def tassel_(p, L, mat): from ak.set_ragged import tassel; return tassel(p, L, mat, .012)
@weapon('katana_iron')
def _(): return katana('Iron', 'Steel', 'Iron', 'Wrap')
@weapon('katana_dawn')
def _(): return katana('Steel', 'Glow', 'Gold', 'Paint', True)
@weapon('pipe_glass')
def _():
    ms = [ltube([(.0125, -.16), (.0155, -.155), (.0155, .22), (.018, .25), (.034, .285), (.052, .33), (.058, .375), (.052, .42), (.034, .452), (.018, .462), (.015, .475), (.019, .487), (.015, .490)], 'Glass', 20)]; a = np.linspace(0, 5 * np.pi, 44); r = np.linspace(.004, .034, 44) * np.sin(np.linspace(.15, 2.9, 44)) ** .5
    ms += [tube(np.stack([np.cos(a) * r, np.sin(a) * r, np.linspace(.27, .455, 44)], 1), np.interp(np.linspace(0, 1, 44), [0, .5, 1], [.002, .0075, .001]), 6, 'GlowGreen'), tube([v3(0, 0, -.13), v3(.003, 0, .05), v3(-.002, 0, .26)], [.002, .0055, .004], 6, 'GlowGreen', n=10), wrapgrip(.0165, -.09, .06, 'Paint', .010), ltube([(.015, -.175), (.021, -.170), (.021, -.150), (.015, -.145)], 'Bronze'), ltube([(.0175, .225), (.0215, .232), (.0175, .240)], 'Bronze')]
    ms += [rope([v3(math.cos(t) * .023, math.sin(t) * .023, .20 + .008 * math.sin(3 * t)) for t in np.linspace(0, 6.3, 26)], .0035, 'Leather'), orient(leaf(.075, .012, 'Bone', bend=.1), v3(0, -.024, .20), (.2, -.4, -1), (0, -1, 0)), M(*sph_(v3(.02, -.012, .185), .006, 6), 'Paint')]; return ms
@weapon('pipe_bent')
def _():
    C = resample([v3(0, 0, -.18), v3(0, 0, .0), v3(0, 0, .30), v3(0, .0, .43), v3(0, -.035, .50), v3(0, -.10, .515), v3(0, -.155, .515)], 40); ms = [tube(C, .0175, 12, 'Rust'), wrapgrip(.018, -.13, .10, 'Dark', .014)]; f = lambda z, h=.016: ltube([(.017, z - h), (.0255, z - h), (.0265, z), (.0255, z + h), (.017, z + h)], 'Iron', 8)
    ms += [f(-.17), f(.27), f(.37, .012)]; e = f(0, .018).xf(basis(v3(0, -1, 0))).move((0, -.145, .515)); ms.append(e); ms.append(tube([v3(0, 0, .32), v3(.05, 0, .32)], .008, 8, 'Iron')); a = np.arange(24) / 24 * 2 * np.pi; ms.append(tube(np.stack([0 * a + .055, np.cos(a) * .036, .32 + np.sin(a) * .036], 1), .0058, 7, 'Paint', closed=True))
    for i in range(4): t = i * np.pi / 2; ms.append(tube([v3(.055, 0, .32), v3(.055, math.cos(t) * .035, .32 + math.sin(t) * .035)], .0042, 6, 'Paint'))
    ms.append(tube([v3(0, -.165, .512), v3(0, -.172, .48), v3(0, -.172, .455)], [.010, .007, .001], 7, 'GlowGreen', n=7)); return ms
@weapon('bat_nail')
def _():
    ms = [ltube([(.0, -.155), (.022, -.152), (.026, -.142), (.019, -.128), (.0135, -.11), (.014, .02), (.018, .18), (.030, .38), (.0345, .52), (.034, .60), (.027, .635), (.012, .648), (.0, .649)], 'Wood', 16), wrapgrip(.0145, -.11, .07, 'Dark', .013)]; rs = np.random.RandomState(3)
    for i in range(15): z = .33 + .28 * ((i * .618) % 1); a = i * 2.4; r = np.interp(z, [.18, .38, .52, .6], [.018, .030, .0345, .034]); d = unit(v3(math.cos(a), math.sin(a), rs.uniform(-.3, .3))); p = v3(0, 0, z) + d * r * .6; l = .045 + .02 * rs.rand(); k = v3(rs.uniform(-.01, .01), rs.uniform(-.01, .01), rs.uniform(-.012, .012)); ms.append(tube([p, p + d * l * .7, p + d * l + k], [.0024, .0022, .0004], 5, 'Steel', n=5))
    for z in (.30, .46, .575): r = np.interp(z, [.18, .38, .52, .6], [.018, .030, .0345, .034]); ms.append(ltube([(r * .98, z - .012), (r + .003, z - .010), (r + .003, z + .010), (r * .98, z + .012)], 'Rust', 16))
    ms.append(tube([v3(.0355, 0, .40), v3(.031, .014, .44), v3(.0355, .004, .47), v3(.034, .012, .50)], .0022, 5, 'Dark', n=14)); return ms
def rbox(w, d, h, r, mat, c=(0, 0, 0), n=4):
    """rounded box via superellipse plate stack"""
    a = np.arange(40) / 40 * 2 * np.pi; e = .28; o = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e * w, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e * h], 1); m = plate(o, d * 2, r, mat); m.V = np.stack([m.V[:, 0], -m.V[:, 2] + d, m.V[:, 1]], 1); m.flip() if False else None; return m.fixout().move(c)
def boombox(sc, body, trim, glow, extra=False):
    w, h, d = .20 * sc, .115 * sc, .055 * sc; c = v3(0, 0, .075 + h); ms = [rbox(w, d, h, .012 * sc, body, c), rbox(w * .97, d * .2, h * .93, .004, trim, c + v3(0, -d * .98, 0))]
    for s in (1, -1):
        q = c + v3(s * w * .60, -d * 1.18, -h * .10); r = h * .66; f = lambda p, m, k=22: lathe(p, k, m).xf(basis(v3(0, -1, 0))).move(q); ms += [f([(r * 1.1, -.004), (r * 1.12, .004), (r * 1.04, .010), (r * .95, .008), (r * .93, .0)], 'Steel' if not extra else 'Gold'), f([(r * .95, .003), (r * .8, -.004), (r * .45, -.012), (r * .38, -.006), (r * .28, .003), (r * .10, .007), (.0002, .0075)], 'Dark'), f([(r * .74, -.001), (r * .77, .0025), (r * .70, .0015)], glow)]
    ms.append(rbox(w * .20, .006, h * .30, .003, 'Dark', c + v3(0, -d * 1.17, -h * .05))); 
    for s in (1, -1): a = np.arange(12) / 12 * 2 * np.pi; ms.append(tube(c + v3(s * w * .085, -d * 1.30, -h * .05) + np.stack([np.cos(a), 0 * a, np.sin(a)], 1) * .011 * sc, .0028 * sc, 5, glow, closed=True))
    for i in range(7): hh = .35 + .65 * abs(math.sin(i * 1.9 + .6)); ms.append(rbox(w * .034, .003, h * .13 * hh, .001, glow, c + v3((i - 3) * w * .095, -d * 1.19, h * .62 + h * .13 * (hh - 1))))
    for i in range(5): ms.append(rbox(w * .055, d * .35, .006 * sc, .002, trim if i % 2 else 'Steel', c + v3((i - 2) * w * .15, -d * .2, h + .004)))
    for s in (1, -1): ms.append(tube([v3(s * w * .72, 0, c[2] + h * -.90), v3(s * w * .74, .0, .030), v3(s * w * .55, 0, .002), v3(0, 0, 0)], [.0105 * sc, .010 * sc, .010 * sc, .0125 * sc], 9, 'Steel' if not extra else 'Gold', n=16))
    ms.append(wrapgrip(.013, -.05, .05, 'Leather', .010).xf(basis(v3(1, 0, 0), v3(0, 1, 0)))); ms.append(tube([v3(w * .85, d * .5, c[2] + h * .9), v3(w * .95, d * .5, c[2] + h * 1.9)], [.004, .0022], 6, 'Steel', n=4)); ms.append(M(*sph_(v3(w * .95, d * .5, c[2] + h * 1.9), .006, 6), glow)); return ms, c, w, h, d
@weapon('boombox_small')
def _(): ms, c, w, h, d = boombox(.86, 'Paint', 'Paper', 'Glow'); ms.append(rbox(w * .30, .0015, h * .10, .0005, 'Ribbon', c + v3(-w * .55, -d * 1.2, h * .78))); return ms
@weapon('boombox_gold')
def _():
    ms, c, w, h, d = boombox(1.18, 'Gold', 'Dark', 'GlowViolet', True)
    for s in (1, -1):
        a = np.linspace(0, 3 * np.pi, 26); r = .042 * np.exp(-a * .14); q = c + v3(s * (w + .018), 0, h * .55); ms.append(tube(np.stack([q[0] - s * r * np.cos(a), 0 * a, q[2] + r * np.sin(a)], 1), np.linspace(.013, .006, 26), 7, 'Gold', flat=1.8)); ms += [tube([v3(s * w * .98, y, c[2] - h * .95), v3(s * w * 1.0, y, c[2] + h * .7)], .0065, 7, 'Gold', n=4) for y in (-d * .6, 0, d * .6)]
        for i in range(6): t = i / 5; ms.append(orient(leaf(.052, .011, 'Gold', bend=.12), v3(s * w * (.08 + .62 * t), -d * .4, c[2] + h * (1.02 + .16 * t)), v3(s * .8, 0, .9), (0, -1, .2)))
    return ms
@weapon('mic_ribbon')
def _():
    ms = [ltube([(.0, -.15), (.012, -.148), (.0135, -.14), (.0135, -.03), (.0165, .09), (.021, .125), (.0235, .135), (.0235, .150), (.020, .155)], 'Dark', 16), ltube([(.0236, .136), (.0262, .139), (.0262, .147), (.0236, .150)], 'Gold', 18), ltube([(.018, .150), (.029, .165), (.0345, .190), (.031, .217), (.019, .236), (.0, .241)], 'Steel', 18), ltube([(.0345, .185), (.0365, .188), (.0365, .194), (.0345, .197)], 'Gold', 18), ltube([(.0137, -.10), (.0152, -.098), (.0152, -.085), (.0137, -.083)], 'Glow', 14)]
    for i in range(10): a = i / 10 * 2 * np.pi; z = np.linspace(.158, .238, 7); r = np.interp(z, [.150, .165, .190, .217, .236, .241], [.018, .029, .0345, .031, .019, .002]) + .0008; ms.append(tube(np.stack([np.cos(a) * r, np.sin(a) * r, z], 1), .0011, 4, 'Dark'))
    for i, (cm, ph) in enumerate((('Ribbon', 0), ('Paint', 2.2), ('Gold', 4.1))): t = np.linspace(0, 1, 26); C = np.stack([.013 * np.cos(ph) * (1 - t) + .055 * np.sin(t * 9 + ph) * t, .013 * np.sin(ph) * (1 - t) + .045 * np.cos(t * 7.5 + ph) * t + .05 * t, -.145 - .36 * t + .02 * np.sin(t * 12)], 1); T, a, b = frames(C); w = .012 * (1 - .4 * t); m = grid(np.stack([C + a * (u * w)[:, None] for u in (-1, 0, 1)], 1), mat=cm).solidify(.0014); ms.append(m)
    return ms
@weapon('wand_bone')
def _():
    ms = [tube([v3(0, 0, -.13), v3(.003, 0, -.04), v3(-.002, 0, .1), v3(.004, 0, .22), v3(0, 0, .30)], [.013, .0095, .0085, .0085, .012], 10, 'Bone', n=26), M(*sph_(v3(.009, 0, -.135), (.0125, .011, .012)), 'Bone'), M(*sph_(v3(-.009, 0, -.135), (.0125, .011, .012)), 'Bone'), wrapgrip(.0105, -.075, .05, 'Dark', .008)]
    for i in range(3): a = i * 2.094; d = v3(math.cos(a), math.sin(a), 0); ms.append(tube([v3(0, 0, .285) + d * .006, v3(0, 0, .325) + d * .030, v3(0, 0, .375) + d * .028, v3(0, 0, .405) + d * .010], [.0085, .0070, .0048, .0010], 7, 'Bone', n=12))
    ms += [M(*sph_(v3(0, 0, .345), .0175, 9), 'GlowViolet')] + [ltube([(.0095, z - .003), (.0125, z), (.0095, z + .003)], 'Gold', 12) for z in (.065, .20, .275)]; return ms
@weapon('tome_shadow')
def _():
    ms = []; w, h = .115, .165; c = v3(0, 0, .02)     # open book, spine on the grip, pages face the front (-Y)
    for s in (1, -1):
        t = np.linspace(0, 1, 9); x = s * (.010 + w * t); y = -.010 - .030 * np.sin(t * 1.9) * (1 - .25 * t) ; yc = -.004 + .012 * t - .024 * t
        pg = np.stack([np.stack([x, y - .010 * (1 - t) * 0, np.full(9, z)], 1) for z in np.linspace(-h, h, 9)], 1); m = grid(pg, mat='Paper'); m = m if m.normals()[0][:, 1].mean() < 0 else m.flip(); ms.append(m.solidify(.010))
        cv = np.stack([np.stack([s * (.004 + (w + .008) * t), .006 - .018 * np.sin(t * 1.7), np.full(9, z)], 1) for z in np.linspace(-h - .008, h + .008, 7)], 1); m = grid(cv, mat='Dark'); m = m if m.normals()[0][:, 1].mean() > 0 else m.flip(); ms.append(m.solidify(.007))
        for q in (1, -1): ms.append(orient(leaf(.045, .018, 'Gold', bend=.1), v3(s * (w - .012), -.006, q * (h - .020)), v3(s, -.1, q), (0, 1, .0)))
        for i in range(6): z = h * .72 - i * .040; ms.append(tube([v3(s * .028, -.0315, z), v3(s * .06, -.0405, z + .002), v3(s * (.088 + .012 * (i % 3) / 2), -.0385, z)], .0016, 4, 'GlowViolet', n=5))
    ms += [ltube([(.0, -h - .012), (.012, -h - .010), (.013, 0), (.012, h + .010), (.0, h + .012)], 'Dark', 12).move((0, .006, 0))] + [ltube([(.0128, z - .006), (.0158, z), (.0128, z + .006)], 'Gold', 12).move((0, .006, 0)) for z in (-.11, .11)]
    a = np.linspace(.5, 2 * np.pi - .5, 24); ms.append(tube(np.stack([.034 * np.cos(a) + .052, 0 * a + .001, .034 * np.sin(a)], 1), np.sin(np.linspace(.1, 3.04, 24)) * .0085 + .001, 7, 'Gold')); ms.append(flat_ribbon([v3(0, -.028, h), v3(.01, -.045, 0), v3(.006, -.045, -h * .9), v3(.02, -.03, -h - .07)], .006, 'Paint')); return ms
def flat_ribbon(C, w, mat): C = resample(C, 14); return grid(np.stack([C + v3(u * w, 0, 0) for u in (-1, 0, 1)], 1), mat=mat).solidify(.0012)
@weapon('staff_moon')
def _():
    C = [(0, 0, -.78), (.004, 0, -.4), (0, 0, 0), (-.004, 0, .5), (0, 0, .92)]; m = tube(C, [.010, .0145, .0155, .0155, .018], 8, 'Dark', n=40); a = np.arctan2(m.V[:, 1], m.V[:, 0]); m.V += (m.V * v3(1, 1, 0)) * (.16 * np.sin(a * 2 + m.V[:, 2] * 22))[:, None]; ms = [m, ltube([(.0, -.80), (.011, -.78), (.0165, -.70), (.012, -.69)], 'Gold')]
    a = np.linspace(np.radians(-62), np.radians(242), 46); w = np.sin(np.linspace(0, np.pi, 46)); q = v3(0, 0, 1.09); Rr = .150; cc = np.stack([np.cos(a - np.pi * 0) * Rr, 0 * a, -np.sin(a) * Rr], 1) * v3(1, 1, 1); cm = tube(q + cc + v3(0, 0, .0), .003 + .030 * w ** 1.2, 9, 'Gold', flat=.42, up=v3(0, 0, 1)); ms.append(cm); cc2 = cc * .80; ms.append(tube((q + cc2)[6:-6], .0016 + .003 * w[6:-6], 5, 'GlowViolet'))
    ms += [ltube([(.016, .84), (.025, .855), (.021, .88), (.034, .905), (.030, .925), (.016, .935)], 'Gold', 14), M(*sph_(q, .046, 12), 'GlowViolet')]; b = np.arange(30) / 30 * 2 * np.pi; ms.append(tube(q + np.stack([np.cos(b) * .072, np.sin(b) * .072, .022 * np.cos(b)], 1), .0026, 5, 'Gold', closed=True)); ms.append(wrapgrip(.0168, -.14, .12, 'Leather'))
    for i, (x, l) in enumerate(((-.115, .10), (-.07, .15), (.115, .08), (.075, .13))): p = q + v3(x, 0, -math.sqrt(Rr ** 2 - x ** 2) - .012 if abs(x) < .1 else -.10); C = np.array([p, p - v3(0, 0, l)]); ms.append(tube(C, .0012, 4, 'Gold', n=3)); ms.append(orient(leaf(.030, .010, 'GlowViolet', bend=0), C[1], (0, 0, -1), (0, -1, 0)))
    return ms
# ------------------------------------------------------------------ anime weapons: flat colours, big readable shapes
from ak.newlib import star5_ as _s5, flame, bow
def mats2():
    for n, c, me, em in (('White', '#fbf7ff', 0, None), ('Pink', '#ff8fbe', 0, None), ('Rose', '#d94a86', 0, None), ('GoldF', '#ffc93c', 1., None), ('SteelF', '#c9d3e6', 1., None), ('IronF', '#59607a', 1., None), ('Red', '#d63a2c', 0, None), ('Navy', '#27335c', 0, None), ('Black', '#211f2e', 0, None), ('WoodF', '#b06a35', 0, None),
        ('GlowStar', '#ffd23a', 0, '#7a4a00'), ('GlowPink', '#ff6fb0', 0, '#80204a'), ('GlowFire', '#ff7a1c', 0, '#8a3000'), ('GlowBlue', '#4ac8ff', 0, '#1a5a90'), ('GlowViolet2', '#a060ff', 0, '#40189a'), ('GlowSun', '#ffc021', 0, '#8a4400'), ('GlowWhite', '#e8f4ff', 0, '#404a60')): mat(n, c, .5, me, emit=em, estr=1.)
def flatm(m, c=(0, 0, 0), n=(0, -1, 0), up=(0, 0, 1)): return placed(m, c, n, up)
def both_sides(mk, c, up=(0, 0, 1), off=0.):
    return [placed(mk(), A(c, float) + v3(0, s * off, 0), (0, s, 0), up) for s in (-1, 1)]
def ring2d(R0, w, a0=0., a1=360., mat='GoldF', c=(0, 0, 0), flat=.8, taper=False, n=40):
    a = np.radians(np.linspace(a0, a1, n + (a1 - a0 >= 359.9))[:n]); t = np.linspace(0, 1, n); r = w * (np.sin(np.pi * t) ** .7 * .95 + .05) if taper else w; return tube(A(c, float) + np.stack([np.cos(a) * R0, 0 * a, np.sin(a) * R0], 1), r, 8, mat, closed=a1 - a0 >= 359.9, flat=flat, up=v3(0, 1, 0) if a1 - a0 < 359.9 else None)
def rrect(w, h, r=.25, n=5):
    r = min(w, h) * r; o = []
    for cx, cy, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)): o += [(cx + r * math.cos(math.radians(a0 + 90 * i / (n - 1))), cy + r * math.sin(math.radians(a0 + 90 * i / (n - 1)))) for i in range(n)]
    return o
def bolt(L, w, mat, t=.008): return plate(outline([(-.10 * w, L * .5), (w * .9, L * .5), (w * .30, L * .12), (w * .95, L * .12), (-w * .35, -L * .5), (w * .02, -L * .06), (-w * .70, -L * .06)], 40), t, .002, mat, n_in=1)
def wing(L, mat, n=4, sgn=1):
    o = []
    for i in range(n): t = i / (n - 1); a = np.radians(8 + 24 * i); d = v3(sgn * math.cos(a), 0, math.sin(a)); o.append(orient(leaf(L * (1 - .20 * i), L * .16, mat, bend=.10, fold_=.15), v3(sgn * .006, 0, .012 * i), d, (0, -1, 0)))
    return o
def wand(gold=False):
    a, b = ('White', 'Pink') if not gold else ('Rose', 'GoldF'); ms = [ltube([(.0, -.155), (.012, -.150), (.0135, -.138), (.0095, -.125), (.0085, .02), (.0095, .20), (.013, .225), (.017, .235), (.013, .245), (.008, .27)], a, 14), wrapgrip(.0092, -.10, .045, b, .012, .0028), M(*sph_(v3(0, 0, -.165), .014, 8), 'GoldF')]
    q = v3(0, 0, .365); ms += both_sides(lambda: _s5(.098, .016, 'GlowStar'), q, off=.0) + both_sides(lambda: _s5(.052, .012, 'White'), q, off=.013); ms += [ring2d(.122, .0060, mat='GoldF', c=q)]
    for g in (1, -1): ms += [x.move(v3(g * .012, 0, .232)) for x in wing(.105 if not gold else .145, 'White', 3 if not gold else 4, g)]
    ms += bow((0, -.020, .232), .058, b if not gold else 'Pink', n=v3(0, -1, 0), tails=.8, spread=.5)
    if gold:
        for i in range(8): t = np.radians(22.5 + i * 45); d = v3(math.cos(t), 0, math.sin(t)); ms.append(orient(leaf(.050, .010, 'GoldF', bend=0), q + d * .124, d, (0, -1, 0)))
        ms += both_sides(lambda: _s5(.020, .006, 'GlowPink'), q + v3(0, 0, .185), off=0)
    return ms
@weapon('wand_star')
def _(): return wand()
@weapon('wand_star_gold')
def _(): return wand(True)
@weapon('wand_supernova')
def _():
    ms = [ltube([(.0, -.21), (.014, -.20), (.016, -.185), (.011, -.17), (.0105, .02), (.012, .25), (.018, .28), (.011, .30), (.010, .33)], 'Navy', 14), wrapgrip(.0112, -.13, .06, 'GoldF', .010, .0028), M(*sph_(v3(0, 0, -.225), .018, 8), 'GlowPink')]; q = v3(0, 0, .50)
    ms += [M(*sph_(q, .064, 14), 'GlowPink'), ring2d(.155, .0095, 200, 520, 'GoldF', q, taper=True), ring2d(.125, .0045, 20, 340, 'GlowStar', q, taper=True)]; b = np.arange(40) / 40 * 2 * np.pi; ms.append(tube(q + np.stack([np.cos(b) * .205, np.sin(b) * .205, .075 * np.cos(b)], 1), .0050, 6, 'GlowStar', closed=True))
    for i in range(12): t = np.radians(i * 30); d = v3(math.cos(t), 0, math.sin(t)); L = .150 if i % 3 == 0 else .070; ms.append(orient(leaf(L, .016 if i % 3 == 0 else .010, 'GlowStar', bend=0, fold_=.1), q + d * .068, d, (0, -1, 0))); 
    for k, an in enumerate((.4, 2.5, 4.4)): p = q + v3(math.cos(an) * .205, math.sin(an) * .205, .075 * math.cos(an)); ms.append(M(*sph_(p, (.021, .021, .021)[k], 8), ('GlowBlue', 'White', 'GlowPink')[k]))
    for g in (1, -1): ms += [x.move(v3(g * .014, 0, .285)) for x in wing(.19, 'White', 4, g)]
    return ms + bow((0, -.024, .285), .075, 'Rose', n=v3(0, -1, 0), tails=1.0, spread=.5)
def spatula(head, w, h, z0, L=-.42, handle='WoodF', metal='IronF', slots=4, slotm='Black', rimm=None):
    """oversized grill spatula: handle, neck, slotted blade"""
    ms = [ltube([(.0, L), (.017, L + .006), (.020, L + .022), (.017, L + .05), (.0165, .10), (.019, .13), (.013, .145)], handle, 14), wrapgrip(.0168, -.13, .10, 'Red', .016, .003), ltube([(.0195, L + .06), (.023, L + .066), (.023, L + .084), (.0195, L + .09)], metal, 14), ltube([(.0185, .125), (.024, .132), (.024, .152), (.012, .165)], metal, 14), ring2d(.018, .0045, mat=metal, c=(0, 0, L - .016))]
    ms.append(tube([v3(0, 0, .14), v3(0, .008, z0 * .6), v3(0, .010, z0 - .03), v3(0, 0, z0 + .02)], [.0125, .0110, .0125, .0170], 9, metal, n=16)); o = [(-w * .55, 0), (w * .55, 0), (w * .92, h * .16), (w, h * .88), (w * .88, h), (-w * .88, h), (-w, h * .88), (-w * .92, h * .16)]; pl_ = plate(outline(o, 56), .018, .005, head, n_in=2); ms.append(placed(pl_, v3(0, .009, z0), (0, -1, 0)))
    if rimm: ms.append(placed(plate(outline([(x * 1.06, (y - h * .5) * 1.05 + h * .5) for x, y in o], 56), .010, .003, rimm, n_in=1), v3(0, .005, z0), (0, -1, 0)))
    for i in range(slots): x = (i - (slots - 1) / 2) * w * 1.55 / slots; ms += both_sides(lambda: plate(rrect(w * .085, h * .30, .9), .0035, .001, slotm, n_in=1), v3(x, 0, z0 + h * .52), off=.0085)
    return ms
@weapon('spatula_iron')
def _(): return spatula('SteelF', .105, .27, .36)
@weapon('spatula_inferno')
def _():
    w, h, z = .135, .33, .38; ms = spatula('IronF', w, h, z, -.46, 'Black', 'GoldF', 5, 'GlowFire', 'GoldF')
    for g in (1, -1):
        for i in range(4): ms.append(placed(flame(.115 - .012 * i, .032, 'GlowFire', .012), v3(g * (w * 1.0), .006, z + .05 + i * .075), (0, -1, 0), unit(v3(g * .9, 0, .75))))
    for i in range(5): ms.append(placed(flame(.13 if i % 2 == 0 else .09, .034, 'GlowFire', .012), v3((i - 2) * w * .42, .006, z + h - .010), (0, -1, 0)))
    return ms
@weapon('spatula_sun')
def _():
    w, h, z = .150, .34, .46; ms = spatula('White', w, h, z, -.52, 'Navy', 'GoldF', 0, 'Black', 'GoldF'); q = v3(0, 0, z + h * .52); ms += both_sides(lambda: disc(.082, .014, 'GlowSun', 28, rim=.2), q, off=.008)
    for i in range(16): t = np.radians(i * 22.5); d = v3(math.cos(t), 0, math.sin(t)); L = .125 if i % 2 == 0 else .075; ms.append(orient(plate(outline([(-.022, 0), (.022, 0), (.006, L * .62), (0, L), (-.006, L * .62)], 24), .010, .003, 'GlowSun' if i % 2 == 0 else 'GoldF', n_in=1).move((0, 0, -.005)), q + d * (.155 if abs(d[0]) > .5 else .185), d, (0, -1, 0)))
    ms.append(ring2d(.215, .0090, -60, 240, 'GoldF', q, taper=True)); return ms
@weapon('fork_trident')
def _():
    ms = [ltube([(.0, -.62), (.014, -.61), (.019, -.585), (.0155, -.56), (.0150, 0), (.0150, .62), (.020, .65), (.026, .665), (.017, .69)], 'WoodF', 14), wrapgrip(.0152, -.14, .13, 'Red', .016, .003)] + [ltube([(.015, z - .012), (.0215, z - .008), (.0215, z + .008), (.015, z + .012)], 'GoldF', 14) for z in (-.54, -.20, .20, .60)]
    ms.append(tube([v3(-.095, 0, .86), v3(-.090, 0, .775), v3(-.045, 0, .715), v3(0, 0, .700), v3(.045, 0, .715), v3(.090, 0, .775), v3(.095, 0, .86)], .0150, 9, 'SteelF', n=34)); ms.append(tube([v3(0, 0, .68), v3(0, 0, .90)], .0165, 9, 'SteelF', n=5))
    for x, L in ((-.095, .19), (0, .26), (.095, .19)): ms.append(placed(plate(outline([(-.014, 0), (.014, 0), (.027, .035), (.013, L * .55), (0, L), (-.013, L * .55), (-.027, .035)], 32), .014, .005, 'SteelF', n_in=1), v3(x, .007, .85 if x else .89), (0, -1, 0)))
    s = [lathe([(.0002, -.010), (.030, -.008), (.034, 0), (.030, .008), (.0002, .010)], 16, m).move(v3(0, 0, z)) for m, z in (('Red', .935), ('GlowFire', .958))]; return ms + s
@weapon('katana_storm')
def _():
    ms = katana('SteelF', 'GlowBlue', 'GoldF', 'Navy'); ms = [m for m in ms]
    for i, (z, sg, L) in enumerate(((.20, 1, .13), (.36, -1, .15), (.54, 1, .13))): y = .050 * ((z - .035) / .74) ** 2; b = bolt(L, .032, 'GlowBlue', .008); ms.append(placed(b, v3(-.004, y + sg * .030, z), (1, 0, 0), v3(0, .25 * sg, 1)))
    for k in range(6): t = k * np.pi / 3; d = v3(math.cos(t), math.sin(t), 0); ms.append(orient(leaf(.060, .013, 'GoldF', bend=.25), d * .026 + v3(0, 0, .010), d + v3(0, 0, .35), (0, 0, 1)))
    ms.append(tassel_(v3(0, .012, -.262), .15, 'Navy')); return ms
@weapon('pipe_comet')
def _():
    C = resample([v3(0, 0, -.22), v3(0, 0, .15), v3(0, 0, .38), v3(0, -.012, .48), v3(0, -.045, .56)], 34); ms = [tube(C, .0190, 12, 'Navy'), wrapgrip(.0195, -.15, .10, 'GoldF', .014, .003)] + [ltube([(.018, z - .014), (.0275, z - .012), (.0275, z + .012), (.018, z + .014)], 'GoldF', 6) for z in (-.20, .20, .40)]; q = v3(0, -.095, .645)
    m = M(*sph_(q, .078, 16), 'IronF'); m.V += .010 * noise(m.V, 26, 3)[:, None] * unit(m.V - q); ms += [m, M(*sph_(q + v3(0, -.012, .010), .072, 12), 'GlowBlue')]; d0 = unit(v3(0, .62, .78))
    for i in range(7): t = i / 7 * 2 * np.pi; B = basis(d0); o = np.cos(t) * B[:, 0] + np.sin(t) * B[:, 1]; L = .30 if i % 2 == 0 else .19; ms.append(strand([q + o * .050, q + o * .060 + d0 * L * .45, q + o * .012 + d0 * L], .026, 8, 6, .6, mat='GlowBlue' if i % 2 == 0 else 'White', tip=.03, up=np.cross(d0, o)))
    for i in range(5): t = i * 1.3; ms.append(placed(_s5(.016 - .001 * i, .005, 'GlowStar'), v3(.020 * math.cos(t), .020 * math.sin(t), .26 + .035 * i), v3(math.cos(t), math.sin(t), 0)))
    return ms
@weapon('boombox_nova')
def _():
    ms, c, w, h, d = boombox(1.12, 'Navy', 'Black', 'GlowPink', True); ms += [ring2d(h * .78, .008, 200, 520, 'GlowBlue', c + v3(s * w * .60, -d * 1.30, -h * .10), taper=True) for s in (1, -1)]
    for g in (1, -1): ms += [x.scale((1, 1, 1)).move(c + v3(g * w * .96, .0, -h * .2)) for x in wing(.24, 'GlowPink', 4, g)]
    ms += both_sides(lambda: _s5(.050, .012, 'GlowStar'), c + v3(0, -d * .2, h + .055), off=0.); ms += [M(*sph_(c + v3(0, 0, h + .058), .014, 7), 'White')]; return ms
@weapon('staff_eclipse')
def _():
    ms = [ltube([(.0, -.84), (.010, -.80), (.019, -.72), (.013, -.70), (.0150, 0), (.0145, .84), (.024, .87), (.018, .90), (.030, .93), (.014, .95)], 'Black', 12), wrapgrip(.0155, -.15, .14, 'GoldF', .010, .0026)] + [ltube([(.015, z - .010), (.0225, z), (.015, z + .010)], 'GoldF', 12) for z in (-.68, -.30, .30, .60)]; q = v3(0, 0, 1.13)
    ms += both_sides(lambda: disc(.100, .016, 'Black', 36, rim=.08), q) + [ring2d(.112, .0110, mat='GlowSun', c=q, flat=1.)]; ms.append(ring2d(.185, .0150, 215, 505, 'GoldF', q, taper=True))
    for i in range(16): t = np.radians(11.25 + i * 22.5); d = v3(math.cos(t), 0, math.sin(t)); L = .085 if i % 2 else .045; ms.append(orient(leaf(L, .013, 'GlowSun', bend=0, fold_=.1), q + d * .118, d, (0, -1, 0)))
    for g in (1, -1): p = q + v3(g * .150, 0, -.110); ms += [tube([p, p - v3(0, 0, .11)], .0018, 4, 'GoldF', n=3), orient(leaf(.045, .014, 'GlowViolet2', bend=0), p - v3(0, 0, .10), (0, 0, -1), (0, -1, 0))]
    return ms
if __name__ == '__main__':
    from ak import core
    core.SMOOTH = True
    want = sys.argv[sys.argv.index('--') + 1:] or list(W_)
    for n in want:
        reset(); mats(); mats2(); ms = W_[n](); 
        for m in ms:
            if not hasattr(m, 'F'): raise SystemExit(n)
        bake_ao([m for m in ms if not str(m.mat[0]).startswith(('Glow', 'Glass'))], (), dist=.05, rays=14); m = join_raw([M(x.V, x.F, x.mat, x.C, uv=x.uv, sharp=float(min(x.sharp.min(), 50))) for x in ms]); m.W = None; to_obj(n, m, None, weights=False); export(f'weapons/{n}.glb')
