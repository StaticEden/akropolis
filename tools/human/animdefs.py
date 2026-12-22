from .animlib import *
sin, cos, pi = np.sin, np.cos, np.pi
def pl(s, x, y, heel=0., fy=12, z=0.):
    """planted foot: ball of the foot stays at the same place while the heel lifts by `heel` degrees; s = L/R/B"""
    h = np.radians(heel); f = np.radians(fy); dy = .137 * cos(h) - .063 * sin(h); dz = .137 * sin(h) + .063 * cos(h); bx, by = x + .137 * sin(f), y + .022 - .137 * cos(f)
    return {s + 'ax': bx - dy * sin(f), s + 'ay': by + dy * cos(f), s + 'az': .022 + dz + z, s + 'fp': -heel, s + 'to': heel, s + 'fy': fy}
def loopf(dur, fn, fps=30): n = int(round(dur * fps)); return [fn(i / n) for i in range(n + 1)]
def w3(s, x, y, z, k=1.): return {s + 'w': k, s + 'wx': x, s + 'wy': y, s + 'wz': z}
def hand(s, x, y, z, **k): o = {s + 'x': x, s + 'y': y, s + 'z': z}; o.update({s + a: b for a, b in k.items()}); return o
def clothlag(fr, loop): return lag(fr, ['t2', 't3'], 3, loop)
def tail(c, ph, a=8, b=6): c.update(ty=a * sin(ph), t1=b * .5 * sin(2 * ph), t2=14 + b * sin(ph - .6), t3=16 + b * sin(ph - 1.3)); return c
def add(c, **k): c = dict(c); [c.__setitem__(a, c[a] + b) for a, b in k.items()]; return c
FE = pl('B', .115, .022)

@anim('idle', 4.0, True)
def _():
    def f(t):
        a = 2 * pi * t; b = sin(a * 2 - .5)
        return tail(P(hx=.012 * sin(a), hz=-.016 + .003 * b, hr=1.6 * sin(a), hyaw=1.5 * sin(a), sr=-1.4 * sin(a), sp=1.5 + .6 * b, cp=1.5 - 1.8 * b, cr=-.6 * sin(a), dy=7 * sin(a + .8), dp=1.5 * sin(a * 2 + 1), dr=1.5 * sin(a), Bsh=1.0 + 1.6 * b, **pl('L', .118, .012, 0, 14), **pl('R', .112, .045, 0, 18),
              **hand('L', .070 + .004 * b, -.045 + .008 * sin(a), -.482 + .004 * b, f=16 + 3 * b), **hand('R', .070 + .004 * b, -.055 - .008 * sin(a), -.480 + .004 * b, f=46 - 3 * b), **w3('R', .10, -.80, -.60)), a, 10, 5)
    return loopf(4, f)

def gait(dur, st, y0, y1, lift, width, hipz, bob, fn, heel=38, strike=16, kick=.0, side=.02):
    def leg(p):
        p %= 1
        if p < st:
            u = p / st; y = y0 + (y1 - y0) * u; h = heel * sstep(.55, 1.0, u) ** 1.2; q = pl('X', width, y, h, 6)
            if u < .22 and strike: k = strike * (1 - u / .22); q['Xfp'] = k; q['Xto'] = 0; q['Xaz'] = .085 + .046 * sin(np.radians(k)) 
            return q
        u = (p - st) / (1 - st); e = pl('X', width, y1, heel, 6); s_ = strike; s0 = dict(Xax=width, Xay=y0, Xaz=.085 + .046 * sin(np.radians(s_)), Xfp=s_, Xto=0, Xfy=6); m = u * u * (3 - 2 * u); o = {k: e[k] + (s0[k] - e[k]) * m for k in s0}
        o['Xaz'] += lift * sin(pi * u) ** 1.0 * (1 + .5 * kick * cos(pi * u)); o['Xfp'] = -heel * (1 - sstep(.25, .85, u)) * (1 + kick * sin(pi * min(u * 2, 1))) + s_ * sstep(.45, 1, u); o['Xto'] = heel * (1 - sstep(0, .3, u)); return o
    def f(t):
        L = leg(t); Rr = leg(t + .5); a = 2 * pi * t; c = {}; c.update({'L' + k[1:]: v for k, v in L.items()}); c.update({'R' + k[1:]: v for k, v in Rr.items()}); return fn(a, t, c)
    return loopf(dur, f)
@anim('walk', .9667, True)
def _():
    def fn(a, t, c):    # left heel strikes at t=0
        s = cos(a - .15); q = P(hz=-.030 + .014 * -cos(2 * a - .35), hx=.018 * sin(a), hy=-.01, hp=2, hyaw=-7 * s, hr=2.6 * sin(a), sp=2, sy=5 * s, sr=-2.0 * sin(a), cp=1.5 + 1.2 * cos(2 * a), cy=8 * s, cr=-.8 * sin(a), ny=-2 * s, dy=-4 * s, dp=-1.5 - 1.2 * cos(2 * a),
              Lx=.075, Ly=-.06 + .21 * s, Lz=-.475 + .022 * abs(s), Rx=.075, Ry=-.06 - .21 * s, Rz=-.475 + .022 * abs(s), Lb=6 - 8 * s, Rb=6 + 8 * s, Lf=20, Rf=46, Lsf=-4 * s, Rsf=4 * s, cbx=2, **w3('R', .10, -.80, -.62 + .12 * s), **c); return tail(q, a, 9, 5)
    return lag(gait(.9667, .60, -.36, .40, .055, .085, 0, 0, fn, 40, 18), ['dp', 'Lf', 'Rf'], 2, True)
def runner(armf, lean=20, hz=-.085):
    def fn(a, t, c):
        s = cos(a - .55); q = dict(hz=hz + .032 * -cos(2 * a - .9), hx=.012 * sin(a - .3), hy=-.02, hp=lean * .55, hyaw=-11 * s, hr=4 * sin(a - .4), sp=lean * .5, sy=9 * s, sr=-3 * sin(a - .4), cp=lean * .45 + 2 * cos(2 * a), cy=14 * s, ny=-5 * s, np=-lean * .45, dy=-7 * s, dp=-lean * .6 - 1.5 * cos(2 * a - 1), cbx=16, cfx=-3, **c); q.update(armf(s, a)); q = P(**q); q = tail(q, a, 12, 9); q['t1'] += 14; return q
    return lag(gait(.6, .30, -.44, .66, .25, .062, 0, 0, fn, 58, 4, 1.2), ['dp', 'dy'], 1, True)
@anim('run', .6, True)        # big sprint: elbows high behind, fists to the chin in front
def _():
    def arms(s, a):
        o = {}
        for k, v in (('L', s), ('R', -s)): f = max(v, 0); b = max(-v, 0); o.update(hand(k, .050 - .10 * f + .10 * b, -.10 - .24 * f + .30 * b, -.30 + .20 * f + .02 * b, ex=.80, ey=.9, ez=.10 + .35 * b, b=6, f=58, sf=9 * v, sh=3 + 6 * b))
        return o
    return runner(arms, 20)
@anim('combat_run', .6, True) # low and fast, both arms swept back, blade trailing
def _():
    def arms(s, a):
        o = hand('L', .20 + .02 * s, .22 - .05 * s, -.33 + .03 * sin(2 * a), ex=.6, ey=.6, ez=.5, f=30, sf=-10, sh=4, b=-10); o.update(hand('R', .22 + .02 * s, .24 - .05 * s, -.34 + .02 * sin(2 * a), ex=.6, ey=.7, ez=.45, f=62, sf=-10, sh=4)); o.update(w3('R', .30, .88, -.18 + .06 * sin(2 * a))); return o
    return runner(arms, 30, -.125)
CI = P(hz=-.085, hy=.0, hx=0, hp=4, hyaw=-24, sp=5, sy=5, cp=5, cy=6, np=-4, ny=6, dy=10, dp=-5, **pl('L', .125, -.20, 0, 2), **pl('R', .150, .24, 14, 38),
       **hand('R', .10, -.20, -.315, ex=.8, ey=.75, ez=-.1, f=62, sh=1), **w3('R', -.10, -.62, .78), **hand('L', .02, -.330, -.225, ex=.85, ey=.3, ez=-.4, f=30, t=35, b=14))
@anim('combat_idle', 1.8, True)
def _():
    def f(t):
        a = 2 * pi * t; b = sin(a); c = add(CI, hz=-.008 * b, hx=.010 * cos(a), cp=-1.5 * b, sp=1.0 * b, dp=.8 * b, Ly=.006 * cos(a - .6), Lz=.012 * sin(a - .5), Rz=.012 * sin(a - .7), Ry=.008 * cos(a), Rwz=.05 * sin(a - .9), Lf=5 * sin(a - 1)); return tail(c, a, 14, 7)
    return loopf(1.8, f)
@anim('jump', .6)
def _():
    a = P(hz=-.02, **FE); c = P(hz=-.20, hp=16, sp=12, cp=10, dp=-14, **FE, **hand('B', .12, .22, -.42, f=35)); u = P(hz=.055, hy=-.03, hp=-3, sp=-5, cp=-7, dp=-6, **pl('B', .105, .022, 55, 8), **hand('B', .22, -.22, .16, ex=.9, ey=.4, ez=-.4, f=18)); 
    v = P(hz=.06, hp=5, sp=4, cp=2, dp=2, **hand('L', .30, -.12, -.10, f=16), **hand('R', .30, -.05, -.16, f=16), Lax=.11, Lay=-.17, Laz=.34, Lfp=-25, Lto=10, Rax=.12, Ray=.17, Raz=.20, Rfp=-48, Rto=15)
    return track([(0, a), (.13, c), (.27, u), (.42, add(v, hz=.02)), (.6, v)], .6, False)
@anim('fall', .8, True)
def _():
    v = P(hz=.06, hp=5, sp=4, cp=2, dp=2, **hand('L', .30, -.12, -.10, f=16), **hand('R', .30, -.05, -.16, f=16), Lax=.11, Lay=-.17, Laz=.34, Lfp=-25, Lto=10, Rax=.12, Ray=.17, Raz=.20, Rfp=-48, Rto=15, cbx=22, cfx=10, t1=24, t2=14, t3=10)
    return loopf(.8, lambda t: add(v, Lz=.05 * sin(2 * pi * t), Rz=-.05 * sin(2 * pi * t), Lx=.02 * cos(2 * pi * t), Lay=.03 * sin(2 * pi * t), Ray=-.03 * sin(2 * pi * t), hr=2 * sin(2 * pi * t), ty=8 * sin(2 * pi * t)))
# ---- attacks (right hand leads; contact ~40 %, cancel-friendly recoveries that end in combat_idle)
@anim('attack_1', .8)      # diagonal cut high right -> low left with a step
def _():
    w = P(CI, hz=-.07, hy=.05, hyaw=-46, sy=-12, cy=-22, cp=-6, sp=0, dy=38, ny=22, np=0, dp=0, **hand('R', .20, .02, .22, ex=.9, ey=.35, ez=-.3, f=64, sh=16), **w3('R', .35, .55, .75), **hand('L', -.06, -.40, -.16, f=30, t=20))
    h = P(CI, hz=-.15, hy=-.13, hyaw=8, sy=12, cy=18, cp=16, sp=10, dy=-12, ny=-8, dp=-8, **pl('L', .130, -.36, 0, 0), **pl('R', .150, .24, 32, 28), **hand('R', -.12, -.42, -.18, ex=.8, ey=.4, ez=-.4, f=64, sf=14), **w3('R', -.10, -.96, -.10), **hand('L', .24, .12, -.36, f=36))
    e = P(h, hyaw=22, sy=18, cy=28, cp=20, dy=-28, ny=-16, **hand('R', -.30, -.20, -.40, ex=.7, ey=.5, ez=-.2, f=64, sf=12), **w3('R', -.75, -.10, -.60)); return track([(0, CI), (.20, w), (.27, add(w, hyaw=-2, Rz=.01)), (.36, h), (.44, e), (.54, add(e, hyaw=2, Rz=-.01)), (.8, CI)], .8, False)
@anim('attack_2', .8)      # backhand sweep low left -> high right
def _():
    w = P(CI, hz=-.14, hy=-.02, hyaw=20, sy=16, cy=26, cp=14, dy=-22, ny=-16, **pl('L', .13, -.26, 0, 0), **hand('R', -.32, -.16, -.34, ex=.7, ey=.5, ez=-.1, f=64, sf=14), **w3('R', -.85, .30, -.25), **hand('L', .22, .06, -.34, f=36))
    h = P(CI, hz=-.10, hy=-.10, hyaw=-18, sy=-4, cy=-8, cp=2, dy=16, ny=10, **pl('L', .13, -.34, 0, 0), **hand('R', .16, -.45, -.02, ex=.7, ey=.5, ez=-.5, f=64, sf=8), **w3('R', .30, -.95, .12), **hand('L', .30, .02, -.26, f=36))
    e = P(h, hz=-.07, hyaw=-44, sy=-14, cy=-24, cp=-5, dy=40, ny=22, **hand('R', .42, .02, .14, ex=.5, ey=.7, ez=-.5, f=64, sh=8), **w3('R', .80, .35, .52), **hand('L', .28, -.20, -.22, f=30)); return track([(0, CI), (.18, w), (.24, w), (.33, h), (.42, e), (.52, add(e, hyaw=-2)), (.8, CI)], .8, False)
@anim('attack_3', 1.0)     # two-handed overhead finisher with a hop step
def _():
    w = P(hz=-.03, hy=.06, hyaw=-14, hp=-8, sp=-10, cp=-14, dp=14, np=6, dy=8, **pl('L', .12, -.10, 24, 4), **pl('R', .15, .24, 6, 36), **hand('R', .03, -.10, .40, ex=.9, ey=-.1, ez=-.1, f=64, sh=16), **w3('R', -.05, .80, .55), lock=1, lk=.13, Lex=.9, Ley=-.2, Lez=0, Lf=60)
    h = P(hz=-.24, hy=-.20, hyaw=-4, hp=22, sp=16, cp=14, dp=-24, np=-10, **pl('L', .13, -.46, 0, 2), **pl('R', .15, .24, 42, 20), **hand('R', -.14, -.40, -.30, ex=.7, ey=.5, ez=-.2, f=64, sf=10), **w3('R', 0, -.97, -.22), lock=1, lk=.13, Lex=.7, Ley=.5, Lez=-.2, Lf=60)
    m = P(h, hz=-.10, hy=-.10, hp=6, sp=4, cp=4, dp=-6, **hand('R', -.10, -.42, .12, f=64), **w3('R', -.02, -.55, .83)); m.update(pl('L', .13, -.34, 0, 2, .08)); return track([(0, P(CI, lk=.13)), (.30, w), (.40, add(w, cp=-2)), (.47, m), (.54, h), (.72, add(h, hz=-.008, Rwz=-.04)), (1.0, P(CI, lk=.13))], 1.0, False)
CL = P(hz=-.06, hyaw=-8, sp=2, cp=-2, dp=-6, np=-2, **pl('L', .16, -.10, 0, 10), **pl('R', .16, .16, 0, 26), **hand('L', .10, -.36, .02, ex=.9, ey=.2, ez=-.5, t=70, b=-38, f=-6, sh=5), **hand('R', .07, -.33, -.02, ex=.9, ey=.3, ez=-.4, f=58, sh=5), **w3('R', .05, -.30, .95))
@anim('cast_loop', 1.6, True)
def _():
    def f(t): a = 2 * pi * t; return tail(add(CL, hz=.010 * sin(a), cp=-2 * sin(a - .4), Lx=.035 * cos(a), Lz=.045 * sin(a), Rz=.030 * sin(a + 2.2), Ry=.02 * cos(a + 2), Lf=8 * sin(a * 2), hyaw=2.5 * sin(a), dr=2 * sin(a), Rwx=.10 * cos(a), cbx=5 + 4 * sin(a), cfx=3 + 3 * sin(a + 1)), a, 16, 10)
    return loopf(1.6, f)
@anim('cast_release', .7)
def _():
    w = P(CL, hz=-.10, hy=.06, hyaw=-20, cp=-8, sp=-4, cy=-10, dy=16, ny=8, **hand('L', .12, -.10, -.04, ex=.9, ey=.4, ez=-.3, t=60, b=-20, f=25, sh=8), **hand('R', .12, -.08, .02, ex=.9, ey=.5, ez=-.2, f=60, sh=10), **w3('R', .15, .25, .95))
    h = P(CL, hz=-.12, hy=-.12, hyaw=10, hp=6, sp=8, cp=8, cy=4, dy=-6, dp=-12, **pl('R', .16, .16, 30, 22), **hand('L', .10, -.50, .05, ex=.9, ey=.2, ez=-.5, t=75, b=-55, f=-12, sf=12), **hand('R', .04, -.50, .06, ex=.8, ey=.4, ez=-.5, f=60, sf=12), **w3('R', .03, -.97, .25), cbx=20)
    return track([(0, CL), (.16, w), (.24, h), (.38, add(h, hy=-.01, Lz=.02)), (.7, CI)], .7, False)
@anim('consume', 1.2)      # something from the pocket, down the hatch, full-body shiver
def _():
    a = P(hz=-.03, **pl('L', .125, -.02), **pl('R', .125, .05, 0, 18)); b = P(a, cy=-8, dp=16, dy=-14, **hand('L', -.02, -.06, -.40, ex=.8, ey=.8, f=45, t=10), **hand('R', .05, -.08, -.47, f=50)); c = P(a, cp=-3, dp=-4, **hand('L', -.17, -.25, .115, ex=.9, ey=.1, ez=-.5, f=58, t=55, b=30), **hand('R', .10, -.06, -.46, f=40)); 
    d = P(a, hz=-.035, hp=-4, sp=-8, cp=-10, np=-10, dp=-24, **hand('L', -.165, -.24, .15, ex=.95, ey=.0, ez=-.1, f=58, t=70, b=34, sh=8), **hand('R', .16, .04, -.44, f=55)); s = P(a, hz=-.10, hp=5, sp=10, cp=8, dp=10, Bsh=14, **hand('B', .06, -.22, -.26, ex=.9, ey=.5, f=66)); ks = [(0, a), (.18, b), (.40, c), (.56, d), (.70, d)]
    for i in range(6): ks.append((.78 + i * .045, add(s, cy=(-1) ** i * 7, dy=-(-1) ** i * 12, hz=.012 * (-1) ** i, dr=(-1) ** i * 5)))
    ks += [(1.10, P(a, hz=-.01, cp=-8, dp=-4, Bsh=4, **hand('B', .20, -.06, -.44, f=0))), (1.2, a)]; return track(ks, 1.2, False)
@anim('hit', .4)
def _():
    h = P(CI, hz=-.12, hy=.07, hp=-6, sp=12, cp=14, cy=-16, dp=16, dy=-14, dr=-10, **hand('L', .04, -.26, -.30, f=45), **hand('R', .22, -.10, -.32, f=62), Bsh=10); return track([(0, CI), (.08, h), (.16, add(h, hy=.01, hz=-.01)), (.4, CI)], .4, False)
@anim('die', 1.6)
def _():
    a = P(CI, hz=-.10, hy=.06, sp=14, cp=18, dp=20, **hand('L', -.08, -.18, -.26, f=50), **hand('R', .10, -.05, -.42, f=40)); 
    k = P(hz=-.46, hy=.02, hp=6, sp=12, cp=18, dp=26, np=8, Lax=.12, Lay=.42, Laz=.105, Lfp=-78, Lto=60, Lfy=4, Rax=.13, Ray=.38, Raz=.105, Rfp=-78, Rto=60, Rfy=8, **hand('L', .06, -.10, -.46, f=18), **hand('R', .16, -.06, -.46, f=22))
    m = P(k, hz=-.62, hx=.05, hp=52, hr=8, sp=12, cp=8, dp=-6, dy=16, **hand('L', .20, -.36, -.10, ex=.9, ey=.4, ez=.3, f=10), **hand('R', .16, -.42, .02, ex=.9, ey=.4, ez=.3, f=14), Lay=.52, Ray=.46)
    e = P(k, hz=-.835, hy=.10, hx=.03, hp=88, hr=4, sp=2, cp=-3, dp=-8, dy=62, dr=0, np=-4, **hand('L', .26, -.02, .34, ex=1, ey=.1, ez=-.2, f=20, t=-40), **hand('R', .16, -.03, -.44, ex=.9, ey=.1, f=26, t=40), Lax=.15, Lay=.915, Laz=.075, Lfp=-150, Lto=12, Lfy=14, Rax=.10, Ray=.93, Raz=.075, Rfp=-152, Rto=12, Rfy=6, Lkn=12)
    return track([(0, CI), (.18, a), (.55, k), (.68, add(k, sp=3, dp=4)), (1.02, m), (1.18, e), (1.26, add(e, hz=.008)), (1.36, e), (1.6, e)], 1.6, False)
@anim('sit', 4.0, True)    # cross-legged on the ground
def _():
    c = P(hz=-.835, hy=.03, hp=-8, sp=8, cp=6, dp=-2, Lax=-.10, Lay=-.265, Laz=.075, Lfp=-62, Lfy=62, Lkn=6, Lto=6, Rax=-.08, Ray=-.385, Raz=.070, Rfp=-62, Rfy=62, Rkn=6, Rto=6, **hand('L', .12, -.30, -.375, ex=.9, ey=.4, ez=-.2, f=22, t=35, b=10), **hand('R', .12, -.30, -.375, ex=.9, ey=.4, ez=-.2, f=26, t=35, b=10), cfx=0, t1=8, t2=30, t3=30)
    def f(t): a = 2 * pi * t; b = sin(2 * a); q = add(c, cp=-1.6 * b, sp=.6 * b, Bz=.0) if False else add(c, cp=-1.6 * b, sp=.6 * b, dy=9 * sin(a), dp=2 * sin(a * 2 + 1), hr=.6 * sin(a), Lz=.004 * b, Rz=.004 * b); q['ty'] = 22 * sin(a); return q
    return loopf(4, f)
@anim('talk', 3.2, True)
def _():
    b0 = P(hz=-.018, **pl('L', .12, .0, 0, 14), **pl('R', .115, .045, 0, 20)); K = lambda **k: P(b0, **k)
    r = hand('B', .10, -.05, -.475, f=18)
    ks = [(0, K(dp=2, **r)), (.45, K(hx=.012, hr=1.5, cy=5, dy=6, dp=-3, **hand('L', .13, -.31, -.23, ex=.8, ey=.6, ez=-.4, t=-60, b=-6, f=6), **hand('R', .10, -.10, -.44, f=22))), (.80, K(hx=.012, cy=6, dy=2, dp=6, **hand('L', .22, -.31, -.26, ex=.8, ey=.6, ez=-.4, t=-72, b=-14, f=0), **hand('R', .10, -.12, -.43, f=22))),
      (1.25, K(cy=-2, dy=-6, dr=4, dp=0, **hand('L', .15, -.30, -.27, ex=.8, ey=.6, ez=-.4, t=-60, f=8), **hand('R', .15, -.30, -.24, ex=.8, ey=.6, ez=-.4, t=-60, f=6))), (1.65, K(hx=-.012, hr=-1.5, cy=-6, dy=-8, dp=7, dr=-3, Bsh=7, **hand('B', .25, -.27, -.27, ex=.8, ey=.6, ez=-.4, t=-78, b=-10, f=-2))), (2.1, K(hx=-.010, cy=-3, dy=5, dp=-2, **hand('L', .10, -.08, -.46, f=18), **hand('R', .04, -.33, -.16, ex=.8, ey=.5, ez=-.5, t=10, b=0, f=30))), (2.45, K(cy=-3, dy=4, dp=9, **hand('L', .10, -.05, -.47, f=18), **hand('R', .05, -.36, -.22, ex=.8, ey=.5, ez=-.5, t=10, b=10, f=30))), (3.2, K(dp=2, **r))]
    return track(ks, 3.2, True)
@anim('transform', 2.4)    # job change: curl in, rise, burst open, land in stance
def _():
    a = P(hz=-.02, **FE); c = P(hz=-.36, hp=26, sp=26, cp=26, dp=26, np=8, Bsh=8, **pl('B', .13, .022, 26, 16), **hand('L', -.17, -.24, -.12, ex=.9, ey=0, ez=-.6, f=60, t=30), **hand('R', -.15, -.20, -.15, ex=.9, ey=0, ez=-.6, f=60, t=30), t1=-30)
    r = P(hz=.055, hp=-6, sp=-10, cp=-16, dp=-22, np=-10, **pl('B', .10, .022, 52, 10), **hand('B', .36, -.02, .34, ex=.4, ey=.7, ez=-.5, t=40, b=-20, f=-10, sh=14), cbx=26, cfx=18, t1=26, t2=20); ks = [(0, a), (.50, c)]
    for i in range(6): ks.append((.60 + i * .09, add(c, hz=-.006 * i + .004 * (-1) ** i, cr=1.6 * (-1) ** i, Bf=0) if False else add(c, hz=-.006 * i + .004 * (-1) ** i, cr=1.6 * (-1) ** i)))
    ks += [(1.28, r), (1.75, add(r, hz=.006, cp=-3, Lz=.02, Rz=.02)), (2.05, P(CI, hz=-.17, dp=4)), (2.4, CI)]; return track(ks, 2.4, False)
@anim('iaijutsu', 1.8)
def _():
    st = {**pl('L', .13, .30, 34, 18), **pl('R', .12, -.20, 0, 4)}
    k = P(hz=-.25, hy=.05, hyaw=26, hp=14, sp=10, sy=10, cp=8, cy=16, np=-8, ny=-20, dp=-14, dy=-28, **st, **hand('L', .015, -.04, -.395, ex=.95, ey=.7, ez=.1, f=62), **w3('L', .20, -.85, .10), **hand('R', -.31, -.25, -.33, ex=.75, ey=-.25, ez=-.35, f=64, sf=16), **w3('R', -.72, .62, -.22))   # weapon lies along the left hip, tip behind
    g = add(k, hz=-.03, hyaw=5, cy=3, Rz=-.005, dy=-3); lung = {**pl('L', .14, .30, 48, 16), **pl('R', .13, -.50, 0, 0)}
    h1 = P(k, hz=-.31, hy=-.16, hyaw=4, sy=2, cy=0, ny=-4, dy=-2, hp=12, cp=6, **lung, **hand('R', -.10, -.47, -.12, ex=.7, ey=.5, ez=-.4, f=64, sf=10), **w3('R', -.60, -.80, -.02), **hand('L', .08, .06, -.42, ex=.8, ey=.8, f=60))
    h2 = P(h1, hz=-.32, hy=-.19, hyaw=-34, sy=-12, cy=-22, ny=16, dy=42, hp=10, cp=2, dp=-8, **hand('R', .46, -.10, -.04, ex=.3, ey=.8, ez=-.5, f=64), **w3('R', .97, .10, .10), **hand('L', .22, .12, -.38, ex=.8, ey=.8, f=56), cbx=24)
    z = add(h2, hz=-.006, hyaw=-4, cy=-3, Rwy=.22); ch = P(k, hz=-.12, hy=-.06, hyaw=-14, sy=0, cy=-4, dy=8, ny=6, hp=3, sp=3, cp=2, dp=4, **pl('L', .13, .22, 18, 24), **pl('R', .12, -.26, 0, 4), **hand('R', .30, -.22, -.36, ex=.6, ey=.7, ez=-.2, f=62), **w3('R', .25, -.72, -.62), **hand('L', .03, -.05, -.40, ex=.9, ey=.8, f=55))
    return track([(0, CI), (.30, k), (.55, g), (.62, g), (.68, h1), (.75, h2), (.84, z), (1.12, add(z, hz=-.004, hyaw=-1)), (1.34, ch), (1.44, add(ch, Rwx=.35, Rwz=-.1, Rx=.05)), (1.8, CI)], 1.8, False)
@anim('twitch_idle', 4.0, True)   # wired, scratching, checking over the shoulder
def _():
    b = P(hz=-.05, hp=4, sp=10, cp=12, np=6, dp=-14, Bsh=7, **pl('L', .10, .0, 0, 2), **pl('R', .125, .05, 0, 26)); arm = hand('L', .04, -.20, -.36, f=40, ex=.8, ey=.7); arr = hand('R', .06, -.14, -.42, f=34, ex=.8, ey=.7); K = lambda **k: P(b, **{**arm, **arr, **k})
    sc = lambda i: hand('R', -.20 + .012 * (-1) ** i, -.255, -.185 + .035 * (-1) ** i, ex=.9, ey=.1, ez=-.4, f=48, t=60, b=30)
    ks = [(0, K()), (.12, K(dy=16, dr=6)), (.2, K(dy=14, dr=4)), (.55, K(dy=-10, hx=.012)), (.62, K(dy=-14, dr=-9, Rsh=16)), (.72, K(dy=-10, Rsh=7))]
    ks += [(.95 + .09 * i, K(cy=6, dp=2, dy=12, **sc(i), Ly=-.27, Lx=-.02, Lz=-.30)) for i in range(9)]
    ks += [(2.0, K(hx=-.014, dy=0)), (2.25, K(hx=-.016, cy=-22, sy=-10, ny=-22, dy=-46, dp=-8, hz=-.012 - .05)), (2.62, K(hx=-.016, cy=-23, sy=-10, ny=-22, dy=-48, dp=-6, dr=4)), (2.72, K(hx=.01, cy=14, sy=6, ny=20, dy=40, hz=-.07)), (3.0, K(hx=.012, cy=14, sy=6, ny=18, dy=38, dr=-6)), (3.2, K(dy=0, dp=-20)), (3.32, K(dp=-8, dr=8)), (3.42, K(dp=-16, dr=-6)), (3.5, K(dp=-12, dr=5)), (4.0, K())]
    fr = track(ks, 4.0, True)
    for i, c in enumerate(fr): c['Raz'] += .0; h = 15 * abs(sin(pi * i / 5)) * (1 if i < 60 or i > 96 else 0); c.update(pl('L', .10, .0, h, 2)); c['ty'] = 14 * sin(i * 2 * pi / 40); c['Lf'] += 14 * sin(i * 2 * pi / 6); c['hz'] += .004 * sin(i * 2 * pi / 5)
    return fr
@anim('wave', 1.8)
def _():
    b = P(hz=-.018, **pl('L', .118, .012, 0, 14), **pl('R', .112, .045, 0, 18), **hand('B', .10, -.05, -.48, f=16)); up = lambda k: P(b, hx=-.012, hr=-2, cr=-3, cp=-3, dr=5, dp=-3, **hand('R', .17 + .10 * k, -.17, .32 - .015 * abs(k), ex=.9, ey=.3, ez=-.5, t=52, b=-6, d=-22 * k, f=-6, sh=12)); return track([(0, b), (.16, P(b, **hand('R', .13, -.12, -.44, f=24), dp=2)), (.42, up(1)), (.60, up(-.6)), (.78, up(1)), (.96, up(-.6)), (1.14, up(1)), (1.28, up(.2)), (1.8, b)], 1.8, False)
@anim('cheer', 2.0)
def _():
    b = P(hz=-.018, **FE, **hand('B', .10, -.05, -.48, f=16)); c = P(hz=-.16, hp=10, sp=10, cp=10, dp=-10, **FE, **hand('B', .06, -.12, -.30, ex=.9, ey=.8, f=62)); 
    def j(z, k): return P(hz=.05 + z, hp=-3, sp=-5, cp=-9, dp=-16, dr=6 * k, cr=4 * k, **hand('L', .14, -.08, .44 + .03 * k, ex=.9, ey=.2, f=64, sh=16), **hand('R', .14, -.08, .44 - .03 * k, ex=.9, ey=.2, f=64, sh=16), Lax=.13, Lay=.06 + .06 * (k > 0), Laz=.085 + z + .06 * (k > 0), Lfp=-35, Lto=10, Rax=.13, Ray=.06 + .06 * (k < 0), Raz=.085 + z + .06 * (k < 0), Rfp=-35, Rto=10)
    l = P(c, hz=-.12, cp=0, dp=-12, **hand('B', .16, -.14, .24, ex=.9, ey=.3, f=64, sh=8)); return track([(0, b), (.22, c), (.40, j(.20, 1)), (.58, l), (.66, add(l, hz=-.02)), (.84, j(.24, -1)), (1.02, l), (1.10, add(l, hz=-.02)), (1.32, P(b, hz=-.01, cp=-8, dp=-10, **hand('B', .16, -.10, .42, ex=.9, ey=.3, f=62, sh=14))), (1.55, P(b, cp=-6, dp=-8, **hand('B', .16, -.10, .42, ex=.9, ey=.3, f=62, sh=14))), (2.0, b)], 2.0, False)
# ---- dances: our own choreography. All loop on a 120 bpm grid (beat = 15 frames).
BT = .5
def beat(t, dur): return t * dur / BT
def bump(x): return np.abs(sin(pi * x))                       # 0 on the beat, 1 between
@anim('dance_1', 4.0, True)   # "The Olive Press": grind an imaginary mill with the whole body, then stamp the olives
def _():
    def f(t):
        b = beat(t, 4.); a = pi * b / 1.0 * .5; st = sstep(4, 4.4, b) - sstep(7.6, 8, b); q = P(hz=-.12 - .04 * cos(pi * b * 2) * .8 - .02, hx=.06 * sin(a) * (1 - st), hyaw=20 * sin(a) * (1 - st), sr=-10 * sin(a) * (1 - st), sp=10 + 6 * cos(a), cp=8, cy=14 * sin(a), dy=-22 * sin(a), dp=-10 + 8 * bump(b), dr=8 * sin(a), Bf=60)
        for s, k in (('L', 0), ('R', 1)):
            g = 1 if s == 'L' else -1; ang = 2 * a; x = .02 * g + .15 * cos(ang); z = -.30 + .10 * sin(ang); up = st * bump((b + k) / 1.) * ((int(b) + k) % 2 == 0)
            q.update(hand(s, (x * g - .10) * (1 - st) + st * .30, -.36 * (1 - st) - .10 * st, z * (1 - st) + st * (-.02 + .20 * bump(b)), ex=.9, ey=.4, ez=-.3, f=60)); q.update(pl(s, .19, .0 + (.03 if k else -.03), 0, 24, .20 * up)); 
            if up > .02: q[s + 'kn'] = 22; q[s + 'fp'] = -18 * up; q[s + 'to'] = 0
        q['hx'] += st * .05 * (1 if int(b) % 2 else -1) * bump(b); q['hr'] = st * 7 * (1 if int(b) % 2 else -1) * bump(b); return tail(q, a * 2, 22, 14)
    return loopf(4, f)
@anim('dance_2', 4.0, True)   # "Heron on Hot Marble": one-legged hops with beak-neck and wing elbows
def _():
    def f(t):
        b = beat(t, 4.); side = 1 if (b % 4) < 2 else -1; u = b % 2; hop = bump(b) * .07; peck = sstep(.0, .12, b % 1) - sstep(.2, .6, b % 1); sw = np.tanh(3.2 * sin(pi * b / 2 + .0)); fl = sin(2 * pi * b)
        q = P(hz=-.055 + hop * .7 - .03 * (1 - bump(b)), hx=.075 * sw, hr=-5 * sw, sr=6 * sw, sp=10, cp=-4 + 8 * peck, np=16 * peck, dp=-10 - 6 * peck, cy=12 * sw, dy=-10 * sw + 14 * sin(pi * b), ny=0, Bsh=10)
        for s, g in (('L', 1), ('R', -1)):
            on = .5 + .5 * sw * g; k = 1 - on; q.update(pl(s, .095 + .02 * k, .0, 26 * bump(b) * on, 10 + 30 * k, hop * on)); q[s + 'ax'] = q[s + 'ax'] * on + k * .06; q[s + 'ay'] = q[s + 'ay'] * on + k * -.10; q[s + 'az'] = q[s + 'az'] * on + k * (.52 + hop); q[s + 'kn'] = 48 * k; q[s + 'fp'] = q[s + 'fp'] * on - 30 * k; q[s + 'to'] *= on
            q.update(hand(s, .03, .05 + .02 * fl, -.16 - .06 * fl, ex=1.0, ey=.25, ez=.30 + .45 * fl, f=10, b=55, sh=8 + 8 * fl))
        return tail(q, pi * b, 24, 16)
    return loopf(4, f)
@anim('dance_3', 4.0, True)   # "Tax Collector": side shuffle stamping scrolls in the palm, then a smug double shoulder brush
def _():
    def f(t):
        b = beat(t, 4.); sg = 1 if (b % 8) < 4 else -1; c = (b % 4); go = (sstep(0, .8, c) - sstep(2.4, 3.2, c)); d = sg; stp = b % 1; q = P(hz=-.07 - .035 * (1 - bump(b)), hx=.13 * sg * go * (1 if 1 else 0) - .0, hr=6 * sin(pi * b), sr=-7 * sin(pi * b), cy=16 * sg * go, dy=-18 * sg * go, dr=8 * sin(pi * b), dp=-4 + 9 * (1 - bump(b)), sp=4, cp=-2)
        for s, g in (('L', 1), ('R', -1)):
            ph = (b + (0 if g == 1 else 1)) % 2; lift = sin(pi * ph) if ph < 1 else 0; q.update(pl(s, .16, .02, 0, 18, .10 * lift)); q[s + 'ax'] += g * .13 * sg * go * (1 if 1 else 0); q[s + 'fp'] = -14 * lift; q[s + 'to'] = 0
        st = (c < 2.6); hit_ = 1 - bump(b); br = sin(2 * pi * b)
        if c < 2.6: pass
        m = sstep(2.4, 2.8, c) - sstep(3.75, 4, c); A1 = {**hand('L', -.12, -.34, -.24), 'Lt': -75, 'Lf': 0, 'Lb': -5}; A2 = {**hand('L', .05, -.10, -.44), 'Lt': 0, 'Lf': 30, 'Lb': 5}; B1 = {**hand('R', -.10, -.33, -.20 + .20 * bump(b)), 'Rt': 20, 'Rf': 64, 'Rb': 20}; B2 = {**hand('R', -.33 + .04 * br, -.16, .02 + .03 * br), 'Rt': 45, 'Rf': 6, 'Rb': 28}
        for x, y in ((A1, A2), (B1, B2)):
            for k in x: q[k] = x[k] * (1 - m) + y[k] * m
        q.update(Lex=.9, Ley=.4, Lez=-.3, Rex=.95, Rey=.1, Rez=-.15); q['Lsh'] = 10 * m * bump(b * 2); q['dy'] += 22 * m; q['dp'] -= 8 * m; return tail(q, pi * b, 20, 10)
    return loopf(4, f)
@anim('dance_4', 4.0, True)   # "Broken Fountain": body wave travelling up, arms spray over the head, slow spin of the shoulders
def _():
    def f(t):
        b = beat(t, 4.); a = pi * b; w = lambda k: sin(a - k); q = P(hz=-.13 + .055 * w(0), hy=-.05 * w(.2), hp=14 * w(.3), sp=4 - 20 * w(1.0), cp=2 - 18 * w(1.7), np=-10 * w(2.3), dp=-4 - 14 * w(2.8), hyaw=14 * sin(a / 2), cy=18 * sin(a / 2 - .4), dy=10 * sin(a / 2 - .8), hx=.04 * sin(a / 2), **pl('L', .17, -.02, 18 * max(0, w(0)), 20), **pl('R', .17, .05, 18 * max(0, w(0)), 24))
        for s, g, o in (('L', 1, 0), ('R', -1, pi)):
            p = a / 1.0 + o * .0; u = .5 - .5 * cos(p - 1.6); sp = sin(p - 1.6); q.update(hand(s, .08 + .30 * max(0, sp) ** 1 * 1. + .02, -.24 - .06 * u + .10 * max(sp, 0), -.36 + .78 * u, ex=.95, ey=.45, ez=-.25, f=8 - 14 * sp, b=-24 * sp, t=30 + 30 * u, sh=12 * u))
        q.update(cbx=6 + 8 * w(0), cfx=6 * w(1)); return tail(q, a, 26, 18)
    return loopf(4, f)
@anim('dance_5', 4.0, True)   # "Goat on the Roof": crouched knee-knock kicks with horn hands and head butts
def _():
    def f(t):
        b = beat(t, 4.); i = int(b) % 8; u = b % 1; g0 = 1 if i % 2 == 0 else -1; k = bump(b); kn = i >= 6; q = P(hz=-.24 + .07 * k, hx=-.04 * g0 * k, hp=8, sp=12, cp=6 + (12 * (1 - k) if kn else 0), np=(14 * (1 - k) if kn else 0), dp=-20 + (30 * (1 - k) if kn else 6 * (1 - k)), dr=9 * g0 * k, cy=-14 * g0 * k, dy=10 * g0 * k, hyaw=8 * g0 * k)
        for s, g in (('L', 1), ('R', -1)):
            kick = k * (g == g0) * (not kn); q.update(pl(s, .15, .0, 14 * (1 - k) if g != g0 or kn else 0, 20)); q[s + 'ay'] -= .46 * kick ** 1.3; q[s + 'az'] += .34 * kick; q[s + 'fp'] = 22 * kick if kick > .02 else q[s + 'fp']; q[s + 'to'] *= (1 - kick); q[s + 'kn'] = -16 * (1 - k) if kn else 0
            q.update(hand(s, .04 + .02 * k, -.13 - .02 * k, .235 + .025 * k, ex=1., ey=.1, ez=-.15, f=52, t=95, b=8, sh=8))
        return tail(q, pi * b, 30, 20)
    return loopf(4, f)
@anim('dance_6', 4.0, True)   # "Lighthouse Keeper": wide lunge sweeps with a level pointing arm, then a stuttering full-body ratchet back
def _():
    def f(t):
        b = beat(t, 4.); c = b % 8; s1 = sstep(0, 3.2, c) if c < 4 else 1 - np.clip((np.floor((c - 4) * 2) + sstep(0, .35, ((c - 4) * 2) % 1)) / 8, 0, 1); x = 2 * s1 - 1; bo = bump(b); q = P(hz=-.17 - .05 * abs(x) + .025 * bo, hx=.16 * x, hyaw=16 * x, hr=-3 * x, sr=5 * x, sp=5, cp=0, sy=12 * x, cy=26 * x, ny=6 * x, dy=14 * x, dp=-6 + 4 * (1 - bo), **pl('L', .30, .0, 0, 26), **pl('R', .30, .0, 0, 26))
        q['Lkn'] = q['Rkn'] = 8; q.update(hand('L', .10, -.51, .05 + .012 * bo, ex=.8, ey=.4, ez=-.6, f=-6, t=8, sf=12)); q.update(hand('R', -.02, -.14, .21, ex=1., ey=.15, ez=.0, f=4, t=88, b=16, sh=12)); q['Rz'] += .012 * bo; return tail(q, pi * b, 24, 12)
    return loopf(4, f)

# ---- anime additions
def spin(c, deg):
    """turn the whole figure by deg around the vertical axis, feet included"""
    c = dict(c); r = np.radians(deg); co, si = cos(r), sin(r)
    for s_, g in (('L', 1), ('R', -1)): x, y = c[s_ + 'ax'] * g, c[s_ + 'ay']; c[s_ + 'ax'] = (x * co - y * si) * g; c[s_ + 'ay'] = x * si + y * co; c[s_ + 'fy'] += g * deg
    hx, hy = c['hx'], c['hy']; c['hx'] = hx * co - hy * si; c['hy'] = hx * si + hy * co; c['hyaw'] += deg; return c
def spun(fr, fn): n = len(fr) - 1; return [spin(c, fn(i / n)) for i, c in enumerate(fr)]
AIR = dict(Lax=.10, Lay=-.20, Laz=.42, Lfp=-30, Lto=6, Rax=.11, Ray=.22, Raz=.22, Rfp=-62, Rto=8)
@anim('dash', .45)            # burst forward: one long low streak, settles into the run lean
def _():
    a = P(hz=-.10, hp=18, sp=14, cp=10, dp=-30, np=-8, **pl('L', .10, -.30, 0, 2), **pl('R', .10, .30, 40, 6), **hand('L', .12, .10, -.40, f=40), **hand('R', .16, .14, -.38, f=62), **w3('R', .25, .9, -.2))
    d = P(hz=-.20, hy=-.10, hp=40, sp=16, cp=6, dp=-46, np=-14, cbx=52, cfx=-6, t1=50, t2=16, Lax=.08, Lay=-.42, Laz=.20, Lfp=-10, Lto=0, Rax=.09, Ray=.78, Raz=.34, Rfp=-80, Rto=10, **hand('L', .20, .30, -.26, ex=.6, ey=.5, ez=.6, f=18, sh=6, b=-14), **hand('R', .22, .32, -.26, ex=.6, ey=.5, ez=.6, f=62, sh=6), **w3('R', .22, .96, .05))
    return track([(0, a), (.08, d), (.30, add(d, hz=.01, Raz=.02)), (.45, P(a, hz=-.12))], .45, False)
@anim('air_spin', .6)         # double jump: a tight tucked pirouette that opens at the top
def _():
    a = P(hz=.02, hp=6, sp=4, dp=-6, **AIR, **hand('B', .20, -.16, -.10, f=20)); t = P(hz=.10, hp=10, sp=14, cp=10, dp=-4, Lax=.07, Lay=-.12, Laz=.50, Lfp=-40, Rax=.07, Ray=.04, Raz=.46, Rfp=-50, **hand('L', -.16, -.24, -.16, ex=.9, ey=.2, f=55), **hand('R', -.14, -.20, -.20, ex=.9, ey=.2, f=62), t1=30, cbx=14)
    o = P(hz=.12, hp=-4, sp=-6, cp=-8, dp=-8, Lax=.13, Lay=-.10, Laz=.24, Lfp=-40, Rax=.12, Ray=.26, Raz=.34, Rfp=-60, **hand('L', .40, -.06, .12, ex=.5, ey=.6, ez=-.5, f=-4, sh=8), **hand('R', .40, -.02, .02, ex=.5, ey=.7, ez=-.4, f=60, sh=6), cbx=30, cfx=20, t1=26); v = P(hz=.06, hp=5, sp=4, cp=2, dp=2, **AIR, **hand('L', .30, -.12, -.10, f=16), **hand('R', .30, -.05, -.16, f=16))
    return spun(track([(0, a), (.10, t), (.32, t), (.46, o), (.6, v)], .6, False), lambda u: 720 * sstep(0, .80, u))
@anim('glide', 1.6, True)     # arms spread wide, coat full of wind
def _():
    v = P(hz=.06, hp=34, sp=10, cp=2, dp=-34, np=-10, Lax=.09, Lay=.44, Laz=.42, Lfp=-70, Lto=6, Rax=.10, Ray=.56, Raz=.34, Rfp=-76, Rto=6, **hand('B', .46, .04, .10, ex=.3, ey=.8, ez=-.5, t=20, b=-10, f=-6, sh=9), cbx=46, cfx=-10, t1=44, t2=10, t3=-6)
    return loopf(1.6, lambda t: add(v, hr=5 * sin(2 * pi * t), hz=.02 * sin(4 * pi * t), Lz=.05 * sin(2 * pi * t + .4), Rz=-.05 * sin(2 * pi * t + .4), Lay=.04 * sin(2 * pi * t), Ray=-.04 * sin(2 * pi * t), cbx=7 * sin(4 * pi * t + 1), cr=-3 * sin(2 * pi * t), dy=6 * sin(2 * pi * t - .6), ty=10 * sin(2 * pi * t)))
@anim('ride', .8, True)       # seated on a mount, both hands forward on the reins; hips sit where the Seat marker is
def _():
    c = P(hz=-.42, hy=.02, hp=8, sp=4, cp=2, dp=-8, Lax=.27, Lay=-.16, Laz=.16, Lfp=8, Lfy=18, Lkn=36, Rax=.27, Ray=-.16, Raz=.16, Rfp=8, Rfy=18, Rkn=36, **hand('B', -.05, -.34, -.30, ex=.85, ey=.55, ez=-.2, f=62, t=6), cfx=6, cbx=22, t1=24)
    def f(t): a = 2 * pi * t; b = sin(a); return tail(add(c, hz=.022 * b, hp=2.5 * cos(a), sp=-1.5 * b, cp=-2 * sin(a - .5), dp=1.8 * sin(a - .9), Lz=.014 * sin(a - .7), Rz=.014 * sin(a - .7), Laz=.008 * b, Raz=.008 * b, cbx=5 * sin(a - .8)), a, 6, 8)
    return loopf(.8, f)
@anim('swim', 1.4, True)      # relaxed breaststroke, body almost flat
def _():
    def f(t):
        a = 2 * pi * t; p = .5 - .5 * cos(a); r = sin(a); k = .5 - .5 * cos(a - 1.6); q = P(hz=-.12 + .03 * sin(a - .5), hp=66 + 5 * r, sp=2 - 4 * p, cp=-4, np=-14, dp=-46 + 8 * p, cbx=20, cfx=-8, t1=20)
        q.update(hand('B', .02 + .40 * p, -.30 + .36 * p * p, .42 - .52 * p, ex=.8, ey=.4, ez=-.5, f=-4, b=-6 - 16 * p, t=30))
        for s_ in 'LR': q.update({s_ + 'ax': .09 + .13 * k, s_ + 'ay': .74 - .26 * k, s_ + 'az': .56 - .02 * k, s_ + 'fp': -70 + 46 * k, s_ + 'fy': 10 + 26 * k, s_ + 'kn': 26 * k, s_ + 'to': 0})
        return tail(q, a, 14, 12)
    return loopf(1.4, f)
@anim('ultimate', 2.2)        # gather, freeze in the hero pose for the cut-in, then release everything forward
def _():
    g = P(hz=-.26, hp=14, sp=16, cp=14, dp=6, hyaw=-30, cy=-14, dy=30, **pl('L', .19, -.14, 0, 8), **pl('R', .20, .22, 10, 40), **hand('L', -.12, -.28, -.20, ex=.9, ey=.2, ez=-.5, f=60, t=30), **hand('R', .16, .14, -.32, ex=.8, ey=.7, f=64), **w3('R', .35, .70, -.55), t1=-16)
    h = P(hz=-.17, hy=.02, hp=-4, sp=-6, cp=-10, hyaw=-34, sy=-6, cy=-12, dy=48, dp=2, np=0, **pl('L', .22, -.24, 0, 0), **pl('R', .24, .26, 0, 52), **hand('L', .06, -.47, .20, ex=.8, ey=.4, ez=-.6, f=-8, t=60, b=-46, sh=8), **hand('R', .20, .06, .43, ex=.95, ey=.3, ez=-.1, f=64, sh=16), **w3('R', .30, .10, .95), cbx=30, cfx=16, t1=26, t2=20)
    c = add(h, hz=-.05, hyaw=-6, cp=-4, hy=.03, Rz=.02); r = P(hz=-.30, hy=-.26, hp=22, sp=14, cp=12, hyaw=14, cy=16, dy=-14, dp=-28, np=-8, **pl('L', .15, -.56, 0, 0), **pl('R', .18, .30, 46, 26), **hand('R', -.10, -.49, -.06, ex=.7, ey=.5, ez=-.4, f=64, sf=14), **w3('R', -.05, -.99, .08), **hand('L', .34, .24, .10, ex=.6, ey=.8, ez=-.2, f=10, sh=6), cbx=40, t1=20)
    ks = [(0, CI), (.30, g), (.46, add(g, hz=-.02)), (.66, h)] + [(.76 + .08 * i, add(h, cr=.8 * (-1) ** i, hz=-.003 * i, cbx=5 * (-1) ** i)) for i in range(8)] + [(1.42, c), (1.52, r), (1.62, add(r, hz=-.015, hy=-.015)), (1.86, add(r, hz=.02)), (2.2, CI)]; return track(ks, 2.2, False)
@anim('victory', 2.6)         # small hop, twirl, one hand on the hip, two fingers to the sky
def _():
    b = P(hz=-.018, **FE, **hand('B', .10, -.05, -.48, f=16)); c = P(hz=-.16, hp=10, sp=10, cp=6, dp=-8, **FE, **hand('B', .05, -.14, -.30, ex=.9, ey=.7, f=60)); u = P(hz=.24, hp=-3, cp=-8, dp=-10, Lax=.09, Lay=.10, Laz=.38, Lfp=-44, Rax=.10, Ray=-.02, Raz=.32, Rfp=-36, **hand('L', .30, -.12, .10, f=10, sh=8), **hand('R', .12, -.10, .44, f=62, sh=16), cbx=20, cfx=14, t1=20)
    p = P(hz=-.05, hx=.055, hr=7, sr=-8, cr=-5, hyaw=-10, cy=-6, cp=-5, dr=9, dy=14, dp=-6, **pl('L', .12, -.02, 0, 10), **pl('R', .22, .0, 0, 34), **hand('L', .13, .04, -.33, ex=1., ey=.25, ez=.1, f=50, t=-20, b=20, sh=3), **hand('R', .14, -.12, .46, ex=.95, ey=.1, f=10, sh=16), **w3('R', .20, -.10, .97, 0), t1=8); fr = track([(0, b), (.24, c), (.46, u), (.72, add(p, hz=-.08)), (.90, p), (1.7, add(p, dr=-3, hz=.006)), (2.2, p), (2.6, p)], 2.6, False)
    return spun(fr, lambda t: 360 * sstep(.10, .28, t))
@anim('shield_bash', .7)      # left shoulder and forearm first, the whole weight behind it
def _():
    w = P(CI, hz=-.16, hy=.09, hyaw=-46, sy=-6, cy=-10, cp=6, dy=46, dp=-4, **pl('L', .13, -.10, 10, 0), **pl('R', .17, .26, 0, 46), **hand('L', -.04, -.24, -.10, ex=.95, ey=.1, ez=-.4, f=64, t=20, sh=8), **hand('R', .22, .10, -.34, f=64))
    h = P(CI, hz=-.19, hy=-.24, hyaw=-62, sy=-6, cy=-6, hp=8, sp=10, cp=8, dy=60, dp=-6, **pl('L', .13, -.52, 0, 0), **pl('R', .17, .26, 46, 40), **hand('L', .16, -.36, .02, ex=.95, ey=.0, ez=-.6, f=66, t=30, sh=12), **hand('R', .26, .24, -.30, f=64), cbx=22, t1=18); return track([(0, CI), (.18, w), (.26, h), (.38, add(h, hz=-.01, hy=-.015)), (.7, CI)], .7, False)
@anim('sparkle_cast', 1.0)    # twirl on the toes, wand draws a circle, ends with a pointed finish
def _():
    a = P(CL, hz=-.08, **hand('R', -.10, -.32, -.16, f=60), **w3('R', -.3, -.5, .8)); u = P(hz=.02, hp=-3, sp=-4, cp=-8, dp=-10, Lax=.05, Lay=-.03, Laz=.17, Lfp=-56, Lto=50, Rax=.07, Ray=.16, Raz=.42, Rfp=-50, Rkn=20, **hand('R', .12, -.10, .46, ex=.9, ey=.2, f=60, sh=16), **w3('R', .05, -.10, 1.), **hand('L', .40, -.02, .04, ex=.5, ey=.7, ez=-.4, f=-6, sh=6), cbx=26, cfx=18, t1=22)
    p = P(CL, hz=-.07, hx=.03, hy=-.05, hyaw=-24, hr=5, sr=-6, cy=-8, dy=30, dr=8, dp=-4, **pl('L', .11, -.24, 0, 2), **pl('R', .13, .16, 40, 30), **hand('R', .06, -.50, .10, ex=.8, ey=.4, ez=-.5, f=60, sf=12), **w3('R', .06, -.96, .28), **hand('L', .13, .05, -.33, ex=1., ey=.25, ez=.1, f=50, t=-20, b=20)); return spun(track([(0, a), (.20, u), (.44, u), (.60, p), (.80, p), (1.0, P(CL))], 1.0, False), lambda t: -360 * sstep(.10, .56, t))
