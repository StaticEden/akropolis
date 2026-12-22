"""PYTHONPATH=<dir with pycairo> python3 face_atlas.py : paints assets/textures/face/face_atlas.png and iris.png
Channels are masks, colour comes from toon_face.gdshader:  R ink line, G fill (eye white / mouth inside / blush), B second mask (lid crease / mouth 0 dark .5 tongue 1 teeth / hatch).
Grid 10 x 5. Columns = expression. Rows: eyes sharp, eyes round, brows, mouths, extras. Eye cells: +x = towards the ear, y up, cell = -1..1."""
import cairo, numpy as np, os
from scipy.interpolate import CubicSpline, PchipInterpolator
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', 'assets', 'textures', 'face'); os.makedirs(OUT, exist_ok=True)
C, SS = 320, 3; FACES = 'neutral blink happy angry surprised sad smug hurt dead focused'.split()
A = lambda *p: np.array(p, float)
def spl(P, n=60):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(P, axis=0), axis=1)))]; d /= d[-1]; return CubicSpline(d, P)(np.linspace(0, 1, n))
class Cell:
    def __init__(s, n=C * SS, asp=1.):
        s.n = n; s.ch = [cairo.ImageSurface(cairo.FORMAT_A8, n, n) for _ in range(3)]; s.cx = [cairo.Context(c) for c in s.ch]
        for c in s.cx: c.translate(n / 2, n / 2); c.scale(n / 2, -n / 2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def poly(s, ch, P, a=1., erase=False):
        c = s.cx[ch]; c.set_operator(cairo.OPERATOR_DEST_OUT if erase else cairo.OPERATOR_OVER); c.new_path(); [c.line_to(*p) for p in P]; c.close_path(); c.set_source_rgba(0, 0, 0, a); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    def brush(s, ch, P, w, a=1., n=80, sm=True):
        """stroke with varying width: P control points, w widths along it"""
        P = spl(P, n) if sm and len(P) > 2 else np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(P)), np.asarray(P, float)[:, i]) for i in (0, 1)], 1); w = np.asarray(w, float); w = PchipInterpolator(np.linspace(0, 1, len(w)), w)(np.linspace(0, 1, n)) if len(w) > 1 else np.full(n, w[0])
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); s.poly(ch, np.r_[P + N * w[:, None] / 2, (P - N * w[:, None] / 2)[::-1]], a)
    def soft(s, ch, x, y, rx, ry, a=1.):
        c = s.cx[ch]; c.save(); c.translate(x, y); c.scale(rx, ry); g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); [g.add_color_stop_rgba(t, 0, 0, 0, a * (1 - t * t) ** 1.5) for t in np.linspace(0, 1, 9)]; c.set_source(g); c.arc(0, 0, 1, 0, 7); c.fill(); c.restore()
    def arr(s):
        o = []
        for c in s.ch: c.flush(); a = np.frombuffer(c.get_data(), np.uint8).reshape(s.n, c.get_stride())[:, :s.n]; o.append(a)
        return np.asarray(Image.fromarray(np.stack(o, -1)).resize((s.n // SS, s.n // SS), Image.BOX))
# ------------------------------------------------------------------ eyes
TOP = {'round': [(-.56, -.10), (-.47, .20), (-.20, .445), (.12, .485), (.42, .32), (.60, .02)], 'sharp': [(-.62, -.17), (-.47, .11), (-.19, .335), (.14, .40), (.46, .29), (.68, .08)]}
BOT = {'round': [(.60, .02), (.52, -.30), (.24, -.52), (-.12, -.545), (-.43, -.41), (-.56, -.10)], 'sharp': [(.68, .08), (.53, -.21), (.20, -.43), (-.16, -.455), (-.47, -.35), (-.62, -.17)]}
def eye(st, top=lambda x, y: y, bot=lambda x, y: y, lash=1., crease=1., low=1.):
    c = Cell(); T = spl([(x, top(x, y)) for x, y in TOP[st]]); B = spl([(x, bot(x, y)) for x, y in BOT[st]]); B[0], B[-1] = T[-1], T[0]
    c.poly(1, np.r_[T, B]); n = len(T); t = np.linspace(0, 1, n); D = np.gradient(T, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.stack([-D[:, 1], D[:, 0]], 1)
    rd = st == 'round'; th = PchipInterpolator([0, .12, .4, .72, .9, 1], A(.022, .075, .125, .165, .15, .10) if rd else A(.03, .085, .125, .150, .145, .11))(t) * lash; th = th[:, None]
    up = T + N * th + A(0, .012); lo = T - N * .020; e = T[-1]; tail = e + (A(.165, -.045) if rd else A(.215, .125))          # the outer wing
    out = np.r_[lo[2:], [e + A(.02, -.055)], [e + (A(.10, -.07) if rd else A(.12, .0))], [tail], [e + (A(.075, .075) if rd else A(.08, .165))], up[::-1][3:]]; c.poly(0, out)
    for k, dx, dy, w in (((-9, .13, .085, .055), (-17, .075, .115, .05)) if rd else ((-11, .125, .135, .05),)): p = T[k] + N[k] * th[k] * .55; c.brush(0, [p, p + A(dx, dy) * .6 + A(.012, -.012), p + A(dx, dy) * 1.35], [w * 1.7, w, .004])
    # lower line: only the outer part and a short inner touch
    if low: c.brush(0, B[4:36] , [.02, .046 * low, .034 * low, .004]); c.brush(0, B[46:58], [.004, .014, .010, .004], .6)
    if low and rd: p = B[13]; c.brush(0, [p, p + A(.085, -.06)], [.03, .004], sm=False)
    if crease: K = T[10:-8] + N[10:-8] * (th[10:-8] + .085) + A(0, .02); c.brush(2, K, [.004, .022, .028, .006], .9 * crease)
    return c
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def eyes(st):
    inn = lambda x: 1 - sm(-.62, .35, x); ou = lambda x: sm(-.2, .65, x); r = st == 'round'; out = {}
    out['neutral'] = eye(st)
    out['angry'] = eye(st, lambda x, y: y - .30 * inn(x) * sm(-.7, -.35, x) - .035, lambda x, y: y + .07 * (y < -.1), 1.12, 1., 1.2)
    out['focused'] = eye(st, lambda x, y: y * (.84 if y > 0 else 1) - .15 * inn(x) * sm(-.7, -.35, x), lambda x, y: y + .07 * (y < -.1), 1.08)
    out['surprised'] = eye(st, lambda x, y: y * (1.20 if y > 0 else 1), lambda x, y: y * (1.08 if y < 0 else 1), .85)
    out['sad'] = eye(st, lambda x, y: y * .92 - .20 * ou(x) * (1 - sm(.6, .75, x) * .8) , lambda x, y: y + (.04 if y < -.3 else 0), .95)
    out['smug'] = eye(st, lambda x, y: y * (.50 if y > 0 else 1) - .02, lambda x, y: y + .10 * (y < -.2), 1.15, 1.)
    out['half'] = eye(st, lambda x, y: y * .1 - .06 if y > 0 else y - .02, lambda x, y: y * .85, 1.05, .7)
    c = Cell(); k = .0 if r else .03     # closed, relaxed: hangs down
    c.brush(0, [(-.55, -.10), (-.30, -.235), (.02, -.28), (.34, -.225), (.62, -.06 + k), (.76, .03 + 2 * k)], [.02, .07, .105, .12, .09, .006])
    for x, y, dx, dy in ((.50, -.15, .12, -.12), (.32, -.23, .08, -.13)) if r else ((.50, -.14, .14, -.08),): c.brush(0, [(x, y), (x + dx, y + dy)], [.065, .004], sm=False)
    c.brush(2, [(-.36, -.02), (0, .02), (.40, .02)], [.004, .024, .004], .8); out['blink'] = c
    c = Cell(); c.brush(0, [(-.58, -.23), (-.36, .02), (-.02, .165), (.32, .06), (.58, -.20), (.68, -.27)], [.02, .09, .135, .135, .08, .006]); c.brush(0, [(.44, -.02), (.60, .03), (.72, .10)], [.07, .045, .004]); c.brush(2, [(-.30, .30), (0, .37), (.30, .29)], [.004, .024, .004], .7); out['happy'] = c
    c = Cell(); c.brush(0, [(.52, .30), (.10, .12), (-.44, -.04)], [.02, .12, .11], sm=False); c.brush(0, [(-.44, -.04), (.08, -.16), (.50, -.33)], [.11, .11, .01], sm=False); c.brush(2, [(.0, .33), (.3, .42), (.52, .48)], [.004, .022, .004], .7); out['hurt'] = c
    c = Cell(); c.brush(0, [(-.36, .32), (.0, -.02), (.38, -.36)], [.03, .125, .03], sm=False); c.brush(0, [(.38, .32), (.0, -.02), (-.36, -.36)], [.03, .125, .03], sm=False); out['dead'] = c
    return out
# ------------------------------------------------------------------ brows (cell is drawn on a patch twice as wide as high, x: inner -> outer)
def brow(P, w=(.04, .21, .235, .19, .11, .01)):
    c = Cell(); c.brush(0, [(x, y) for x, y in P], w); return c
BROW = dict(neutral=[(-.72, -.08), (-.30, .16), (.20, .30), (.78, -.02)], blink=[(-.72, -.24), (-.30, .06), (.20, .24), (.78, -.06)], happy=[(-.70, .06), (-.30, .42), (.20, .58), (.78, .20)], angry=[(-.80, -.72), (-.36, -.34), (.20, .20), (.82, .32)], surprised=[(-.70, .28), (-.30, .62), (.20, .72), (.78, .36)],
  sad=[(-.70, .46), (-.30, .38), (.22, .10), (.76, -.36)], smug=[(-.74, -.36), (-.30, .02), (.22, .46), (.80, .26)], hurt=[(-.76, -.44), (-.34, -.28), (.20, -.08), (.76, -.22)], dead=[(-.70, .20), (-.30, .26), (.20, .12), (.76, -.20)], focused=[(-.80, -.52), (-.36, -.20), (.20, .16), (.80, .16)])
# ------------------------------------------------------------------ mouths, x: character's right -> left on screen, y up, cell half width = 26 mm
def mouth(k):
    c = Cell(); L = lambda P, w=(.01, .045, .055, .045, .01), a=1.: c.brush(0, P, w, a)
    def opened(up, lo, teeth=0., tongue=0., low=0.):
        U, D = spl(up), spl(lo); P = np.r_[U, D[::-1]]; c.poly(1, P); c.cx[2].save(); q = c.cx[2]; q.new_path(); [q.line_to(*p) for p in P]; q.close_path(); q.clip()
        if tongue: y0 = D[:, 1].min(); q.set_source_rgba(0, 0, 0, .5); q.save(); q.translate(0, y0); q.scale(1, .8); q.arc(0, 0, tongue, 0, 7); q.restore(); q.fill()
        if teeth: c.poly(2, np.r_[U + A(0, .02), (U - A(0, teeth))[::-1]])
        if low: c.poly(2, np.r_[D - A(0, .02), (D + A(0, low))[::-1]])
        q.restore(); L(up, (.02, .055, .06, .055, .02)); L(lo, (.02, .04, .045, .04, .02))
    if k == 'neutral': L([(-.38, .045), (-.19, -.02), (0, -.04), (.19, -.02), (.38, .045)]); c.brush(2, [(-.10, -.26), (0, -.28), (.10, -.26)], [.004, .03, .004], .0)
    if k == 'blink': L([(-.30, .02), (-.15, -.02), (0, -.03), (.15, -.02), (.30, .02)])
    if k == 'happy': opened([(-.52, .14), (-.26, .07), (0, .045), (.26, .07), (.52, .14)], [(-.52, .14), (-.36, -.28), (0, -.47), (.36, -.28), (.52, .14)], .11, .27); L([(-.60, .19), (-.53, .13), (-.47, .11)], (.01, .05, .01)); L([(.60, .19), (.53, .13), (.47, .11)], (.01, .05, .01))
    if k == 'angry': opened([(-.42, -.10), (-.22, .10), (0, .14), (.22, .10), (.42, -.10)], [(-.42, -.10), (-.26, -.25), (0, -.22), (.26, -.25), (.42, -.10)], .13, 0, .11); [c.brush(0, [(x, .10 - abs(x) * .25), (x, -.22)], [.018, .018], .8, sm=False) for x in (-.18, 0, .18)]
    if k == 'surprised': opened([(-.19, -.04), (-.13, .16), (0, .22), (.13, .16), (.19, -.04)], [(-.19, -.04), (-.14, -.27), (0, -.34), (.14, -.27), (.19, -.04)], 0, .13)
    if k == 'sad': L([(-.30, -.13), (-.17, -.02), (0, .025), (.17, -.02), (.30, -.13)]); c.brush(0, [(-.10, -.22), (0, -.20), (.10, -.22)], [.004, .025, .004], .6)
    if k == 'smug': L([(-.30, -.03), (-.10, -.075), (.14, -.04), (.32, .06), (.44, .17)], (.01, .045, .06, .06, .01)); L([(.40, .22), (.47, .14), (.49, .06)], (.004, .035, .004))
    if k == 'hurt': opened([(-.52, .04), (-.28, .19), (0, .12), (.28, .19), (.52, .04)], [(-.52, .04), (-.34, -.33), (0, -.26), (.34, -.33), (.52, .04)], .16, 0, .14); [c.brush(0, [(x, .15), (x, -.29)], [.022, .022], .8, sm=False) for x in (-.24, 0, .24)]
    if k == 'dead': L([(-.50, -.02), (-.33, .09), (-.16, -.08), (.02, .08), (.20, -.08), (.36, .08), (.50, -.03)], (.03, .075, .075, .075, .03)); c.poly(1, spl([(.06, -.02), (.06, -.34), (.18, -.50), (.30, -.34), (.30, -.02)])); q = c.cx[2]; q.set_source_rgba(0, 0, 0, .5); q.rectangle(0, -.55, .42, .55); q.fill(); c.brush(0, [(.06, -.05), (.06, -.34), (.18, -.50), (.30, -.34), (.30, -.05)], [.04, .05, .04]); c.brush(0, [(.18, -.08), (.18, -.30)], [.03, .01], .7, sm=False)
    if k == 'focused': L([(-.27, -.03), (-.13, .0), (0, .005), (.13, .0), (.27, -.03)], (.01, .05, .06, .05, .01))
    if k == 'talk_a': opened([(-.30, .06), (-.15, .09), (0, .09), (.15, .09), (.30, .06)], [(-.30, .06), (-.20, -.24), (0, -.33), (.20, -.24), (.30, .06)], .08, .19)
    if k == 'talk_b': opened([(-.24, .03), (-.12, .07), (0, .08), (.12, .07), (.24, .03)], [(-.24, .03), (-.15, -.10), (0, -.13), (.15, -.10), (.24, .03)], 0, .12)
    return c
def nose():
    """hint of a nose: short shade under the tip"""
    c = Cell(); c.brush(0, [(-.17, .02), (-.02, -.05), (.15, -.01)], [.01, .075, .01], .9); return c
def blush():
    c = Cell(); c.soft(1, 0, 0, .98, .92, 1.); [c.brush(2, [(x - .10, -.30), (x + .10, .30)], [.03, .085, .03], sm=False) for x in (-.40, -.05, .30)]; return c
def sweat():
    c = Cell(); P = spl([(0, .75), (.18, .28), (.34, -.12), (.26, -.50), (0, -.64), (-.26, -.50), (-.34, -.12), (-.18, .28), (0, .75)], 90); c.poly(1, P); c.brush(0, P, [.07], n=120); c.brush(2, [(-.16, -.12), (-.14, -.34), (-.02, -.46)], [.03, .09, .02]); return c
def vein():
    c = Cell()
    for i in range(4): a = i * np.pi / 2; r = lambda x, y: (x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)); c.brush(0, [r(.14, .74), r(.17, .30), r(.30, .17), r(.74, .14)], [.05, .20, .20, .05])
    return c
def iris(st):
    """R brightness, G pupil + ring (dark), B highlights (never mirrored)"""
    n = 512; y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j]; rx, ry = (.86, .96) if st == 'round' else (.86, .93); r = np.hypot(x / rx, y / ry); an = np.arctan2(y / ry, x / rx); aa = lambda d, w=.012: np.clip(.5 - d / w, 0, 1)
    v = .30 + .62 * np.clip(.42 - .85 * y, 0, 1)                                                    # dark under the lid, glowing at the bottom
    cres = np.exp(-(((np.hypot(x / .60, (y + .16) / .66)) - .95) / .16) ** 2) * sm(.10, -.35, y); v = v + .38 * cres
    sp = (np.cos(an * 22 + .6) * .5 + .5) ** 3 * sm(.42, .55, r) * (1 - sm(.80, .90, r)) * sm(.35, -.35, y); v = v + .22 * sp
    ring = aa(np.maximum(.86 - r, r - 1.02), .05); up = sm(.30, .75, y) * .40                    # the pupil is drawn by the shader (round, slit)
    g = np.clip(np.maximum(ring * .92, up * (r < 1)), 0, 1)
    hl = aa(np.hypot((x + .30) / .245, (y - .42) / .285) - 1, .05); hl = np.maximum(hl, aa(np.hypot((x - .32) / .125, (y + .40) / .145) - 1, .09)); hl = np.maximum(hl, aa(np.hypot((x + .02) / .07, (y + .62) / .06) - 1, .15) * .8)
    return np.stack([np.clip(v, 0, 1), g, hl], -1)
if __name__ == '__main__':
    at = np.zeros((C * 5, C * 10, 3), np.uint8); put = lambda r, c, a: at.__setitem__((slice(r * C, r * C + C), slice(c * C, c * C + C)), a)
    for r, st in enumerate(('sharp', 'round')):
        E = eyes(st); [put(r, i, E[k].arr()) for i, k in enumerate(FACES)]; put(4, r, E['half'].arr())
    for i, k in enumerate(FACES): put(2, i, brow(BROW[k]).arr()); put(3, i, mouth(k).arr())
    for i, k in ((2, mouth('talk_a')), (3, mouth('talk_b')), (4, nose()), (5, blush()), (6, sweat()), (7, vein())): put(4, i, k.arr())
    Image.fromarray(at).save(os.path.join(OUT, 'face_atlas.png'), optimize=True)
    Image.fromarray((np.concatenate([iris('sharp'), iris('round')], 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'iris.png'), optimize=True); print('atlas', at.shape)
