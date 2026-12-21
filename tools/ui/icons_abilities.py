"""Ability, status, class and system icons."""
import math
from iconkit import *

R = {}


def icon(name, back):
    def d(f):
        R[name] = (back, f)
        return f
    return d


WOOD, STEEL, BRZ, GOLD, BONE, SKIN = '9a6a3c', 'c9d4e2', 'c48a4a', 'f0be4c', 'efe6d2', 'e0aa7c'


# --- shared motifs ---------------------------------------------------------
def coin(i, x, y, r, col=GOLD):
    i.oval(x, y, r); i.ink(col, 2.4)
    i.oval(x, y, r * .72); i.c.set_line_width(r * .1); i.c.set_source_rgb(*darken(col, .45)); i.c.stroke()
    i.poly([(x - r * .3, y + r * .32), (x, y - r * .42), (x + r * .3, y + r * .32)]); i.flat(darken(col, .45))


def flame(i, x, y, s, col, core='ffe9a0'):
    with i:
        i.c.translate(x, y); i.c.scale(s, s)
        i.blob([(0, -38), (9, -18), (22, -4), (20, 18), (0, 30), (-20, 18), (-20, 0), (-10, -8), (-8, -22)]); i.ink(col, 3)
        i.blob([(2, -12), (9, 4), (10, 16), (0, 25), (-10, 16), (-7, 4)]); i.flat(core, .92)


def boot(i, col, x=0, y=0, s=1.0, rot=0, sole='2c2430'):
    with i:
        i.xf(x, y, rot, s)
        i.poly([(34, 16), (58, 16), (58, 50), (80, 60), (86, 74), (34, 74)]); i.ink(col)
        i.rrect(31, 72, 58, 9, 3); i.ink(sole, 2.5)


def skull(i, x, y, s, col=BONE):
    with i:
        i.c.translate(x, y); i.c.scale(s, s)
        i.blob([(-22, -8), (-16, -26), (0, -32), (16, -26), (22, -8), (18, 8), (10, 13), (10, 24), (-10, 24), (-10, 13), (-18, 8)], k=.8); i.ink(col)
        for sx in (-1, 1):
            i.oval(sx * 9, -5, 6.2, 7); i.flat('1a1020')
        i.poly([(0, 3), (3.5, 10), (-3.5, 10)]); i.flat('1a1020')
        for q in (-4, 1, 6):
            i.line([(q - 1, 16), (q - 1, 23)], 1.6, '1a1020')


def staff(i, a, b, head=None):
    i.tube([a, b], 7, WOOD)
    if head:
        i.oval(*a, 7); i.ink(head, 2.6)


def fist(i, x, y, s, col=SKIN, flip=1):
    with i:
        i.c.translate(x, y); i.c.scale(s * flip, s)
        i.rrect(-18, -14, 34, 32, 9); i.ink(col)
        for k in range(4):
            i.rrect(-20 + k * 9.4, -20, 9.4, 18, 4.4); i.ink(col, 1.8)
        i.rrect(-20, -3, 22, 10, 5); i.ink(lighten(col, .1), 2)


def figure(i, joints, col, w=8.5, head=(50, 20)):
    """Dancer pictogram out of limbs."""
    for limb in joints:
        i.tube(limb, w, col, True, 3)
    i.oval(*head, 9.5); i.ink(col, 3)


def snow(i, x, y, r, col='e6f8ff', w=2.6):
    for k in range(6):
        a = k * math.pi / 3
        e = (x + r * math.cos(a), y + r * math.sin(a))
        i.line([(x, y), e], w, col)
        for s in (-.5, .5):
            m = (x + r * .62 * math.cos(a), y + r * .62 * math.sin(a))
            i.line([m, (m[0] + r * .3 * math.cos(a + s * 1.8), m[1] + r * .3 * math.sin(a + s * 1.8))], w * .8, col)


def note(i, x, y, s, col, double=False):
    with i:
        i.c.translate(x, y); i.c.scale(s, s)
        i.line([(6, 0), (6, -30)], 9, darken(col, .8)); i.line([(6, 0), (6, -30)], 4.4, col)
        if double:
            i.poly([(4, -34), (32, -40), (32, -30), (4, -24)]); i.ink(col, 2.4)
            i.line([(30, -4), (30, -34)], 9, darken(col, .8)); i.line([(30, -4), (30, -34)], 4.4, col)
            i.oval(23, -3, 9, 7, -20); i.ink(col, 2.6)
        else:
            i.blob([(4, -32), (18, -24), (17, -10), (12, -18), (4, -22)]); i.ink(col, 2.4)
        i.oval(-1, 1, 9, 7, -20); i.ink(col, 2.6)


def baggie(i, col, content):
    i.poly([(22, 26), (78, 26), (84, 88), (16, 88)]); i.ink('c9d8e8', 3, a=.42)
    content()
    i.rrect(18, 17, 64, 12, 4); i.ink(col)
    i.line([(24, 23), (76, 23)], 1.8, lighten(col, .6))
    i.line([(27, 36), (24, 80)], 3, 'ffffff', a=.55)


# --- classes ---------------------------------------------------------------
@icon('class_vagabond', 'a5834f')
def _(i):
    i.rays('ffe2a8', 12)
    staff(i, (14, 84), (84, 26))
    i.blob([(72, 34), (88, 46), (90, 68), (72, 80), (52, 72), (50, 50), (62, 38)], k=.9); i.ink('b5473a')
    i.blob([(70, 36), (54, 22), (50, 32), (62, 40)]); i.ink('d2604c', 2.6); i.blob([(70, 36), (86, 20), (92, 30), (78, 40)]); i.ink('d2604c', 2.6)
    for x, y in ((64, 54), (78, 52), (70, 66), (60, 68), (82, 66)):
        i.oval(x, y, 2.8); i.flat('ffe9c0')


@icon('class_samurai', 'b8362f')
def _(i):
    i.oval(50, 46, 30); i.flat('ff9b6b', .55)
    i.poly([(20, 60), (28, 34), (50, 22), (72, 34), (80, 60)]); i.ink('30344c')
    i.poly([(12, 62), (88, 62), (96, 76), (4, 76)]); i.ink('40465f')
    i.blob([(50, 40), (30, 26), (18, 6), (40, 22), (50, 28), (60, 22), (82, 6), (70, 26)], k=.8); i.ink(GOLD)
    i.oval(50, 40, 7); i.ink('d9443a', 2.4)


@icon('class_crackhead', '6fa53a')
def _(i):
    i.rays('e6ffb0', 9, seed=.3)
    i.oval(46, 50, 31, 33); i.ink('d9c08a')
    i.poly([(14, 42), (20, 18), (46, 8), (74, 18), (80, 42)]); i.ink('6a4f73')
    i.rrect(11, 36, 71, 11, 5); i.ink('8a6a96')
    for x, r in ((33, 11), (61, 8)):
        i.oval(x, 58, r); i.ink('ffffff', 2.6, dk=.12); i.oval(x + 2, 57, r * .28); i.flat('180f1c')
    i.line([(32, 76), (40, 72), (47, 77), (54, 72), (62, 76)], 4, '3a2230')
    i.spark(84, 22, 9, 'd6ff80')


@icon('class_dancer', '23a7bd')
def _(i):
    i.rays('c8fbff', 12)
    figure(i, [[(50, 32), (50, 56)], [(50, 36), (30, 28), (20, 10)], [(50, 36), (70, 46), (86, 32)], [(50, 56), (34, 68), (36, 90)], [(50, 56), (70, 62), (80, 84)]], 'fdf6e4')
    note(i, 14, 62, .55, 'ff7ad0')


@icon('class_wizard', '6a3fc4')
def _(i):
    i.glow(50, 56, 44, 'b98bff', .5)
    i.blob([(8, 66), (32, 56), (68, 56), (92, 66), (66, 76), (34, 76)]); i.ink('3a2768')
    i.poly([(26, 62), (42, 26), (62, 8), (80, 16), (64, 24), (74, 62)]); i.ink('4c3390')
    i.poly([(28, 57), (31, 49), (70, 49), (73, 57), (74, 62), (26, 62)]); i.ink(GOLD, 2.4)
    for x in (36, 64):
        i.oval(x, 80, 5, 4); i.flat('f7e27a')
    coin(i, 50, 88, 9)


# --- shared ----------------------------------------------------------------
@icon('potion', 'a8322c')
def _(i):
    i.glow(50, 60, 40, 'ff7a66', .5)
    i.blob([(41, 34), (59, 34), (62, 46), (78, 66), (70, 86), (30, 86), (22, 66), (38, 46)], k=.9); i.ink('dfe9ee', 3.4, a=.65)
    i.blob([(27, 60), (50, 56), (73, 60), (75, 70), (67, 82), (33, 82), (25, 70)], k=.8); i.ink('e2453c', 0, shadow=False)
    i.rrect(40, 16, 20, 16, 4); i.ink('a87447'); i.rrect(36, 29, 28, 8, 3); i.ink(BRZ, 2.4)
    i.oval(38, 66, 4, 8, 20); i.flat('ffffff', .6); i.oval(58, 72, 3); i.flat('ffc9bd', .8)


@icon('tonic', '2d5fb0')
def _(i):
    i.glow(50, 58, 40, '7ab4ff', .5)
    i.poly([(42, 34), (58, 34), (58, 44), (74, 52), (74, 86), (26, 86), (26, 52), (42, 44)]); i.ink('dfe9ee', 3.4, a=.65)
    i.poly([(30, 60), (70, 60), (70, 82), (30, 82)]); i.ink('4a8cf0', 0, shadow=False)
    i.rrect(40, 14, 20, 20, 3); i.ink('d9dde2')
    i.star(50, 71, 9, 4, .3); i.flat('e4f1ff'); i.line([(33, 56), (33, 80)], 3, 'ffffff', a=.55)


# --- vagabond --------------------------------------------------------------
@icon('staff_crack', 'a8782f')
def _(i):
    staff(i, (22, 14), (66, 62), None)
    i.star(68, 66, 27, 8, .5, 10); i.ink('ffcf5a'); i.star(68, 66, 14, 8, .5, 10); i.flat('fffbe6')


@icon('low_sweep', '8f7a35')
def _(i):
    i.crescent(50, 30, 44, 160, 20, 20); i.ink('ffe19a', 2.6)
    staff(i, (14, 62), (88, 82))
    i.line([(10, 92), (90, 92)], 3, 'ffe9bd', a=.6)


@icon('skull_knock', '9c4d24')
def _(i):
    skull(i, 46, 62, 1.12)
    i.tube([(90, 8), (62, 32)], 8, WOOD)
    for a, b in (((40, 24), (34, 12)), ((26, 32), (14, 24)), ((55, 24), (55, 10))):
        i.line([a, b], 4, 'ffe08a')


@icon('sling_stone', '6f6a60')
def _(i):
    for k, y in enumerate((36, 50, 64)):
        i.line([(8 + k * 4, y + 22), (40 + k * 3, y - 4)], 4, 'fff1d0', a=.35 + .15 * k)
    i.blob([(52, 22), (74, 20), (88, 38), (80, 60), (58, 64), (42, 46)], k=.8); i.ink('b3a893')
    i.line([(60, 34), (68, 42), (66, 52)], 2.6, '5b5348')


@icon('second_wind', '3f8a4a')
def _(i):
    for y, w, r in ((36, 60, 11), (54, 74, 13), (72, 50, 9)):
        x = 12 + w
        i.tube([(12, y), (x - 14, y), (x, y - r * .3), (x - 2, y - r * 1.4), (x - 12, y - r * 1.1)], 6, 'd9ffd6', True)
    i.poly([(72, 62), (80, 62), (80, 70), (88, 70), (88, 78), (80, 78), (80, 86), (72, 86), (72, 78), (64, 78), (64, 70), (72, 70)]); i.ink('6fe07a', 2.6)


@icon('road_dust', '9a7448')
def _(i):
    for x, y, r, c in ((28, 56, 19, 'cba878'), (72, 54, 20, 'cba878'), (50, 42, 23, 'e2c598'), (40, 70, 17, 'b8925f'), (64, 72, 16, 'b8925f')):
        i.oval(x, y, r); i.ink(c, 2.6)
    for x, y in ((14, 24), (50, 10), (84, 22), (90, 80), (12, 84)):
        i.star(x, y, 6, 4, .4); i.flat('fff0cf')


@icon('stubborn', '8c6a34')
def _(i):
    i.poly([(50, 8), (86, 20), (82, 58), (50, 92), (18, 58), (14, 20)]); i.ink('b98a4a')
    i.poly([(50, 18), (76, 27), (73, 54), (50, 80), (27, 54), (24, 27)]); i.ink('7a5a34', 1.5, shadow=False)
    # a donkey, naturally
    i.poly([(38, 40), (32, 20), (44, 34), (56, 34), (68, 20), (62, 40), (60, 64), (54, 72), (46, 72), (40, 64)]); i.ink('d8c7a6', 2.6)
    for x in (45, 55):
        i.oval(x, 47, 2.4); i.flat('20141c')
    i.oval(47, 66, 1.6); i.flat('20141c'); i.oval(53, 66, 1.6); i.flat('20141c')


# --- samurai ---------------------------------------------------------------
def blade(i, x=0, y=0, rot=0, s=1.0, col=STEEL):
    with i:
        i.xf(x, y, rot, s)
        i.poly([(46, 6), (54, 14), (54, 66), (46, 66)]); i.ink(col, 2.8)
        i.line([(50.5, 14), (50.5, 64)], 1.2, darken(col, .4))
        i.rrect(38, 65, 24, 5, 2); i.ink(GOLD, 2.4)
        i.rrect(46, 70, 8, 23, 2.5); i.ink('3a2f4a', 2.6)
        for q in (74, 80, 86):
            i.line([(47, q), (53, q + 3)], 1.6, 'e0cfae')


@icon('first_cut', 'a83a34')
def _(i):
    i.poly([(8, 90), (50, 42), (94, 6), (62, 58)]); i.ink('ffe4dc', 2.4)
    blade(i, 6, 6, 45, .82)


@icon('crosswind', 'b04a3c')
def _(i):
    i.crescent(6, 96, 66, -82, -8, 15); i.ink('ffd9cc', 2.4)
    i.crescent(94, 96, 66, 188, 262, 15); i.ink('ff9d88', 2.4)
    i.spark(50, 47, 17)


@icon('falling_petal', 'c05a80')
def _(i):
    i.line([(92, 6), (10, 74)], 5, 'fff2f4', a=.8)
    for x, y, r, s in ((62, 34, 30, 1.0), (34, 56, -25, .85), (66, 72, 70, .95), (22, 26, 10, .6)):
        with i:
            i.c.translate(x, y); i.c.rotate(math.radians(r)); i.c.scale(s, s)
            i.blob([(0, -18), (12, -8), (12, 8), (0, 18), (-12, 8), (-12, -8)], k=.9); i.ink('ffb3c8', 2.6)
            i.poly([(-4, -20), (0, -11), (4, -20)]); i.flat('8c3658')
            i.line([(0, -6), (0, 12)], 1.4, 'd96a92')


@icon('dawn_draw', 'c96a24')
def _(i):
    i.rays('fff0b8', 16, 50, 62, .3)
    i.c.save(); i.c.rectangle(0, 0, 100, 63); i.c.clip(); i.oval(50, 62, 27); i.ink('ffd45e', 2.6); i.c.restore()
    i.poly([(2, 66), (98, 58), (98, 62), (40, 70)]); i.ink('ffffff', 2.4, dk=.1)
    i.rrect(4, 70, 90, 3, 1); i.flat('5a2412', .8)
    i.rrect(16, 78, 68, 3, 1); i.flat('5a2412', .6)


@icon('wide_moon', '3d4f86')
def _(i):
    i.glow(50, 50, 48, 'a9c8ff', .4)
    i.crescent(50, 50, 32, -60, 250, 19); i.ink('dfeaff', 2.8)
    blade(i, 6, 4, 35, .56)


@icon('crane_step', '56788f')
def _(i):
    for y in (30, 46, 62):
        i.line([(4, y + 8), (30, y)], 3.4, 'ffffff', a=.5)
    i.blob([(30, 58), (44, 40), (66, 38), (76, 50), (60, 64), (42, 66)], k=.8); i.ink('f6f4ee')
    i.poly([(40, 48), (18, 20), (50, 30), (62, 42)]); i.ink('dfe6ec', 2.6)
    i.tube([(70, 46), (78, 32), (74, 20)], 5, 'f6f4ee', True); i.oval(74, 18, 6); i.ink('e2453c', 2.4)
    i.poly([(79, 15), (95, 18), (79, 21)]); i.ink('3a3440', 2)
    i.line([(54, 66), (50, 80), (58, 92)], 3, '30242c'); i.line([(60, 64), (72, 74), (68, 90)], 3, '30242c')


@icon('still_water', '2f7fa8')
def _(i):
    for r, a in ((40, .45), (29, .7), (18, 1)):
        i.oval(50, 70, r, r * .36); i.c.set_line_width(4); i.c.set_source_rgba(*rgb('bfeeff'), a); i.c.stroke()
    i.blob([(50, 10), (62, 34), (64, 48), (50, 58), (36, 48), (38, 34)], k=.7); i.ink('7fd6ff')
    i.oval(44, 44, 3, 6, 15); i.flat('ffffff', .8)


# --- crackhead -------------------------------------------------------------
def pipe(i, x=0, y=0, rot=0, s=1.0, col='b8dbe0'):
    with i:
        i.xf(x, y, rot, s)
        i.tube([(14, 62), (56, 62)], 9, col); i.oval(68, 58, 17); i.ink(col, 3)
        i.oval(68, 50, 9, 4); i.flat('3a2a2a'); i.oval(68, 66, 9, 5); i.flat('e9ffb0', .75)


@icon('pipe_smack', '6d9a35')
def _(i):
    pipe(i, -2, -4, 38, .95)
    i.star(76, 78, 21, 8, .5); i.ink('eaff8a', 2.8)
    for a, b in (((8, 40), (20, 14)), ((22, 48), (34, 24))):
        i.line([a, b], 4, 'f4ffd0', a=.6)


@icon('nail_encore', '7f8a2c')
def _(i):
    fist(i, 60, 58, 1.25)
    for k, y in enumerate((30, 50, 70)):
        i.line([(6, y), (28, y)], 5, 'f3ffb8', a=.9 - .2 * k)
    i.star(86, 24, 11, 6, .45); i.ink('ffe45c', 2.4)


@icon('flail', '5f8f3f')
def _(i):
    for k in range(6):
        a = math.radians(k * 60 + 10)
        i.tube([(50, 50), (50 + 20 * math.cos(a + .35), 50 + 20 * math.sin(a + .35)), (50 + 36 * math.cos(a), 50 + 36 * math.sin(a))], 7, 'dbe9a0' if k % 2 else SKIN, True, 2.6)
        i.oval(50 + 38 * math.cos(a), 50 + 38 * math.sin(a), 7); i.ink(SKIN, 2.2)
    i.oval(50, 50, 15); i.ink('6a4f73')
    i.oval(45, 48, 4); i.flat('ffffff'); i.oval(56, 48, 5.4); i.flat('ffffff'); i.oval(46, 48, 1.4); i.flat('000000'); i.oval(55, 49, 1.4); i.flat('000000')


@icon('glimmer_rock', '1f8a9c')
def _(i):
    i.glow(50, 54, 46, '7ff0ff', .7)
    i.poly([(28, 84), (18, 54), (34, 26), (52, 44), (48, 86)]); i.ink('6fdcf0')
    i.poly([(44, 88), (46, 36), (62, 10), (78, 38), (76, 80)]); i.ink('a8f6ff')
    i.poly([(62, 10), (64, 84), (44, 88), (46, 36)]); i.flat('ffffff', .28)
    i.spark(24, 20, 11); i.spark(86, 24, 7); i.spark(84, 88, 8)


@icon('pigeon_scream', '7a8a5a')
def _(i):
    for r in (20, 32, 44):
        i.crescent(24, 56, r, -48, 48, 6); i.flat('f0ffd0', 1.1 - r / 60)
    i.oval(18, 56, 14, 17); i.ink(SKIN); i.oval(25, 60, 6, 9); i.flat('3a1220'); i.oval(20, 46, 3); i.flat('ffffff'); i.oval(21, 46, 1.2); i.flat('000000')
    with i:
        i.xf(26, -22, -12, .6)
        i.blob([(20, 60), (38, 38), (60, 40), (74, 26), (86, 32), (80, 54), (62, 74), (36, 72)], k=.8); i.ink('9aa3b8')
        i.poly([(42, 46), (30, 14), (64, 44)]); i.ink('7f889f', 3); i.poly([(86, 32), (97, 37), (85, 41)]); i.ink('e8a23c', 2.4); i.oval(80, 33, 2.6); i.flat('ff6a3c')


@icon('zoomdust', 'b03a92')
def _(i):
    def dust():
        i.blob([(24, 82), (30, 62), (44, 56), (56, 48), (68, 60), (78, 82), (50, 86)], k=.7); i.ink('ff8ae0', 2.2)
        for x, y in ((40, 68), (54, 60), (62, 74), (46, 78), (34, 76)):
            i.oval(x, y, 1.8); i.flat('ffffff')
    baggie(i, 'ff4fc0', dust)
    i.poly([(56, 34), (42, 58), (52, 58), (45, 78), (66, 50), (55, 50), (64, 34)]); i.ink('fff27a', 2.6)


@icon('moonmilk', '4c5aa0')
def _(i):
    i.glow(50, 50, 46, 'cfd6ff', .5)
    i.poly([(38, 26), (62, 26), (64, 40), (74, 52), (74, 90), (26, 90), (26, 52), (36, 40)]); i.ink('d9e2f4', 3.2, a=.7)
    i.rrect(30, 54, 40, 32, 5); i.ink('fbfaff', 0, shadow=False, dk=.15)
    i.rrect(35, 14, 30, 13, 4); i.ink('7b86d6')
    i.crescent(49, 70, 9, 60, 300, 8); i.flat('5a66b8')


@icon('rust_nectar', 'a84a1c')
def _(i):
    i.rrect(26, 18, 48, 70, 5); i.ink('c06a34')
    i.oval(50, 18, 24, 7); i.ink('8c4522'); i.oval(50, 18, 15, 4); i.flat('ffb04a')
    for y in (38, 66):
        i.line([(27, y), (73, y)], 3, '6a2f14')
    i.blob([(36, 20), (42, 20), (42, 50), (38, 58), (34, 50)]); i.ink('ffa63c', 2.2)
    i.blob([(60, 20), (66, 20), (66, 36), (63, 42), (59, 36)]); i.ink('ffa63c', 2.2)
    i.poly([(50, 44), (60, 62), (40, 62)]); i.ink('ffd84a', 2); i.line([(50, 50), (50, 56)], 2.4, '3a1a0a')


@icon('god_pebble', 'b8892a')
def _(i):
    i.rays('fffbd0', 18, a=.4)
    i.glow(50, 50, 44, 'fff2a0', .8)
    i.blob([(26, 52), (32, 32), (54, 26), (74, 38), (76, 60), (58, 76), (36, 72)], k=.8); i.ink('f3e6b4')
    i.blob([(34, 51), (50, 40), (66, 51), (50, 61)], k=.6); i.ink('ffffff', 2.4, dk=.1); i.oval(50, 51, 7); i.ink('7a3fd0', 1.6, shadow=False); i.oval(50, 51, 3); i.flat('14081c')
    i.oval(50, 13, 17, 5); i.c.set_line_width(3.4); i.c.set_source_rgb(*rgb('fff6c0')); i.c.stroke()


@icon('comedown', '4a4a5c')
def _(i):
    i.blob([(18, 40), (30, 22), (50, 16), (70, 22), (84, 42), (70, 52), (30, 52)], k=.9); i.ink('83879e')
    for x, y in ((28, 62), (44, 70), (60, 60), (76, 68), (36, 84), (66, 82)):
        i.line([(x, y), (x - 3, y + 10)], 4, '8fc3f0')
    i.line([(38, 36), (46, 40)], 3.4, '2a2736'); i.line([(62, 36), (54, 40)], 3.4, '2a2736'); i.line([(44, 47), (50, 44), (56, 47)], 3, '2a2736', True)


@icon('crashed', '7a3040')
def _(i):
    i.oval(50, 58, 32, 26); i.ink('d9c08a')
    for x in (37, 63):
        i.line([(x - 6, 50), (x + 6, 62)], 4.4, '2a1420'); i.line([(x + 6, 50), (x - 6, 62)], 4.4, '2a1420')
    i.oval(50, 73, 7, 4); i.flat('2a1420'); i.blob([(52, 74), (60, 74), (60, 88), (54, 88)]); i.ink('ff7a8a', 2)
    for k, x in enumerate((20, 40, 62, 82)):
        i.star(x, (24, 13, 13, 24)[k], 9, 5, .45); i.ink('ffe06a', 2)


@icon('you_got_change', '8a4a2a')
def _(i):
    i.poly([(20, 22), (80, 22), (76, 82), (24, 82)]); i.ink('8a5a3a')
    i.poly([(20, 22), (36, 22), (32, 60), (14, 52)]); i.ink('d9cdb4', 2.4); i.poly([(80, 22), (64, 22), (68, 60), (86, 52)]); i.ink('d9cdb4', 2.4)
    i.oval(28, 74, 4); i.flat('c9a040'); i.line([(40, 40), (60, 60)], 5, 'ff6a55'); i.line([(60, 40), (40, 60)], 5, 'ff6a55')


# --- dancer ----------------------------------------------------------------
@icon('noodle_legs', 'b39a1c')
def _(i):
    i.poly([(80, 4), (62, 34), (74, 34), (60, 64), (92, 26), (79, 26), (90, 4)]); i.ink('ffee6a', 2.6)
    figure(i, [[(42, 32), (42, 52)], [(42, 36), (24, 44), (14, 34)], [(42, 36), (56, 46), (62, 36)], [(42, 52), (26, 58), (40, 72), (22, 90)], [(42, 52), (58, 60), (44, 74), (62, 90)]], 'fdf6e4', 8, (42, 19))


@icon('elbow_storm', '2f9a5c')
def _(i):
    for r, y, a0 in ((36, 52, -20), (26, 66, 10), (15, 79, -10)):
        i.oval(50, y, r, r * .3, a0 * .3); i.c.set_line_width(9); i.c.set_source_rgb(*darken('8dffb0', .8)); i.c.stroke()
        i.oval(50, y, r, r * .3, a0 * .3); i.c.set_line_width(5); i.c.set_source_rgb(*rgb('b6ffd0')); i.c.stroke()
    i.tube([(18, 20), (46, 38), (74, 14)], 12, SKIN); i.oval(46, 38, 9); i.ink(SKIN, 2.6)
    i.oval(76, 12, 8); i.ink(SKIN, 2.6)


@icon('drop_the_beat', 'b02a86')
def _(i):
    i.oval(50, 50, 38); i.ink('2a2236'); 
    for r in (32, 26, 20):
        i.oval(50, 50, r); i.c.set_line_width(1.6); i.c.set_source_rgb(*rgb('5c4a70')); i.c.stroke()
    i.oval(50, 50, 14); i.ink('ff5cc8', 2); i.oval(50, 50, 3); i.flat('201020')
    i.poly([(50, 4), (66, 22), (56, 22), (56, 40), (44, 40), (44, 22), (34, 22)][::-1]); 
    i.c.new_path(); i.poly([(43, 4), (57, 4), (57, 24), (68, 24), (50, 44), (32, 24), (43, 24)]); i.ink('fff3a0', 2.8)


@icon('moon_shuffle', '3a78a8')
def _(i):
    i.crescent(64, 30, 17, 70, 310, 15); i.ink('e9f6ff', 2.6)
    i.poly([(28, 44), (46, 44), (46, 64), (72, 72), (76, 82), (28, 82)]); i.ink('f4f6fa'); i.line([(29, 53), (45, 53)], 4, '4fb4e8')
    for k, y in enumerate((60, 70, 80)):
        i.line([(4, y), (20 - k * 2, y)], 4, 'cfefff', a=.8)
    snow(i, 86, 62, 9, w=2)


@icon('lobster_groove', 'b0401c')
def _(i):
    for s in (-1, 1):
        with i:
            i.c.translate(50, 0); i.c.scale(s, 1)
            i.tube([(6, 62), (24, 56), (30, 40)], 7, 'ff6a3c', True)
            i.blob([(22, 40), (18, 20), (30, 6), (34, 20), (30, 28), (38, 24), (44, 10), (46, 30), (36, 44)], k=.8); i.ink('ff6a3c')
    i.blob([(50, 40), (62, 52), (60, 72), (50, 84), (40, 72), (38, 52)], k=.8); i.ink('ff7c4a')
    for y in (60, 69):
        i.line([(41, y), (59, y)], 2.4, '8a2a10')
    for x in (45, 55):
        i.line([(x, 44), (x + (x - 50) * .8, 34)], 2.4, '7a2410'); i.oval(x + (x - 50) * .8, 33, 3); i.flat('1c0c10')
    i.poly([(50, 80), (62, 94), (38, 94)]); i.ink('ff6a3c', 2.6)


@icon('victory_lap', 'a8861f')
def _(i):
    i.rays('fff4b8', 12)
    i.crescent(28, 38, 14, 90, 270, 6); i.ink(GOLD, 2.4); i.crescent(72, 38, 14, -90, 90, 6); i.ink(GOLD, 2.4)
    i.poly([(28, 18), (72, 18), (68, 48), (56, 60), (44, 60), (32, 48)]); i.ink('ffd35c')
    i.rrect(45, 58, 10, 14, 1); i.ink(GOLD, 2.4); i.rrect(32, 72, 36, 13, 3); i.ink('8c5a30')
    i.star(50, 37, 11, 5, .45); i.flat('fffbe0')


@icon('stage_dive', '2a7f9c')
def _(i):
    i.line([(88, 60), (60, 26), (30, 22)], 4, 'c8fbff', True, .7); i.poly([(34, 12), (18, 21), (34, 32)]); i.ink('c8fbff', 2.2)
    with i:
        i.xf(2, 8, -62, .86)
        figure(i, [[(50, 32), (50, 56)], [(50, 36), (32, 30), (22, 18)], [(50, 36), (68, 30), (78, 18)], [(50, 56), (42, 72), (40, 90)], [(50, 56), (60, 72), (64, 88)]], 'fdf6e4', 9)
    for x in (12, 30, 48, 66, 84):
        i.tube([(x, 98), (x + 2, 86)], 5, SKIN, False, 2)


@icon('encore', 'c02a7a')
def _(i):
    i.poly([(26, 0), (44, 0), (66, 82), (6, 82)]); i.flat('fff0a8', .35); i.poly([(56, 0), (74, 0), (94, 82), (34, 82)]); i.flat('9af0ff', .35)
    i.oval(50, 84, 40, 9); i.ink('4a2a5c', 2.4)
    figure(i, [[(50, 34), (50, 56)], [(50, 37), (34, 26), (30, 8)], [(50, 37), (66, 26), (70, 8)], [(50, 56), (36, 66), (32, 82)], [(50, 56), (64, 66), (68, 82)]], 'ffffff', 8, (50, 22))
    for x, y, c in ((12, 20, 'ff7ad0'), (88, 24, '7ff0ff'), (14, 56, 'ffe45c'), (86, 54, 'ffe45c')):
        i.star(x, y, 7, 5, .45); i.flat(c)


# --- wizard ----------------------------------------------------------------
@icon('shadow_bolt', '5a34a8')
def _(i):
    for k, y in ((0, 30), (1, 50), (2, 72)):
        i.poly([(4, y + 14), (50, y - 6), (52, y + 6)]); i.flat('b78bff', .4)
    i.glow(66, 44, 34, 'c39bff', .9)
    i.oval(66, 44, 21); i.ink('6a34d0'); i.oval(66, 44, 12); i.ink('1c0c38', 0, shadow=False); i.spark(60, 37, 8, 'f0e0ff')


@icon('dark_flame', '7a1f4c')
def _(i):
    i.glow(50, 58, 46, 'ff5a8a', .6)
    flame(i, 50, 58, 1.18, 'c02a6a', 'ff9ab8'); i.blob([(50, 60), (56, 70), (50, 82), (44, 70)]); i.flat('2a0a1c')


@icon('cold_cash', '2a7f9c')
def _(i):
    i.poly([(14, 44), (24, 22), (76, 22), (86, 44), (80, 84), (20, 84)]); i.ink('9fe6fa', 3.2, a=.85)
    i.rrect(28, 38, 44, 30, 2); i.ink('6fc47e', 2.4); i.oval(50, 53, 9); i.flat('d6f5cf'); i.poly([(45, 57), (50, 46), (55, 57)]); i.flat('3a7a4a')
    i.line([(22, 46), (30, 28)], 4, 'ffffff', a=.8); i.line([(20, 60), (22, 78)], 3, 'ffffff', a=.6)
    snow(i, 80, 80, 13)


@icon('overdraft_hex', '3f8a34')
def _(i):
    i.poly([(26, 8), (74, 8), (74, 82), (66, 76), (58, 84), (50, 76), (42, 84), (34, 76), (26, 82)]); i.ink('f2ecd8')
    for y, w in ((20, 30), (28, 22), (36, 34)):
        i.line([(34, y), (34 + w * .7, y)], 2.6, '8a8272'); i.line([(64, y), (68, y)], 2.6, 'c0392b')
    i.poly([(50 + 17 * math.cos(math.radians(a * 60)), 58 + 17 * math.sin(math.radians(a * 60))) for a in range(6)]); i.ink('6fd04a', 2.4)
    i.rrect(42, 55.5, 16, 5.5, 1); i.flat('123a0c')


@icon('money_rain', '8a6a1c')
def _(i):
    i.blob([(14, 26), (28, 10), (50, 6), (72, 10), (86, 26), (68, 34), (32, 34)], k=.9); i.ink('5a4a8c')
    for x, y, r in ((24, 52, 10), (52, 58, 12), (78, 50, 9), (36, 82, 11), (68, 84, 10)):
        i.line([(x, y - r - 12), (x, y - r - 3)], 3, 'ffe9a0', a=.7); coin(i, x, y, r)


@icon('repo_step', '4a3490')
def _(i):
    with i:
        boot(i, '7a5cd0', -14, 4, .8); 
    for k in range(3):
        x = 64 + k * 10
        i.line([(x, 22), (x + 12, 34), (x, 46)], 5, 'e4d4ff', a=1 - k * .28)
    i.glow(20, 84, 22, 'b98bff', .6); i.line([(8, 90), (74, 90)], 3, 'c9a8ff', a=.8)


@icon('love_casting', 'b8398c')
def _(i):
    i.glow(48, 48, 44, 'ff9ae0', .5)
    i.blob([(48, 82), (22, 58), (14, 36), (26, 20), (42, 22), (48, 34), (54, 22), (70, 20), (82, 36), (74, 58)], k=.75); i.ink('ff5cb0')
    i.tube([(90, 92), (50, 50)], 6, '4a3490'); i.spark(48, 48, 18)


@icon('velvet_ward', '5a3aa8')
def _(i):
    i.poly([(50, 8), (84, 20), (80, 58), (50, 92), (20, 58), (16, 20)]); i.ink('6a42c0')
    for k in range(5):
        i.line([(30 + k * 10, 24 + abs(2 - k) * -1.5), (34 + k * 8, 62 - abs(2 - k) * 6)], 3, '4a2a8c')
    i.crescent(50, 24, 26, 25, 155, 7); i.ink(GOLD, 2.2); coin(i, 50, 56, 11)


@icon('midnight_bankruptcy', '3a1f8a')
def _(i):
    i.rays('b98bff', 12, a=.25)
    i.oval(50, 48, 35); i.ink('efe8d4'); i.oval(50, 48, 28); i.ink('241640', 0, shadow=False)
    for k in range(12):
        a = k * math.pi / 6; i.oval(50 + 23 * math.sin(a), 48 - 23 * math.cos(a), 1.9); i.flat(GOLD)
    i.line([(50, 48), (50, 27)], 4.4, 'ffffff'); i.line([(50, 48), (50, 34)], 6, GOLD)
    i.line([(18, 84), (40, 66), (54, 78), (86, 96)], 6, 'ff4f5c'); i.poly([(92, 98), (74, 96), (88, 82)]); i.ink('ff4f5c', 2)


# --- statuses --------------------------------------------------------------
@icon('slow', '3a6a8c')
def _(i):
    i.oval(42, 46, 25); i.ink('9ac7dc'); i.blob([(42, 46), (52, 42), (50, 32), (36, 32), (30, 46), (40, 60), (58, 54)], False); i.c.set_line_width(4); i.c.set_source_rgb(*rgb('3a5a70')); i.c.stroke()
    i.blob([(14, 78), (24, 66), (62, 66), (72, 44), (84, 40), (88, 54), (80, 78), (50, 82)], k=.8); i.ink('d9e6c0'); i.line([(80, 42), (76, 28)], 3, 'd9e6c0'); i.line([(86, 42), (90, 28)], 3, 'd9e6c0')


@icon('stun', 'a88a1c')
def _(i):
    i.oval(50, 62, 28, 24); i.ink('cbb9a0'); i.line([(36, 58), (46, 64)], 4, '2a1a20'); i.line([(46, 58), (36, 64)], 4, '2a1a20'); i.line([(54, 58), (64, 64)], 4, '2a1a20'); i.line([(64, 58), (54, 64)], 4, '2a1a20')
    i.oval(50, 30, 36, 11); i.c.set_line_width(3); i.c.set_source_rgb(*rgb('fff0a0')); i.c.stroke()
    for x, y in ((16, 30), (50, 19), (84, 30)):
        i.star(x, y, 11, 5, .45); i.ink('ffe45c', 2.2)


@icon('enraged', 'b02a1c')
def _(i):
    i.rays('ffb090', 10, a=.25)
    i.poly([(20, 34), (10, 12), (34, 24), (66, 24), (90, 12), (80, 34), (82, 62), (50, 90), (18, 62)]); i.ink('e2503c')
    i.poly([(26, 42), (46, 52), (30, 58)]); i.flat('fff0a0'); i.poly([(74, 42), (54, 52), (70, 58)]); i.flat('fff0a0')
    i.poly([(32, 70), (38, 66), (44, 72), (50, 66), (56, 72), (62, 66), (68, 70), (50, 82)]); i.flat('2a0a0c')


# --- system ----------------------------------------------------------------
@icon('gold', None)
def _(i):
    coin(i, 50, 50, 42)


@icon('quest_main', '9c6a1c')
def _(i):
    i.rays('fff0b0', 10); i.poly([(38, 10), (62, 10), (57, 62), (43, 62)]); i.ink('ffd35c'); i.oval(50, 80, 10); i.ink('ffd35c')


@icon('quest_side', '2a7a80')
def _(i):
    i.poly([(26, 14), (78, 14), (78, 78), (26, 78)]); i.ink('efe4c8'); i.rrect(20, 76, 64, 11, 5); i.ink('d9c79c', 2.6); i.rrect(20, 9, 64, 11, 5); i.ink('d9c79c', 2.6)
    for y in (34, 46, 58):
        i.line([(36, y), (68 if y < 58 else 54, y)], 3.4, '7a6a54')


@icon('xp', '7a5a24')
def _(i):
    i.star(50, 50, 40, 4, .34); i.ink('ffd98a'); i.star(50, 50, 24, 4, .34, 45); i.ink('fff2c8', 2)


@icon('menu_inventory', None)
def _(i):
    i.crescent(50, 34, 19, 180, 360, 8); i.ink(BRZ, 2.6); i.blob([(24, 38), (76, 38), (88, 66), (78, 90), (22, 90), (12, 66)], k=.7); i.ink('a8743c'); i.poly([(20, 40), (80, 40), (72, 60), (50, 66), (28, 60)]); i.ink('c48a4a', 2.6); i.oval(50, 64, 6); i.ink(GOLD, 2.2)


@icon('menu_character', None)
def _(i):
    i.blob([(14, 92), (18, 66), (36, 58), (64, 58), (82, 66), (86, 92)], k=.6); i.ink('3f8f8c'); i.oval(50, 34, 21, 23); i.ink(SKIN); i.crescent(50, 32, 22, 185, 355, 11); i.ink('6a4028', 2.4)


@icon('menu_journal', None)
def _(i):
    i.rrect(20, 10, 60, 80, 5); i.ink('8c3a34'); i.rrect(20, 10, 13, 80, 4); i.ink('6a2a28', 2); i.poly([(60, 10), (72, 10), (72, 40), (66, 33), (60, 40)]); i.ink(GOLD, 2.2); i.star(55, 60, 12, 4, .3); i.flat('e2bd84')


@icon('menu_map', None)
def _(i):
    i.poly([(8, 24), (36, 12), (36, 78), (8, 90)]); i.ink('e2d3ac'); i.poly([(36, 12), (64, 24), (64, 90), (36, 78)]); i.ink('cbb888'); i.poly([(64, 24), (92, 12), (92, 78), (64, 90)]); i.ink('e2d3ac')
    i.line([(18, 74), (30, 56), (48, 60), (60, 42)], 3.4, 'b0402c', True); i.line([(72, 34), (84, 46)], 4.4, 'b0402c'); i.line([(84, 34), (72, 46)], 4.4, 'b0402c')


@icon('menu_abilities', None)
def _(i):
    i.poly([(6, 22), (50, 32), (50, 90), (6, 80)]); i.ink('efe4c8'); i.poly([(94, 22), (50, 32), (50, 90), (94, 80)]); i.ink('ddd0ae'); flame(i, 50, 46, .95, '6f8cff', 'dfe9ff')


@icon('menu_settings', None)
def _(i):
    pts = []
    for k in range(32):
        a = k / 32 * math.tau; r = 42 if k % 4 in (0, 1) else 31
        pts.append((50 + r * math.cos(a), 50 + r * math.sin(a)))
    i.poly(pts); i.ink('b9a98c'); i.oval(50, 50, 14); i.ink('2a2432', 2.4, shadow=False, hi=False)


@icon('aetherstone', '2a6a78')
def _(i):
    i.glow(50, 50, 46, '7ff0ff', .5)
    i.oval(50, 50, 38, 14, -24); i.c.set_line_width(9); i.c.set_source_rgb(*darken(BRZ, .7)); i.c.stroke(); i.oval(50, 50, 38, 14, -24); i.c.set_line_width(5); i.c.set_source_rgb(*rgb('e0a860')); i.c.stroke()
    i.poly([(50, 10), (68, 46), (50, 90), (32, 46)]); i.ink('8ff0f4'); i.poly([(50, 10), (50, 90), (32, 46)]); i.flat('ffffff', .3)


def _sigil(k):
    def f(i):
        n = 3 + k % 4
        i.oval(50, 50, 36); i.c.set_line_width(4); i.c.set_source_rgb(*rgb('e2bd84')); i.c.stroke()
        if k < 4:
            i.star(50, 50, 31, n, .45); i.ink('e2bd84', 2.4)
        else:
            i.star(50, 50, 31, n + 1, .72, 20); i.ink('e2bd84', 2.4); i.oval(50, 50, 9); i.flat('2a2036')
    return f


for _k, _b in enumerate(('6a4a8c', '3a6a8c', '8c4a3a', '4a7a4a', '8c7a3a', '3a7a78', '7a3a5c', '5a5a6c')):
    R['sigil_%d' % _k] = (_b, _sigil(_k))
