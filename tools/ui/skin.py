"""Interface skin: slate glass, bronze hairlines, meander corners. Usage: python skin.py <assets/ui dir> [name ...]
Nine-patch pieces are drawn at 2 pixels per interface unit; scripts/ui/skin_box.gd knows the margins."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lit import *

S = 2
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets/ui'
P = {}
BR_HI, BR, BR_LO = (.93, .80, .55), (.70, .54, .32), (.36, .27, .17)
SL_T, SL_B = (.125, .145, .170), (.040, .048, .060)


def piece(f):
    P[f.__name__] = f
    return f


class Art:
    def __init__(self, w, h, s=S):
        self.w, self.h, self.s = w, h, s
        self.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w * s), int(h * s)); self.c = cairo.Context(self.sf); self.c.scale(s, s)

    def vgrad(self, y0, y1, *st):
        g = cairo.LinearGradient(0, y0, 0, y1)
        for t, col, a in st:
            g.add_color_stop_rgba(t, *col, a)
        return g

    def dgrad(self, *st, box=None):
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        g = cairo.LinearGradient(x0, y0, x1, y1)
        for t, col, a in st:
            g.add_color_stop_rgba(t, *col, a)
        return g

    def shadow(self, shape, r, a, dy=0):
        m = cairo.ImageSurface(cairo.FORMAT_A8, int(self.w * self.s), int(self.h * self.s)); c = cairo.Context(m); c.scale(self.s, self.s)
        shape(c); c.set_source_rgba(1, 1, 1, 1); c.fill(); m.flush()
        arr = np.frombuffer(m.get_data(), np.uint8).reshape(m.get_height(), m.get_stride())[:, :m.get_width()].astype(np.float32)
        b = blur(np.roll(arr, int(dy * self.s), 0), r * self.s) * a
        out = np.zeros((m.get_height(), m.get_width(), 4), np.uint8); out[..., 3] = np.clip(b, 0, 255)
        sh = cairo.ImageSurface.create_for_data(bytearray(out.tobytes()), cairo.FORMAT_ARGB32, m.get_width(), m.get_height())
        self.c.save(); self.c.scale(1 / self.s, 1 / self.s); self.c.set_source_surface(sh, 0, 0); self.c.paint(); self.c.restore()

    def image(self):
        self.sf.flush()
        a = np.frombuffer(self.sf.get_data(), np.uint8).reshape(self.sf.get_height(), self.sf.get_stride() // 4, 4)[:, :self.sf.get_width()].astype(np.float32) / 255
        al = a[..., 3:]; c = np.where(al > 0, a[..., [2, 1, 0]] / np.maximum(al, 1e-4), 0)
        return Image.fromarray((np.clip(np.dstack([c, al]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')


def rect_path(x, y, w, h, r):
    return lambda c: rrect(c, x, y, w, h, r)


def hair(a, shape, inset, w, *st, box=None):
    a.c.save(); shape(a.c); a.c.set_line_width(w); a.c.set_source(a.dgrad(*st, box=box)); a.c.stroke(); a.c.restore()


def meander_corner(a, x, y, fx, fy, u, col, al, w=1.0, run=12):
    """Greek key that grows out of the inner hairline."""
    c = a.c
    pts = [(run, 0), (0, 0), (0, 5), (4, 5), (4, 2.0), (2.0, 2.0), (2.0, 3.4)]
    pts = [(run, 0), (5.2, 0), (5.2, 3.6), (2.6, 3.6), (2.6, 1.8), (3.9, 1.8)]
    c.save(); c.translate(x, y); c.scale(fx * u, fy * u)
    c.set_line_join(cairo.LINE_JOIN_MITER); c.set_line_width(w / u); c.set_source_rgba(*col, al)
    # square spiral in the corner, both hairlines end in it
    sp = [(run, 0), (0, 0), (0, 6), (6, 6), (6, 2), (2, 2), (2, 4), (4, 4)]
    c.move_to(*sp[0])
    for q in sp[1:]:
        c.line_to(*q)
    c.stroke()
    c.move_to(0, 8); c.line_to(0, run); c.stroke()
    c.restore()


def frame(size, m, top, bot, al, outset=10, r=3, key=True, hi=1.0, inner=4.5, shadow=.75, u=1.35):
    a = Art(size, size)
    o = outset
    sh = rect_path(o, o, size - 2 * o, size - 2 * o, r)
    if shadow:
        a.shadow(sh, o * .42, shadow, 1.5)
        a.c.save(); sh(a.c); a.c.set_operator(cairo.OPERATOR_CLEAR); a.c.fill(); a.c.restore()
    c = a.c
    sh(c); c.set_source(a.vgrad(o, size - o, (0, top, al), (.35, tuple((top[i] * .55 + bot[i] * .45) for i in range(3)), al), (1, bot, al))); c.fill()
    # outer dark line, bronze hairline lit from the upper left, inner dark line
    rect_path(o - .5, o - .5, size - 2 * o + 1, size - 2 * o + 1, r + .5)(c); c.set_line_width(1); c.set_source_rgba(0, 0, 0, .75); c.stroke()
    hair(a, rect_path(o + .6, o + .6, size - 2 * o - 1.2, size - 2 * o - 1.2, r), 0, 1.2, (0, BR_HI, .95 * hi), (.35, BR, .85 * hi), (.6, BR_LO, .85 * hi), (1, BR, .8 * hi))
    rect_path(o + 1.8, o + 1.8, size - 2 * o - 3.6, size - 2 * o - 3.6, r - 1)(c); c.set_line_width(1); c.set_source_rgba(0, 0, 0, .55); c.stroke()
    c.move_to(o + 3, o + 2.6); c.line_to(size - o - 3, o + 2.6); c.set_line_width(.7); c.set_source_rgba(1, 1, 1, .09); c.stroke()
    if key:
        k = o + inner
        run = (m - k) / u
        for fx, fy, x, y in ((1, 1, k, k), (-1, 1, size - k, k), (1, -1, k, size - k), (-1, -1, size - k, size - k)):
            meander_corner(a, x, y, fx, fy, u, (.80, .64, .40), .62 * hi, 1.0, run)
        c.set_line_width(1.0); c.set_source_rgba(.80, .64, .40, .20 * hi)
        for p, q in (((m, k), (size - m, k)), ((m, size - k), (size - m, size - k)), ((k, m), (k, size - m)), ((size - k, m), (size - k, size - m))):
            c.move_to(*p); c.line_to(*q); c.stroke()
    return a.image()


@piece
def window():
    return frame(112, 34, (.150, .172, .200), SL_B, .955, outset=12)


@piece
def tip():
    return frame(72, 26, (.120, .138, .162), (.030, .036, .046), .975, outset=8, key=False)


@piece
def hud():      # soft smoked glass without a hard edge
    n = 64; a = Art(n, n); sh = rect_path(8, 8, n - 16, n - 16, 3)
    a.shadow(sh, 3.0, .60, 0)
    a.c.save(); sh(a.c); a.c.set_operator(cairo.OPERATOR_CLEAR); a.c.fill(); a.c.restore()
    sh(a.c); a.c.set_source_rgba(.035, .043, .054, .60); a.c.fill()
    return a.image()


@piece
def well():
    n = 40; a = Art(n, n); c = a.c
    rrect(c, .5, .5, n - 1, n - 1, 2.5); c.set_source(a.vgrad(0, n, (0, (.012, .015, .020), .72), (.3, (.03, .036, .045), .58), (1, (.05, .058, .070), .50))); c.fill()
    rrect(c, .5, .5, n - 1, n - 1, 2.5); c.set_line_width(1); c.set_source(a.vgrad(0, n, (0, (0, 0, 0), .9), (.5, (.10, .11, .12), .8), (1, (.42, .36, .26), .55))); c.stroke()
    c.move_to(2, 1.8); c.line_to(n - 2, 1.8); c.set_line_width(1); c.set_source_rgba(0, 0, 0, .45); c.stroke()
    return a.image()


def _row(top, bot, edge, ea):
    n = 40; a = Art(n, n); c = a.c
    rrect(c, .5, .5, n - 1, n - 1, 2); c.set_source(a.vgrad(0, n, (0, *top), (1, *bot))); c.fill()
    rrect(c, .5, .5, n - 1, n - 1, 2); c.set_line_width(1); c.set_source_rgba(*edge, ea); c.stroke()
    return a.image()


@piece
def row(): return _row(((.30, .33, .37), .17), ((.20, .22, .26), .10), (.45, .43, .38), .28)
@piece
def row_hover(): return _row(((.52, .50, .44), .28), ((.34, .32, .28), .16), BR_HI, .55)
@piece
def row_sel(): return _row(((.62, .47, .27), .46), ((.36, .26, .15), .30), BR_HI, .95)


def _btn(top, mid, bot, al, hi, ea=1.0, press=False, glow=0.0):
    w, h = 64, 40; a = Art(w, h); c = a.c; r = 4.0
    sh = lambda cc: notch(cc, 2, 2, w - 4, h - 4, r)
    a.shadow(sh, 1.2, .55, .8)
    sh(c); c.set_source(a.vgrad(2, h - 2, (0, top, al), (.48, mid, al), (.52, tuple(v * .86 for v in mid), al), (1, bot, al))); c.fill()
    if glow:
        c.save(); sh(c); c.clip(); g = cairo.RadialGradient(w / 2, h + 4, 2, w / 2, h + 4, 34); g.add_color_stop_rgba(0, 1, .84, .52, glow); g.add_color_stop_rgba(1, 1, .7, .4, 0); c.set_source(g); c.paint(); c.restore()
    notch(c, 1.5, 1.5, w - 3, h - 3, r - .5); c.set_line_width(1); c.set_source_rgba(0, 0, 0, .8); c.stroke()
    notch(c, 2.6, 2.6, w - 5.2, h - 5.2, r); c.set_line_width(1.1)
    c.set_source(a.dgrad((0, BR_HI, .95 * ea), (.5, BR, .9 * ea), (1, BR_LO if not hi else BR_HI, .9 * ea))); c.stroke()
    c.move_to(9, 4.2); c.line_to(w - 9, 4.2); c.set_line_width(.8); c.set_source_rgba(1, 1, 1, .02 if press else .16); c.stroke()
    return a.image()


@piece
def btn(): return _btn((.250, .275, .305), (.155, .172, .195), (.085, .096, .112), .96, False)
@piece
def btn_hover(): return _btn((.345, .340, .325), (.225, .222, .215), (.150, .135, .110), .98, True, glow=.42)
@piece
def btn_down(): return _btn((.070, .075, .085), (.105, .105, .108), (.200, .165, .115), .98, True, press=True, glow=.25)
@piece
def btn_off(): return _btn((.150, .158, .168), (.110, .116, .125), (.085, .090, .098), .70, False, .35)


def _tab(on, hov=False):
    w, h = 48, 36; a = Art(w, h); c = a.c
    c.new_path(); c.move_to(1, h); c.line_to(1, 7); c.arc(7, 7, 6, math.pi, -math.pi / 2); c.arc(w - 7, 7, 6, -math.pi / 2, 0); c.line_to(w - 1, h)
    p = c.copy_path()
    if on:
        c.set_source(a.vgrad(0, h, (0, (.44, .35, .22), .72), (.5, (.22, .20, .17), .72), (1, (.11, .125, .148), .72)))
    else:
        c.set_source(a.vgrad(0, h, (0, (.17, .19, .22), .62 if not hov else .85), (1, (.07, .08, .095), .55)))
    c.fill(); c.append_path(p); c.set_line_width(1.1); c.set_source(a.vgrad(0, h, (0, BR_HI if on else BR, .95 if on else (.75 if hov else .42)), (1, BR_LO, .55 if on else .25))); c.stroke()
    return a.image()


@piece
def tab(): return _tab(False)
@piece
def tab_hover(): return _tab(False, True)
@piece
def tab_on(): return _tab(True)


# --- action slots --------------------------------------------------------------
@piece
def slot_empty():
    n = 48; a = Art(n, n); c = a.c
    sh = rect_path(1.5, 1.5, n - 3, n - 3, 4.5)
    sh(c); c.set_source(a.vgrad(0, n, (0, (.02, .025, .03), .50), (1, (.16, .18, .20), .34))); c.fill()
    sh(c); c.set_line_width(1.6); c.set_source_rgba(.02, .025, .03, .62); c.stroke()
    rrect(c, 2.8, 2.8, n - 5.6, n - 5.6, 3.5); c.set_line_width(1); c.set_source(a.vgrad(2, n - 2, (0, (.0, .0, .0), .5), (.5, (.7, .74, .78), .14), (1, (.86, .88, .90), .42))); c.stroke()
    return a.image()


def _over(edge_hi, edge_lo, ea):
    """Goes over a filled slot: dark seat, bevelled metal rim, glass highlight on top, shade at the bottom."""
    n = 48; a = Art(n, n); c = a.c
    c.save(); rrect(c, 2, 2, n - 4, n - 4, 4); c.clip()
    c.rectangle(0, 0, n, n); c.set_source(a.vgrad(2, n - 2, (0, (1, 1, 1), .20), (.16, (1, 1, 1), .07), (.17, (1, 1, 1), 0), (.62, (0, 0, 0), 0), (1, (0, 0, 0), .42))); c.fill()
    for i in range(5):
        rrect(c, 2 + i * .7, 2 + i * .7, n - 4 - i * 1.4, n - 4 - i * 1.4, 4); c.set_line_width(1); c.set_source_rgba(0, 0, 0, .26 - i * .05); c.stroke()
    c.restore()
    rrect(c, 1.2, 1.2, n - 2.4, n - 2.4, 5); c.set_line_width(2.2); c.set_source_rgba(.03, .033, .04, .95); c.stroke()
    rrect(c, 2.1, 2.1, n - 4.2, n - 4.2, 4.2); c.set_line_width(1.15); c.set_source(a.dgrad((0, edge_hi, ea), (.45, edge_lo, ea * .9), (1, tuple(v * .55 for v in edge_lo), ea))); c.stroke()
    return a.image()


@piece
def slot_over(): return _over((.90, .88, .82), (.48, .47, .45), .95)
@piece
def slot_hover(): return _over((1, .93, .74), (.93, .76, .46), 1.0)
@piece
def slot_rim():    # white, tinted by code with the rarity colour
    n = 48; a = Art(n, n); c = a.c
    for w, al in ((4.5, .10), (3.0, .22), (1.4, .95)):
        rrect(c, 2.2, 2.2, n - 4.4, n - 4.4, 4.2); c.set_line_width(w); c.set_source_rgba(1, 1, 1, al); c.stroke()
    return a.image()


@piece
def glow():       # soft square glow, additive accent
    n = 64; a = np.zeros((n * S, n * S), np.float32); a[24:-24, 24:-24] = 1; g = blur(a, 9); g[26:-26, 26:-26] *= .0
    return Image.fromarray(np.dstack([np.full(g.shape, 255, np.uint8)] * 3 + [np.clip(g * 330, 0, 255).astype(np.uint8)]), 'RGBA')


@piece
def bar():        # recessed track for thin bars
    w, h = 24, 12; a = Art(w, h); c = a.c
    rrect(c, 1, 1, w - 2, h - 2, 2.5); c.set_source(a.vgrad(1, h - 1, (0, (0, 0, 0), .85), (1, (.10, .11, .125), .80))); c.fill()
    rrect(c, 1, 1, w - 2, h - 2, 2.5); c.set_line_width(1); c.set_source(a.vgrad(0, h, (0, (.05, .05, .05), .95), (.5, BR_LO, .9), (1, BR_HI, .8))); c.stroke()
    return a.image()


@piece
def fill():       # white, tinted; cylinder shading
    w, h = 16, 16; a = Art(w, h); c = a.c
    c.rectangle(0, 0, w, h); c.set_source(a.vgrad(0, h, (0, (.80, .80, .80), 1), (.18, (1, 1, 1), 1), (.38, (.92, .92, .92), 1), (.62, (.66, .66, .66), 1), (1, (.42, .42, .42), 1))); c.fill()
    return a.image()


@piece
def fade():       # white to nothing, left to right; for hairlines and light sweeps
    x = np.linspace(1, 0, 256); g = (x ** 1.6 * 255).astype(np.uint8)[None].repeat(4, 0)
    return Image.fromarray(np.dstack([np.full(g.shape, 255, np.uint8)] * 3 + [g]), 'RGBA')


@piece
def soft():       # soft ellipse used as a halo behind text and as a vignette seed
    Y, X = np.mgrid[-1:1:128j, -1:1:128j]; r = np.hypot(X, Y); g = (np.clip(1 - r, 0, 1) ** 1.5 * 255).astype(np.uint8)
    return Image.fromarray(np.dstack([np.full(g.shape, 255, np.uint8)] * 3 + [g]), 'RGBA')


# --- lit metal ------------------------------------------------------------------
def metal(w, h, s=S):
    L = Lit(w, h, s * 2); return L


def fin(L, w, h, s=S, **k):
    return L.image(px=(int(w * s), int(h * s)), **k)


@piece
def ring():       # minimap bezel, 200 units across, hole radius 82
    n = 216; L = metal(n, n, 1.5); c = L.c; o = n / 2
    def ann(r1, r0):
        c.new_path(); c.arc(o, o, r1, 0, math.tau); c.new_sub_path(); c.arc_negative(o, o, r0, 0, -math.tau); return L.fill()
    L.shade(ann(98, 80), .0)
    m = ann(97, 82); L.over(np.zeros(3, np.float32), np.clip(blur(m, 5 * L.ss) * 1.0, 0, .75) * (1 - ann(82, 0.1)))
    L.lit(ann(94.5, 82.5), '23282e', 'steel', 3.0, .7, wear=.3, shadow=0, tex=.6)
    L.lit(ann(95.5, 92.6), 'a8895a', 'bronze', 1.5, 1.0, shadow=.3, soft=1)
    L.lit(ann(84.6, 81.6), 'bd9c6a', 'bronze', 1.5, 1.0, shadow=.4, soft=1)
    # meander band
    k = 56
    c.new_path()
    for i in range(k):
        a0 = math.tau * i / k; st = math.tau / k
        rr = lambda t, r: (o + r * math.cos(a0 + st * t), o + r * math.sin(a0 + st * t))
        c.move_to(*rr(0, 86.4))
        for q in ((0, 90.8), (.78, 90.8), (.78, 87.6), (.36, 87.6), (.36, 89.2)):
            c.line_to(*rr(*q))
        c.move_to(*rr(0, 86.4)); c.line_to(*rr(1, 86.4))
    L.lit(L.stroke(.8), 'b99a68', 'bronze', .5, 1.0, shadow=.5, soft=.5, tex=0, wear=0)
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        x, y = o + 88.6 * math.cos(a), o + 88.6 * math.sin(a)
        c.new_path(); c.arc(x, y, 5.6, 0, math.tau); L.lit(L.fill(), 'a08052', 'bronze', 2.4, 1.0, shadow=.6, soft=1.4)
        c.new_path(); c.arc(x, y, 3.2, 0, math.tau); L.lit(L.fill(), '2c4a52', 'gem', 2.6, 1.2, shadow=.6, soft=.8)
    return fin(L, n, n)


def _round(core, rim, ck, hot=0.0, n=40):
    L = metal(n, n); c = L.c; o = n / 2
    c.arc(o, o, 17.2, 0, math.tau); m = L.fill(); L.over(np.zeros(3, np.float32), np.clip(blur(m, 1.6 * L.ss) * .9, 0, .7))
    c.arc(o, o, 16.6, 0, math.tau); L.lit(L.fill(), rim, 'bronze', 2.6, 1.0, shadow=0)
    c.arc(o, o, 13.9, 0, math.tau); L.lit(L.fill(), core, 'enamel', 9.0, .42, shadow=.8, soft=1.2)
    if hot:
        L.radial(o, o + 9, 15, 'ffc878', hot, 1.6)
    return fin(L, n, n)


@piece
def round_btn(): return _round('262d35', '96794e', 0)
@piece
def round_hover(): return _round('4a3a26', 'd3b27a', 0, .30)
@piece
def round_on(): return _round('5a2a22', 'b8955f', 0, .10)


@piece
def medal():      # seal beside the main quest
    n = 60; L = metal(n, n); c = L.c; o = n / 2
    pts = []
    for i in range(64):
        a = math.tau * i / 64; r = 27.5 if i % 4 in (0, 1) else 25.2; pts.append((o + r * math.cos(a), o + r * math.sin(a)))
    poly(c, pts); m = L.fill(); L.over(np.zeros(3, np.float32), np.clip(blur(m, 2.2 * L.ss) * .9, 0, .75))
    poly(c, pts); L.lit(L.fill(), 'a5865a', 'bronze', 3, 1, shadow=0)
    c.arc(o, o, 21.5, 0, math.tau); L.lit(L.fill(), '6a2620', 'enamel', 7, .5, shadow=.9, soft=1.4)
    c.arc(o, o, 21.5, 0, math.tau); L.lit(L.stroke(1.5), 'd3b888', 'gold', .9, 1, shadow=.5, soft=.8, tex=0)
    # a column between two laurel sprigs
    for x0, y0, w, h in ((-7.5, -13, 15, 3), (-6, -10.5, 12, 2), (-6, 9.5, 12, 2), (-7.5, 11, 15, 3)):
        c.rectangle(o + x0, o + y0, w, h)
    for x in (-4.4, -.95, 2.5):
        c.rectangle(o + x, o - 8.6, 1.9, 18.2)
    L.lit(L.fill(), 'dcc598', 'gold', 1.1, 1, shadow=.7, soft=1, tex=.3)
    for s in (-1, 1):
        for i in range(6):
            a = math.radians(64 - i * 24); x, y = o + s * 15.6 * math.cos(a), o + 15.6 * math.sin(a)
            c.save(); c.translate(x, y); c.rotate((a if s > 0 else math.pi - a) - s * .9); c.scale(3.1, 1.25); c.new_sub_path(); c.arc(0, 0, 1, 0, math.tau); c.restore()
    L.lit(L.fill(), 'cdb383', 'gold', .9, 1, shadow=.7, soft=.7, tex=0)
    return fin(L, n, n)


@piece
def ribbon():     # main quest plate: slate with a bronze edge, pointed at the right
    w, h = 96, 36; a = Art(w, h); c = a.c
    def sh(cc, g=0):
        cc.new_path(); cc.move_to(2 + g, 2 + g); cc.line_to(w - 14 - g * .4, 2 + g); cc.line_to(w - 3 - g * 1.3, h / 2); cc.line_to(w - 14 - g * .4, h - 2 - g); cc.line_to(2 + g, h - 2 - g); cc.close_path()
    a.shadow(sh, 1.6, .6, .5)
    sh(c); c.set_source(a.vgrad(2, h - 2, (0, (.235, .255, .280), .93), (.5, (.120, .134, .155), .93), (1, (.060, .068, .080), .93))); c.fill()
    sh(c, .6); c.set_line_width(1.1); c.set_source(a.vgrad(2, h - 2, (0, BR_HI, .95), (.6, BR, .9), (1, BR_LO, .9))); c.stroke()
    sh(c, 3.2); c.set_line_width(.8); c.set_source_rgba(.80, .64, .40, .28); c.stroke()
    return a.image()


@piece
def close():
    n = 28; L = metal(n, n); c = L.c
    for s in (1, -1):
        c.move_to(14 - 5.6, 14 - 5.6 * s); c.line_to(14 + 5.6, 14 + 5.6 * s)
    L.lit(L.stroke(3.0), 'c4a876', 'bronze', 1.6, 1.1, shadow=.0)
    c.arc(14, 14, 2.6, 0, math.tau); L.lit(L.fill(), 'dcc598', 'gold', 1.6, 1, shadow=.6, soft=.8, tex=0)
    return fin(L, n, n)


@piece
def grabber():
    n = 22; L = metal(n, n); c = L.c
    poly(c, [(11, 1.5), (18.5, 11), (11, 20.5), (3.5, 11)]); L.lit(L.fill(), 'b8955f', 'bronze', 4.5, 1, shadow=0, profile='chisel', tex=.3)
    return fin(L, n, n)


@piece
def diamond():    # little stud for rules and lists
    n = 14; L = metal(n, n); c = L.c
    poly(c, [(7, 1), (12, 7), (7, 13), (2, 7)]); L.lit(L.fill(), 'cfb07c', 'gold', 4, 1, shadow=0, profile='chisel', tex=0)
    return fin(L, n, n)


def _check(on):
    n = 24; L = metal(n, n); c = L.c
    rrect(c, 3, 3, 18, 18, 2.5); L.lit(L.fill(), '15191f', 'enamel', 3, .5, shadow=0)
    rrect(c, 3.4, 3.4, 17.2, 17.2, 2.5); L.lit(L.stroke(1.3), 'a5865a', 'bronze', .8, 1, shadow=.4, soft=.6, tex=0)
    if on:
        poly(c, [(7.2, 12.2), (10.6, 16), (17.4, 7.6)], False); m = L.stroke(2.6); L.lit(m, 'e6d3a4', 'gold', 1.3, 1, shadow=.6, soft=.8, tex=0); L.bloom(m, 'ffd890', .5, (.6, 1.6), (.4, .5))
    return fin(L, n, n)


@piece
def check_on(): return _check(True)
@piece
def check_off(): return _check(False)


@piece
def arrow():      # page turner in dialogue, target arrow
    n = 26; L = metal(n, n); c = L.c
    poly(c, [(5, 4), (21, 13), (5, 22), (9.5, 13)]); m = L.fill(); L.lit(m, 'e8dab4', 'gold', 4, 1, shadow=0, profile='chisel', tex=0)
    return fin(L, n, n)


@piece
def rule():       # centre piece for banners: meander knot with a gem, hairlines are drawn by code
    w, h = 120, 24; L = metal(w, h); c = L.c; y = 12
    for s in (-1, 1):
        for i in range(2):
            x = 60 + s * (12 + i * 17)
            pts = [(0, 5), (15, 5), (15, -5), (4.5, -5), (4.5, 1), (10, 1), (10, -1.6)]
            c.move_to(x + s * pts[0][0], y + pts[0][1])
            for q in pts[1:]:
                c.line_to(x + s * q[0], y + q[1])
    m = L.stroke(1.25); L.lit(m, 'd9c08e', 'gold', .8, 1, shadow=0, tex=0)
    poly(c, [(60, 2), (68, 12), (60, 22), (52, 12)]); L.lit(L.fill(), 'b39260', 'bronze', 2.2, 1, shadow=0, tex=.2)
    poly(c, [(60, 6), (64.8, 12), (60, 18), (55.2, 12)]); L.lit(L.fill(), '7a2a22', 'gem', 3, 1.2, shadow=.6, soft=.8)
    return fin(L, w, h)


@piece
def meander():    # tiling strip, white, tinted by code
    a = Art(16, 10); c = a.c
    c.set_line_width(1); c.set_line_join(cairo.LINE_JOIN_MITER); c.set_source_rgba(1, 1, 1, 1)
    for x in (-16, 0, 16):
        c.move_to(x, 8.5); c.line_to(x + 13.5, 8.5); c.line_to(x + 13.5, 1.5); c.line_to(x + 4.5, 1.5); c.line_to(x + 4.5, 5.5); c.line_to(x + 9.5, 5.5); c.line_to(x + 9.5, 3.8)
        c.move_to(x + 13, 8.5); c.line_to(x + 16, 8.5)
    c.stroke()
    return a.image()


@piece
def gauge():      # class resource: a seal, a blade-shaped channel for the light, three studs
    w, h = 214, 50; L = metal(w, h); c = L.c; y = 25
    def chan(g):
        c.new_path(); c.move_to(38, y - 8 - g); c.line_to(178, y - 8 - g); c.curve_to(190, y - 8 - g, 198 + g, y - 5, 206 + g * 1.6, y); c.curve_to(198 + g, y + 5, 190, y + 8 + g, 178, y + 8 + g); c.line_to(38, y + 8 + g); c.close_path(); return L.fill()
    seal = lambda r: (c.new_path(), c.arc(25, y, r, 0, math.tau), L.fill())[-1]
    outer = np.maximum(chan(2.6), seal(23)); L.over(np.zeros(3, np.float32), np.clip(blur(outer, 2.2 * L.ss), 0, .75))
    L.lit(chan(2.6), '9c7f54', 'bronze', 2.0, 1, shadow=0)
    hole = chan(-1.2)
    L.over(lin('0b0e13'), hole)
    L.shade(np.clip(chan(2.6) - hole, 0, 1), .8, (0, 1.6), 1.6)
    # little palmette where the channel leaves the seal, hooks above and below
    for s in (1, -1):
        c.new_path(); c.move_to(44, y + s * 9.5); c.curve_to(58, y + s * 10, 62, y + s * 15, 58, y + s * 19); c.curve_to(55, y + s * 21.5, 51, y + s * 19, 53, y + s * 16.5)
        L.lit(L.stroke(2.0), 'b39260', 'bronze', 1.0, 1, shadow=.5, soft=1, tex=0)
        c.new_path(); c.move_to(176, y + s * 9); c.curve_to(186, y + s * 9, 190, y + s * 13, 186, y + s * 16); L.lit(L.stroke(1.6), 'b39260', 'bronze', .8, 1, shadow=.5, soft=1, tex=0)
    for x in (72.5, 108, 143.5):
        poly(c, [(x, y - 13.5), (x + 3.4, y - 9.6), (x, y - 5.8), (x - 3.4, y - 9.6)]); L.lit(L.fill(), 'cfb07c', 'gold', 2.4, 1, shadow=.6, soft=.8, profile='chisel', tex=0)
    L.lit(seal(23), 'a5865a', 'bronze', 3.4, 1, shadow=.7, soft=1.6)
    L.lit(seal(19.2), '1b2027', 'enamel', 8, .35, shadow=.9, soft=1.2)
    c.new_path(); c.arc(25, y, 19.6, 0, math.tau); L.lit(L.stroke(1.1), 'd9c08e', 'gold', .7, 1, shadow=.4, soft=.6, tex=0)
    im = fin(L, w, h)
    hole = hole * (1 - seal(22.5)); a = np.asarray(im).copy()          # the channel itself lets the light through
    m = np.asarray(Image.fromarray((hole * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS)).astype(np.float32) / 255
    a[..., 3] = (a[..., 3] * (1 - m)).astype(np.uint8)
    return Image.fromarray(a, 'RGBA')


@piece
def gauge_bed():  # dark floor under the channel; the fill is drawn between bed and frame
    w, h = 214, 50; L = metal(w, h); c = L.c; y = 25
    c.move_to(38, y - 8.6); c.line_to(178, y - 8.6); c.curve_to(190, y - 8.6, 199, y - 5, 207, y); c.curve_to(199, y + 5, 190, y + 8.6, 178, y + 8.6); c.line_to(38, y + 8.6); c.close_path()
    m = L.fill(); L.over(lin('10141a'), m * .88); L.shade(1 - m, .9, (0, 2), 2.5)
    return fin(L, w, h)


@piece
def gauge_mask(): # white channel, used to clip the fill
    w, h = 214, 50; a = Art(w, h); c = a.c; y = 25
    c.move_to(38, y - 7); c.line_to(178, y - 7); c.curve_to(190, y - 7, 198, y - 4.4, 205, y); c.curve_to(198, y + 4.4, 190, y + 7, 178, y + 7); c.line_to(38, y + 7); c.close_path(); c.set_source_rgba(1, 1, 1, 1); c.fill()
    return a.image()


if __name__ == '__main__':
    names = sys.argv[2:] or list(P)
    os.makedirs(OUT, exist_ok=True)
    for n in names:
        P[n]().save('%s/%s.png' % (OUT, n), optimize=True)
    # contact sheet for the eye
    fs = [Image.open('%s/%s.png' % (OUT, n)) for n in names]
    W = 1500; x = y = 12; rh = 0; sh = Image.new('RGB', (W, 1200), (96, 112, 110))
    for n, f in zip(names, fs):
        if x + f.width > W - 10: x = 12; y += rh + 10; rh = 0
        sh.paste(f, (x, y), f); x += f.width + 12; rh = max(rh, f.height)
    sh.crop((0, 0, W, y + rh + 12)).save('/tmp/skin.png')
