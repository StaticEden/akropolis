"""Grounded body language: overrides and additions to animdefs. Relaxed weight on one leg, quiet hands, no comic poses."""
from .animdefs import *
from . import animlib
def add(c, **k):
    """like animdefs.add, but Bx means both sides"""
    c = dict(c)
    for a, b in k.items():
        for q in (['L' + a[1:], 'R' + a[1:]] if a not in c and a[0] == 'B' else [a]): c[q] = c[q] + b
    return c
CROSS = {**hand('L', -.215, -.235, -.250, ex=.80, ey=.25, ez=-.55, t=38, b=6, f=26), **hand('R', -.200, -.275, -.275, ex=.80, ey=.25, ez=-.55, t=20, b=10, f=30)}
def breathe(base, dur, sway=1., look=9., ty=9):
    def f(t):
        a = 2 * pi * t; b = sin(a * max(1, round(dur / 4)) - .5); q = add(base, hx=.006 * sway * sin(a), hz=.0025 * b, sp=.5 * b, cp=-1.5 * b, hr=.5 * sway * sin(a), sr=-.5 * sway * sin(a), dy=look * (sstep(.22, .30, t) - sstep(.46, .54, t)) - look * .8 * (sstep(.66, .73, t) - sstep(.88, .96, t)), dp=-1.2 * b, dr=1.2 * sin(a + 1), Bsh=1.0 * b, Lz=.003 * b, Rz=.003 * b); return tail(q, a, ty, 5)
    return loopf(dur, f)
STAND = P(hz=-.020, hx=-.030, hr=4.2, hyaw=5, sp=1, sr=-3.4, cp=1, cr=-2.4, cy=-4, nr=.5, dy=-2, dr=2, dp=2, **pl('R', .085, .020, 0, 14), **pl('L', .150, -.075, 0, 26), Lkn=6, **hand('L', .020, -.045, -.492, ex=.8, ey=.75, f=20, b=6), **hand('R', .010, -.010, -.492, ex=.8, ey=.8, f=30, b=6))
@anim('idle', 8.0, True)
def _(): return breathe(STAND, 8.)
@anim('idle_2', 8.0, True)       # arms crossed
def _(): return breathe(P(STAND, cp=-1, sp=0, dp=3, **CROSS), 8., .8, 14)
@anim('idle_3', 8.0, True)       # one hand on the hip, weight on the other leg
def _(): return breathe(P(swap(STAND), **hand('L', .115, .045, -.300, ex=1., ey=.45, ez=.1, f=46, t=-18, b=18), **hand('R', .015, -.035, -.490, ex=.8, ey=.8, f=26, b=6)), 8., 1., 12)
@anim('sit', 8.0, True)          # on a bench, 0.46 m high, leaning on the knees a little
def _():
    c = P(hz=-.405, hy=.0, hp=-3, sp=9, cp=8, np=-3, dp=-6, Lax=.135, Lay=-.440, Laz=.085, Lfy=14, Lkn=8, Rax=.110, Ray=-.385, Raz=.085, Rfy=10, Rkn=5, **hand('L', -.030, -.300, -.395, ex=.9, ey=.5, ez=-.2, f=26, t=22, b=8), **hand('R', -.020, -.320, -.385, ex=.9, ey=.5, ez=-.2, f=22, t=22, b=8), cfx=62, cbx=8, t1=18, t2=34, t3=20); return breathe(c, 8., .5, 16)
@anim('sit_2', 8.0, True)        # on a bench, legs crossed, arm on the backrest
def _():
    c = P(hz=-.405, hy=.02, hp=-8, sp=2, cp=2, cy=8, dp=-2, dy=-4, Lax=.095, Lay=-.440, Laz=.085, Lfy=6, Rax=-.120, Ray=-.560, Raz=.330, Rfp=-26, Rfy=-8, **hand('L', .30, .120, -.190, ex=.7, ey=.7, ez=.2, f=30, b=20), **hand('R', .02, -.310, -.350, ex=.9, ey=.5, ez=-.2, f=24, t=22, b=8), cfx=62, cbx=8, t1=18, t2=34, t3=20); return breathe(c, 8., .4, 18)
@anim('sit_ground', 8.0, True)   # one knee up, arm resting on it
def _():
    c = P(hz=-.850, hy=.05, hp=-14, sp=9, cp=9, cy=-6, dp=2, dy=4, Lax=-.02, Lay=-.330, Laz=.070, Lfp=-58, Lfy=58, Lkn=14, Lto=6, Rax=.140, Ray=-.330, Raz=.085, Rfy=10, Rkn=6, **hand('R', -.02, -.400, -.110, ex=.9, ey=.3, ez=-.5, f=26, b=26), **hand('L', .16, .150, -.470, ex=.6, ey=.9, f=6, b=-30), cfx=30, t1=8, t2=30, t3=30); return breathe(c, 8., .5, 14)
@anim('lean', 8.0, True)         # back against a wall behind him
def _():
    c = P(hz=-.055, hy=-.030, hp=-9, sp=-2, cp=5, np=3, dp=9, **pl('R', .095, -.200, 0, 12), Lax=.115, Lay=.090, Laz=.270, Lfp=-58, Lto=18, Lfy=10, Lkn=10, **CROSS); return breathe(c, 8., .3, 15)
CI = P(hz=-.095, hy=.01, hp=5, hyaw=-26, sp=5, sy=6, cp=6, cy=7, np=-4, ny=6, dy=9, dp=-5, **pl('L', .120, -.215, 0, 4), **pl('R', .145, .240, 12, 42), **hand('R', .10, -.150, -.370, ex=.8, ey=.8, ez=.0, f=62), **w3('R', .02, -.80, .30), **hand('L', .08, -.240, -.300, ex=.85, ey=.5, ez=-.2, f=36, t=30, b=10))
animdefs_CI = CI
@anim('combat_idle', 2.4, True)
def _(): return loopf(2.4, lambda t: tail(add(CI, hz=-.006 * sin(2 * pi * t), hx=.007 * cos(2 * pi * t), cp=-1.2 * sin(2 * pi * t), sp=.8 * sin(2 * pi * t), Lz=.008 * sin(2 * pi * t - .5), Rz=.008 * sin(2 * pi * t - .7), Rwz=.03 * sin(2 * pi * t - .9)), 2 * pi * t, 10, 6))
def armswing(fwd, back, up, base=-.33, out=.045):
    def arms(s, a):
        o = {}
        for k, v in (('L', s), ('R', -s)): f = max(v, 0); b = max(-v, 0); o.update(hand(k, out - .07 * f + .04 * b, -.06 - fwd * f + back * b, base + up * f - .03 * b, ex=.55, ey=1., ez=.0 + .2 * b, b=6, f=46, sf=6 * v))
        return o
    return arms
@anim('run', .667, True)         # a real jog: upright, elbows in, long quiet stride
def _():
    ar = armswing(.17, .20, .10); lean = 9
    def fn(a, t, c):
        s = cos(a - .5); q = dict(hz=-.050 + .026 * -cos(2 * a - .9), hx=.010 * sin(a - .3), hy=-.01, hp=lean * .6, hyaw=-8 * s, hr=2.6 * sin(a - .4), sp=lean * .4, sy=6 * s, sr=-2 * sin(a - .4), cp=lean * .4 + 1.2 * cos(2 * a), cy=9 * s, ny=-3 * s, np=-3, dy=-4 * s, dp=-lean * .55 - 1.0 * cos(2 * a), cbx=14 + 4 * sin(2 * a), cfx=0, **ar(s, a), **c); q['Rf'] = 52; return tail(P(**q), a, 8, 7)
    return lag(gait(.667, .36, -.36, .50, .15, .060, 0, 0, fn, 50, 8, .9), ['dp', 'dy'], 1, True)
@anim('combat_run', .62, True)   # lower, weapon carried at the side
def _():
    ar = armswing(.12, .15, .07, -.35, .09); lean = 15
    def fn(a, t, c):
        s = cos(a - .5); q = dict(hz=-.085 + .024 * -cos(2 * a - .9), hx=.010 * sin(a - .3), hy=-.02, hp=lean * .55, hyaw=-9 * s - 6, hr=2.6 * sin(a - .4), sp=lean * .5, sy=6 * s, sr=-2 * sin(a - .4), cp=lean * .4 + 1.2 * cos(2 * a), cy=9 * s, ny=-3 * s, np=-6, dy=-4 * s + 6, dp=-lean * .6, cbx=18 + 4 * sin(2 * a), **ar(s, a), **c); q.update(hand('R', .16, .06 - .06 * s, -.42, ex=.7, ey=.8, f=62), **w3('R', .16, -.55, -.42 + .05 * s)); return tail(P(**q), a, 8, 7)
    return lag(gait(.62, .34, -.40, .54, .17, .066, 0, 0, fn, 52, 6, 1.), ['dp', 'dy'], 1, True)
def ease(ks, dur): return track(ks, dur, False)
@anim('victory', 3.0)            # breath out, weapon hand down, chin up, small nod
def _(): v = P(STAND, cp=-4, sp=-2, dp=-6, **hand('L', .115, .045, -.300, ex=1., ey=.45, ez=.1, f=46, t=-18, b=18)); return ease([(0, CI), (.5, add(CI, hz=.03, cp=3)), (1.1, v), (1.7, add(v, dp=-2)), (2.0, add(v, dp=11)), (2.3, v), (3.0, v)], 3.0)
@anim('bow', 2.2)
def _(): b = STAND; w = P(b, hp=26, sp=16, cp=8, dp=12, hy=.05, **hand('R', -.16, -.24, -.22, ex=.9, ey=.3, ez=-.5, f=14, t=20), **hand('L', .10, .14, -.44, f=16)); return ease([(0, b), (.6, w), (1.2, add(w, hp=2)), (1.8, b), (2.2, b)], 2.2)
@anim('nod', 1.4)
def _(): return ease([(0, STAND), (.25, add(STAND, dp=14, np=3)), (.5, add(STAND, dp=-3)), (.75, add(STAND, dp=9)), (1.1, STAND), (1.4, STAND)], 1.4)
@anim('think', 6.0, True)
def _(): return breathe(P(STAND, cp=3, dp=7, dy=8, **hand('R', -.150, -.330, .000, ex=.8, ey=.2, ez=-.7, f=58, t=30, b=16), **hand('L', -.200, -.235, -.270, ex=.8, ey=.25, ez=-.55, t=38, f=26)), 6., .5, 5)
@anim('clap', 2.4)
def _():
    b = P(STAND, **hand('B', -.120, -.330, -.180, ex=.8, ey=.5, ez=-.4, f=4, t=-14, b=-6)); o = P(b, Bx=-.055); return ease([(0, STAND), (.3, o)] + [(.38 + .11 * i, b if i % 2 == 0 else o) for i in range(14)] + [(2.1, o), (2.4, STAND)], 2.4)
@anim('laugh', 2.6)
def _():
    b = P(STAND, cp=-6, sp=-3, dp=-14, **hand('L', -.12, -.24, -.30, ex=.9, ey=.3, ez=-.4, f=22, t=30)); return ease([(0, STAND), (.35, b)] + [(.45 + .13 * i, add(b, cp=4 * (i % 2), Bsh=5 * (i % 2), dp=3 * (i % 2))) for i in range(11)] + [(2.15, b), (2.6, STAND)], 2.6)
@anim('point', 2.0)
def _(): p = P(STAND, cy=10, dy=-6, **hand('R', .05, -.50, .02, ex=.8, ey=.4, ez=-.5, f=8, b=0)); return ease([(0, STAND), (.35, p), (1.4, p), (2.0, STAND)], 2.0)
@anim('salute', 2.0)
def _(): p = P(hz=-.012, **FE, cp=-4, dp=-3, **hand('L', .03, -.03, -.495, f=14), **hand('R', -.200, -.250, -.130, ex=.9, ey=.2, ez=-.6, f=64, t=20)); return ease([(0, STAND), (.35, p), (1.5, p), (2.0, STAND)], 2.0)
