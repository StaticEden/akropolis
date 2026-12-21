"""Item icons: weapons, five gear slots times nine sets, junk, empty-slot silhouettes."""
import math
from iconkit import *
from icons_abilities import coin, snow, note, skull, SKIN, WOOD, STEEL, BRZ, GOLD, BONE

R = {}
# set: backing, primary, secondary, metal
SETS = {
    'ragged': ('6a5a40', '9c7a54', '5d6b52', '8a7a60'), 'ronin': ('5a2430', '363b58', 'b83a38', 'd8b25a'),
    'tweaker': ('55663a', '8c9c50', '755680', 'b0b0a8'), 'hype': ('1f7484', 'f2efe6', '2fb9cc', 'ff6ac0'),
    'shadow': ('45308a', '35295a', '7a49d0', 'f0be4c'), 'hoplite': ('7a3a2c', 'c98f4a', 'b03c34', 'e8c07a'),
    'grove': ('48603a', '667c46', '94623c', 'c7d07a'), 'frost': ('3a6a88', 'e3ecf2', '5a8fb0', '9fe6fa'),
    'kolossus': ('8a6a2a', 'ece6d8', 'b8ac98', 'f2bb3c'),
}


def item(name, back):
    def d(f):
        R[name] = (back, f)
        return f
    return d


def cracks(i, lines, w=2.8):
    for l in lines:
        i.line(l, w + 2, '6a4a14', a=.8); i.line(l, w, 'ffd25a')


def leaf(i, x, y, r, s=1.0, col='8fae52'):
    with i:
        i.c.translate(x, y); i.c.rotate(math.radians(r)); i.c.scale(s, s)
        i.blob([(0, -13), (5, -3), (0, 11), (-5, -3)], k=.9); i.ink(col, 2, shadow=False); i.line([(0, -8), (0, 9)], 1.1, darken(col, .5))


def fur(i, pts, col, r=7):
    for x, y in pts:
        i.oval(x, y, r); i.ink(col, 2.2, dk=.15)


# --- head ------------------------------------------------------------------
def head(i, s, P, S, M):
    if s == 'ragged':
        i.poly([(6, 64), (50, 18), (94, 64), (50, 76)]); i.ink('d2ac64')
        for k in range(7):
            x = 14 + k * 12; i.line([(50, 22), (x, 66 + 5 * (1 - abs(k - 3) / 3))], 1.8, '8a6530')
        i.line([(30, 74), (36, 90)], 3, S); i.line([(70, 74), (64, 90)], 3, S)
    elif s == 'ronin':
        i.poly([(10, 74), (24, 46), (76, 46), (90, 74), (72, 84), (28, 84)]); i.ink(P)
        for y in (56, 65, 74):
            i.line([(20, y), (80, y)], 2.6, S)
        i.blob([(24, 48), (32, 26), (50, 18), (68, 26), (76, 48), (50, 54)], k=.8); i.ink(P)
        i.poly([(46, 42), (22, 28), (10, 4), (30, 18), (50, 26), (70, 18), (90, 4), (78, 28), (54, 42)]); i.ink(M); i.oval(50, 37, 6); i.ink(S, 2.2)
    elif s == 'tweaker':
        i.blob([(16, 62), (20, 34), (50, 18), (80, 34), (84, 62)], k=.8); i.ink(P)
        for x in (32, 50, 68):
            i.line([(x, 26), (x - (50 - x) * .15, 58)], 2.4, darken(P, .4))
        i.rrect(11, 58, 78, 19, 7); i.ink(S)
        for x in range(20, 86, 10):
            i.line([(x, 61), (x, 74)], 2, darken(S, .4))
        i.oval(50, 15, 9); i.ink('d8a040', 2.6); i.poly([(62, 40), (72, 44), (66, 52), (58, 48)]); i.ink('c25a4a', 1.8, shadow=False)
    elif s == 'hype':
        i.blob([(14, 54), (18, 34), (50, 24), (82, 34), (86, 54)], k=.7); i.c.set_line_width(15); i.c.set_source_rgb(*darken(P, .8)); i.c.stroke_preserve(); i.c.set_line_width(9); i.c.set_source_rgb(*rgb(P)); i.c.stroke()
        i.poly([(10, 50), (90, 50), (98, 70), (74, 80), (26, 80), (2, 70)]); i.ink(S); i.poly([(18, 55), (54, 55), (34, 76), (24, 76)]); i.flat('ffffff', .4); i.line([(8, 68), (30, 76), (70, 76), (92, 68)], 3, M)
    elif s == 'shadow':
        i.blob([(4, 72), (30, 60), (70, 60), (96, 72), (70, 86), (30, 86)]); i.ink(P); i.poly([(24, 70), (38, 34), (60, 8), (86, 14), (66, 28), (76, 70)]); i.ink(P)
        i.poly([(27, 60), (74, 60), (77, 72), (23, 72)]); i.ink(S, 2.6); i.rrect(41, 57, 19, 17, 2); i.ink(M, 2.4); i.rrect(46, 62, 9, 7, 1); i.flat(darken(M, .7))
    elif s == 'hoplite':
        i.blob([(18, 30), (36, 6), (66, 4), (90, 24), (94, 52), (82, 54), (74, 32), (50, 20)], k=.6); i.ink(S)
        for k in range(5):
            a = math.radians(-120 + k * 32); i.line([(52 + 22 * math.cos(a), 42 + 22 * math.sin(a)), (52 + 34 * math.cos(a), 40 + 34 * math.sin(a))], 2, darken(S, .4))
        i.poly([(22, 48), (28, 28), (50, 20), (72, 28), (78, 48), (74, 92), (56, 88), (54, 58), (46, 58), (44, 88), (26, 92)]); i.ink(P)
        i.poly([(28, 50), (44, 54), (42, 62), (30, 60)]); i.flat('1a1018'); i.poly([(72, 50), (56, 54), (58, 62), (70, 60)]); i.flat('1a1018'); i.line([(50, 24), (50, 54)], 3, lighten(P, .5))
    elif s == 'grove':
        for a in range(-150, 151, 25):
            t = math.radians(a + 90); x, y = 50 + 33 * math.cos(t), 54 - 27 * math.sin(t) * -1
            leaf(i, x, y, a + 160, 1.3, '8fae52' if (a // 25) % 2 else '6f9440')
        for x, y in ((24, 72), (76, 72), (50, 82)):
            i.oval(x, y, 5.5); i.ink('5a4a7c', 2)
    elif s == 'frost':
        i.blob([(16, 90), (12, 46), (30, 16), (50, 8), (70, 16), (88, 46), (84, 90)], k=.7); i.ink(S); i.blob([(32, 88), (28, 54), (50, 34), (72, 54), (68, 88)], k=.7); i.flat('16202e')
        fur(i, [(50 + 27 * math.cos(math.radians(a)), 62 + 29 * math.sin(math.radians(a))) for a in range(130, 415, 24)], P, 7.5)
        i.poly([(44, 16), (50, 2), (56, 16)]); i.ink(M, 2)
    else:
        i.blob([(20, 44), (28, 18), (50, 10), (72, 18), (80, 44), (72, 78), (50, 92), (28, 78)], k=.7); i.ink(P); i.poly([(29, 44), (45, 48), (42, 55), (31, 53)]); i.flat('ffd25a'); i.poly([(71, 44), (55, 48), (58, 55), (69, 53)]); i.flat('ffd25a')
        i.poly([(50, 44), (56, 66), (44, 66)]); i.ink(P, 1.4, shadow=False); i.line([(40, 77), (60, 77)], 3, S); cracks(i, [[(50, 10), (44, 24), (54, 32), (47, 44)], [(76, 60), (64, 64), (66, 74)], [(22, 60), (32, 66)]])


# --- body ------------------------------------------------------------------
def torso(i, col, sleeve=1.0, flare=0, ol=3.2):
    if sleeve:
        for sx in (-1, 1):
            with i:
                i.c.translate(50, 0); i.c.scale(sx, 1)
                i.poly([(18, 18), (30, 22), (30 + 13 * sleeve, 22 + 42 * sleeve), (20 + 11 * sleeve, 28 + 42 * sleeve), (16, 42)]); i.ink(darken(col, .12), ol)
    i.poly([(30, 16), (42, 12), (50, 20), (58, 12), (70, 16), (74, 40), (71 + flare, 90), (29 - flare, 90), (26, 40)]); i.ink(col, ol)


def body(i, s, P, S, M):
    if s == 'ragged':
        torso(i, P, .7); i.line([(27, 62), (73, 62)], 7, S); i.poly([(54, 34), (68, 32), (68, 46), (56, 46)]); i.ink(S, 1.8, shadow=False); i.poly([(42, 14), (50, 34), (58, 14)]); i.flat('2a1c18', .75)
        for x in (32, 44, 58):
            i.poly([(x, 91), (x + 5, 82), (x + 9, 91)]); i.flat(darken('6a5a40', .5))
    elif s == 'ronin':
        for sx in (-1, 1):
            for k in range(3):
                with i:
                    i.c.translate(50, 0); i.c.scale(sx, 1); i.poly([(20, 16 + k * 12), (40 + k * 2, 22 + k * 12), (42 + k * 2, 36 + k * 12), (22, 30 + k * 12)]); i.ink(P, 2.4); i.line([(22, 28 + k * 12), (41 + k * 2, 33 + k * 12)], 2.4, S)
        i.poly([(30, 14), (70, 14), (74, 62), (26, 62)]); i.ink(P)
        for y in (28, 40, 52):
            i.line([(29, y), (71, y)], 3, S)
        i.poly([(24, 62), (76, 62), (82, 92), (18, 92)]); i.ink(P)
        for x in (36, 50, 64):
            i.line([(x, 64), (50 + (x - 50) * 1.3, 90)], 2.2, '14121c')
        i.line([(26, 62), (74, 62)], 7, S); i.oval(50, 24, 6); i.ink(M, 2.2)
    elif s == 'tweaker':
        torso(i, S, 1.05, 4); i.poly([(32, 18), (68, 18), (72, 80), (28, 80)]); i.ink('c08a3c', 2.6); i.poly([(35, 17), (44, 14), (46, 70), (32, 70)]); i.ink(P, 2.6); i.poly([(65, 17), (56, 14), (54, 70), (68, 70)]); i.ink(P, 2.6)
        i.line([(50, 24), (50, 78)], 2.6, M); i.rrect(57, 44, 10, 12, 1); i.ink('c25a4a', 1.6, shadow=False); i.line([(24, 84), (76, 84)], 3, lighten(S, .4))
    elif s == 'hype':
        torso(i, P, 1.0); i.blob([(30, 20), (36, 6), (64, 6), (70, 20), (50, 34)], k=.8); i.ink(S); i.oval(50, 18, 11, 8); i.flat('1b2a34'); i.line([(44, 28), (43, 44)], 2.6, M); i.line([(56, 28), (57, 44)], 2.6, M)
        i.poly([(28, 54), (72, 40), (73, 52), (28, 66)]); i.ink(M, 1.6, shadow=False); i.poly([(34, 70), (66, 70), (70, 86), (30, 86)]); i.ink(S, 2, shadow=False)
    elif s == 'shadow':
        torso(i, P, 1.05, 9); i.poly([(44, 14), (56, 14), (62, 90), (38, 90)]); i.ink(S, 2.2, shadow=False)
        i.blob([(32, 18), (38, 42), (50, 52), (62, 42), (68, 18)], False, .8); i.c.set_line_width(8); i.c.set_source_rgb(*darken(M, .8)); i.c.stroke()
        i.blob([(32, 18), (38, 42), (50, 52), (62, 42), (68, 18)], False, .8); i.c.set_line_width(4.6); i.c.set_dash([4, 5.5]); i.c.set_source_rgb(*rgb(M)); i.c.stroke(); i.c.set_dash([])
        coin(i, 50, 59, 10)
    elif s == 'hoplite':
        i.poly([(26, 66), (74, 66), (80, 92), (20, 92)]); i.ink(S)
        for x in (34, 45, 56, 67):
            i.line([(x, 70), (50 + (x - 50) * 1.2, 91)], 2.6, darken(S, .5))
        i.poly([(24, 16), (40, 12), (50, 24), (60, 12), (76, 16), (72, 40), (74, 68), (26, 68), (28, 40)]); i.ink(P)
        i.blob([(32, 38), (40, 46), (49, 40)], False); i.c.set_line_width(3); i.c.set_source_rgb(*darken(P, .5)); i.c.stroke(); i.blob([(68, 38), (60, 46), (51, 40)], False); i.c.stroke()
        i.line([(50, 30), (50, 62)], 2.4, darken(P, .45)); i.line([(40, 54), (60, 54)], 2.4, darken(P, .45)); i.line([(26, 66), (74, 66)], 5, M)
    elif s == 'grove':
        torso(i, S, .45); i.line([(50, 22), (50, 88)], 2.4, darken(S, .6))
        for y in (32, 44, 56):
            i.line([(44, y), (56, y + 5)], 2.4, M); i.line([(56, y), (44, y + 5)], 2.4, M)
        for x, y, r in ((22, 22, -50), (30, 16, -25), (78, 22, 50), (70, 16, 25), (16, 32, -70), (84, 32, 70), (32, 84, 160), (44, 87, 175), (56, 87, 185), (68, 84, 200)):
            leaf(i, x, y, r, 1.25)
        i.line([(27, 70), (73, 70)], 6, P)
    elif s == 'frost':
        torso(i, S, 1.0, 5); fur(i, [(30, 20), (38, 28), (50, 32), (62, 28), (70, 20)], P, 8.5); fur(i, [(24, 88), (35, 90), (46, 91), (57, 91), (68, 90), (78, 88)], P, 6.5); fur(i, [(12, 66), (88, 66)], P, 7); i.line([(50, 40), (50, 82)], 3, P); snow(i, 38, 60, 9, w=2)
    else:
        for sx in (-1, 1):
            with i:
                i.c.translate(50, 0); i.c.scale(sx, 1); i.blob([(18, 18), (34, 8), (47, 20), (44, 40), (24, 40)], k=.6); i.ink(P)
        i.poly([(28, 16), (42, 14), (50, 24), (58, 14), (72, 16), (74, 52), (66, 90), (34, 90), (26, 52)]); i.ink(P); cracks(i, [[(50, 26), (44, 42), (56, 54), (48, 70), (54, 88)], [(56, 54), (70, 48)], [(44, 42), (30, 36)], [(82, 14), (78, 28), (86, 34)]]); i.oval(51, 50, 8); i.ink(M, 2.4)


# --- hands -----------------------------------------------------------------
def glove(i, col, cuff, x=0, flip=1, cuffw=0):
    with i:
        i.c.translate(50 + x, 0); i.c.scale(flip, 1)
        i.poly([(-13 - cuffw, 62), (13 + cuffw, 62), (15 + cuffw, 92), (-15 - cuffw, 92)]); i.ink(cuff)
        i.tube([(13, 52), (22, 40)], 8, col, False, 3)
        for k in range(4):
            h = (18, 10, 8, 14)[k]; i.rrect(-15 + k * 7.2, h, 7.4, 44, 3.6); i.ink(col, 2, shadow=False)
        i.rrect(-15, 36, 29, 30, 7); i.ink(col, 2.6, shadow=False)


def hands(i, s, P, S, M):
    col, cuff, w = {'ragged': (SKIN, P, 0), 'ronin': (P, P, 3), 'tweaker': (S, P, 2), 'hype': (SKIN, S, 1), 'shadow': (P, S, 5), 'hoplite': (SKIN, P, 3), 'grove': (SKIN, S, 1), 'frost': (S, S, 2), 'kolossus': (P, P, 4)}[s]
    if s in ('tweaker', 'frost'):
        c2 = 'd8843c' if s == 'tweaker' else col
        for x, f, c in ((-22, 1, col), (24, -1, c2)):
            with i:
                i.c.translate(50 + x, 0); i.c.scale(f, 1); i.tube([(10, 56), (21, 42)], 11, c); i.blob([(-15, 60), (-16, 30), (0, 14), (15, 30), (14, 60)], k=.7); i.ink(c); i.rrect(-17, 58, 33, 30, 5); i.ink(cuff if f > 0 else darken(c2, .25))
                if s == 'frost':
                    fur(i, [(-13, 62), (-4, 64), (5, 64), (13, 62)], P, 6.5)
                else:
                    [i.line([(-15, y), (14, y)], 2.4, darken(cuff, .4)) for y in (66, 74, 82)]
        if s == 'frost':
            snow(i, 28, 40, 9, w=2); snow(i, 74, 40, 9, w=2)
        return
    glove(i, col, cuff, -22, 1, w); glove(i, col, cuff, 24, -1, w)
    for x in (28, 74):
        if s == 'ragged':
            for y in (46, 54, 64, 73, 82):
                i.line([(x - 13, y + 3), (x + 13, y - 3)], 4.6, 'd9c9a4'); i.line([(x - 13, y + 5.6), (x + 13, y - .4)], 1.4, '7a6442')
        elif s == 'ronin':
            for y in (68, 76, 84):
                i.line([(x - 14, y), (x + 14, y)], 3, S)
            i.oval(x, 48, 7); i.ink(M, 2)
        elif s == 'hype':
            i.line([(x - 14, 72), (x + 14, 72)], 4, 'ffffff'); i.line([(x - 14, 80), (x + 14, 80)], 4, M)
        elif s == 'shadow':
            for k, c in ((-8, M), (0, 'ff5cb0'), (8, '7ff0ff')):
                i.oval(x + k, 34, 4); i.ink(c, 1.8, shadow=False)
            i.line([(x - 18, 66), (x + 18, 66)], 3, M)
        elif s == 'hoplite':
            i.line([(x, 66), (x, 90)], 3, lighten(P, .5)); i.line([(x - 16, 65), (x + 16, 65)], 4, S); i.line([(x - 17, 89), (x + 17, 89)], 4, M)
        elif s == 'grove':
            i.line([(x - 13, 64), (x + 13, 72), (x - 13, 80), (x + 13, 88)], 3.4, P); leaf(i, x - 10, 66, -40, 1.0); leaf(i, x + 10, 78, 40, 1.0); leaf(i, x, 50, 0, .9)
        else:
            cracks(i, [[(x - 8, 40), (x, 50), (x - 4, 62), (x + 6, 74), (x, 90)]]); i.oval(x + 2, 48, 4); i.flat(M)


# --- legs ------------------------------------------------------------------
def legs(i, s, P, S, M):
    if s in ('ronin', 'hoplite'):
        if s == 'ronin':
            i.poly([(28, 14), (72, 14), (92, 88), (54, 90), (50, 50), (46, 90), (8, 88)]); i.ink(P)
            for x in (-28, -18, -9, 9, 18, 28):
                i.line([(50 + x * .5, 26), (50 + x * 1.15, 86)], 2.2, '14121f')
            i.line([(27, 18), (73, 18)], 9, S); i.poly([(44, 14), (56, 14), (60, 36), (50, 30), (40, 36)]); i.ink(S, 2.2, shadow=False); i.line([(12, 84), (44, 86)], 3, M); i.line([(56, 86), (88, 84)], 3, M)
        else:
            i.poly([(24, 30), (76, 30), (84, 84), (16, 84)]); i.ink(S)
            for k in range(6):
                x = 24 + k * 9; i.poly([(x, 28), (x + 8, 28), (50 + (x + 8 - 50) * 1.24, 74), (50 + (x + 4 - 50) * 1.24, 80), (50 + (x - 50) * 1.24, 74)]); i.ink('d9c9a4' if k % 2 else P, 2, shadow=False)
            i.rrect(20, 16, 60, 15, 3); i.ink(P); i.oval(50, 23, 6.5); i.ink(M, 2)
        return
    base = {'ragged': S, 'tweaker': '6b7690', 'hype': P, 'shadow': P, 'grove': S, 'frost': S, 'kolossus': P}[s]
    i.poly([(26, 14), (74, 14), (80, 90), (56, 90), (50, 42), (44, 90), (20, 90)]); i.ink(base); i.line([(26, 18), (74, 18)], 7, {'ragged': P, 'tweaker': P, 'hype': S, 'shadow': S, 'grove': P, 'frost': P, 'kolossus': M}[s])
    if s == 'ragged':
        i.poly([(26, 54), (40, 52), (40, 66), (25, 66)]); i.ink(P, 1.8, shadow=False); i.line([(24, 56), (28, 60)], 1.8, 'efe4c8'); i.line([(50, 18), (46, 32)], 3, 'd9c9a4')
        for x in (24, 34, 62, 72):
            i.poly([(x, 92), (x + 4, 82), (x + 8, 92)]); i.flat('33291e')
    elif s == 'tweaker':
        i.oval(64, 58, 6, 8); i.flat(SKIN); i.poly([(50, 18), (74, 18), (78, 60), (55, 60)]); i.flat(P, .55); i.line([(24, 80), (43, 80)], 6, S); i.line([(50, 20), (56, 30), (52, 38)], 2.4, 'efe4c8')
    elif s == 'hype':
        for sx in (-1, 1):
            i.line([(50 + sx * 21, 22), (50 + sx * 27, 88)], 4, S); i.line([(50 + sx * 16.5, 22), (50 + sx * 21, 88)], 2.4, M)
    elif s == 'shadow':
        i.line([(38, 24), (32, 88)], 2.6, S); i.line([(62, 24), (68, 88)], 2.6, S); i.rrect(43, 12, 14, 13, 2); i.ink(M, 2.2); i.blob([(62, 22), (72, 40), (76, 24)], False); i.c.set_line_width(3); i.c.set_dash([3, 4]); i.c.set_source_rgb(*rgb(M)); i.c.stroke(); i.c.set_dash([])
    elif s == 'grove':
        leaf(i, 32, 42, -20, 1.4); leaf(i, 68, 42, 20, 1.4); leaf(i, 28, 72, -10, 1.3); leaf(i, 72, 72, 10, 1.3); i.line([(22, 84), (43, 84)], 5, P); i.line([(57, 84), (78, 84)], 5, P)
    elif s == 'frost':
        fur(i, [(22, 86), (31, 88), (41, 87), (59, 87), (69, 88), (78, 86)], P, 6.5); fur(i, [(30, 52), (70, 52)], P, 7); snow(i, 34, 34, 7, w=1.8); snow(i, 66, 34, 7, w=1.8)
    else:
        for sx in (-1, 1):
            for k in (-7, 0, 7):
                i.line([(50 + sx * 17 + k * .8, 34), (50 + sx * 20 + k, 84)], 2.4, darken(P, .3))
        cracks(i, [[(34, 26), (28, 42), (38, 56), (30, 76)], [(66, 24), (72, 48), (64, 66), (72, 88)]]); i.rrect(17, 83, 29, 10, 2); i.ink(S, 2.4); i.rrect(54, 83, 29, 10, 2); i.ink(S, 2.4)


# --- feet ------------------------------------------------------------------
def shoe(i, col, sole, x=0, y=0, h=30, s=1.0):
    with i:
        i.c.translate(x, y); i.c.scale(s, s)
        i.poly([(18, 66 - h), (42, 66 - h), (43, 58), (64, 66), (76, 72), (78, 82), (17, 82)]); i.ink(col); i.rrect(14, 80, 67, 8, 3); i.ink(sole, 2.4)


def feet(i, s, P, S, M):
    def pair(fn):
        with i:
            i.c.translate(22, -20); i.c.scale(.86, .86); fn(True)
        fn(False)
    if s in ('ragged', 'ronin'):
        def f(b):
            i.poly([(8, 74), (74, 74), (84, 82), (80, 90), (8, 90)]); i.ink('c9a25c' if s == 'ronin' else P); i.blob([(18, 74), (18, 46), (34, 42), (40, 62), (64, 66), (74, 74)], k=.5); i.ink(P if s == 'ronin' else SKIN, 2.6)
            for a, b2 in (((40, 62), (54, 74)), ((18, 54), (38, 54)), ((54, 65), (42, 74))):
                i.line([a, b2], 4, S if s == 'ronin' else '6a4a2c')
        pair(f)
    elif s == 'tweaker':
        with i:
            i.c.translate(24, -20); i.c.scale(.84, .84); shoe(i, S, 'e8e2d4'); i.line([(44, 62), (52, 56)], 2.6, 'fff'  'fff'); i.line([(52, 66), (60, 60)], 2.6, 'ffffff')
        i.poly([(6, 78), (70, 78), (80, 84), (76, 92), (6, 92)]); i.ink('b5763c'); i.blob([(14, 78), (14, 54), (30, 52), (36, 68), (58, 70), (70, 78)], k=.5); i.ink('e8e2d4', 2.6); i.line([(36, 66), (50, 78)], 5, P); i.line([(52, 68), (40, 78)], 5, P)
    elif s == 'hype':
        def f(b):
            i.blob([(20, 52), (2, 40), (-2, 26), (12, 30), (8, 18), (24, 30), (30, 46)], k=.6); i.ink(lighten(M, .3), 2.4); shoe(i, P, M, 6, 4, 26); i.poly([(26, 62), (52, 66), (40, 80), (24, 80)]); i.ink(S, 1.8, shadow=False); i.line([(50, 64), (58, 58)], 2.6, S); i.line([(58, 67), (66, 62)], 2.6, S)
        pair(f)
    elif s == 'shadow':
        def f(b):
            i.poly([(16, 34), (42, 34), (42, 62), (62, 66), (76, 58), (74, 44), (86, 50), (88, 70), (76, 86), (14, 86)]); i.ink(P); i.line([(16, 40), (42, 40)], 6, S); i.oval(76, 45, 4.4); i.ink(M, 2); i.rrect(24, 60, 13, 10, 1); i.ink(M, 2, shadow=False)
        pair(f)
    elif s == 'hoplite':
        for x in (-19, 19):
            with i:
                i.c.translate(x, 0); i.poly([(38, 10), (62, 10), (66, 44), (60, 78), (40, 78), (34, 44)]); i.ink(P); i.blob([(41, 14), (50, 6), (59, 14), (56, 28), (44, 28)]); i.ink(M, 2, shadow=False); i.line([(50, 32), (50, 74)], 3, lighten(P, .5)); i.rrect(33, 78, 34, 11, 3); i.ink(S, 2.6)
    else:
        def f(b):
            if s == 'grove':
                shoe(i, S, '3a2a20', 0, 2, 32); leaf(i, 22, 38, -30, 1.1); leaf(i, 32, 36, 0, 1.1); leaf(i, 42, 40, 30, 1.1); i.line([(20, 56), (42, 62)], 3.4, P); i.line([(20, 66), (46, 66)], 3.4, P)
            elif s == 'frost':
                shoe(i, S, '2c3a4a', 0, 2, 30); fur(i, [(17, 40), (26, 38), (35, 38), (44, 41)], P, 7.5); snow(i, 30, 62, 8, w=2); i.poly([(66, 74), (72, 60), (77, 76)]); i.ink(M, 2)
            else:
                i.rrect(10, 80, 74, 11, 1); i.ink(S); i.rrect(16, 72, 62, 9, 1); i.ink(P, 2.6); i.poly([(20, 32), (46, 32), (46, 56), (68, 64), (72, 73), (20, 73)]); i.ink(P); cracks(i, [[(32, 34), (28, 48), (38, 58), (34, 72)], [(38, 58), (54, 62)]])
        pair(f)


for _s, (_b, _p, _q, _m) in SETS.items():
    for _n, _f in (('head', head), ('body', body), ('hands', hands), ('legs', legs), ('feet', feet)):
        R['%s_%s' % (_s, _n)] = (_b, (lambda i, f=_f, s=_s, p=_p, q=_q, m=_m: f(i, s, p, q, m)))


# --- weapons (drawn upright, tilted 45 degrees) ------------------------------
def tilt(i, rot=42, s=1.08):
    i.xf(0, 0, rot, s)


@item('staff_branch', '6a5a40')
def _(i):
    with i:
        tilt(i); i.tube([(50, 104), (47, 70), (52, 40), (49, 4)], 8, WOOD, True); i.tube([(51, 34), (62, 22)], 5, WOOD); leaf(i, 66, 15, 35, 1.1); i.oval(49, 60, 3); i.flat('5a3a1c')


@item('staff_bronze', '7a5a34')
def _(i):
    with i:
        tilt(i); i.tube([(50, 104), (50, -4)], 8, '7a4a2c')
        for y in (-8, 40, 60, 90):
            i.rrect(43, y, 14, 14 if y != -8 else 22, 3); i.ink(BRZ, 2.6)
        i.line([(46, 52), (54, 58)], 2, 'e8c07a')


def katana(i, blade, guard, wrap, glow=None):
    with i:
        tilt(i)
        if glow:
            i.glow(50, 26, 44, glow, .75)
        i.poly([(47, -8), (55, 2), (57, 34), (55, 66), (46, 66), (48, 34)]); i.ink(blade, 2.8); i.line([(52, 4), (53.4, 34), (51, 64)], 1.6, lighten(blade, .8) if glow else darken(blade, .35))
        i.oval(50, 68, 12, 4.4); i.ink(guard, 2.4); i.rrect(45.5, 71, 9, 32, 3); i.ink(wrap, 2.6)
        for y in (75, 82, 89, 96):
            i.line([(46, y), (54, y + 4)], 1.8, 'efe4c8')


@item('katana_iron', '4a5060')
def _(i):
    katana(i, STEEL, '8a8f9c', '4a2f3a')


@item('katana_dawn', 'a8562a')
def _(i):
    i.rays('ffe0a0', 14, a=.25); katana(i, 'ffb84f', GOLD, '7a1f2c', 'ffd98a')


@item('pipe_glass', '4a7a5a')
def _(i):
    with i:
        tilt(i, 40); i.tube([(50, 98), (50, 40)], 10, 'b8e4e0'); i.oval(50, 24, 20); i.ink('b8e4e0', a=.92); i.oval(50, 28, 11, 9); i.flat('8fd84a', .8); i.oval(43, 16, 4, 6, 30); i.flat('ffffff', .9)
    i.line([(74, 20), (80, 12), (76, 4)], 3, 'e6ffe0', True, .6)


@item('pipe_bent', '5a6a70')
def _(i):
    with i:
        tilt(i, 36); i.tube([(50, 100), (50, 34), (52, 18), (72, 10)], 13, '9aa8b0', False); i.rrect(41, 60, 18, 11, 2); i.ink('b5763c', 2.6); i.poly([(66, -2), (80, 2), (76, 22), (62, 18)]); i.ink('7f8d96', 2.6)
        i.line([(46, 80), (54, 90)], 2.4, '8a4a2a')


@item('bat_nail', '7a4a34')
def _(i):
    with i:
        tilt(i)
        for x, y, a in ((60, 6, 20), (62, 22, 0), (38, 12, 180), (37, 28, 200), (58, 38, 10)):
            r = math.radians(a); i.line([(x, y), (x + 15 * math.cos(r), y + 15 * math.sin(r))], 5.4, '20161c'); i.line([(x, y), (x + 15 * math.cos(r), y + 15 * math.sin(r))], 2.6, 'd9dfe6')
        i.poly([(40, -4), (60, -4), (62, 34), (55, 76), (45, 76), (38, 34)]); i.ink('c08a52'); i.rrect(44, 74, 12, 28, 3); i.ink('3a2f3c', 2.6)
        for y in (80, 88):
            i.line([(45, y), (55, y + 5)], 2, 'c25a4a')


def boombox(i, col, trim, spk):
    i.crescent(50, 38, 27, 185, 355, 9); i.ink(trim, 2.6); i.rrect(8, 34, 84, 50, 6); i.ink(col)
    for x in (27, 73):
        i.oval(x, 62, 15); i.ink('2a2632', 2.4, shadow=False); i.oval(x, 62, 9); i.ink(spk, 1.4, shadow=False); i.oval(x, 62, 3); i.flat('1a1420')
    i.rrect(43, 52, 14, 22, 2); i.ink(trim, 2, shadow=False); i.rrect(16, 39, 68, 7, 2); i.flat('1a1822')
    for k in range(8):
        i.rrect(19 + k * 8, 41, 5, 3, 1); i.flat(('7dff9a', 'ffe45c', 'ff6a5c')[min(2, k // 3)])


@item('boombox_small', '35606c')
def _(i):
    boombox(i, '9aa6b4', '5c6a7a', '8ab4c8')


@item('boombox_gold', '8a6a1f')
def _(i):
    i.rays('fff0b0', 12); boombox(i, GOLD, 'ffe9a8', 'ff6ac0'); i.spark(86, 34, 11); i.spark(14, 78, 7)


@item('mic_ribbon', '7a3a6c')
def _(i):
    with i:
        tilt(i, 36, 1.0); i.line([(50, 96), (50, 80)], 8, '20161c'); i.rrect(44, 54, 12, 42, 4); i.ink('4a4456'); i.rrect(33, 4, 34, 48, 13); i.ink('c9d0da')
        for y in range(12, 48, 6):
            i.line([(37, y), (63, y)], 1.8, '6a7280')
        i.rrect(30, 24, 40, 7, 2); i.ink(GOLD, 2)
    i.blob([(30, 74), (12, 66), (20, 88), (40, 82), (56, 94)], False); i.c.set_line_width(8); i.c.set_source_rgb(*darken('ff5cb0', .8)); i.c.stroke(); i.blob([(30, 74), (12, 66), (20, 88), (40, 82), (56, 94)], False); i.c.set_line_width(4.6); i.c.set_source_rgb(*rgb('ff5cb0')); i.c.stroke()


@item('wand_bone', '4a3f6a')
def _(i):
    with i:
        tilt(i)
        for x in (44, 56):
            i.oval(x, 6, 8); i.ink(BONE); i.oval(x, 94, 7); i.ink(BONE)
        i.poly([(45, 8), (55, 8), (53, 50), (55, 92), (45, 92), (47, 50)]); i.ink(BONE); i.line([(46, 76), (54, 80)], 4, '6a3fc4'); i.line([(46, 70), (54, 74)], 4, '6a3fc4')
    i.spark(80, 14, 13, 'd9b8ff')


@item('tome_shadow', '3f2a7a')
def _(i):
    i.glow(50, 50, 46, 'a06bff', .4)
    with i:
        i.xf(0, 0, -8); i.poly([(22, 16), (80, 12), (84, 82), (26, 88)]); i.ink('efe4c8'); i.poly([(16, 12), (74, 10), (78, 82), (20, 86)]); i.ink('3a2768'); i.poly([(16, 12), (27, 11.5), (31, 85.5), (20, 86)]); i.ink('5a3aa0', 2, shadow=False)
        for x, y in ((68, 14), (72, 76)):
            i.oval(x, y, 5); i.ink(GOLD, 2, shadow=False)
        i.oval(52, 47, 15); i.ink(GOLD, 2.2, shadow=False); i.crescent(54, 47, 7, 60, 300, 6); i.flat('3a2768')


@item('staff_moon', '4a3aa0')
def _(i):
    with i:
        tilt(i); i.tube([(50, 106), (50, 36)], 7, '4a3a7a'); i.glow(50, 14, 36, 'cfe0ff', .8); i.crescent(50, 14, 17, 120, 420, 11); i.ink('dfe9ff', 2.8); i.oval(50, 14, 6); i.ink('a06bff', 2); i.rrect(44, 36, 12, 9, 2); i.ink(GOLD, 2.4); i.rrect(44, 70, 12, 6, 2); i.ink(GOLD, 2.2)


# --- junk ------------------------------------------------------------------
@item('junk_tusk', '5a6040')
def _(i):
    i.blob([(18, 84), (12, 58), (30, 30), (70, 12), (52, 34), (42, 56), (40, 82)], k=.8); i.ink(BONE); leaf(i, 58, 40, 60, 1.4); leaf(i, 72, 30, 40, 1.4); leaf(i, 60, 62, 100, 1.3); i.line([(44, 50), (74, 22)], 2.6, '6a4a2c')


@item('junk_shard', '7a4a34')
def _(i):
    i.poly([(16, 30), (44, 10), (84, 26), (76, 60), (52, 90), (28, 66)]); i.ink('c8693c'); i.line([(20, 38), (80, 34)], 3, '1f1418')
    for k in range(5):
        x = 24 + k * 11; i.line([(x, 54), (x, 45), (x + 7, 45), (x + 7, 51), (x + 3.5, 51)], 2.6, '1f1418')
    i.line([(27, 61), (75, 58)], 3, '1f1418')


@item('junk_wing', '6a5430')
def _(i):
    i.blob([(14, 82), (22, 46), (50, 16), (84, 10), (90, 30), (72, 62), (40, 82)], k=.7); i.ink('d09a54')
    for e in ((84, 18), (84, 36), (68, 58), (46, 74)):
        i.line([(18, 80), e], 2.4, '6a4420')
    i.line([(34, 54), (52, 62), (60, 30), (76, 44)], 2, '6a4420'); i.oval(17, 81, 5); i.ink(BRZ, 2)


@item('junk_horn', '3a6a88')
def _(i):
    i.blob([(22, 84), (16, 50), (40, 18), (74, 20), (84, 46), (66, 62), (56, 48), (66, 38), (52, 34), (42, 52), (50, 84)], k=.7); i.ink('aee8fa')
    for a, b in (((20, 62), (44, 60)), ((26, 38), (46, 44)), ((46, 18), (52, 34)), ((74, 22), (64, 38))):
        i.line([a, b], 2.4, '4a90b0')
    i.spark(82, 78, 10, 'e6faff')


@item('junk_feather', '4a5a7a')
def _(i):
    i.blob([(22, 82), (30, 46), (60, 16), (88, 10), (84, 38), (62, 66), (34, 80)], k=.7); i.ink('dfe8f2'); i.line([(12, 94), (30, 74), (80, 18)], 3.4, '5a6a80', True)
    for a, b in (((44, 58), (40, 38)), ((56, 44), (54, 24)), ((48, 54), (68, 56)), ((62, 38), (80, 38))):
        i.line([a, b], 2, '8a9ab4')
    i.poly([(56, 70), (68, 62), (66, 72)]); i.flat('4a5a7a')


@item('junk_marble', '6a6470')
def _(i):
    i.blob([(44, 12), (56, 12), (62, 44), (78, 64), (72, 80), (50, 86), (26, 80), (22, 64), (38, 44)], k=.6); i.ink('eae5da'); i.oval(38, 76, 6, 4); i.flat('4a4450'); i.oval(62, 76, 6, 4); i.flat('4a4450'); i.line([(56, 16), (52, 30), (60, 42), (56, 54)], 2, '9a94a0')


# --- empty equipment slots ---------------------------------------------------
def _ghost(fn):
    def f(i):
        import cairo
        i.c.push_group(); fn(i); g = i.c.pop_group()
        i.c.set_source_rgba(*rgb('8a7a66'), .5); i.c.mask(g)
    return f


R['slot_head'] = (None, _ghost(lambda i: head(i, 'hoplite', *SETS['hoplite'][1:])))
R['slot_body'] = (None, _ghost(lambda i: torso(i, 'ffffff', .8)))
R['slot_hands'] = (None, _ghost(lambda i: (glove(i, 'ffffff', 'ffffff', 0, 1, 2))))
R['slot_legs'] = (None, _ghost(lambda i: legs(i, 'grove', 'ffffff', 'ffffff', 'ffffff')))
R['slot_feet'] = (None, _ghost(lambda i: shoe(i, 'ffffff', 'ffffff', 2, 0, 40)))
R['slot_weapon'] = (None, _ghost(lambda i: katana(i, 'ffffff', 'ffffff', 'ffffff')))
