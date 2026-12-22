"""Icons for everything in the wardrobe: outfits, hair, colours, headwear, backs, auras, dyes, pets, mounts."""
import math
from iconkit import *
from icons_abilities import coin, flame, skull, snow, note, SKIN, WOOD, STEEL, BRZ, GOLD, BONE
from icons_items import torso
from icons_new import R as NEW, star5, heart, feather

R = {}
INK = '1a0f2c'


def icon(*names, back):
    def d(f):
        for n in names:
            R[n] = (back, f)
        return f
    return d


# --- faces and hair ----------------------------------------------------------
def visage(i, x=50, y=56, s=1.0, skin='ffd8b8', eye='4a8ae0', smile=True, body=None):
    with i:
        i.c.translate(x, y); i.c.scale(s, s)
        i.poly([(-7, 20), (7, 20), (9, 40), (-9, 40)]); i.ink(darken(skin, .14), 2.6)
        if body:
            i.blob([(-36, 52), (-28, 36), (-8, 32), (0, 38), (8, 32), (28, 36), (36, 52)], k=.6); i.ink(body)
        i.blob([(-24, -10), (-20, -28), (0, -34), (20, -28), (24, -10), (20, 10), (8, 23), (0, 26), (-8, 23), (-20, 10)], k=.8); i.ink(skin, 3, dk=.2, lt=.15)
        for sx in (-1, 1):
            i.oval(sx * 11, -1, 5.4, 8); i.flat('ffffff'); i.oval(sx * 11, 0, 4.6, 7.2); i.flat(eye); i.oval(sx * 11, 1, 2.2, 4.2); i.flat(INK); i.oval(sx * 11 - 1.6, -3.4, 1.7, 2.2); i.flat('ffffff')
            i.line([(sx * 5, -7.5), (sx * 11, -10), (sx * 17.5, -6)], 3, INK, True); i.oval(sx * 16, 10, 3.6, 2); i.flat('ff9a9a', .7)
        if smile:
            i.line([(-4, 14), (0, 16.4), (4, 14)], 2.4, '8a3040', True)


def bangs(i, col, pts):
    """Front hair: cap over the skull with a jagged fringe given by pts (right to left)."""
    i.blob([(22, 52), (20, 34), (32, 18), (50, 12), (68, 18), (80, 34), (78, 52)], False, .9)
    for p in pts:
        i.c.line_to(*p)
    i.c.close_path(); i.ink(col, 3, lt=.5)
    i.c.save(); i.crescent(50, 46, 27, 215, 262, 5); i.flat(lighten(col, .75), .9); i.crescent(50, 46, 27, 272, 300, 4); i.flat(lighten(col, .75), .8); i.c.restore()


FR = [(72, 40), (67, 50), (61, 36), (54, 50), (47, 36), (40, 50), (34, 37), (28, 50)]
SWEEP = [(73, 38), (62, 50), (54, 36), (40, 46), (30, 40), (27, 54)]
BLUNT = [(76, 48), (70, 44), (62, 45), (54, 44), (46, 45), (38, 44), (30, 45), (24, 48)]


def h1(i, c):  # short spiky
    i.star(50, 38, 42, 11, .72, 4); i.ink(c); visage(i); bangs(i, c, FR)


def h2(i, c):  # long straight
    i.blob([(18, 40), (30, 16), (50, 9), (70, 16), (82, 40), (86, 96), (14, 96)], k=.5); i.ink(c); visage(i); bangs(i, c, BLUNT)


def h3(i, c):  # ponytail
    i.blob([(62, 12), (84, 4), (97, 26), (92, 56), (84, 80), (78, 52), (70, 30)], k=.8); i.ink(c); visage(i); bangs(i, c, SWEEP); i.oval(68, 16, 6); i.ink('e8443c', 2.4)


def h4(i, c):  # twin tails
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); i.blob([(24, 24), (42, 16), (49, 36), (46, 66), (38, 92), (30, 66), (28, 40)], k=.8); i.ink(c); i.oval(27, 25, 5.5); i.ink('5ad0ff', 2.2)
    visage(i); bangs(i, c, FR)


def h5(i, c):  # bob
    i.blob([(16, 44), (28, 16), (50, 9), (72, 16), (84, 44), (82, 74), (66, 80), (34, 80), (18, 74)], k=.6); i.ink(c); visage(i); bangs(i, c, BLUNT)
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); i.poly([(20, 40), (31, 40), (34, 72), (22, 78)]); i.ink(c, 2.6)


def h6(i, c):  # wild mane
    pts = []
    for k in range(22):
        a = math.radians(-210 + k * 11.4); r = 47 if k % 2 else 34
        pts.append((50 + r * math.cos(a), 46 + r * math.sin(a) * 1.02))
    i.poly(pts + [(84, 94), (66, 80), (34, 80), (16, 94)]); i.ink(c); visage(i); bangs(i, c, FR)


def h7(i, c):  # braid
    i.oval(50, 40, 33, 31); i.ink(c); visage(i); bangs(i, c, SWEEP)
    for k in range(5):
        i.oval(77 - k * 1.5, 50 + k * 10, 8 - k * .6, 6.6, 25 if k % 2 else -25); i.ink(c, 2.6)
    i.oval(70, 97, 4); i.ink('e8443c', 2)


def h8(i, c):  # undercut
    visage(i); i.blob([(24, 50), (22, 38), (30, 30), (34, 44)], k=.6); i.ink(darken(c, .4), 2.4)
    i.blob([(28, 36), (34, 14), (58, 6), (84, 18), (88, 44), (80, 60), (72, 40), (56, 34), (42, 42)], k=.7); i.ink(c); i.crescent(56, 44, 26, 230, 290, 5); i.flat(lighten(c, .75), .9)


def h9(i, c):  # afro puffs
    for x in (17, 83):
        for dx, dy in ((0, 0), (-7, 9), (7, 9), (-6, -9), (7, -8)):
            i.oval(x + dx, 26 + dy, 11); i.ink(c, 2.8)
        i.oval(x, 27, 12); i.flat(c)
    visage(i, skin='b07850', eye='c88a20'); bangs(i, c, [(75, 40), (60, 33), (50, 35), (40, 33), (25, 40)])


def h10(i, c):  # side-swept
    i.blob([(18, 44), (28, 16), (54, 9), (76, 20), (82, 46), (74, 66), (24, 66)], k=.6); i.ink(c); visage(i); bangs(i, c, [(76, 46), (70, 32), (58, 44), (44, 58), (34, 62), (24, 66)])


def h11(i, c):  # bun with needles
    i.oval(50, 13, 15, 12); i.ink(c); i.line([(24, 20), (78, 4)], 6, INK); i.line([(24, 20), (78, 4)], 3, GOLD); i.line([(76, 20), (22, 4)], 6, INK); i.line([(76, 20), (22, 4)], 3, GOLD)
    i.oval(50, 42, 31, 29); i.ink(c); visage(i); bangs(i, c, SWEEP)


def h12(i, c):  # long wavy
    i.blob([(20, 36), (32, 14), (50, 9), (68, 14), (80, 36), (90, 52), (82, 66), (94, 84), (80, 97), (20, 97), (6, 84), (18, 66), (10, 52)], k=1.0); i.ink(c); visage(i); bangs(i, c, SWEEP)


HC = ['5a3a2a', '4a62c8', 'c8402f', 'ff8ac0', '3a3450', 'ffc83a', 'a5622c', '3fb89a', '2c2024', '9aa8d8', '2a2440', 'b06ae0']
HB = ['6ab0e8', 'e8a8c8', '58b898', '8a7ae8', 'e8b048', '4a68c8', '98c068', 'e87a6a', 'f0b850', '6a5ab8', 'd8586a', '5ab8c8']
for _k, _f in enumerate((h1, h2, h3, h4, h5, h6, h7, h8, h9, h10, h11, h12)):
    R['cos_hair_%02d' % (_k + 1)] = (HB[_k], lambda i, f=_f, c=HC[_k]: f(i, c))
R['tab_hair'] = ('8a7ae8', lambda i: h4(i, 'ff8ac0'))


# --- colours ----------------------------------------------------------------
def lock(i, col):
    i.blob([(20, 8), (50, 4), (78, 12), (88, 40), (76, 70), (52, 96), (56, 70), (40, 90), (40, 62), (22, 74), (28, 44), (14, 40)], k=.7); i.ink(col, 3.4, lt=.5)
    i.blob([(38, 14), (56, 26), (58, 52), (50, 72)], False, .9); i.c.set_line_width(3); i.c.set_source_rgb(*darken(col, .5)); i.c.stroke()
    i.crescent(44, 40, 24, 215, 300, 6); i.flat(lighten(col, .85), .95)


def eye(i, col):
    i.blob([(6, 54), (24, 30), (54, 22), (84, 34), (94, 56), (76, 76), (48, 82), (22, 74)], k=.8); i.ink('ffffff', 3, dk=.12)
    i.oval(51, 52, 21, 26); i.ink(col, 3); i.oval(51, 64, 15, 12); i.flat(lighten(col, .5), .8); i.oval(51, 52, 9, 13); i.flat(INK); i.oval(43, 40, 7, 8); i.flat('ffffff'); i.oval(59, 66, 3.6); i.flat('ffffff')
    i.blob([(4, 54), (22, 26), (54, 15), (88, 30), (97, 50), (82, 37), (54, 27), (26, 38)], k=.8); i.flat(INK)


def pot(i, col):
    i.poly([(18, 40), (82, 40), (76, 92), (24, 92)]); i.ink('f4f0ff'); i.oval(50, 40, 33, 11); i.ink('d8d0ec', 3); i.oval(50, 40, 26, 7.6); i.ink(col, 1.6, shadow=False)
    i.blob([(66, 38), (76, 42), (76, 64), (71, 76), (65, 62)], k=.7); i.ink(col, 2.6); i.rrect(32, 56, 28, 24, 4); i.ink(col, 2.4, shadow=False)
    i.tube([(58, 36), (84, 6)], 6, WOOD); i.blob([(48, 42), (58, 28), (66, 34), (58, 44)], k=.6); i.ink(col, 2.4)


for n, c, b in (('starlight', 'dfe4f2', '4a4a90'), ('sakura', 'ff9ec4', '6a3a78'), ('ocean', '2f7fd6', 'a8d8f0'), ('ember', 'ff5a2c', '4a2848'), ('mint', '6fe3bd', '2a5a78'), ('royal', '8a4fe0', 'f0c8e8'), ('gold', 'ffc93c', '5a3a90'), ('void', '2a2440', 'c8a8f0'), ('cherry', '9e1f3c', 'f8c8b8'), ('sky', '8fd6ff', '3a5ab0')):
    R['cos_hc_' + n] = (b, lambda i, c=c: lock(i, c))
R['tab_haircolor'] = ('5a3a90', lambda i: (lock(i, 'ff9ec4')))
for n, c, b in (('ruby', 'ff3b5c', 'f0a0b0'), ('sun', 'ffc53a', 'e8843a'), ('ice', '8fe6ff', '4a7ad0'), ('leaf', '6fe05a', '3a8a6a'), ('violet', 'a86bff', 'd0a8f0'), ('white', 'e4e0ff', '4a4470')):
    R['cos_ec_' + n] = (b, lambda i, c=c: eye(i, c))
R['tab_eyes'] = ('4a7ad0', lambda i: eye(i, '4fd6e8'))
for n, c in (('white', 'f4f1ea'), ('black', '37334a'), ('red', 'd8323c'), ('blue', '2a72d4'), ('teal', '1fa79a'), ('green', '6d8a3a'), ('yellow', 'ffd23f'), ('orange', 'e8743b'), ('pink', 'ff8fb8'), ('violet', '7a4fe0'), ('sky', '7cc8f5'), ('brown', '7a4a2c'), ('gold', 'e0a93a'), ('mint', '9fe8cc')):
    _h, _s, _v = colorsys.rgb_to_hsv(*rgb(c)); R['cos_dye_' + n] = (colorsys.hsv_to_rgb((_h + .5) % 1, .42, .62), lambda i, c=c: pot(i, c))
R['tab_dye'] = ('6a5ad0', lambda i: pot(i, 'ff8fb8'))


# --- outfits ----------------------------------------------------------------
def robe(i, col, trim, sash, flare=10):
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); i.poly([(16, 20), (28, 22), (46, 56), (40, 74), (24, 66)]); i.ink(darken(col, .06)); i.line([(26, 66), (40, 73)], 4, trim)
    i.poly([(32, 14), (68, 14), (74, 50), (70 + flare, 94), (30 - flare, 94), (26, 50)]); i.ink(col)
    i.line([(36, 14), (56, 48)], 6, trim); i.line([(64, 14), (44, 48)], 6, trim); i.rrect(25, 48, 50, 14, 2); i.ink(sash, 2.6)


@icon('cos_yukata', back='3a4fb0')
def _(i):
    robe(i, '5a74e8', 'ffffff', 'ff8fb8', 6)
    for x, y in ((36, 76), (62, 84), (56, 70), (22, 50), (78, 48)):
        i.star(x, y, 7, 5, .55); i.flat('ffd0e4')


@icon('cos_techwear', back='5ab85a')
def _(i):
    torso(i, '34384c', 1.1, 5); i.blob([(28, 22), (34, 4), (66, 4), (72, 22), (50, 34)], k=.7); i.ink('44495f'); i.oval(50, 17, 11, 7); i.flat(INK); i.line([(50, 30), (50, 88)], 4, '7fe05a')
    for x, y in ((32, 44), (58, 44), (32, 66), (58, 66)):
        i.rrect(x, y, 13, 14, 2); i.ink('565c78', 2.2, shadow=False); i.line([(x + 2, y + 5), (x + 11, y + 5)], 2, '7fe05a')


@icon('cos_royal', back='3a5fc8')
def _(i):
    i.blob([(14, 30), (30, 14), (70, 14), (86, 30), (92, 94), (8, 94)], k=.4); i.ink('3a5fc8'); torso(i, 'fbf8f0', .9, 6)
    for y in (34, 48, 62):
        i.line([(36, y), (64, y)], 4, GOLD); i.oval(50, y, 2.6); i.flat('e8443c')
    for x in (24, 76):
        i.oval(x, 20, 11, 6); i.ink(GOLD, 2.6)
    i.poly([(38, 6), (42, 0), (50, 6), (58, 0), (62, 6), (60, 14), (40, 14)]); i.ink(GOLD, 2.4)


@icon('cos_cafe', back='c8925a')
def _(i):
    torso(i, 'fbf6ea', 1.0, 0); i.poly([(33, 16), (43, 14), (50, 34), (57, 14), (67, 16), (70, 60), (30, 60)]); i.ink('4a342c', 2.6); i.poly([(26, 58), (74, 58), (78, 92), (22, 92)]); i.ink('6a4636'); i.poly([(41, 13), (50, 19), (59, 13), (59, 25), (50, 20), (41, 25)]); i.ink('e8443c', 2.2); i.rrect(38, 66, 24, 13, 2); i.ink('85604c', 2, shadow=False)


for _n, _src, _b in (('intern', 'intern_body', 'ff86b8'), ('grill', 'grill_body', 'e86a30'), ('skylander', 'skylander_body', '58a8e8'), ('eclipse', 'eclipse_body', 'c8962c')):
    R['cos_%s_look' % _n] = (_b, NEW[_src][1])
import icons_items
for _n in ('ronin', 'shadow', 'hype', 'kolossus'):
    R['cos_%s_look' % _n] = icons_items.R['%s_body' % _n]


# --- head -------------------------------------------------------------------
@icon('cos_glasses_round', back='6ab0a0')
def _(i):
    for x in (28, 72):
        i.oval(x, 52, 21); i.c.set_line_width(13); i.c.set_source_rgb(.10, .05, .18); i.c.stroke(); i.oval(x, 52, 21); i.flat('d8f4ff', .75); i.oval(x, 52, 21); i.c.set_line_width(6.5); i.c.set_source_rgb(*rgb(GOLD)); i.c.stroke(); i.line([(x - 9, 56), (x + 5, 40)], 4.4, 'ffffff')
    i.tube([(47, 48), (50, 45), (53, 48)], 4.4, GOLD, True)


@icon('cos_shades_star', back='e85ab0')
def _(i):
    for x in (27, 73):
        i.star(x, 52, 27, 5, .56); i.ink('ffd24a', 3.4); i.star(x, 52, 18, 5, .56); i.ink('7a2ce0', 1.4, shadow=False); i.line([(x - 6, 54), (x + 3, 44)], 3.4, 'ffffff')
    i.tube([(44, 46), (56, 46)], 5, 'ffd24a')


@icon('cos_cat_ears', 'tab_head', back='7a6ae0')
def _(i):
    i.crescent(50, 86, 44, 192, 348, 9); i.ink('3a3450')
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); i.poly([(8, 48), (34, 8), (43, 62)]); i.ink('4a4468'); i.poly([(16, 46), (32, 22), (36, 54)]); i.ink('ff9ec4', 1.4, shadow=False)
    i.oval(50, 74, 7); i.ink(GOLD, 2.4)


@icon('cos_flower_crown', back='6ab868')
def _(i):
    i.oval(50, 54, 40, 22); i.c.set_line_width(12); i.c.set_source_rgb(.10, .05, .18); i.c.stroke(); i.oval(50, 54, 40, 22); i.c.set_line_width(6); i.c.set_source_rgb(*rgb('5a9a4a')); i.c.stroke()
    for x, y, c, r in ((12, 58, 'ffd24a', 11), (30, 72, 'ff8fc0', 13), (52, 76, 'ffffff', 14), (74, 71, 'ff8fc0', 13), (89, 57, 'ffd24a', 11), (50, 33, 'ff8fc0', 9), (24, 38, 'ffffff', 8), (76, 38, 'ffffff', 8)):
        i.star(x, y, r, 5, .68); i.ink(c, 2.4); i.oval(x, y, r * .28); i.flat('ff8a3c' if c != 'ffd24a' else 'c85a2c')


@icon('cos_headphones', back='4f6ae0')
def _(i):
    i.crescent(50, 58, 36, 182, 358, 13); i.ink('ffffff')
    for x in (4, 74):
        i.rrect(x, 46, 22, 38, 9); i.ink('ff5a8a'); i.rrect(x + (15 if x < 50 else -1), 50, 8, 30, 4); i.ink('3a3450', 2)
    note(i, 50, 66, .7, 'ffe27a')


@icon('cos_mask_fox', back='c83a3a')
def _(i):
    i.poly([(14, 8), (38, 28), (62, 28), (86, 8), (88, 46), (74, 70), (50, 94), (26, 70), (12, 46)]); i.ink('fffaf2'); i.poly([(18, 16), (32, 30), (20, 42)]); i.flat('e8443c'); i.poly([(82, 16), (68, 30), (80, 42)]); i.flat('e8443c')
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); i.blob([(7, 52), (18, 42), (30, 42), (20, 53)], k=.6); i.flat(INK); i.line([(12, 66), (26, 62)], 3, 'e8443c'); i.line([(12, 74), (22, 71)], 3, 'e8443c')
    i.star(50, 36, 7, 4, .4); i.flat('e8443c'); i.poly([(45, 82), (55, 82), (50, 90)]); i.flat(INK)


@icon('cos_crown_tiny', back='8a4ad0')
def _(i):
    i.poly([(18, 74), (10, 30), (32, 50), (50, 16), (68, 50), (90, 30), (82, 74)]); i.ink('ffd24a'); i.rrect(16, 70, 68, 15, 3); i.ink('ffc02c')
    for x, y, c in ((10, 28, 'ff5a8a'), (50, 14, '6fd0ff'), (90, 28, 'ff5a8a')):
        i.oval(x, y, 6.5); i.ink(c, 2.4)
    i.oval(50, 78, 5); i.ink('e8443c', 2); i.oval(32, 78, 3.4); i.ink('6fd0ff', 1.8); i.oval(68, 78, 3.4); i.ink('6fd0ff', 1.8)


@icon('cos_horns_neon', back='2c2460')
def _(i):
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); p = [(8, 82), (22, 74), (34, 56), (36, 36), (28, 12), (44, 32), (46, 58), (36, 80), (18, 92)]
            i.glow(34, 46, 36, 'ff4ad8', .7); i.blob(p, k=.7); i.ink('ff4ad8'); i.line([(20, 82), (36, 66), (41, 44), (36, 26)], 3.4, 'ffd8f8', True)


@icon('cos_halo_gold', back='5aa0e8')
def _(i):
    i.glow(50, 40, 48, 'fff6c0', .8); i.oval(50, 36, 38, 15); i.c.set_line_width(17); i.c.set_source_rgb(.10, .05, .18); i.c.stroke(); i.oval(50, 36, 38, 15); i.c.set_line_width(10); i.c.set_source_rgb(*rgb('ffd24a')); i.c.stroke(); i.oval(50, 34, 38, 14); i.c.set_line_width(3); i.c.set_source_rgb(*rgb('fffbe0')); i.c.stroke()
    for sx, r in ((-1, -50), (1, 50)):
        feather(i, 50 + sx * 20, 76, r, .7)


R['cos_grill_hat'] = NEW['grill_head']


# --- backs ------------------------------------------------------------------
def wings(i, col, tip, n=5):
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1)
            for k in range(n):
                with i:
                    i.c.translate(8, 58); i.c.rotate(math.radians(112 - k * 19)); i.c.scale(1, 1.0 - .07 * k + (.0 if k else -.2)); i.blob([(0, 0), (-8, -22), (-5, -42), (0, -50 + k), (6, -42), (8, -22)], k=.7); i.ink(col, 2.8); i.blob([(-5, -38), (0, -49 + k), (6, -38), (0, -32)], k=.7); i.flat(tip)
    i.oval(50, 58, 6); i.ink(GOLD, 2.4)


@icon('cos_wings_feather', 'tab_back', back='4f9ae8')
def _(i):
    wings(i, 'ffffff', '9fe0ff')


@icon('cos_wings_neon', back='241c5a')
def _(i):
    i.glow(50, 50, 48, '7a5aff', .6)
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1)
            for p, c in (([(6, 52), (30, 6), (44, 10), (24, 50)], '4ff0ff'), ([(6, 58), (46, 34), (47, 50), (20, 64)], 'ff5ad8'), ([(6, 64), (38, 72), (28, 92), (10, 76)], '4ff0ff')):
                i.poly(p); i.ink('1c1446', 2); i.poly(p); i.c.set_line_width(4); i.c.set_source_rgb(*rgb(c)); i.c.stroke()


@icon('cos_wings_paper', back='e87a5a')
def _(i):
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); i.poly([(4, 62), (18, 12), (32, 44)]); i.ink('ffffff'); i.poly([(4, 62), (32, 44), (48, 22), (42, 66)]); i.ink('e4dcf4'); i.poly([(4, 62), (42, 66), (28, 90)]); i.ink('ffffff'); i.line([(4, 62), (32, 44)], 2, '9a8fc0')


@icon('cos_cape_star', back='6a5ae0')
def _(i):
    i.blob([(28, 16), (72, 16), (90, 88), (70, 82), (50, 94), (30, 82), (10, 88)], k=.4); i.ink('2c2c78')
    for x, y, r in ((34, 40, 6), (62, 34, 8), (50, 60, 9), (28, 68, 6), (72, 66, 6), (48, 78, 4)):
        i.star(x, y, r, 5, .5); i.flat('ffe27a')
    i.rrect(24, 10, 52, 11, 5); i.ink(GOLD); i.oval(50, 16, 6); i.ink('e8443c', 2.2)


@icon('cos_frog_pack', back='f0b048')
def _(i):
    i.blob([(18, 52), (22, 34), (50, 26), (78, 34), (82, 52), (78, 84), (50, 92), (22, 84)], k=.6); i.ink('6fc84a')
    for x in (30, 70):
        i.oval(x, 26, 14); i.ink('6fc84a'); i.oval(x, 25, 8); i.ink('ffffff', 1.6, dk=.1, shadow=False); i.oval(x, 26, 4.4); i.flat(INK); i.oval(x - 2, 23, 1.7); i.flat('ffffff')
    i.line([(28, 54), (50, 62), (72, 54)], 4, INK, True); i.rrect(34, 68, 32, 17, 4); i.ink('a8e87a', 2.4, shadow=False); i.oval(24, 56, 4.4, 3); i.flat('ff9a9a'); i.oval(76, 56, 4.4, 3); i.flat('ff9a9a')


@icon('cos_sword_huge', back='7a86a8')
def _(i):
    with i:
        i.xf(0, 0, 40, 1.05); i.poly([(36, 4), (64, 14), (64, 66), (36, 66)]); i.ink('d4def0'); i.poly([(56, 14), (64, 14), (64, 66), (56, 66)]); i.flat('8a9ac0'); i.rrect(26, 64, 48, 8, 2); i.ink(GOLD); i.rrect(45, 72, 10, 24, 3); i.ink('8a2c3c')
        for y in (28, 44):
            i.oval(47, y, 3.4); i.flat('6a7aa0')


@icon('cos_balloon_bunch', back='7ac8f0')
def _(i):
    for x, y in ((28, 34), (50, 24), (72, 34), (40, 48), (62, 48)):
        i.line([(x, y), (50, 96)], 2.6, INK, a=.8)
    for x, y, c in ((26, 32, 'ff5a7a'), (74, 32, '5a8aff'), (50, 22, 'ffd24a'), (38, 48, '6fd86a'), (63, 48, 'ff8fd0')):
        i.oval(x, y, 15, 17.5); i.ink(c, 2.8); i.oval(x - 5, y - 7, 3, 5, 25); i.flat('ffffff', .85)
    i.oval(50, 94, 4); i.ink('e8443c', 2)


# --- auras ------------------------------------------------------------------
def aura(i, col, draw):
    i.oval(50, 88, 34, 8); i.c.set_line_width(4); i.c.set_source_rgba(*rgb(col), .9); i.c.stroke()
    i.glow(50, 52, 46, col, .55)
    i.blob([(36, 88), (34, 56), (40, 42), (60, 42), (66, 56), (64, 88)], k=.5); i.ink('3a3068'); i.oval(50, 30, 13); i.ink('3a3068')
    for x, y, s in ((16, 26, 1.0), (84, 20, .8), (14, 62, .8), (86, 54, 1.05), (30, 82, .7), (72, 80, .75), (50, 8, .7)):
        with i:
            i.c.translate(x, y); i.c.scale(s, s); draw(i)


def _petal(i):
    i.blob([(0, -12), (9, -4), (5, 10), (0, 6), (-5, 10), (-9, -4)], k=.9); i.ink('ffb7c5', 2.4, shadow=False)


def _coin(i):
    coin(i, 0, 0, 10)


def _star(i):
    star5(i, 0, 0, 12, 'c8d8ff', 2.2)


def _bolt(i):
    i.poly([(2, -14), (-8, 3), (-1, 3), (-4, 14), (9, -4), (2, -4)]); i.ink('a8f4ff', 2.4, shadow=False)


def _smoke(i):
    i.blob([(0, -14), (6, -4), (10, 4), (2, 12), (-9, 8), (-8, -2)], k=1); i.ink('8a4aff', 2.4, shadow=False)


def _pow(i):
    i.poly([(0, -20), (6, 4), (0, 12), (-6, 4)]); i.ink('ffe27a', 2.2, shadow=False)


def _ink(i):
    i.blob([(0, -12), (7, 2), (4, 10), (-4, 10), (-7, 2)], k=.8); i.ink('f0ecff', 2.4, shadow=False)


for n, c, b, f in (('petals', 'ffb7c5', 'd8709a', _petal), ('notes', 'ffe45c', '3a9ac8', lambda i: note(i, 0, 8, .55, 'ffe45c')), ('snow', 'dff2ff', '4a80c8', lambda i: snow(i, 0, 0, 11, 'ffffff', 3)), ('embers', 'ff7a3c', '8a3040', lambda i: flame(i, 0, 0, .36, 'ff8a2c')),
                   ('coins', 'ffcf4d', '6a5ab0', _coin), ('stars', '9fb8ff', '3a3a98', _star), ('lightning', '8fe8ff', '4a4ac0', _bolt), ('shadow', '7a3cff', '3a2468', _smoke), ('power', 'ffe27a', 'd88a28', _pow), ('ink', 'e8e4ff', '4a4470', _ink)):
    R['cos_aura_' + n] = (b, lambda i, c=c, f=f: aura(i, c, f))
R['tab_aura'] = R['cos_aura_stars']


# --- pets -------------------------------------------------------------------
def eyes(i, y, dx=12, r=4.6, x=50, col=INK):
    for sx in (-1, 1):
        i.oval(x + sx * dx, y, r, r * 1.35); i.flat(col); i.oval(x + sx * dx - r * .35, y - r * .5, r * .42); i.flat('ffffff')
        i.oval(x + sx * dx * 1.75, y + r * 2, r * .95, r * .55); i.flat('ff9aa8')


@icon('cos_pet_mochi', 'tab_pet', back='f090b0')
def _(i):
    i.blob([(10, 74), (18, 42), (50, 24), (82, 42), (90, 74), (72, 88), (28, 88)], k=.8); i.ink('fff8f4')
    for sx in (-1, 1):
        i.line([(50 + sx * 12 - 6, 58), (50 + sx * 12, 62), (50 + sx * 12 + 6, 58)], 4, INK, True); i.oval(50 + sx * 25, 67, 5, 3); i.flat('ff9aa8')
    i.line([(46, 69), (50, 72), (54, 69)], 3, INK, True); i.blob([(50, 28), (38, 14), (52, 18), (64, 8), (62, 24)], k=.7); i.ink('6fc84a', 2.6); i.line([(74, 26), (82, 26), (74, 36), (82, 36)], 3.4, 'ffffff'); i.line([(86, 12), (94, 12), (86, 21), (94, 21)], 3, 'ffffff')


@icon('cos_pet_sprout', back='88c858')
def _(i):
    i.tube([(50, 42), (50, 22)], 5, '5a9a3a')
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 22); i.c.scale(sx, 1); i.blob([(0, 2), (12, -16), (34, -14), (28, 4), (12, 8)], k=.8); i.ink('8ae05a')
    i.blob([(18, 66), (26, 42), (74, 42), (82, 66), (70, 90), (30, 90)], k=.7); i.ink('e8c890'); eyes(i, 64); i.line([(45, 74), (50, 77), (55, 74)], 3, INK, True)


@icon('cos_pet_owlet', back='6a6ac8')
def _(i):
    i.poly([(22, 34), (20, 10), (42, 22), (58, 22), (80, 10), (78, 34)]); i.ink('8a6a58'); i.blob([(16, 56), (24, 28), (50, 20), (76, 28), (84, 56), (72, 88), (28, 88)], k=.8); i.ink('a88468'); i.blob([(32, 64), (50, 56), (68, 64), (64, 86), (36, 86)], k=.7); i.ink('f4e4cc', 2, shadow=False)
    for x in (35, 65):
        i.oval(x, 44, 15); i.ink('ffffff', 2.8, dk=.1); i.oval(x, 45, 8); i.flat('ffb02c'); i.oval(x, 45, 4.6); i.flat(INK); i.oval(x - 3, 41, 2); i.flat('ffffff')
    i.poly([(45, 52), (55, 52), (50, 62)]); i.ink('ff9a2c', 2.2); i.line([(20, 44), (12, 60)], 2.6, GOLD)


@icon('cos_pet_ember', back='d8482c')
def _(i):
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); i.poly([(20, 48), (46, 26), (46, 52), (38, 50), (32, 64)]); i.ink('ffb84a'); i.poly([(10, 30), (18, 6), (24, 34)]); i.ink('fff0d0', 2.6)
    i.blob([(20, 50), (28, 28), (50, 20), (72, 28), (80, 50), (72, 86), (28, 86)], k=.7); i.ink('ff6a3c'); i.blob([(36, 66), (50, 60), (64, 66), (62, 84), (38, 84)], k=.6); i.ink('ffe0a0', 2, shadow=False); eyes(i, 46, 13, 5.4); i.line([(42, 57), (50, 60), (58, 57)], 3, INK, True); i.poly([(54, 58), (59, 58), (56, 63)]); i.flat('ffffff')


@icon('cos_pet_kolossling', back='a89ac8')
def _(i):
    i.blob([(14, 60), (18, 32), (50, 16), (82, 32), (86, 60), (76, 90), (24, 90)], k=.5); i.ink('f2ecde'); i.line([(62, 20), (56, 32), (66, 40), (60, 50)], 5, 'b8862c'); i.line([(62, 20), (56, 32), (66, 40), (60, 50)], 2.6, 'ffd24a')
    eyes(i, 56, 14, 5.4, col='c8861c'); i.line([(28, 44), (40, 48)], 4.4, INK); i.line([(72, 44), (60, 48)], 4.4, INK); i.line([(43, 71), (50, 68), (57, 71)], 3.4, INK, True); i.poly([(30, 18), (38, 6), (46, 14), (54, 4), (60, 14)]); i.ink('6fa84a', 2.4)


# --- mounts -----------------------------------------------------------------
@icon('cos_mount_stag', 'tab_mount', back='5a9a6a')
def _(i):
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(sx, 1); i.tube([(10, 36), (22, 24), (24, 6)], 5, GOLD, True); i.tube([(21, 24), (38, 20), (42, 6)], 5, GOLD, True); i.blob([(18, 44), (38, 36), (32, 52)], k=.7); i.ink('b8742c')
    i.blob([(28, 44), (50, 32), (72, 44), (66, 70), (58, 92), (42, 92), (34, 70)], k=.6); i.ink('d8923c'); i.oval(50, 86, 8, 5); i.flat(INK)
    for x in (37, 63):
        i.oval(x, 56, 4.4, 5.6); i.flat('7ff0ff'); i.oval(x - 1, 54, 1.6); i.flat('ffffff')
    i.star(50, 45, 7, 4, .4); i.flat('fff0b0')


@icon('cos_mount_swan', back='5ab0d8')
def _(i):
    i.line([(4, 88), (28, 84), (52, 88), (76, 84), (96, 88)], 5, 'ffffff', True, .8); i.blob([(18, 62), (44, 56), (84, 44), (94, 58), (80, 82), (34, 84)], k=.7); i.ink('ffffff'); i.blob([(44, 62), (66, 50), (88, 50), (76, 70), (54, 74)], k=.7); i.ink('dfe6fa', 2.6)
    i.tube([(26, 66), (18, 46), (32, 34), (30, 18)], 12, 'ffffff', True); i.oval(29, 18, 11); i.ink('ffffff'); i.poly([(20, 17), (4, 22), (20, 26)]); i.ink('ff9a2c', 2.6); i.oval(27, 15, 2.4); i.flat(INK); i.poly([(26, 5), (30, 0), (35, 5), (40, 1), (39, 9), (27, 9)]); i.ink(GOLD, 2)


@icon('cos_mount_broom', back='5a3ab8')
def _(i):
    i.oval(78, 20, 13); i.flat('ffe9a8'); i.tube([(94, 26), (40, 60)], 7, WOOD); i.poly([(46, 48), (54, 62), (30, 92), (4, 86), (14, 62)]); i.ink('ffc85a')
    for a, b in (((40, 60), (22, 86)), ((34, 58), (12, 78))):
        i.line([a, b], 2.6, 'a8702c')
    i.poly([(42, 46), (52, 42), (60, 56), (52, 64)]); i.ink('e8443c', 2.6); i.spark(20, 24, 9); i.spark(48, 18, 6)


@icon('cos_mount_cloud', back='58a8f0')
def _(i):
    for x, y, r in ((24, 60, 19), (76, 60, 19), (50, 46, 25), (40, 68, 18), (62, 68, 18)):
        i.oval(x, y, r); i.ink('ffffff', 3.4)
    for x, y, r in ((24, 60, 17), (76, 60, 17), (50, 47, 23), (42, 67, 16), (60, 67, 16)):
        i.oval(x, y, r); i.flat('ffffff')
    i.blob([(10, 66), (50, 78), (90, 66), (74, 80), (28, 80)], k=.6); i.flat('c8d8fa'); eyes(i, 54, 11, 4.4); i.line([(46, 63), (50, 66), (54, 63)], 3, INK, True)
