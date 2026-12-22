"""Icons for the anime rework: new classes, abilities, statuses, gear sets, weapons, menu and wardrobe tabs."""
import math
from iconkit import *
from icons_abilities import coin, flame, boot, skull, fist, figure, snow, note, blade, SKIN, WOOD, STEEL, BRZ, GOLD, BONE
from icons_items import torso, glove, shoe, tilt, katana, boombox, cracks

R = {}


def icon(*names, back):
    def d(f):
        for n in names:
            R[n] = (back, f)
        return f
    return d


PINK, SKY, RED, INK = 'ff8fc0', '6fd0ff', 'e8443c', '1a0f2c'


# --- motifs ----------------------------------------------------------------
def star5(i, x, y, r, col='ffe27a', ol=3, rot=0):
    i.star(x, y, r, 5, .52, rot); i.ink(col, ol)


def heart(i, x, y, s, col=PINK, ol=3):
    with i:
        i.c.translate(x, y); i.c.scale(s, s); c = i.c
        c.new_path(); c.move_to(0, 24); c.curve_to(-34, 2, -28, -26, -11, -24); c.curve_to(-4, -23, 0, -17, 0, -13)
        c.curve_to(0, -17, 4, -23, 11, -24); c.curve_to(28, -26, 34, 2, 0, 24); c.close_path(); i.ink(col, ol)


def paper(i, x=50, y=50, rot=0, s=1.0, lines=4, col='fffaf0', lc='9a8fc0'):
    with i:
        i.c.translate(x, y); i.c.rotate(math.radians(rot)); i.c.scale(s, s)
        i.poly([(-22, -30), (14, -30), (24, -20), (24, 30), (-22, 30)]); i.ink(col, 3, dk=.15)
        i.poly([(14, -30), (24, -20), (14, -20)]); i.flat('c9bfe0')
        for k in range(lines):
            i.line([(-14, -14 + k * 10), (14 - (k % 2) * 8, -14 + k * 10)], 3, lc)


def wand(i, a, b, col=PINK, w=7, tip='ffe27a', r=17):
    i.tube([a, b], w, col); star5(i, *a, r, tip)


def spatula(i, x=0, y=0, rot=0, s=1.0, blade_c=STEEL, handle='c8402f', slots=True):
    with i:
        i.xf(x, y, rot, s)
        i.tube([(50, 94), (50, 48)], 7, handle); i.poly([(33, 8), (67, 8), (70, 44), (58, 52), (42, 52), (30, 44)]); i.ink(blade_c)
        if slots:
            for q in (41, 50, 59):
                i.line([(q, 17), (q, 38)], 4, darken(blade_c, .6))


def speed(i, ys=(28, 48, 68), x=4, l=30, col='ffffff', a=.75):
    for k, y in enumerate(ys):
        i.line([(x, y), (x + l - k * 5, y)], 4.5, col, a=a)


def arrow_up(i, x, y, s, col):
    with i:
        i.c.translate(x, y); i.c.scale(s, s)
        i.poly([(0, -20), (18, 0), (8, 0), (8, 18), (-8, 18), (-8, 0), (-18, 0)]); i.ink(col, 2.6)


def face(i, x, y, r, col=SKIN):
    i.oval(x, y, r, r * 1.05); i.ink(col, 3)


# --- classes ---------------------------------------------------------------
@icon('class_magical', back='ff7ab8')
def _(i):
    i.rays('ffffff', 12, a=.3)
    i.star(50, 48, 40, 5, .52); i.ink('ffe27a', 4)
    i.poly([(43, 34), (57, 34), (54, 43), (62, 72), (50, 82), (38, 72), (46, 43)]); i.ink('e8447a', 3)
    i.spark(84, 18, 10); i.spark(16, 82, 9)


@icon('class_grill', back='ff7a3c')
def _(i):
    flame(i, 50, 44, 1.35, 'ffb02c', 'fff0a0')
    spatula(i, -10, 8, -34, .82); spatula(i, 10, 8, 34, .82)
    i.oval(50, 74, 13); i.ink('2c2a3a', 3); i.line([(42, 74), (58, 74)], 3.4, 'ff6a2c')


# --- samurai ---------------------------------------------------------------
@icon('swallow_return', back='4f7fc8')
def _(i):
    i.crescent(54, 60, 40, 150, 330, 12); i.ink('eaf4ff', 2.6)
    i.blob([(20, 62), (40, 46), (70, 36), (90, 40), (72, 52), (48, 62)], k=.8); i.ink('2a3566')
    i.poly([(52, 44), (30, 8), (72, 38)]); i.ink('3a4a8a', 2.8); i.poly([(58, 54), (56, 90), (74, 46)]); i.ink('3a4a8a', 2.8)
    i.poly([(26, 58), (2, 48), (18, 60), (4, 74), (30, 66)]); i.ink('2a3566', 2.4); i.oval(80, 41, 2); i.flat('ffffff')


@icon('petal_storm', back='d85a94')
def _(i):
    i.crescent(50, 50, 34, 20, 320, 12); i.ink('fff0f6', 2.4)
    for k in range(7):
        a = k * .9; r = 12 + k * 5
        with i:
            i.c.translate(50 + r * math.cos(a), 50 + r * math.sin(a)); i.c.rotate(a + 1); i.c.scale(.62, .62)
            i.blob([(0, -18), (12, -6), (7, 14), (0, 9), (-7, 14), (-12, -6)], k=.9); i.ink('ffb3cf', 3)


@icon('perfect_stance', back='e0a030')
def _(i):
    i.rays('fff6c8', 14, a=.4)
    i.blob([(16, 84), (34, 62), (66, 62), (84, 84), (50, 92)], k=.7); i.ink('c83a34'); i.poly([(38, 38), (62, 38), (68, 72), (32, 72)]); i.ink('2f3558')
    i.oval(50, 27, 13); i.ink(SKIN); i.crescent(50, 25, 13, 180, 360, 8); i.ink(INK, 2)
    i.poly([(4, 60), (96, 52), (96, 56), (20, 64)]); i.ink('ffffff', 2.4)


@icon('thousand_cuts', back='c8283c')
def _(i):
    for a, l in ((-62, 46), (-40, 48), (-16, 47), (10, 48), (34, 46), (58, 47), (82, 44)):
        with i:
            i.c.translate(50, 50); i.c.rotate(math.radians(a)); i.poly([(-l, 0), (0, -3.4), (l, 0), (0, 3.4)]); i.ink('fff4f0', 1.6, shadow=False)
    i.spark(50, 50, 26)


# --- crackhead -------------------------------------------------------------
@icon('cart_ram', back='7a94b0')
def _(i):
    speed(i, (30, 48, 66), 0, 22)
    i.poly([(24, 28), (92, 34), (82, 64), (34, 64)]); i.ink('dfe8f2')
    for x in (42, 55, 68, 80):
        i.line([(x, 33), (x - 2, 62)], 2.6, '5a6a88')
    i.line([(29, 46), (87, 49)], 2.6, '5a6a88'); i.tube([(8, 16), (22, 20), (34, 64), (40, 76), (80, 76)], 5, 'e8443c', True)
    for x in (42, 76):
        i.oval(x, 86, 8); i.ink('2c2a3a', 2.6); i.oval(x, 86, 2.6); i.flat('ffffff')


@icon('astral_gravy', back='7a4fd0')
def _(i):
    for x, y in ((14, 18), (84, 14), (90, 40), (10, 50)):
        i.spark(x, y, 7)
    i.blob([(14, 46), (30, 40), (70, 40), (92, 30), (86, 52), (76, 74), (50, 82), (26, 74)], k=.8); i.ink('f4ecff')
    i.oval(50, 45, 28, 7); i.ink('b06aff', 2.4); i.oval(44, 44, 9, 2.6); i.flat('e6ccff'); i.poly([(38, 82), (62, 82), (68, 92), (32, 92)]); i.ink('d9c8f0')
    i.blob([(88, 34), (94, 48), (90, 62), (85, 50)]); i.ink('b06aff', 2)


@icon('group_discount', back='58a84a')
def _(i):
    for x, c in ((26, '8ad0ff'), (74, 'ffb07a'), (50, 'ffe27a')):
        i.blob([(x - 18, 90), (x - 14, 66), (x + 14, 66), (x + 18, 90)], k=.6); i.ink(c, 3); i.oval(x, 52, 11); i.ink(SKIN, 3)
    i.poly([(30, 8), (86, 8), (92, 22), (86, 36), (30, 36)]); i.ink('e8443c', 3); i.oval(80, 22, 3); i.flat('ffffff')
    i.oval(44, 17, 3.4); i.flat('ffffff'); i.oval(60, 27, 3.4); i.flat('ffffff'); i.line([(61, 13), (43, 31)], 3.4, 'ffffff')


@icon('whole_bag', back='e0a828')
def _(i):
    i.rays('ffffff', 14, a=.35)
    i.blob([(30, 34), (70, 34), (88, 66), (74, 90), (26, 90), (12, 66)], k=.8); i.ink('b07a48')
    for x, y, c in ((36, 26, '7ff0ff'), (52, 18, 'ff7ad9'), (66, 27, 'ffe66b'), (46, 30, '9be15d')):
        i.star(x, y, 13, 6, .55, x); i.ink(c, 2.4)
    i.tube([(28, 38), (50, 44), (72, 38)], 6, 'e8443c', True); i.oval(38, 62, 5, 6); i.flat('ffffff'); i.oval(62, 62, 5, 6); i.flat('ffffff'); i.oval(39, 63, 2); i.flat(INK); i.oval(61, 63, 2); i.flat(INK)
    i.line([(38, 77), (46, 82), (54, 77), (62, 82)], 3.4, INK, True)


# --- dancer ----------------------------------------------------------------
@icon('gravity_slide', back='7a5ae8')
def _(i):
    for r in (42, 31, 20):
        i.oval(50, 74, r, r * .34); i.c.set_line_width(4); i.c.set_source_rgba(1, 1, 1, .7); i.c.stroke()
    figure(i, [[(44, 32), (54, 54)], [(44, 34), (28, 40), (16, 30)], [(46, 36), (62, 30), (78, 38)], [(54, 54), (40, 66), (24, 78)], [(54, 54), (66, 68), (82, 74)]], 'fff6e4', head=(40, 20))


@icon('mosh_pit', back='e0408c')
def _(i):
    for x, y, c in ((18, 72, '8ad0ff'), (82, 72, 'ffe27a'), (50, 60, 'ffffff')):
        i.tube([(x - 6, y + 12), (x - 12, y - 18), (x - 9, y - 32)], 7, c, True); i.tube([(x + 6, y + 12), (x + 12, y - 18), (x + 9, y - 32)], 7, c, True); i.oval(x, y, 12); i.ink(c, 3)
        i.oval(x - 4, y - 1, 1.8); i.flat(INK); i.oval(x + 4, y - 1, 1.8); i.flat(INK); i.oval(x, y + 5, 3.4, 3); i.flat(INK)
    i.star(50, 14, 11, 4, .3); i.ink('ffe27a', 2)


@icon('autotune', back='2fb0d8')
def _(i):
    i.line([(6, 78), (18, 40), (28, 70), (40, 24), (50, 62)], 9, INK, True); i.line([(6, 78), (18, 40), (28, 70), (40, 24), (50, 62)], 5, 'ffffff', True)
    i.line([(50, 50), (62, 50), (62, 36), (76, 36), (76, 22), (94, 22)], 9, INK); i.line([(50, 50), (62, 50), (62, 36), (76, 36), (76, 22), (94, 22)], 5, 'ffe45c')
    note(i, 74, 82, .85, PINK)


@icon('festival_season', back='3a3aa0')
def _(i):
    for x, y, r, c in ((30, 30, 25, 'ffe45c'), (74, 24, 18, 'ff7ad9'), (66, 60, 15, '7ff0ff')):
        for k in range(10):
            a = k * math.tau / 10
            i.line([(x + r * .35 * math.cos(a), y + r * .35 * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a))], 4, c); i.oval(x + r * math.cos(a), y + r * math.sin(a), 2.4); i.flat('ffffff')
    i.poly([(8, 94), (30, 62), (52, 94)]); i.ink('e8443c'); i.poly([(22, 94), (30, 62), (38, 94)]); i.ink('ffffff', 0, shadow=False)


# --- wizard ----------------------------------------------------------------
@icon('compound_interest', back='4fa84a')
def _(i):
    for k, h in enumerate((18, 32, 50, 72)):
        i.rrect(10 + k * 21, 88 - h, 16, h, 3); i.ink(['c8f07a', 'a0e05a', '6fd05a', '3fb84a'][k], 2.8)
    i.line([(10, 58), (34, 42), (54, 30), (84, 8)], 8, INK, True); i.line([(10, 58), (34, 42), (54, 30), (84, 8)], 4.4, 'ffe27a', True); i.poly([(90, 2), (70, 6), (86, 22)]); i.ink('ffe27a', 2.4)


@icon('shadow_loan', back='6a48c8')
def _(i):
    i.blob([(6, 66), (30, 54), (60, 58), (90, 48), (94, 60), (66, 78), (30, 84), (6, 82)], k=.7); i.ink('2c1c58'); i.line([(40, 62), (64, 64)], 3, '8a6ae0', True)
    i.glow(52, 30, 26, 'c8a0ff', .7); i.blob([(52, 6), (66, 26), (64, 42), (52, 48), (40, 42), (38, 26)], k=.8); i.ink('9a6aff'); i.oval(47, 32, 3, 6, 15); i.flat('ffffff', .85)
    coin(i, 80, 34, 10)


@icon('umbral_audit', back='c8963a')
def _(i):
    paper(i, 42, 48, -8, 1.2, 5)
    i.tube([(72, 74), (92, 94)], 10, '4a3390'); i.oval(60, 60, 20); i.ink('4a3390', 3); i.oval(60, 60, 14); i.ink('c9b4ff', 1.6, shadow=False)
    i.blob([(48, 60), (60, 52), (72, 60), (60, 68)], k=.6); i.flat('ffffff'); i.oval(60, 60, 5); i.flat('7a2cff'); i.oval(60, 60, 2); i.flat(INK)


@icon('hostile_takeover', back='4a28b0')
def _(i):
    i.oval(72, 24, 18); i.ink('ffe9a8', 2.6)
    for x, w, h in ((8, 20, 44), (32, 24, 66), (60, 18, 38), (80, 14, 26)):
        i.rrect(x, 94 - h, w, h, 1.5); i.ink('37246e', 2.4)
        for yy in range(int(100 - h), 88, 11):
            for xx in range(int(x + 5), int(x + w - 3), 7):
                i.rrect(xx, yy, 3.6, 5, .8); i.flat('ffd84a')
    fist(i, 44, 34, 1.0, '9a6aff')


# --- magical intern --------------------------------------------------------
@icon('star_memo', back='ff78b0')
def _(i):
    paper(i, 40, 56, -14, 1.1, 4, 'fff6b8', 'd8b04a'); star5(i, 70, 32, 26)


@icon('sparkle_invoice', back='e8a02c')
def _(i):
    paper(i, 48, 52, 8, 1.3, 3); coin(i, 72, 74, 17); i.spark(22, 22, 13); i.spark(84, 24, 9)


@icon('coffee_break', back='c08a58')
def _(i):
    for x in (36, 52):
        i.line([(x, 28), (x + 6, 20), (x, 12), (x + 5, 4)], 5, 'ffffff', True, .85)
    i.oval(76, 58, 14, 13); i.c.set_line_width(13); i.c.set_source_rgb(.10, .05, .18); i.c.stroke(); i.oval(76, 58, 14, 13); i.c.set_line_width(7); i.c.set_source_rgb(*rgb('fff6ec')); i.c.stroke()
    i.poly([(16, 38), (74, 38), (70, 82), (60, 90), (30, 90), (20, 82)]); i.ink('fff6ec'); i.oval(45, 39, 28, 6); i.ink('6a3a24', 2.6); heart(i, 45, 64, .6, PINK, 2)


@icon('ribbon_binding', back='e84a7c')
def _(i):
    i.oval(50, 50, 22, 26); i.ink('8d86b8')
    for y in (36, 50, 64):
        i.tube([(22, y + 7), (50, y - 2), (78, y + 7)], 8, 'ff5a8a', True)
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 24); i.c.scale(sx, 1); i.blob([(2, 0), (20, -16), (36, -8), (30, 10), (12, 8)], k=.8); i.ink('ff7aa8')
    i.oval(50, 24, 8); i.ink('ff3a74', 2.6)


@icon('glitter_sheet', back='3fa8d8')
def _(i):
    i.rrect(12, 14, 76, 72, 5); i.ink('ffffff', dk=.1); i.rrect(12, 14, 76, 15, 5); i.ink('4fc88a', 0, shadow=False)
    for x in (37, 62):
        i.line([(x, 16), (x, 84)], 2.6, '9ab0d0')
    for y in (29, 48, 67):
        i.line([(14, y), (86, y)], 2.6, '9ab0d0')
    for x, y, c in ((24, 39, 'ff8fc0'), (50, 58, 'ffd24a'), (75, 39, 'b07aff'), (75, 77, 'ff8fc0'), (24, 77, '5ad0ff')):
        star5(i, x, y, 11, c, 1.8)


@icon('reply_all', back='e870b8')
def _(i):
    for dx, dy in ((14, -12), (7, -6), (0, 0)):
        i.rrect(22 + dx, 38 + dy, 62, 42, 4); i.ink('ffffff', 2.8, dk=.12)
    i.line([(24, 41), (53, 62), (82, 41)], 4, 'e84a8c')
    for k in (0, 14):
        i.poly([(26 - k * .4 + 6, 52 + 2), (4 + k, 72), (26 - k * .4 + 6, 92)]) if k else i.poly([(24, 54), (2, 74), (24, 94)]); i.ink('ffd24a', 2.6)
    i.rrect(24, 68, 26, 12, 2); i.ink('ffd24a', 2.6)


@icon('emergency_cape', back='f07ab0')
def _(i):
    speed(i, (22, 40), 66, 28)
    i.blob([(34, 20), (60, 18), (86, 62), (78, 88), (60, 78), (46, 92), (30, 80), (12, 86), (16, 58)], k=.6); i.ink('ff4a86')
    i.blob([(38, 24), (55, 24), (62, 70), (46, 80), (32, 70)], k=.5); i.ink('ff86ae', 0, shadow=False); star5(i, 47, 54, 13); i.oval(47, 19, 8); i.ink(GOLD, 2.6)


@icon('unpaid_overtime', back='e8a838')
def _(i):
    i.oval(50, 54, 34); i.ink('ff8fc0'); i.oval(50, 54, 25); i.ink('ffffff', 2, dk=.1, shadow=False)
    i.line([(50, 54), (50, 37)], 5, INK); i.line([(50, 54), (64, 62)], 5, 'e8443c')
    for sx in (-1, 1):
        i.oval(50 + sx * 27, 20, 11); i.ink('ffd24a')
    i.poly([(20, 90), (80, 90), (80, 98), (20, 98)]); i.flat(INK, 0); i.spark(86, 82, 9)


@icon('transformation', back='ff6ab0')
def _(i):
    i.rays('ffffff', 16, a=.4)
    for r, c in ((40, 'ffe27a'), (30, 'ffffff')):
        i.oval(50, 52, r, r); i.c.set_line_width(5); i.c.set_source_rgb(*rgb(c)); i.c.stroke()
    heart(i, 50, 54, 1.05, 'ff5a9e', 3.6); i.star(50, 50, 13, 5, .5); i.ink('ffe27a', 2.2); i.spark(16, 18, 11); i.spark(86, 84, 11)


@icon('heart_laser', back='e03a88')
def _(i):
    i.poly([(40, 40), (100, 26), (100, 74), (40, 60)]); i.ink('ffd0e6', 2.6); i.poly([(40, 45), (100, 40), (100, 60), (40, 55)]); i.flat('ffffff')
    heart(i, 34, 52, 1.12, 'ff4a94'); i.oval(25, 42, 4, 6, 30); i.flat('ffffff', .9)


@icon('motivational_poster', back='58b888')
def _(i):
    i.rrect(16, 10, 68, 80, 3); i.ink('2c2a48'); i.rrect(23, 17, 54, 44, 1); i.ink('8ad8ff', 0, shadow=False)
    i.poly([(23, 61), (44, 32), (56, 48), (64, 40), (77, 61)]); i.flat('5a7ad0'); i.oval(66, 27, 6); i.flat('ffe27a')
    i.line([(34, 70), (66, 70)], 4.4, 'ffffff'); i.line([(40, 79), (60, 79)], 3.4, 'b8b0d8')


@icon('deadline', back='d83a3a')
def _(i):
    i.rrect(14, 20, 72, 68, 6); i.ink('ffffff', dk=.12); i.rrect(14, 20, 72, 18, 6); i.ink('e8443c', 2, shadow=False)
    for x in (32, 68):
        i.tube([(x, 12), (x, 26)], 5, 'c9c4e0')
    skull(i, 50, 66, .72, 'e8e0ff')


@icon('quarterly_miracle', back='7a5ae8')
def _(i):
    for k in range(4):
        i.poly([(58 + k * 3, 42 - k * 2), (100, -10 + k * 14), (64 + k * 2, 50 + k * 2)]); i.flat(['ff8fc0', 'ffe27a', '7ff0ff', 'ffffff'][k], .9)
    star5(i, 42, 58, 34, 'ffe27a', 4, 8); i.oval(35, 56, 3, 4.6); i.flat(INK); i.oval(50, 56, 3, 4.6); i.flat(INK); i.line([(38, 66), (43, 69), (48, 66)], 3, INK, True)


# --- grillmaster -----------------------------------------------------------
@icon('spatula_slap', back='d86a34')
def _(i):
    i.star(68, 34, 30, 9, .55); i.ink('ffe27a', 3); spatula(i, 2, 4, 42, .98)


@icon('flip_it', back='e88a3c')
def _(i):
    i.crescent(50, 58, 38, 195, 340, 9); i.ink('fff0c8', 2.4); i.poly([(92, 34), (94, 58), (74, 48)]); i.ink('fff0c8', 2.4)
    with i:
        i.c.translate(48, 58); i.c.rotate(-.35)
        i.blob([(-28, -6), (-20, -22), (20, -22), (28, -6)], k=.6); i.ink('e8a850'); i.rrect(-30, -6, 60, 9, 4); i.ink('7a3a24', 2.6); i.rrect(-29, 3, 58, 6, 3); i.ink('7ad04a', 2.2); i.rrect(-27, 9, 54, 11, 5); i.ink('e8a850', 2.6)


@icon('tongs_throw', back='7a88a8')
def _(i):
    speed(i, (24, 44, 64), 2, 26)
    for d in (-1, 1):
        i.tube([(88, 14), (58 + d * 9, 42 + d * 9), (34 + d * 4, 72 + d * 4)], 8, STEEL, True)
    i.oval(88, 14, 7); i.ink('e8443c', 2.6)


@icon('medium_rare', back='c83c2c')
def _(i):
    i.blob([(18, 40), (40, 18), (72, 24), (88, 50), (74, 78), (46, 74), (22, 66)], k=.8); i.ink('8a3a28'); i.blob([(27, 43), (43, 27), (68, 32), (78, 50), (68, 68), (46, 65), (30, 58)], k=.8); i.ink('ff7a70', 0, shadow=False)
    i.blob([(44, 40), (58, 38), (62, 50), (52, 56), (42, 50)], k=.8); i.ink('fff0dc', 2.4)
    for x in (30, 56, 76):
        i.line([(x, 14), (x + 5, 8), (x, 0)], 4, 'ffffff', True, .8)


@icon('apron_authority', back='a83c34')
def _(i):
    i.tube([(36, 26), (50, 8), (64, 26)], 5, 'ffffff', True)
    i.poly([(34, 24), (66, 24), (70, 46), (86, 52), (80, 92), (20, 92), (14, 52), (30, 46)]); i.ink('3c3c50'); i.rrect(34, 58, 32, 22, 3); i.ink('55556e', 2.4, shadow=False); star5(i, 50, 39, 10, GOLD, 2)


@icon('grease_fire', back='e8642c')
def _(i):
    for x, s in ((22, .66), (78, .66), (50, 1.1)):
        flame(i, x, 48 if s < 1 else 40, s * 1.08, 'ff8a2c')
    i.oval(50, 80, 42, 11); i.ink('2c2a3a'); i.oval(50, 77, 32, 6); i.flat('ffb84a')


@icon('dad_joke', back='e0b838')
def _(i):
    face(i, 38, 60, 30); i.crescent(38, 56, 31, 190, 350, 8); i.ink('8a5a34', 2)
    for x in (27, 49):
        i.line([(x - 6, 58), (x, 53), (x + 6, 58)], 4, INK, True)
    i.blob([(22, 68), (54, 68), (47, 82), (29, 82)], k=.6); i.ink('8a2a34', 2.2); i.poly([(25, 68), (51, 68), (49, 73), (27, 73)]); i.flat('ffffff')
    i.poly([(56, 6), (96, 6), (96, 40), (76, 40), (66, 52), (66, 40), (56, 40)]); i.ink('ffffff', 3, dk=.1); i.line([(64, 17), (88, 17)], 4, '9a8fc0'); i.line([(64, 28), (80, 28)], 4, '9a8fc0')


@icon('cold_one', back='4fa8e0')
def _(i):
    i.rrect(26, 20, 48, 70, 7); i.ink('e4edf6'); i.rrect(26, 38, 48, 34, 1); i.ink('2f8fe0', 0, shadow=False); i.oval(50, 20, 23, 6); i.ink('b8c6d8', 2.6); snow(i, 50, 55, 13, 'ffffff', 3.2)
    for x, y in ((16, 34), (86, 48), (14, 70), (84, 80)):
        i.oval(x, y, 3, 5); i.flat('ffffff', .9)


@icon('propane', back='3a86d8')
def _(i):
    flame(i, 76, 30, .82, '4fb4ff', 'e8fbff')
    i.blob([(16, 50), (22, 38), (58, 38), (64, 50), (64, 82), (56, 92), (24, 92), (16, 82)], k=.4); i.ink('f4f4fa'); i.rrect(30, 26, 20, 13, 3); i.ink('8a94b0', 2.6); i.rrect(16, 56, 48, 14, 1); i.ink('e8443c', 0, shadow=False); i.tube([(50, 30), (66, 30)], 4, '8a94b0')


@icon('charcoal_dash', back='6a5a6a')
def _(i):
    for x, y, r in ((14, 74, 14), (30, 82, 13), (12, 52, 10)):
        i.oval(x, y, r); i.ink('b8acc0', 2.4)
    boot(i, 'e8642c', 12, -6, .92, -14); speed(i, (18, 34), 2, 30)
    for x, y in ((44, 90), (62, 92)):
        i.oval(x, y, 4); i.flat('ff8a2c')


@icon('thermostat', back='d8b03a')
def _(i):
    i.rrect(16, 14, 68, 72, 10); i.ink('f8f4ff'); i.oval(50, 46, 24); i.ink('3c3c58'); i.crescent(50, 46, 20, 150, 330, 6); i.flat('ff7a2c')
    i.line([(50, 46), (62, 33)], 4.4, 'ffffff'); i.oval(50, 46, 4); i.flat('ffffff'); i.line([(20, 90), (80, 10)], 12, INK, a=.95); i.line([(20, 90), (80, 10)], 7, 'e8443c')


@icon('smoke_screen', back='7a7a98')
def _(i):
    for x, y, r, c in ((26, 60, 20, 'd0cce4'), (72, 58, 22, 'd0cce4'), (48, 40, 25, 'f0eefa'), (44, 74, 19, 'b0aac8'), (68, 78, 14, 'b0aac8')):
        i.oval(x, y, r); i.ink(c, 2.8)
    i.oval(40, 44, 3, 5); i.flat(INK); i.oval(55, 44, 3, 5); i.flat(INK)


@icon('summer_cookout', back='ff9a2c')
def _(i):
    i.rays('fff2b0', 14, 50, 30, .5); flame(i, 50, 30, .9, 'ff6a2c')
    i.blob([(14, 50), (86, 50), (74, 74), (26, 74)], k=.5); i.ink('d8343c'); i.rrect(10, 45, 80, 7, 3); i.ink('4a4a60', 2.4)
    for a, b in (((34, 74), (24, 96)), ((66, 74), (76, 96)), ((50, 74), (50, 94))):
        i.tube([a, b], 4.4, '8a94b0')


# --- statuses --------------------------------------------------------------
@icon('dodge', back='2fb8a8')
def _(i):
    for k, a in enumerate((.35, .6, 1)):
        with i:
            i.c.translate(k * 17 - 14, 0)
            figure(i, [[(50, 34), (44, 58)], [(50, 38), (34, 46), (26, 38)], [(50, 38), (64, 48), (74, 42)], [(44, 58), (56, 70), (50, 90)], [(44, 58), (30, 70), (14, 72)]], mix('2fb8a8', 'ffffff', a), 8, (56, 21))


@icon('mount', back='6aa04a')
def _(i):
    i.tube([(18, 90), (18, 46), (50, 18), (82, 46), (82, 90)], 13, 'c88a4a', True); i.oval(18, 90, 8, 5); i.ink(STEEL, 2.4); i.oval(82, 90, 8, 5); i.ink(STEEL, 2.4)
    for x, y in ((22, 60), (34, 36), (66, 36), (78, 60)):
        i.oval(x, y, 2.8); i.flat(INK)


@icon('inked', back='4a3a78')
def _(i):
    i.blob([(50, 8), (62, 28), (84, 22), (80, 46), (96, 62), (72, 70), (66, 92), (48, 78), (24, 90), (26, 66), (6, 54), (26, 42), (22, 18), (42, 28)], k=.8); i.ink('17122c')
    i.oval(40, 38, 6, 9, 30); i.flat('ffffff', .7); i.oval(12, 82, 6); i.ink('17122c', 2); i.oval(90, 86, 5); i.ink('17122c', 2)


# --- gear ------------------------------------------------------------------
@icon('intern_head', back='ff86b8')
def _(i):
    i.crescent(50, 56, 34, 185, 355, 10); i.ink('ffffff'); i.rrect(8, 50, 16, 28, 6); i.ink(PINK); i.rrect(76, 50, 16, 28, 6); i.ink(PINK)
    for sx in (-1, 1):
        with i:
            i.c.translate(50, 24); i.c.scale(sx, 1); i.blob([(2, 0), (18, -16), (34, -10), (30, 12), (12, 8)], k=.8); i.ink('ff5a94')
    star5(i, 50, 24, 10); i.tube([(20, 76), (34, 88), (46, 86)], 4, 'ffffff', True)


@icon('intern_body', back='ff86b8')
def _(i):
    torso(i, PINK, 1.05, 6); i.poly([(40, 13), (60, 13), (62, 88), (38, 88)]); i.ink('ffffff', 2.2, shadow=False); i.poly([(46, 20), (54, 20), (57, 54), (50, 62), (43, 54)]); i.ink('e8447a', 2.2, shadow=False)
    i.poly([(40, 13), (50, 24), (34, 34)]); i.ink('ffc4dc', 2); i.poly([(60, 13), (50, 24), (66, 34)]); i.ink('ffc4dc', 2); star5(i, 72, 48, 7, 'ffe27a', 1.6)


@icon('intern_hands', back='ff86b8')
def _(i):
    glove(i, 'ffffff', PINK, 0, 1); star5(i, 50, 78, 9, 'ffe27a', 1.8)


def slacks(i, col, belt, trim, k=0):
    i.poly([(28, 12), (72, 12), (80, 92), (56, 92), (50, 40), (44, 92), (20, 92)]); i.ink(col); i.line([(29, 16), (71, 16)], 8, belt)
    for sx in (-1, 1):
        i.line([(50 + sx * 14, 28), (50 + sx * 19, 88)], 2.6, trim)


@icon('intern_legs', back='ff86b8')
def _(i):
    slacks(i, '4a4a78', 'ffe27a', '8a8ac0')


@icon('intern_feet', back='ff86b8')
def _(i):
    shoe(i, 'ffffff', PINK, -8, -8, 30, .8); shoe(i, 'ffffff', PINK, 10, 12, 30, .8); star5(i, 40, 34, 8, 'ffe27a', 1.6)


@icon('grill_head', back='d85a30')
def _(i):
    i.blob([(18, 52), (22, 26), (50, 14), (78, 26), (82, 52)], k=.7); i.ink('3c3c50'); i.poly([(10, 50), (90, 50), (96, 66), (4, 66)]); i.ink('e8443c'); flame(i, 50, 36, .42, 'ffb02c')


@icon('grill_body', back='d85a30')
def _(i):
    torso(i, 'e8443c', .7); i.poly([(34, 24), (66, 24), (72, 50), (76, 92), (24, 92), (28, 50)]); i.ink('55586e'); i.line([(36, 24), (30, 10)], 5, 'fff0d0'); i.line([(64, 24), (70, 10)], 5, 'fff0d0')
    flame(i, 50, 48, .5, 'ff8a2c'); i.rrect(36, 68, 28, 14, 3); i.ink('6e7290', 2.2, shadow=False)


@icon('grill_hands', back='d85a30')
def _(i):
    i.blob([(26, 88), (24, 40), (36, 14), (58, 14), (70, 38), (70, 88)], k=.5); i.ink('e8443c'); i.blob([(68, 62), (72, 42), (88, 34), (90, 52), (74, 74)], k=.7); i.ink('e8443c'); i.rrect(22, 72, 52, 20, 4); i.ink('55586e')
    for x, y in ((38, 36), (54, 36), (46, 52)):
        i.star(x, y, 6, 4, .4); i.flat('fff0d0')


@icon('grill_legs', back='d85a30')
def _(i):
    slacks(i, '6a6a58', 'e8443c', '4a4a40'); i.rrect(16, 52, 18, 18, 3); i.ink('7e7e6a', 2.4); i.rrect(66, 52, 18, 18, 3); i.ink('7e7e6a', 2.4)


@icon('grill_feet', back='d85a30')
def _(i):
    shoe(i, 'f4f4fa', '8a94b0', -8, -8, 14, .82); shoe(i, 'f4f4fa', '8a94b0', 10, 12, 14, .82)


def feather(i, x, y, r, s=1.0, col='ffffff', tip=SKY):
    with i:
        i.c.translate(x, y); i.c.rotate(math.radians(r)); i.c.scale(s, s)
        i.blob([(0, -34), (11, -18), (10, 8), (0, 24), (-10, 8), (-11, -18)], k=.9); i.ink(col, 2.8); i.blob([(0, -34), (8, -20), (0, -12), (-8, -20)], k=.8); i.flat(tip); i.line([(0, -24), (0, 32)], 2.2, '7a94c8')


@icon('skylander_head', back='58a8e8')
def _(i):
    for r in (-46, -16, 16, 46):
        feather(i, 50 + r * .5, 42 + abs(r) * .16, r, .95)
    i.crescent(50, 58, 30, 195, 345, 11); i.ink(GOLD); i.star(50, 40, 11, 4, .5); i.ink('7ff0ff', 2.4)


@icon('skylander_body', back='58a8e8')
def _(i):
    torso(i, 'f4f8ff', 1.1, 10); i.poly([(30, 15), (50, 50), (70, 15), (78, 24), (56, 66), (44, 66), (22, 24)]); i.ink('5fb4e8', 2.4, shadow=False); i.line([(26, 68), (74, 68)], 9, GOLD); feather(i, 50, 80, 180, .45)


@icon('skylander_hands', back='58a8e8')
def _(i):
    glove(i, 'f4f8ff', '5fb4e8'); feather(i, 30, 76, -40, .6); feather(i, 70, 76, 40, .6)


@icon('skylander_legs', back='58a8e8')
def _(i):
    i.poly([(28, 12), (72, 12), (90, 86), (58, 92), (50, 44), (42, 92), (10, 86)]); i.ink('f4f8ff'); i.line([(28, 17), (72, 17)], 10, '5fb4e8'); i.blob([(58, 18), (72, 34), (76, 66), (64, 58), (58, 36)], k=.7); i.ink('5fb4e8', 2.6)


@icon('skylander_feet', back='58a8e8')
def _(i):
    boot(i, 'f4f8ff', -4, 2, .95, sole=GOLD); feather(i, 26, 34, -62, .7); feather(i, 24, 50, -86, .6)


@icon('eclipse_head', back='c8962c')
def _(i):
    i.rays('fff0b0', 16, 50, 48, .5)
    for k in range(9):
        a = math.radians(-170 + k * 20); i.poly([(50 + 26 * math.cos(a - .12), 56 + 26 * math.sin(a - .12)), (50 + 48 * math.cos(a), 56 + 48 * math.sin(a)), (50 + 26 * math.cos(a + .12), 56 + 26 * math.sin(a + .12))]); i.ink('ffd24a', 2.2)
    i.oval(50, 58, 28); i.ink('201a34'); i.crescent(50, 58, 25, 120, 300, 6); i.flat('fff6d8')


@icon('eclipse_body', back='c8962c')
def _(i):
    torso(i, '2a2440', 1.05, 8); i.poly([(36, 14), (50, 34), (64, 14), (70, 90), (30, 90)]); i.ink('f8f4ff', 2.4, shadow=False)
    for x in (30, 70):
        i.line([(x + (3 if x < 50 else -3), 18), (x, 88)], 4, 'ffc83a')
    i.oval(50, 48, 13); i.ink('ffc83a', 2.6); i.oval(50, 48, 8.4); i.ink('201a34', 0, shadow=False)


@icon('eclipse_hands', back='c8962c')
def _(i):
    glove(i, '2a2440', 'ffc83a')
    for x in (32, 44, 56, 67):
        i.poly([(x - 4, 22), (x + 1, 2), (x + 5, 22)]); i.ink('ffc83a', 2)


@icon('eclipse_legs', back='c8962c')
def _(i):
    slacks(i, '2a2440', 'ffc83a', 'ffc83a')
    for sx in (-1, 1):
        i.poly([(50 + sx * 8, 22), (50 + sx * 30, 24), (50 + sx * 36, 56), (50 + sx * 18, 62)]); i.ink('f8f4ff', 2.6)


@icon('eclipse_feet', back='c8962c')
def _(i):
    boot(i, '2a2440', 0, 2, 1.0, sole='ffc83a'); i.poly([(34, 18), (58, 18), (52, 40), (40, 40)]); i.ink('ffc83a', 2.4); i.poly([(74, 60), (98, 70), (84, 74)]); i.ink('ffc83a', 2.4)


# --- weapons ---------------------------------------------------------------
@icon('wand_star', back='f07ab0')
def _(i):
    i.glow(68, 30, 34, 'fff0b0', .8); wand(i, (68, 30), (22, 84), 'ffffff', 8, 'ffe27a', 27); i.oval(68, 31, 6); i.ink(PINK, 2)


@icon('wand_star_gold', back='d8982c')
def _(i):
    i.rays('fff6c0', 12, 66, 32, .5); wand(i, (66, 32), (20, 86), PINK, 8, 'ffd24a', 31); heart(i, 66, 33, .42, 'ff5a94', 2)
    for sx, r in ((-1, 20), (1, 70)):
        i.poly([(44, 58), (30 + r * .3, 44 + r * .4), (42, 70)]); i.ink('ffffff', 2)


@icon('wand_supernova', back='5a3ac8')
def _(i):
    i.rays('ff8fe0', 16, 64, 34, .5); i.tube([(56, 44), (18, 88)], 8, 'c8d4ff'); i.star(64, 34, 36, 8, .5, 10); i.ink('ff6ac8', 3); i.star(64, 34, 24, 8, .55, 32); i.ink('ffe27a', 2.4); i.oval(64, 34, 8); i.ink('ffffff', 2)


@icon('spatula_iron', back='7a5a50')
def _(i):
    spatula(i, 0, 0, 40, 1.08)


@icon('fork_trident', back='6a6a80')
def _(i):
    with i:
        tilt(i, 40); i.tube([(50, 98), (50, 44)], 7, WOOD)
        for x in (34, 50, 66):
            i.tube([(50, 46), (x, 38), (x, 10)], 6, STEEL)
        i.rrect(42, 44, 16, 9, 3); i.ink(GOLD, 2.4)


@icon('spatula_inferno', back='c8441c')
def _(i):
    flame(i, 66, 34, 1.15, 'ff8a2c'); spatula(i, 0, 2, 40, .98, '3c3448', 'ffb02c')


@icon('spatula_sun', back='e88a1c')
def _(i):
    i.star(65, 33, 40, 12, .7); i.ink('ffe27a', 3); spatula(i, 0, 2, 40, .92, 'ffc83a', 'f8f4ff')


@icon('katana_storm', back='3a6ad0')
def _(i):
    katana(i, '9fe8ff', GOLD, '2a3a78', '9fe8ff'); i.poly([(20, 10), (36, 34), (28, 36), (40, 60), (14, 32), (24, 30)]); i.ink('ffe45c', 2.6)


@icon('pipe_comet', back='3a7ad0')
def _(i):
    i.poly([(60, 30), (4, 8), (40, 46)]); i.ink('8ad8ff', 2.4); i.poly([(56, 38), (4, 34), (48, 52)]); i.ink('ffe27a', 2)
    with i:
        tilt(i, -40); i.tube([(50, 98), (50, 44)], 9, '5a6aa0')
    i.oval(66, 34, 21); i.ink('6fe0ff'); i.star(66, 34, 13, 5, .5); i.ink('ffffff', 2)


@icon('boombox_nova', back='8a3ad8')
def _(i):
    i.rays('ff8fe0', 14, a=.4); boombox(i, '2c2458', 'ff6ac8', '6ff0ff'); i.spark(50, 16, 12)


@icon('staff_eclipse', back='c8962c')
def _(i):
    with i:
        tilt(i, 40); i.tube([(50, 100), (50, 50)], 7, '2a2440')
    for k in range(10):
        a = k * math.tau / 10; i.poly([(66 + 20 * math.cos(a - .16), 32 + 20 * math.sin(a - .16)), (66 + 33 * math.cos(a), 32 + 33 * math.sin(a)), (66 + 20 * math.cos(a + .16), 32 + 20 * math.sin(a + .16))]); i.ink('ffd24a', 2)
    i.oval(66, 32, 21); i.ink('201a34'); i.crescent(66, 32, 18, 110, 300, 5); i.flat('fff6d8')


# --- currency, menu, tabs --------------------------------------------------
@icon('stardust', back='4a6ae0')
def _(i):
    i.glow(50, 50, 48, 'bfe8ff', .8); i.star(50, 50, 40, 4, .34); i.ink('8fe0ff', 3.4); i.star(50, 50, 20, 4, .4, 45); i.ink('ffffff', 2, dk=.1, shadow=False); i.spark(82, 20, 9); i.spark(18, 80, 9)


@icon('achievement', back='c8862c')
def _(i):
    i.rays('fff0b0', 12, a=.4); cup(i)


def cup(i):
    for sx in (-1, 1):
        i.oval(50 + sx * 28, 36, 11, 13); i.c.set_line_width(11); i.c.set_source_rgb(.10, .05, .18); i.c.stroke(); i.oval(50 + sx * 28, 36, 11, 13); i.c.set_line_width(5.5); i.c.set_source_rgb(*rgb('ffc83a')); i.c.stroke()
    i.blob([(24, 16), (76, 16), (72, 46), (56, 62), (44, 62), (28, 46)], k=.5); i.ink('ffd24a'); i.rrect(44, 60, 12, 14, 2); i.ink('e8a82c', 2.4); i.rrect(28, 74, 44, 14, 4); i.ink('a8482c'); star5(i, 50, 36, 13, 'ffffff', 2)


@icon('menu_classes', back=None)
def _(i):
    for r, c, x in ((-16, 'e8443c', 32), (14, '4fd6e8', 68)):
        with i:
            i.c.translate(x, 50); i.c.rotate(math.radians(r)); i.rrect(-19, -30, 38, 60, 5); i.ink(c)
    i.rrect(29, 14, 42, 66, 5); i.ink('ffd24a'); blade(i, 0, -4, 0, .6)


def dress(i):
    i.tube([(50, 26), (50, 18), (58, 12), (50, 5), (43, 10)], 4.4, STEEL, True); i.poly([(50, 24), (68, 34), (92, 50), (82, 66), (72, 58), (76, 92), (24, 92), (28, 58), (18, 66), (8, 50), (32, 34)]); i.ink('ff6aa8'); i.poly([(42, 30), (58, 30), (50, 46)]); i.ink('ffffff', 2); star5(i, 50, 66, 12, 'ffe27a', 2)


R['menu_wardrobe'] = (None, dress)
R['tab_outfit'] = ('6a5ad8', dress)


@icon('menu_bounties', back=None)
def _(i):
    i.poly([(18, 8), (82, 12), (80, 92), (16, 88)]); i.ink('f8e2b0'); i.line([(30, 24), (70, 26)], 8, 'e8443c'); skull(i, 50, 56, .72, 'ffffff'); i.line([(32, 80), (66, 81)], 4, '9a7a50'); i.oval(50, 9, 6); i.ink('e8443c', 2.4)


@icon('menu_achievements', back=None)
def _(i):
    cup(i)


@icon('title', 'tab_title', back='7a4fd0')
def _(i):
    i.poly([(4, 40), (22, 34), (22, 72), (4, 78), (14, 58)]); i.ink('c83a6a', 2.8); i.poly([(96, 40), (78, 34), (78, 72), (96, 78), (86, 58)]); i.ink('c83a6a', 2.8); i.poly([(16, 28), (84, 28), (84, 66), (16, 66)]); i.ink('ff5a8a'); star5(i, 50, 47, 15)


@icon('tab_pieces', back='6a7ad0')
def _(i):
    with i:
        i.xf(-20, -18, 0, .6); torso(i, '5fb4e8', .9)
    with i:
        i.xf(20, 16, 0, .6); boot(i, 'e8a03c')
    with i:
        i.xf(22, -22, 0, .5); glove(i, 'ff8fc0', 'ffffff')


@icon('tab_weapon', back='c8483c')
def _(i):
    blade(i, 0, 0, 45, 1.0); blade(i, 0, 0, -45, 1.0)


# --- emotes ----------------------------------------------------------------
@icon('emote_wave', back='4fb0e8')
def _(i):
    with i:
        i.xf(0, 4, 16, 1.0); i.rrect(34, 72, 32, 22, 4); i.ink('ff6a8a')
        for x, h in ((33, 22), (43, 12), (53, 13), (63, 22)):
            i.rrect(x - 5, h, 10, 44, 5); i.ink(SKIN, 2.6)
        i.tube([(32, 62), (18, 46)], 9, SKIN); i.rrect(28, 46, 41, 32, 9); i.ink(SKIN, 2.6)
    for a, b, c in (((84, 14), (92, 26), (90, 40)), ((10, 20), (6, 32), (10, 44))):
        i.line([a, b, c], 4.4, 'ffffff', True)


@icon('emote_cheer', back='f0a030')
def _(i):
    i.rays('ffffff', 12, a=.35); figure(i, [[(50, 38), (50, 64)], [(50, 42), (32, 28), (22, 8)], [(50, 42), (68, 28), (78, 8)], [(50, 64), (38, 78), (30, 94)], [(50, 64), (62, 78), (70, 94)]], 'fff6e4', head=(50, 25)); i.spark(12, 58, 9); i.spark(88, 58, 9)


@icon('emote_victory', back='e84a7c')
def _(i):
    i.rrect(34, 70, 32, 24, 4); i.ink('5ad0ff'); i.tube([(42, 56), (30, 12)], 11, SKIN); i.tube([(56, 56), (68, 12)], 11, SKIN); i.rrect(30, 48, 40, 28, 9); i.ink(SKIN); i.rrect(38, 54, 30, 9, 4); i.ink(SKIN, 2.2); i.spark(50, 22, 10)


@icon('emote_sit', back='6ab868')
def _(i):
    figure(i, [[(40, 34), (40, 62)], [(40, 40), (52, 52), (62, 50)], [(40, 62), (66, 62), (68, 88)], [(40, 62), (60, 66), (62, 90)]], 'fff6e4', head=(41, 20)); i.rrect(16, 68, 42, 10, 3); i.ink('b07a48'); i.rrect(20, 78, 8, 16, 2); i.ink('8a5a34')


@icon('emote_talk', back='7a6ae8')
def _(i):
    i.poly([(10, 16), (72, 16), (72, 56), (40, 56), (24, 74), (26, 56), (10, 56)]); i.ink('ffffff', dk=.12)
    for x in (26, 41, 56):
        i.oval(x, 36, 5); i.flat('e8447a')
    i.poly([(50, 62), (92, 62), (92, 88), (84, 88), (86, 97), (74, 88), (50, 88)]); i.ink('ffd24a')


@icon('emote_ultimate', back='c83a34')
def _(i):
    i.rays('ffd8a0', 14, 50, 84, .4); figure(i, [[(56, 34), (46, 58)], [(56, 38), (76, 48), (92, 34)], [(54, 40), (40, 58), (40, 84)], [(46, 58), (66, 66), (66, 88)], [(46, 58), (26, 70), (10, 86)]], 'fff6e4', head=(62, 20)); i.line([(8, 93), (92, 93)], 4.4, 'ffe27a')
