"""Interface icons: menu glyphs (tinted by code), class emblems, quest marks, status seals, weather. All 128 px on transparent ground."""
from lit import *

R = {}
T = math.tau


def icon(f):
    R[f.__name__] = f
    return f


def reg(name, f):
    R[name] = f


def arc(c, x, y, r, a0=0, a1=360):
    c.new_sub_path(); c.arc(x, y, r, math.radians(a0), math.radians(a1))


def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(math.radians(rot)); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, T); c.restore(); c.close_path()


def at(c, x, y, rot, f, s=1.0):
    c.save(); c.translate(x, y); c.rotate(math.radians(rot)); c.scale(s, s); f(c); c.restore()


def star_pts(x, y, r, n=5, k=.42, rot=-90):
    return [(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(rot + i * 180 / n)), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(rot + i * 180 / n))) for i in range(n * 2)]


# --- glyphs: solid shapes and cuts, light grey relief, tinted in the game ----------
G = {}


def glyph(name):
    def d(f):
        G[name] = f
        return f
    return d


def render_glyph(f):
    L = Lit(100, 100, 2.56)
    m = np.zeros((L.ph, L.pw), np.float32)

    class P:
        def add(self, w=0):
            nonlocal m
            m = np.maximum(m, L.stroke(w) if w else L.fill())

        def cut(self, w=0):
            nonlocal m
            m = m * (1 - (L.stroke(w) if w else L.fill()))
    f(L.c, P())
    L.lit(m, 'f4f4f0', 'plain', 4, .55, shadow=0, tex=0, wear=0, sat_dirt=False)
    im = np.asarray(L.image(px=(128, 128), grain=0)).copy()
    a = im[..., 3:4].astype(np.float32) / 255
    g = im[..., :3].astype(np.float32).mean(-1, keepdims=True)
    g = np.clip(150 + (g - 150) * 1.0, 120, 255)
    im[..., :3] = np.where(a > .01, g, 255)
    return Image.fromarray(im, 'RGBA')


@glyph('character')
def _(c, p):
    ell(c, 50, 27, 14, 17); p.add()
    curve(c, [(50, 50), (76, 56), (86, 90), (50, 94), (14, 90), (24, 56)], k=.7); p.add()
    poly(c, [(41, 50), (50, 68), (59, 50)]); p.cut()


@glyph('inventory')
def _(c, p):
    rrect(c, 16, 38, 68, 48, 9); p.add()
    c.new_path(); arc(c, 50, 38, 18, 180, 360); p.add(7)
    c.rectangle(10, 54, 80, 4.5); p.cut()
    rrect(c, 42, 48, 16, 18, 3); p.cut(); rrect(c, 45, 51, 10, 12, 2); p.add()


@glyph('abilities')
def _(c, p):
    for r in (45, -45):
        at(c, 50, 50, r, lambda c: poly(c, [(-4.5, -40), (0, -48), (4.5, -40), (4.5, 22), (-4.5, 22)])); p.add()
        at(c, 50, 50, r, lambda c: c.rectangle(-14, 20, 28, 6)); p.add()
        at(c, 50, 50, r, lambda c: c.rectangle(-3.4, 26, 6.8, 15)); p.add()


@glyph('classes')
def _(c, p):
    curve(c, [(50, 8), (84, 20), (82, 58), (50, 93), (18, 58), (16, 20)], k=.6); p.add()
    curve(c, [(50, 18), (75, 27), (73, 55), (50, 81), (27, 55), (25, 27)], k=.6); p.cut()
    poly(c, star_pts(50, 47, 21, 4, .34)); p.add()


@glyph('wardrobe')
def _(c, p):
    poly(c, [(36, 12), (50, 20), (64, 12), (90, 26), (82, 46), (70, 40), (73, 90), (27, 90), (30, 40), (18, 46), (10, 26)]); p.add()
    c.move_to(50, 22); c.line_to(50, 90); p.cut(3)
    for y in (40, 54, 68):
        c.new_path(); arc(c, 58, y, 2.6); p.cut()


@glyph('journal')
def _(c, p):
    curve(c, [(50, 22), (30, 13), (9, 18)], False); c.line_to(9, 78); c.curve_to(25, 73, 38, 75, 50, 84); c.close_path(); p.add()
    curve(c, [(50, 22), (70, 13), (91, 18)], False); c.line_to(91, 78); c.curve_to(75, 73, 62, 75, 50, 84); c.close_path(); p.add()
    c.move_to(50, 20); c.line_to(50, 88); p.cut(4)
    for y in (34, 46, 58):
        for s in (0, 1):
            c.move_to(18 + s * 42, y - 2 + s * 4); c.line_to(40 + s * 42, y + 2 - s * 4); p.cut(3.2)


@glyph('map')
def _(c, p):
    poly(c, [(10, 24), (36, 14), (64, 24), (90, 14), (90, 76), (64, 86), (36, 76), (10, 86)]); p.add()
    for x, y0, y1 in ((36, 14, 78), (64, 24, 86)):
        c.move_to(x, y0); c.line_to(x, y1); p.cut(3)
    for x, y in ((20, 62), (28, 54), (44, 50), (54, 56)):
        ell(c, x, y, 2.8, 2.8); p.cut()
    c.move_to(70, 34); c.line_to(82, 48); c.move_to(82, 34); c.line_to(70, 48); p.cut(4.4)


@glyph('social')
def _(c, p):
    for x, y, s in ((28, 34, .72), (72, 34, .72)):
        ell(c, x, y, 14 * s, 16 * s); p.add(); curve(c, [(x, y + 16), (x + 19, y + 22), (x + 22, y + 48), (x - 22, y + 48), (x - 19, y + 22)], k=.6); p.add()
    ell(c, 50, 38, 16, 18); p.cut(); curve(c, [(50, 54), (76, 62), (82, 96), (18, 96), (24, 62)], k=.6); p.cut()
    ell(c, 50, 38, 12.5, 14.5); p.add(); curve(c, [(50, 58), (72, 65), (77, 92), (23, 92), (28, 65)], k=.6); p.add()


@glyph('bounties')
def _(c, p):
    rrect(c, 20, 12, 60, 78, 3); p.add()
    c.new_path(); arc(c, 50, 42, 15); p.cut(4.5)
    for a in range(4):
        x, y = math.cos(a * T / 4), math.sin(a * T / 4); c.move_to(50 + 9 * x, 42 + 9 * y); c.line_to(50 + 22 * x, 42 + 22 * y)
    p.cut(4)
    for y in (70, 79):
        c.move_to(32, y); c.line_to(68, y); p.cut(3.4)
    ell(c, 50, 12, 6, 6); p.add()


@glyph('achievements')
def _(c, p):
    poly(c, star_pts(50, 44, 24, 5, .45)); p.add()
    for s in (-1, 1):
        for i in range(7):
            a = math.radians(80 - i * 23); x, y = 50 + s * 38 * math.cos(a), 50 + 38 * math.sin(a)
            ell(c, x, y, 9, 4, math.degrees(a) * s + (0 if s > 0 else 180) + 62 * -s); p.add()


@glyph('emotes')
def _(c, p):
    curve(c, [(12, 14), (50, 20), (88, 14), (86, 50), (72, 80), (50, 94), (28, 80), (14, 50)], k=.5); p.add()      # theatre mask
    for s in (-1, 1):
        curve(c, [(50 + s * 10, 42), (50 + s * 20, 33), (50 + s * 31, 40), (50 + s * 20, 47)], k=.8); p.cut()
    curve(c, [(26, 56), (50, 66), (74, 56), (62, 76), (50, 81), (38, 76)], k=.6); p.cut()


@glyph('pause')
def _(c, p):
    n = 8; pts = []
    for i in range(n):
        for da, r in ((-.27, 31), (-.17, 42), (.17, 42), (.27, 31)):
            a = i * T / n + da; pts.append((50 + r * math.cos(a), 50 + r * math.sin(a)))
    poly(c, pts); p.add(); ell(c, 50, 50, 13, 13); p.cut()


@glyph('chat')
def _(c, p):
    ell(c, 50, 44, 40, 30); p.add(); poly(c, [(28, 62), (22, 90), (52, 70)]); p.add()
    for x in (32, 50, 68):
        ell(c, x, 44, 4.5, 4.5); p.cut()


@glyph('weapon')
def _(c, p):
    at(c, 50, 50, 45, lambda c: poly(c, [(-6, -44), (0, -54), (6, -44), (6, 20), (-6, 20)])); p.add()
    at(c, 50, 50, 45, lambda c: c.rectangle(-18, 19, 36, 7)); p.add(); at(c, 50, 50, 45, lambda c: c.rectangle(-4, 26, 8, 18)); p.add()
    at(c, 50, 50, 45, lambda c: ell(c, 0, 48, 6.5, 6.5)); p.add()


@glyph('helmet')
def _(c, p):
    curve(c, [(20, 50), (24, 22), (50, 10), (76, 22), (80, 50), (76, 88), (60, 84), (56, 58), (44, 58), (40, 84), (24, 88)], k=.5); p.add()
    poly(c, [(28, 48), (44, 52), (42, 60), (30, 57)]); p.cut(); poly(c, [(72, 48), (56, 52), (58, 60), (70, 57)]); p.cut()


@glyph('dye')
def _(c, p):
    curve(c, [(50, 8), (66, 36), (78, 60), (66, 84), (50, 91), (34, 84), (22, 60), (34, 36)], k=.7); p.add()
    c.new_path(); arc(c, 48, 60, 19, 95, 190); p.cut(5)


@glyph('eye')
def _(c, p):
    curve(c, [(6, 50), (28, 28), (50, 22), (72, 28), (94, 50), (72, 72), (50, 78), (28, 72)], k=.8); p.add(); ell(c, 50, 50, 19, 19); p.cut(); ell(c, 50, 50, 10, 10); p.add()


@glyph('reset')
def _(c, p):
    c.new_path(); arc(c, 50, 52, 28, -50, 220); p.add(9); poly(c, [(58, 6), (84, 26), (54, 42)]); p.add()


@glyph('rotate')
def _(c, p):
    c.save(); c.translate(50, 50); c.scale(1, .42); c.new_path(); c.arc(0, 0, 38, math.radians(-30), math.radians(215)); c.restore(); p.add(8)
    poly(c, [(74, 16), (96, 32), (72, 50)]); p.add(); c.rectangle(46, 14, 8, 72); p.add(); 


@glyph('invite')
def _(c, p):
    ell(c, 40, 30, 14, 17); p.add(); curve(c, [(40, 52), (64, 58), (72, 90), (8, 90), (16, 58)], k=.6); p.add()
    c.move_to(80, 22); c.line_to(80, 54); c.move_to(64, 38); c.line_to(96, 38); p.add(8)


@glyph('leave')
def _(c, p):
    rrect(c, 14, 12, 42, 76, 3); p.add(); c.rectangle(24, 22, 36, 56); p.cut(); c.move_to(38, 50); c.line_to(78, 50); p.add(8); poly(c, [(70, 32), (92, 50), (70, 68)]); p.add()


@glyph('hunt')
def _(c, p):
    c.new_path(); arc(c, 50, 50, 32); p.add(7)
    for a in range(4):
        x, y = math.cos(a * T / 4), math.sin(a * T / 4); c.move_to(50 + 20 * x, 50 + 20 * y); c.line_to(50 + 44 * x, 50 + 44 * y)
    p.add(7); ell(c, 50, 50, 6, 6); p.add()


@glyph('guild')
def _(c, p):
    poly(c, [(26, 10), (80, 10), (72, 34), (80, 58), (26, 58)]); p.add(); c.rectangle(16, 6, 8, 88); p.add(); poly(c, star_pts(50, 34, 14, 4, .35)); p.cut()


@glyph('lock')
def _(c, p):
    c.new_path(); arc(c, 50, 40, 18, 180, 360); p.add(8); rrect(c, 22, 42, 56, 44, 6); p.add(); ell(c, 50, 60, 6, 6); p.cut(); c.rectangle(47, 60, 6, 14); p.cut()


@glyph('photo')
def _(c, p):
    rrect(c, 8, 28, 84, 56, 7); p.add(); poly(c, [(34, 28), (40, 16), (60, 16), (66, 28)]); p.add(); ell(c, 50, 56, 20, 20); p.cut(); ell(c, 50, 56, 13, 13); p.add()


@glyph('hanger')
def _(c, p):
    c.new_path(); arc(c, 50, 22, 9, 170, 420); p.add(6); c.move_to(50, 38); c.line_to(90, 70); c.line_to(10, 70); c.close_path(); p.add(7)


@glyph('hands')
def _(c, p):
    rrect(c, 30, 40, 40, 40, 9); p.add()
    for i, h in enumerate((20, 27, 26, 18)): rrect(c, 30 + i * 10.4, 44 - h, 8.8, h + 8, 4.4); p.add()
    at(c, 27, 56, -38, lambda c: rrect(c, -5, -14, 10, 26, 5)); p.add(); rrect(c, 32, 78, 36, 14, 3); p.add(); c.rectangle(28, 78, 44, 3); p.cut()


@glyph('legs')
def _(c, p):
    poly(c, [(24, 10), (76, 10), (82, 92), (58, 92), (50, 40), (42, 92), (18, 92)]); p.add(); c.rectangle(18, 19, 64, 3.4); p.cut()


@glyph('feet')
def _(c, p):
    poly(c, [(30, 8), (58, 8), (58, 52), (78, 62), (90, 74), (90, 84), (30, 84)]); p.add(); c.rectangle(26, 72, 70, 3.4); p.cut(); c.rectangle(26, 24, 40, 3.4); p.cut()


@glyph('cape')
def _(c, p):
    curve(c, [(34, 10), (66, 10), (76, 48), (90, 88), (64, 80), (50, 92), (36, 80), (10, 88), (24, 48)], k=.5); p.add(); ell(c, 50, 16, 7, 7); p.cut(); c.move_to(50, 34); c.line_to(50, 78); p.cut(3)


@glyph('glasses')
def _(c, p):
    ell(c, 27, 54, 18, 16); p.add(6); ell(c, 73, 54, 18, 16); p.add(6); c.new_path(); arc(c, 50, 54, 8, 200, 340); p.add(5)
    c.move_to(9, 50); c.line_to(4, 40); c.move_to(91, 50); c.line_to(96, 40); p.add(5)


@glyph('search')
def _(c, p):
    ell(c, 42, 42, 27, 27); p.add(9); c.move_to(62, 62); c.line_to(88, 88); p.add(12)


for k, f in G.items():
    reg('glyph_' + k, (lambda f: lambda: render_glyph(f))(f))


# --- class emblems ---------------------------------------------------------------
def emblem(draw):
    L = Lit(100, 100, 2.56)
    draw(L, L.c)
    return L.image(px=(128, 128), grain=0, contrast=1.08)


def met(L, m, col='e2d2ae', b=4, mat='gold', prof='chisel', sh=.75):
    L.lit(m, col, mat, b, 1.1, shadow=sh, soft=1.8, tex=.25, profile=prof)


@icon
def emblem_vagabond():
    def d(L, c):
        c.new_path(); arc(c, 54, 44, 31, 125, 395); met(L, L.stroke(6), 'b39a70', 3)
        c.move_to(22, 90); c.line_to(68, 20); met(L, L.stroke(8.5), 'e2d2ae', 4)
        curve(c, [(62, 14), (76, 8), (88, 20), (84, 34), (72, 36)], False); met(L, L.stroke(7), 'e2d2ae', 3.5)
        for x, y in ((34, 60), (44, 45)):
            c.move_to(x - 6, y - 4); c.line_to(x + 8, y + 6); met(L, L.stroke(4.5), '8f5a3a', 2.2)
    return emblem(d)


@icon
def emblem_samurai():          # helmet crest: two horns, a sun, the blade between them
    def d(L, c):
        for s in (-1, 1):
            c.new_path(); c.move_to(50 + s * 5, 66); c.curve_to(50 + s * 34, 60, 50 + s * 44, 34, 50 + s * 40, 6); c.curve_to(50 + s * 30, 34, 50 + s * 20, 42, 50 + s * 5, 48); c.close_path(); met(L, L.fill(), 'e2d2ae', 6)
        poly(c, [(46.4, 60), (46.4, 14), (50, 3), (53.6, 14), (53.6, 60)]); met(L, L.fill(), 'eef1f2', 3, 'steel')
        c.new_path(); arc(c, 50, 62, 14); met(L, L.fill(), 'cdb383', 4)
        c.new_path(); arc(c, 50, 62, 9.6); met(L, L.fill(), 'a8362c', 7, 'enamel', 'round')
        rrect(c, 46, 76, 8, 20, 3); met(L, L.fill(), '8a7a60', 3)
    return emblem(d)


@icon
def emblem_crackhead():
    def d(L, c):
        poly(c, [(50, 6), (68, 30), (62, 64), (50, 78), (38, 64), (32, 30)]); L.lit(L.fill(), 'c6dcb0', 'gem', 9, 1.2, shadow=.7, profile='chisel')
        poly(c, [(24, 34), (36, 48), (38, 74), (24, 70), (16, 50)]); L.lit(L.fill(), 'a9c690', 'gem', 7, 1.2, shadow=.7, profile='chisel')
        poly(c, [(76, 30), (84, 48), (76, 70), (62, 74), (66, 46)]); L.lit(L.fill(), 'a9c690', 'gem', 7, 1.2, shadow=.7, profile='chisel')
        curve(c, [(12, 72), (30, 90), (70, 90), (88, 72)], False); met(L, L.stroke(7), 'd9c08e', 3.5)
    return emblem(d)


@icon
def emblem_dancer():
    def d(L, c):
        for s in (-1, 1):
            curve(c, [(50 + s * 10, 88), (50 + s * 34, 74), (50 + s * 30, 44), (50 + s * 22, 26), (50 + s * 34, 10)], False); met(L, L.stroke(8), 'e2d2ae', 4)
        c.move_to(22, 28); c.line_to(78, 28); met(L, L.stroke(6), 'cdb383', 3)
        for x in (40, 50, 60):
            c.move_to(x, 30); c.line_to(x, 80)
        met(L, L.stroke(2.4), 'cfe3ea', 1.4, 'steel')
        c.rectangle(36, 80, 28, 11); met(L, L.fill(), 'e2d2ae', 4)
    return emblem(d)


@icon
def emblem_wizard():
    def d(L, c):
        c.new_path(); c.arc(46, 50, 38, math.radians(40), math.radians(320)); c.arc_negative(62, 50, 29, math.radians(300), math.radians(60)); c.close_path(); met(L, L.fill(), 'dcd3ea', 7, 'silver')
        poly(c, star_pts(68, 50, 21, 4, .30)); met(L, L.fill(), 'e2d2ae', 5)
        c.new_path(); arc(c, 68, 50, 5); L.lit(L.fill(), '7a4ac0', 'gem', 4, 1.2, shadow=.6)
    return emblem(d)


@icon
def emblem_magical():
    def d(L, c):
        c.move_to(50, 50); c.line_to(50, 94); met(L, L.stroke(7), 'cdb383', 3.5)
        for s in (-1, 1):
            c.new_path(); c.move_to(50, 62); c.curve_to(50 + s * 20, 44, 50 + s * 44, 52, 50 + s * 42, 70); c.curve_to(50 + s * 30, 60, 50 + s * 24, 74, 50, 70); c.close_path(); met(L, L.fill(), 'e6dcd2', 5, 'silver')
        poly(c, star_pts(50, 32, 28, 5, .46)); met(L, L.fill(), 'ecd9a8', 8)
        c.new_path(); arc(c, 50, 33, 6.5); L.lit(L.fill(), 'b8506a', 'gem', 5, 1.2, shadow=.6)
    return emblem(d)


@icon
def emblem_grill():
    def d(L, c):
        curve(c, [(50, 6), (84, 16), (84, 54), (50, 94), (16, 54), (16, 16)], k=.6); met(L, L.fill(), 'a39a86', 6, 'steel', 'round')
        curve(c, [(50, 14), (77, 22), (77, 52), (50, 85), (23, 52), (23, 22)], k=.6); met(L, L.fill(), '2a2d33', 4, 'steel', 'flat')
        curve(c, [(50, 20), (58, 38), (68, 48), (66, 64), (50, 74), (34, 64), (33, 50), (43, 46), (44, 32)], k=.8); met(L, L.fill(), 'dc8a48', 8, 'gold', 'round')
        curve(c, [(51, 46), (58, 58), (50, 69), (42, 59)], k=.8); met(L, L.fill(), 'f0d79c', 5, 'gold', 'round')
    return emblem(d)


# --- quest marks ------------------------------------------------------------------
def seal(L, core, rim='a5865a', r=40, scallop=False):
    c = L.c; o = 50
    if scallop:
        poly(c, [(o + (r + 5 if i % 4 in (0, 1) else r + 1) * math.cos(T * i / 56), o + (r + 5 if i % 4 in (0, 1) else r + 1) * math.sin(T * i / 56)) for i in range(56)])
    else:
        arc(c, o, o, r + 4)
    m = L.fill(); L.over(np.zeros(3, np.float32), np.clip(blur(m, 3.2 * L.ss) * .95, 0, .8))
    if scallop:
        poly(c, [(o + (r + 5 if i % 4 in (0, 1) else r + 1) * math.cos(T * i / 56), o + (r + 5 if i % 4 in (0, 1) else r + 1) * math.sin(T * i / 56)) for i in range(56)])
    else:
        arc(c, o, o, r + 3)
    L.lit(L.fill(), rim, 'bronze', 5, 1, shadow=0)
    arc(c, o, o, r - 5.5); L.lit(L.fill(), core, 'enamel', 14, .45, shadow=.9, soft=2)
    arc(c, o, o, r - 5.5); L.lit(L.stroke(2.4), 'dcc598', 'gold', 1.4, 1, shadow=.5, soft=1, tex=0)


def done(L):
    return L.image(px=(128, 128), grain=0)


@icon
def mark_main():
    L = Lit(100, 100, 2.56); seal(L, '702a22', scallop=True); c = L.c
    for x0, y0, w, h in ((-14, -23, 28, 5.5), (-11, -18, 22, 4), (-11, 14, 22, 4), (-14, 18, 28, 5.5)): c.rectangle(50 + x0, 50 + y0, w, h)
    for x in (-8, -1.7, 4.6): c.rectangle(50 + x, 34, 3.6, 31)
    L.lit(L.fill(), 'ecdcb0', 'gold', 2, 1, shadow=.7, soft=1.4, tex=.2); return done(L)


@icon
def mark_available():
    L = Lit(100, 100, 2.56); seal(L, '3a3226'); c = L.c
    poly(c, [(36, 28), (62, 28), (62, 66), (36, 66)]); L.lit(L.fill(), 'e9dcb8', 'paper', 2, 1, shadow=.7)
    for y in (28, 66): rrect(c, 31, y - 4.5, 36, 9, 4.5); L.lit(L.fill(), 'd9c79a', 'paper', 4, 1, shadow=.6, soft=1.4)
    for y in (39, 46, 53): c.move_to(41, y); c.line_to(57, y)
    L.flat(L.stroke(2.4), '5a4a30', .9); return done(L)


@icon
def mark_ready():
    L = Lit(100, 100, 2.56); seal(L, '2c5232'); c = L.c
    poly(c, [(32, 50), (45, 64), (69, 34)], False); m = L.stroke(8); L.lit(m, 'f3e6bc', 'gold', 4, 1, shadow=.7, tex=0); L.bloom(m, 'e8ffb0', .35, (2, 6), (.4, .5)); return done(L)


@icon
def mark_active():
    L = Lit(100, 100, 2.56); L.key = .8; seal(L, '262a30', '7d7462'); c = L.c
    for x in (34, 50, 66): arc(c, x, 50, 5)
    L.lit(L.fill(), 'c9c3b2', 'silver', 4, 1, shadow=.7, tex=0); return done(L)


@icon
def mark_hunt():
    L = Lit(100, 100, 2.56); seal(L, '6a4312', 'b08a4a', scallop=True); c = L.c
    for r in (45, -45):
        at(c, 50, 50, r, lambda c: poly(c, [(-3.6, -20), (0, -27), (3.6, -20), (3.6, 12), (-3.6, 12)])); L.lit(L.fill(), 'eef1f2', 'steel', 2.5, 1, shadow=.7, profile='chisel')
        at(c, 50, 50, r, lambda c: c.rectangle(-9, 11, 18, 4.5)); L.lit(L.fill(), 'dcc598', 'gold', 2, 1, shadow=.6)
        at(c, 50, 50, r, lambda c: c.rectangle(-2.4, 15, 4.8, 10)); L.lit(L.fill(), '6a4a30', 'leather', 2, 1, shadow=.6)
    return done(L)


# --- status seals beside names ---------------------------------------------------
@icon
def stat_new():
    L = Lit(100, 100, 2.56); c = L.c
    c.move_to(50, 92); c.curve_to(50, 70, 48, 60, 50, 44); L.lit(L.stroke(9), '7fae4a', 'leaf', 4, 1, shadow=.3)
    curve(c, [(50, 48), (30, 46), (8, 22), (34, 16), (50, 34)], k=.8); L.lit(L.fill(), '9ccf5a', 'leaf', 12, 1, shadow=.4)
    curve(c, [(50, 48), (72, 44), (92, 18), (66, 14), (50, 34)], k=.8); L.lit(L.fill(), 'b4dc6c', 'leaf', 12, 1, shadow=.4); return done(L)


@icon
def stat_mentor():
    L = Lit(100, 100, 2.56); c = L.c
    poly(c, [(12, 34), (32, 52), (50, 18), (68, 52), (88, 34), (80, 80), (20, 80)]); L.lit(L.fill(), 'e6cf92', 'gold', 8, 1, shadow=.4)
    for x, y in ((12, 32), (50, 16), (88, 32)): arc(c, x, y, 7)
    L.lit(L.fill(), 'f0e0b4', 'gold', 6, 1, shadow=.4); arc(c, 50, 64, 7); L.lit(L.fill(), 'a03a30', 'gem', 6, 1, shadow=.6); return done(L)


@icon
def stat_party():
    L = Lit(100, 100, 2.56); c = L.c
    arc(c, 50, 50, 42); L.lit(L.fill(), '3f78b8', 'enamel', 14, .6, shadow=.3)
    for x, y, k in ((36, 36, 1.0), (66, 44, .82)):
        ell(c, x, y, 9 * k, 10.5 * k); m = L.fill(); curve(c, [(x, y + 13 * k), (x + 13 * k, y + 18 * k), (x + 15 * k, y + 38 * k), (x - 15 * k, y + 38 * k), (x - 13 * k, y + 18 * k)], k=.6); L.lit(np.maximum(m, L.fill()), 'eef3f6', 'plain', 5, .8, shadow=.5, sat_dirt=False)
    return done(L)


@icon
def stat_away():
    L = Lit(100, 100, 2.56); c = L.c
    c.arc(46, 50, 40, math.radians(40), math.radians(320)); c.arc_negative(66, 50, 31, math.radians(300), math.radians(60)); c.close_path(); L.lit(L.fill(), 'e0c070', 'gold', 10, 1, shadow=.4); return done(L)


# --- weather ----------------------------------------------------------------------
def cloud(L, x, y, s, col, k=1.0):
    c = L.c
    for dx, dy, r in ((-24, 6, 15), (-8, -6, 20), (14, -2, 18), (30, 8, 12)): arc(c, x + dx * s, y + dy * s, r * s)
    rrect(c, x - 38 * s, y + 4 * s, 79 * s, 17 * s, 8 * s) if False else None
    m = L.fill(); c.rectangle(x - 26 * s, y + 4 * s, 58 * s, 17 * s); m = np.maximum(m, L.fill()); L.lit(m, col, 'plain', 14 * s, .9, shadow=.35, sat_dirt=False)


@icon
def weather_clear():
    L = Lit(100, 100, 2.56); c = L.c
    m = 0
    for i in range(12):
        at(c, 50, 50, i * 30, lambda c: poly(c, [(-4.5, -29), (0, -46 if i % 2 == 0 else -40), (4.5, -29)])); m = np.maximum(m, L.fill())
    L.lit(m, 'f0c868', 'gold', 3, 1, shadow=0, tex=0); arc(c, 50, 50, 23); m = L.fill(); L.lit(m, 'ffdf90', 'gold', 18, .8, shadow=.3, tex=0); L.bloom(m, 'ffcf70', .35); return done(L)


@icon
def weather_night():
    L = Lit(100, 100, 2.56); c = L.c
    c.arc(48, 50, 34, math.radians(40), math.radians(320)); c.arc_negative(64, 50, 26, math.radians(300), math.radians(60)); c.close_path(); m = L.fill(); L.lit(m, 'e6ecf6', 'silver', 9, .9, shadow=0, tex=0); L.bloom(m, '9fc0ff', .3)
    poly(c, star_pts(70, 40, 11, 4, .26)); L.lit(L.fill(), 'ffffff', 'silver', 3, 1, shadow=0, tex=0); return done(L)


@icon
def weather_cloudy():
    L = Lit(100, 100, 2.56); arc(L.c, 66, 34, 17); L.lit(L.fill(), 'ffdf90', 'gold', 14, .8, shadow=0, tex=0); cloud(L, 46, 54, 1.0, 'dfe5ea'); return done(L)


@icon
def weather_fog():
    L = Lit(100, 100, 2.56)
    for i, y in enumerate((28, 44, 60, 76)): L.c.move_to(16 + (i % 2) * 10, y); L.c.line_to(76 + (i % 2) * 10, y)
    L.lit(L.stroke(8), 'd5dde2', 'plain', 4, .8, shadow=.2, sat_dirt=False); return done(L)


def _fall(col, f):
    L = Lit(100, 100, 2.56); f(L); cloud(L, 48, 40, .98, col); return done(L)


@icon
def weather_rain():
    def f(L):
        for x in (28, 46, 64): L.c.move_to(x + 4, 62); L.c.line_to(x - 4, 88)
        L.lit(L.stroke(6), '9cc8f0', 'glass', 3, 1, shadow=0)
    return _fall('aab4be', f)


@icon
def weather_snow():
    def f(L):
        for x, y in ((28, 74), (48, 84), (68, 74), (38, 92)): arc(L.c, x, y, 5)
        L.lit(L.fill(), 'ffffff', 'plain', 5, .8, shadow=0, sat_dirt=False)
    return _fall('ccd6de', f)


@icon
def weather_storm():
    def f(L):
        poly(L.c, [(54, 56), (36, 78), (48, 78), (40, 98), (66, 70), (54, 70), (62, 56)]); m = L.fill(); L.lit(m, 'ffe08a', 'gold', 4, 1, shadow=0); L.bloom(m, 'ffd060', .5)
    return _fall('7d8894', f)


@icon
def weather_eclipse():
    L = Lit(100, 100, 2.56); c = L.c; arc(c, 50, 50, 33); m = L.fill(); L.bloom(m, 'f0c890', .9, (1.5, 4, 9), (.8, .5, .3)); L.flat(m, '14121a'); arc(c, 50, 50, 33); L.lit(L.stroke(2.6), 'fff0cc', 'gold', 1.4, 1, shadow=0, tex=0); return done(L)
