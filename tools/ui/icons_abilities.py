"""Actions and statuses. Every picture: dark ground, one strong light, one clear event."""
from paint import *
from icons_ui import icon as _ui

R = {}


def icon(name, dark, light, cx=50, cy=46, r=78, k=1.0, cloud=.8):
    def d(f):
        def go():
            L = canvas(dark, light, cx, cy, r, abs(hash_(name)) % 60, k, cloud); f(L, L.c); return save(L)
        R[name] = go
        return f
    return d


def hash_(s):
    h = 7
    for ch in s: h = (h * 31 + ord(ch)) % 99991
    return h


# --- vagabond: dust, wood, evening sun -----------------------------------------------
@icon('staff_crack', '2a1a10', 'a8703a', 60, 40)
def _(L, c):
    slash(L, 30, 78, 58, -100, -10, 22, 'ffb868', .55)
    staff_(L, (12, 88), (72, 28), 8)
    burst(L, 74, 26, 'ffd890', 13, 7, 40, 1.0, 3, 5); motes(L, 14, 'ffe0a8', 4, (50, 8, 96, 60))


@icon('low_sweep', '241812', '9a6a3a', 50, 70)
def _(L, c):
    figure(L, 'kneel', 46, 44, .86, '1a1512', ('ffcc88', 1.2))
    slash(L, 50, 62, 40, 200, -20, 15, 'ffc070', 1.0, .38, -6)
    L.c.rectangle(4, 78, 92, 16); smoke(L, L.fill(), 'a08058', .7)


@icon('skull_knock', '1e1210', 'b06a30', 52, 34)
def _(L, c):
    burst(L, 52, 40, 'ffc060', 16, 12, 56, .8, 5, 7)
    m = cut(L, lambda c: (c.move_to(-20, 4), c.curve_to(-26, -30, 26, -30, 20, 4), c.curve_to(20, 12, 12, 12, 11, 20), c.line_to(-11, 20), c.curve_to(-12, 12, -20, 12, -20, 4), c.close_path()), 48, 56, -10)
    L.lit(m, 'd9ccb0', 'bone', 14, 1, shadow=.7)
    for s in (-1, 1): L.lit(cut(L, lambda c: ell(c, s * 9, 0, 6, 6.6), 48, 56, -10), '0c0a0c', 'plain', 3, -.5, shadow=0); 
    L.lit(cut(L, lambda c: (c.move_to(0, 7), c.line_to(3, 13), c.line_to(-3, 13), c.close_path()), 48, 56, -10), '0c0a0c', 'plain', 1, shadow=0)
    m = 0
    for q in (-6, -2, 2, 6): m = np.maximum(m, pen(L, lambda c: (c.move_to(q, 15), c.line_to(q, 21)), 1, 48, 56, -10))
    L.flat(m, '1a1412', .8); staff_(L, (96, 2), (54, 36), 8)
    line(L, [(46, 38), (42, 46), (47, 50), (43, 58)], 2.2, 'ffe6b0', 1.0, False)


@icon('sling_stone', '1c2028', '6a7684', 40, 40)
def _(L, c):
    line(L, [(4, 90), (30, 70), (60, 44)], 13, 'b8c8d8', .5, core=.2); line(L, [(2, 74), (30, 60), (58, 40)], 5, 'ffffff', .4)
    m = cut(L, lambda c: curve(c, [(-17, -4), (-8, -17), (9, -15), (18, 0), (12, 14), (-6, 16)], k=.6), 66, 36); L.lit(m, '9a9284', 'stone', 10, 1.1, shadow=.6)
    motes(L, 16, 'd8d0c0', 3, (6, 40, 70, 96), (.6, 1.8), .5, (-7, 6))


@icon('second_wind', '0c2018', '3f8a5a', 50, 30)
def _(L, c):
    for a, k in ((0, 1), (1, .8), (2, .6)):
        x = 26 + a * 22; line(L, [(x, 96), (x + 12, 74), (x - 8, 54), (x + 10, 34), (x - 2, 10 + a * 6)], 8 - a, 'a8f0a0', .55 * k, core=.35)
    figure(L, 'arms_up', 50, 54, .82, '101a16', ('d8ffc8', 1.8)); L.radial(50, 40, 16, 'e8ffd0', .6)


@icon('road_dust', '2a2016', 'b8905a', 50, 60)
def _(L, c):
    figure(L, 'roar', 50, 48, .84, '1a1410', ('ffe0b0', 1.4))
    for y, s in ((84, 1), (76, .7)): L.c.new_path(); ell(L.c, 50, y, 48 * s, 12 * s); smoke(L, L.fill(), 'c8a470', .85, int(y))
    motes(L, 24, 'f0d8a8', 9, (4, 40, 96, 90), (.6, 1.7), .5); halo(L, 50, 82, 40, 'ffe0a0', .5, 1.5, .28)


@icon('stubborn', '1c1610', '8a6a40', 50, 30)
def _(L, c):
    m = cut(L, lambda c: curve(c, [(0, -38), (30, -28), (29, 8), (0, 40), (-29, 8), (-30, -28)], k=.6), 50, 50); L.bloom(m, 'e0b070', .6)
    L.lit(m, '9a744a', 'bronze', 6, 1.1); L.lit(cut(L, lambda c: curve(c, [(0, -30), (23, -22), (22, 6), (0, 31), (-22, 6), (-23, -22)], k=.6), 50, 50), '4a3626', 'leather', 5, .7, shadow=.7)
    L.lit(cut(L, lambda c: ell(c, 0, -2, 11, 11), 50, 50), 'c9a468', 'bronze', 9, 1.1); m = 0
    for a in range(8): m = np.maximum(m, cut(L, lambda c: ell(c, 17 * math.cos(a * T / 8), -3 + 19 * math.sin(a * T / 8), 2, 2), 50, 50))
    L.lit(m, 'd8b87a', 'bronze', 2, 1); line(L, [(34, 66), (44, 46), (62, 28)], 2, 'ffe8c0', .7)


# --- samurai: cold steel, one colour of blood -----------------------------------------
@icon('first_cut', '14060a', '7a2028', 60, 36)
def _(L, c):
    slash(L, 6, 104, 88, -82, -18, 15, 'ff6a5a', 1.0); katana(L, 26, 78, 42, 1.12)
    motes(L, 10, 'ffb0a0', 2, (40, 6, 94, 50), k=.7)


@icon('crosswind', '0e0a14', '64243a', 50, 50)
def _(L, c):
    slash(L, 50, 118, 84, -132, -48, 15, 'ff7a6a', 1.05); slash(L, 50, -20, 84, 132, 48, 13, 'e8f0ff', .95)
    L.radial(50, 48, 22, 'ffe0d8', 1.0); motes(L, 16, 'ffd0c8', 7, (10, 20, 90, 80), k=.8, streak=(8, -1))


def petal(L, x, y, rot, s, col='d87a8e'):
    m = cut(L, lambda c: (c.move_to(0, -9), c.curve_to(8, -8, 8, 5, 0, 10), c.curve_to(-8, 5, -8, -8, -1.5, -9), c.line_to(0, -6), c.close_path()), x, y, rot, s); L.lit(m, col, 'velvet', 4 * s, 1.1, shadow=.4)
    L.light(m, col, .10)


@icon('falling_petal', '10060c', '6a2036', 40, 30)
def _(L, c):
    slash(L, 96, 0, 84, 176, 100, 11, 'ff8aa0', .9)
    for x, y, r, s in ((34, 36, 40, 1.5), (62, 62, -30, 1.25), (22, 72, 100, 1.0), (76, 28, 10, .9), (48, 86, 60, .8), (86, 80, -70, .75)): petal(L, x, y, r, s)


@icon('dawn_draw', '1a0808', 'd87a30', 50, 52, 70, 1.2)
def _(L, c):
    L.c.new_path(); L.c.arc(50, 56, 23, 0, T); m = L.fill(); L.flat(m, 'ffd890', .95); L.bloom(m, 'ff9a40', 1.0)
    L.c.rectangle(0, 74, 100, 26); L.lit(L.fill(), '140a0c', 'plain', 2, .4, shadow=0)
    figure(L, 'guard', 46, 52, .74, '12090a', ('ffc070', 2.2), coat=.75)
    slash(L, 50, 58, 48, 186, -4, 7, 'fff0c8', 1.5, .20, -3)


@icon('wide_moon', '060a18', '2c4274', 50, 34)
def _(L, c):
    L.c.new_path(); L.c.arc(50, 32, 19, 0, T); m = L.fill(); L.lit(m, 'dfe6f0', 'stone', 26, .5, shadow=0, tex=.4); L.bloom(m, '9ab8f0', .7)
    figure(L, 'spin', 50, 52, .72, '0a0c14', ('c8dcff', 1.8), coat=.8); slash(L, 50, 66, 43, 160, 520, 12, 'bcd4ff', 1.0, .34, -4)


@icon('crane_step', '101418', '6a7c8c', 66, 44)
def _(L, c):
    for i, y in enumerate((30, 44, 58, 72)): line(L, [(0, y + 6), (30, y + 2), (62, y)], 5 - i * .6, 'dfeaf4', .45, core=.4)
    figure(L, 'lunge', 56, 50, .88, '14161a', ('ffffff', 1.7), coat=.7); line(L, [(64, 43), (82, 38), (99, 31)], 2.6, 'ffffff', 1.0)


@icon('still_water', '04121c', '1c5a78', 50, 36)
def _(L, c):
    m = cut(L, lambda c: (c.move_to(0, -30), c.curve_to(6, -12, 18, 0, 18, 13), c.curve_to(18, 30, -18, 30, -18, 13), c.curve_to(-18, 0, -6, -12, 0, -30), c.close_path()), 50, 38, 0, .8)
    L.lit(m, '5ab4d8', 'gem', 12, 1, shadow=.3, tex=0); L.bloom(m, '5ac0e8', .5)
    for r, k in ((12, 1), (26, .75), (42, .5)): halo(L, 50, 80, r, 'a8e4ff', k * .8, 1.5, .26)


@icon('swallow_return', '0c0e18', '34507c', 60, 40)
def _(L, c):
    line(L, [(4, 86), (40, 78), (70, 54), (62, 26), (34, 24)], 7, 'cfe4ff', .9)
    m = cut(L, lambda c: (c.move_to(0, -4), c.curve_to(14, -14, 28, -14, 40, -20), c.curve_to(32, -4, 18, 4, 8, 6), c.line_to(12, 22), c.line_to(3, 12), c.line_to(-6, 24), c.line_to(-5, 7), c.curve_to(-18, 4, -30, -4, -36, -18), c.curve_to(-24, -12, -12, -12, 0, -4), c.close_path()), 40, 34, -24, .9)
    L.lit(m, '1a2234', 'feather', 5, 1); L.light(np.clip(blur(1 - m, 2) * m * 2, 0, 1), 'cfe4ff', .8)


@icon('petal_storm', '12060e', '7a2440', 50, 50)
def _(L, c):
    slash(L, 50, 52, 36, 20, 330, 9, 'ff9ab0', .7, .8, 20); slash(L, 50, 52, 22, 200, 480, 6, 'ffd0d8', .7, .8, 20)
    for i in range(13):
        a = i * 2.4; r = 12 + i * 2.7; petal(L, 50 + r * math.cos(a), 52 + r * .85 * math.sin(a), i * 47, .55 + (i % 4) * .17)


@icon('perfect_stance', '14100a', 'a8803a', 50, 40)
def _(L, c):
    halo(L, 50, 46, 36, 'ffd890', .8, 1.6); halo(L, 50, 46, 41, 'ffd890', .4, .8); w = figure(L, 'guard', 50, 52, .88, '15110d', ('ffe0a0', 1.9), coat=.8)
    line(L, [(40, 34), (52, 20), (72, 6)], 2.4, 'fff6e0', 1.2)


@icon('thousand_cuts', '12040a', '8a1a2c', 50, 50)
def _(L, c):
    q = rng(11)
    for i in range(15):
        a = q.uniform(0, 180); o = q.uniform(-26, 26); d = (math.cos(math.radians(a)), math.sin(math.radians(a))); p = (50 - d[1] * o, 50 + d[0] * o); l = q.uniform(36, 62)
        line(L, [(p[0] - d[0] * l, p[1] - d[1] * l), (p[0], p[1]), (p[0] + d[0] * l, p[1] + d[1] * l)], q.uniform(1.2, 3.6), 'ff6a78' if i % 3 else 'ffffff', .75)
    figure(L, 'kneel', 50, 54, .62, '12080c', ('ffb0b0', 1.4), coat=.6)


# --- crackhead: found chemistry ------------------------------------------------------
@icon('pipe_smack', '141a0e', '5c7030', 62, 36)
def _(L, c):
    slash(L, 20, 92, 70, -84, -12, 18, 'c0e870', .6); L.c.move_to(10, 92); L.c.line_to(66, 36); L.c.curve_to(72, 30, 80, 30, 86, 36); L.lit(L.stroke(10), '8a8f92', 'iron', 5, 1.1)
    for p, q in (((62, 32), (72, 42)), ((22, 74), (30, 82))): L.c.move_to(*p); L.c.line_to(*q); L.lit(L.stroke(5), 'a87a50', 'bronze', 2.4, 1)
    burst(L, 84, 28, 'e8ffa0', 11, 5, 30, .8, 2, 4)


@icon('nail_encore', '171410', '7a6a34', 50, 44)
def _(L, c):
    slash(L, 0, 100, 78, -76, -20, 9, 'e8f090', .7); slash(L, 10, 108, 78, -72, -24, 9, 'ffd070', .7)
    m = cut(L, lambda c: (c.move_to(-4, 40), c.curve_to(-4, 10, -9, -14, -9, -34), c.curve_to(-8, -42, 8, -42, 9, -34), c.curve_to(9, -14, 4, 10, 4, 40), c.close_path()), 48, 52, 38); L.lit(m, '8a6440', 'wood', 7, 1.1)
    m = 0
    for y, s in ((-34, 1), (-26, -1), (-18, 1), (-30, -1), (-10, 1)): m = np.maximum(m, pen(L, lambda c: (c.move_to(s * 5, y), c.line_to(s * 18, y - 3)), 2.2, 48, 52, 38))
    L.lit(m, 'c9ced0', 'steel', 1.4, 1)


@icon('flail', '141a10', '64783a', 50, 46)
def _(L, c):
    slash(L, 50, 50, 40, 30, 200, 9, 'd0f080', .8); slash(L, 50, 50, 34, 210, 380, 9, 'ffffff', .6); slash(L, 50, 50, 27, 100, 260, 6, 'a8d860', .7); figure(L, 'spin', 50, 52, .74, '12150e', ('e8ffb0', 1.6))


def crystal(L, x, y, s, col, k=.6):
    for dx, h, r, w in ((-13, 26, -16, 8), (12, 30, 14, 8.5), (0, 42, 0, 11), (-5, 20, -34, 6), (7, 18, 36, 6)):
        m = cut(L, lambda c: poly_(c, [(-w * .5, 0), (-w * .55, -h * .74), (0, -h), (w * .55, -h * .74), (w * .5, 0)]), x + dx * s, y, r, s); L.lit(m, col, 'gem', 6 * s, 1.1, shadow=.4, profile='chisel'); L.bloom(m, col, k * .5)


def poly_(c, pts):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()


@icon('glimmer_rock', '061418', '1c6a74', 50, 48)
def _(L, c): crystal(L, 50, 82, 1.45, '7adce8', .9); motes(L, 12, 'd0ffff', 3, (10, 8, 90, 70)); line(L, [(50, 6), (50, 22), (50, 38)], 3, 'ffffff', .8); line(L, [(36, 22), (50, 22), (64, 22)], 3, 'ffffff', .8)


@icon('zoomdust', '180a18', '7a2c64', 40, 60)
def _(L, c):
    figure(L, 'run', 60, 48, .8, '160e18', ('ffb0e8', 1.8)); m = 0
    for y in (36, 48, 60, 72): line(L, [(0, y), (24, y - 2), (50, y - 4)], 4, 'ff8ad8', .5)
    L.c.rectangle(0, 62, 62, 24); smoke(L, L.fill(), 'e8a0d0', .7); motes(L, 22, 'ffc8f0', 5, (2, 40, 60, 92), k=.8, streak=(-6, 0))


@icon('moonmilk', '0a0c18', '4a5488', 50, 40)
def _(L, c): L.radial(50, 34, 46, 'c8d0ff', .5); flask(L, 50, 58, 1.02, 'd4daf4', .7); L.c.arc(50, 60, 10, math.radians(40), math.radians(320)); L.c.arc_negative(55, 60, 8, math.radians(300), math.radians(60)); L.c.close_path(); energy(L, L.fill(), 'ffffff', .5)


@icon('rust_nectar', '180a06', '8a3a18', 50, 52)
def _(L, c):
    L.c.rectangle(30, 56, 40, 36); fire(L, L.fill(), k=.7, rise=30); flask(L, 50, 58, 1.02, 'e0621e', 1.0, cork=False); motes(L, 14, 'ffb060', 6, (24, 4, 76, 50))


@icon('god_pebble', '1a1406', 'c89a34', 50, 46, 70, 1.1)
def _(L, c):
    burst(L, 50, 48, 'ffe08a', 24, 20, 62, .8, 4, 5); m = cut(L, lambda c: curve(c, [(-17, 2), (-10, -14), (8, -15), (18, -2), (12, 13), (-8, 14)], k=.7), 50, 52); L.lit(m, 'e8d49a', 'marble', 13, 1.1, core=('ffcf60', .5)); L.bloom(m, 'ffdc80', .5)
    halo(L, 50, 24, 13, 'fff0b0', 1.0, 1.8, .34)


@icon('pigeon_scream', '12160c', '6c7c3c', 30, 50)
def _(L, c):
    m = cut(L, lambda c: (c.move_to(-26, 34), c.line_to(-26, 20), c.curve_to(-40, 8, -38, -34, -4, -34), c.curve_to(14, -34, 16, -20, 16, -12), c.line_to(22, -2), c.line_to(16, 0), c.line_to(4, 6), c.line_to(16, 12), c.line_to(12, 22), c.line_to(-2, 22), c.line_to(-2, 34), c.close_path()), 34, 56, 0, .92)
    L.rim = ('f0ffc0', 1.5); L.lit(m, '1c1e18', 'skin', 7, 1.1); L.rim = None
    for r, k in ((16, 1), (28, .85), (40, .65), (52, .45)): L.c.new_path(); L.c.arc(46, 60, r, math.radians(-34), math.radians(30)); energy(L, L.stroke(3.2), 'e4ffb0', k)


@icon('cart_ram', '0e1412', '4c7060', 66, 50)
def _(L, c):
    for y in (36, 50, 64): line(L, [(0, y), (22, y), (44, y)], 4, 'c8f0d0', .4)
    P = [(34, 34), (84, 40), (78, 62), (42, 62)]; poly(c, P); L.lit(L.stroke(3.6), 'c0c8cc', 'steel', 1.8, 1); m = 0
    for t in (.2, .4, .6, .8):
        for A, B, C, D in ((P[0], P[1], P[3], P[2]), (P[0], P[3], P[1], P[2])):
            a = [A[i] + (B[i] - A[i]) * t for i in (0, 1)]; b = [C[i] + (D[i] - C[i]) * t for i in (0, 1)]; c.move_to(*a); c.line_to(*b)
    L.lit(L.stroke(1.7), 'a8b0b4', 'steel', .9, 1, shadow=.4); poly(c, [(20, 28), (34, 34), (44, 72), (80, 72)], False); L.lit(L.stroke(3.6), 'c0c8cc', 'steel', 1.8, 1)
    for x in (48, 76): c.arc(x, 80, 6, 0, T); L.lit(L.fill(), '2a2c30', 'iron', 3, 1)
    burst(L, 88, 50, 'd8ffd0', 10, 4, 26, .8, 4, 4)


@icon('astral_gravy', '0c0618', '4a2a84', 50, 46)
def _(L, c):
    q = rng(2); motes(L, 40, 'e0d0ff', 3, (4, 4, 96, 96), (.3, .9), .8); slash(L, 50, 44, 26, 200, 520, 12, 'b080ff', .7, .5, -14)
    m = cut(L, lambda c: (c.move_to(-30, -8), c.curve_to(-26, 22, 26, 22, 30, -8), c.line_to(42, -16), c.line_to(34, -14), c.close_path()), 48, 64); L.lit(m, 'b0b4c0', 'silver', 6, 1); L.lit(cut(L, lambda c: ell(c, 0, -8, 29, 7), 48, 64), '6a3ab8', 'gem', 7, .6, core=('a070ff', .8))


@icon('group_discount', '0c180c', '4a8a3c', 50, 44)
def _(L, c):
    m = cut(L, lambda c: poly_(c, [(-30, -20), (20, -20), (36, 0), (20, 20), (-30, 20)]), 48, 50, -20); L.lit(m, 'c8bb90', 'paper', 4, 1); L.lit(cut(L, lambda c: ell(c, 24, 0, 4, 4), 48, 50, -20), '0c140c', 'plain', 1, shadow=0)
    for y in (-8, 8): L.lit(cut(L, lambda c: ell(c, -14 if y < 0 else 8, y, 6, 6), 48, 50, -20), '3f7a34', 'enamel', 3, 1)
    L.lit(pen(L, lambda c: (c.move_to(-16, 13), c.line_to(10, -13)), 4, 48, 50, -20), '3f7a34', 'enamel', 2, 1); L.radial(50, 46, 50, 'a8f090', .3); motes(L, 10, 'd8ffb0', 4)


@icon('whole_bag', '161008', 'a07a2c', 50, 36)
def _(L, c):
    for x, col, r in ((30, 'e86ac0', -18), (44, '6ad8e8', -6), (58, 'e8d060', 6), (70, 'e8662c', 18)): crystal(L, x, 48, .62, col, .8)
    m = cut(L, lambda c: curve(c, [(-22, -12), (22, -12), (32, 16), (24, 36), (-24, 36), (-32, 16)], k=.6), 50, 56); L.lit(m, '7a5c3a', 'leather', 10, 1.2); L.c.move_to(28, 46); L.c.curve_to(40, 52, 60, 52, 72, 46); L.lit(L.stroke(4), 'c9a86a', 'cloth', 2, 1); motes(L, 14, 'fff0b0', 8, (14, 4, 86, 44))


# --- dancer: stage light -------------------------------------------------------------
def stage(L, col, k=.6):
    for x, t in ((14, 40), (86, 60)):
        poly(L.c, [(x - 3, -4), (x + 3, -4), (t + 20, 100), (t - 20, 100)]); L.light(blur(L.fill(), 3 * L.ss) * np.clip(1.1 - L.Y / 100, 0, 1), col, k)


@icon('noodle_legs', '10101e', '34406c', 50, 40)
def _(L, c): stage(L, 'fff0a0', .35); bolt(L, (16, 6), (30, 92), 'ffe870', .9, 3); bolt(L, (88, 4), (70, 92), 'ffe870', .9, 5); figure(L, 'noodle', 50, 52, .88, '121218', ('fff4b0', 1.9))
@icon('elbow_storm', '081812', '2c7a58', 50, 46)
def _(L, c): slash(L, 50, 54, 40, 150, 480, 10, 'a0ffc8', .8, .5, -10); figure(L, 'elbow', 50, 50, .86, '0e1512', ('c8ffe0', 1.8)); slash(L, 50, 66, 34, -20, 200, 8, 'e0fff0', .7, .4, 8)
@icon('moon_shuffle', '060e1c', '2a5a94', 60, 32)
def _(L, c):
    c.arc(66, 30, 20, 0, T); m = L.fill(); L.lit(m, 'cfe4f4', 'stone', 26, .5, shadow=0, tex=.4); L.bloom(m, '8ac0ff', .6); figure(L, 'moonw', 46, 52, .84, '0c1018', ('c0e4ff', 1.9)); c.rectangle(0, 82, 100, 12); smoke(L, L.fill(), 'a8d0f0', .8)
@icon('lobster_groove', '1a0806', '9a3418', 50, 56)
def _(L, c): c.rectangle(8, 74, 84, 22); fire(L, L.fill(), k=.8, rise=34); figure(L, 'lobster', 50, 50, .84, '160c0a', ('ffb070', 2.0)); L.c.rectangle(4, 90, 92, 8); fire(L, L.fill(), k=.7, rise=14, seed=9)
@icon('gravity_slide', '0a0818', '3a2c80', 50, 50)
def _(L, c):
    for r in (14, 24, 34, 45): slash(L, 50, 56, r, 20 * r, 20 * r + 250, 5, 'a890ff', .6, .5, 10)
    L.radial(50, 56, 14, '08040f', 1); figure(L, 'slide', 50, 46, .84, '0e0c18', ('d0c0ff', 1.9))
@icon('victory_lap', '1a1206', 'b0842c', 50, 40)
def _(L, c):
    burst(L, 50, 38, 'ffe090', 18, 20, 56, .5, 6, 5); m = cut(L, lambda c: (c.move_to(-20, -28), c.line_to(20, -28), c.curve_to(20, 0, 8, 6, 4, 10), c.line_to(4, 20), c.line_to(14, 28), c.line_to(-14, 28), c.line_to(-4, 20), c.line_to(-4, 10), c.curve_to(-8, 6, -20, 0, -20, -28), c.close_path()), 50, 50, 0, 1.1)
    L.lit(pen(L, lambda c: (c.move_to(-20, -22), c.curve_to(-38, -22, -32, 0, -12, 0), c.move_to(20, -22), c.curve_to(38, -22, 32, 0, 12, 0)), 4, 50, 50, 0, 1.1), 'c49a54', 'gold', 2, 1); L.lit(m, 'e0b964', 'gold', 11, 1.1); motes(L, 10, 'fff4c8', 2)
@icon('stage_dive', '0a121c', '2f7890', 36, 40)
def _(L, c):
    stage(L, 'b0f0ff', .5); figure(L, 'dive', 52, 40, .92, '0e1318', ('b8f4ff', 1.9)); m = 0
    for x in range(6, 100, 11): m = np.maximum(m, cap(L, (x, 100), (x + (x % 7) - 3, 74 + (x * 7 % 9)), 3.4, 2.2)); c.arc(x + 5, 94, 5.5, 0, T); m = np.maximum(m, L.fill())
    L.lit(m, '0c1016', 'cloth', 3, 1, shadow=.2); 
@icon('drop_the_beat', '16061a', '8a2470', 50, 60)
def _(L, c):
    for r, k in ((16, 1), (28, .8), (41, .55)): halo(L, 50, 62, r, 'ff80d8', k, 2.6, .5)
    c.arc(50, 58, 21, 0, T); L.lit(L.fill(), '1c1a22', 'iron', 4, 1); c.arc(50, 58, 16, 0, T); L.lit(L.fill(), '2c2a34', 'leather', 14, -.8); c.arc(50, 58, 7, 0, T); L.lit(L.fill(), '55505e', 'iron', 6, 1.1); line(L, [(50, 0), (50, 20), (50, 40)], 7, 'ffc8f0', .9); burst(L, 50, 42, 'ff90e0', 10, 3, 24, .7, 4, 3)
@icon('encore', '14061c', '7a2a90', 50, 36)
def _(L, c): stage(L, 'ffb0f0', .7); poly(c, [(46, -4), (54, -4), (76, 100), (24, 100)]); L.light(blur(L.fill(), 3 * L.ss), 'ffe0ff', .45); figure(L, 'arms_up', 50, 54, .84, '140e18', ('ffd0f8', 2.0), coat=.7); halo(L, 50, 92, 28, 'ffb0f0', .8, 2, .22); motes(L, 22, 'ffd0f0', 5)
@icon('mosh_pit', '18060e', '94204a', 50, 50)
def _(L, c):
    slash(L, 50, 60, 42, 0, 170, 9, 'ff70a8', .8, .42); slash(L, 50, 60, 42, 180, 350, 9, 'ff70a8', .8, .42)
    for p, x, y, s, f in (('leap', 26, 48, .5, 1), ('roar', 76, 48, .5, 1), ('spin', 50, 46, .66, 1)): figure(L, p, x, y, s, '160c10', ('ffb0c8', 1.7), f)
@icon('autotune', '061418', '1c7084', 50, 46)
def _(L, c):
    for i in range(13): h = [10, 18, 30, 22, 40, 52, 34, 58, 38, 26, 34, 18, 10][i]; x = 14 + i * 6; c.move_to(x, 50 - h / 2); c.line_to(x, 50 + h / 2); energy(L, L.stroke(3), 'a0f4ff' if i % 2 else '70c8ff', .75)
@icon('festival_season', '0c0a1e', '4a3a84', 50, 40)
def _(L, c):
    for x, y, col, r, s in ((30, 30, 'ffb050', 30, 2), (70, 24, '70d8ff', 26, 5), (56, 56, 'ff70b0', 28, 7)): burst(L, x, y, col, 20, 4, r, .75, s, 2)
    m = 0
    for x in range(4, 100, 9): m = np.maximum(m, cap(L, (x, 100), (x + (x % 5) - 2, 78 + (x * 5 % 8)), 3, 1.8)); c.arc(x + 4, 95, 4.6, 0, T); m = np.maximum(m, L.fill())
    L.lit(m, '0a0a12', 'cloth', 3, 1, shadow=.2)


# --- wizard: violet dark and gold ------------------------------------------------------
@icon('shadow_bolt', '0c0618', '3a1c70', 62, 40)
def _(L, c): line(L, [(4, 92), (34, 66), (66, 36)], 16, '8a4af0', .5, core=.05); c.arc(66, 36, 13, 0, T); fire(L, L.fill(), VIOLET, 1.0, 8, 4); c.arc(66, 36, 9, 0, T); m = L.fill(); L.flat(m, '0a0412', .9); halo(L, 66, 36, 10, 'd8a0ff', 1.0, 1.6)
@icon('dark_flame', '12040e', '5a1040', 50, 66)
def _(L, c): curve(c, [(50, 26), (72, 56), (68, 84), (32, 84), (28, 58)], k=.8); fire(L, L.fill(), ('000000', '1a0420', '64106a', 'e0386a', 'ff9a70', 'fff0d8'), 1.1, 22, 7); curve(c, [(50, 54), (58, 70), (50, 82), (42, 70)], k=.8); m = blur(L.fill(), 2 * L.ss); L.over(lin('08020c'), m * .85); motes(L, 14, 'ff90a0', 4, (20, 4, 80, 50))
@icon('cold_cash', '04121e', '1c5c84', 50, 50)
def _(L, c):
    coin(L, 50, 54, 24); 
    for x, y, h, r, w in ((24, 92, 58, -14, 13), (78, 94, 64, 12, 14), (50, 98, 34, 0, 16), (38, 96, 30, -8, 9), (64, 96, 34, 10, 9)): L.lit(cut(L, lambda c: poly_(c, [(-w * .5, 0), (-w * .5, -h * .7), (0, -h), (w * .5, -h * .7), (w * .5, 0)]), x, y, r), '9ad4ee', 'ice', 7, 1, a=.82, profile='chisel')
    motes(L, 14, 'd8f6ff', 6); L.radial(50, 40, 44, '80d0ff', .25)
@icon('overdraft_hex', '08140a', '2c6a34', 50, 48)
def _(L, c):
    halo(L, 50, 50, 38, 'a8ff80', .9, 1.6); halo(L, 50, 50, 31, 'a8ff80', .5, .9); pts = [(50 + 31 * math.sin(i * 2 * T / 5), 50 - 31 * math.cos(i * 2 * T / 5)) for i in range(5)]; poly(c, pts); energy(L, L.stroke(1.5), 'c8ff98', .8); coin(L, 50, 50, 11, col='9aa85a')
    motes(L, 12, 'd0ffb0', 3)
@icon('money_rain', '160f06', '8a6420', 50, 20)
def _(L, c):
    for x, y, r, s, a in ((26, 26, 11, .55, 20), (62, 20, 9, .9, 0), (78, 48, 12, .45, -30), (44, 52, 15, .85, 10), (20, 70, 10, .4, 40), (68, 80, 13, .7, -10)): line(L, [(x, y - 34), (x, y - 18), (x, y - 4)], r * .8, 'ffd070', .28); coin(L, x, y, r, s, a)
@icon('repo_step', '0a0818', '3c2a7c', 40, 50)
def _(L, c):
    figure(L, 'run', 30, 50, .74, '2a1a50', ('9a70ff', 1.2)); L.col *= .82; smoke(L, cut(L, lambda c: ell(c, 34, 60, 26, 26)), '5a3aa8', .75); figure(L, 'run', 66, 48, .82, '100c18', ('d8c0ff', 1.9), coat=.8); motes(L, 18, 'c0a0ff', 3, (4, 20, 60, 90), k=.8, streak=(-8, 0))
@icon('love_casting', '180818', '7a2c70', 50, 46)
def _(L, c):
    m = cut(L, lambda c: (c.move_to(0, 26), c.curve_to(-40, -2, -26, -34, 0, -14), c.curve_to(26, -34, 40, -2, 0, 26), c.close_path()), 50, 52); L.lit(m, 'c03a7a', 'gem', 13, 1.1, tex=.5); L.bloom(m, 'ff60b8', .7); slash(L, 50, 50, 41, 200, 420, 5, 'ffc0f0', .8, .5, -18); star(c, 74, 22, 11, 4, .16); energy(L, L.fill(), 'ffe0ff', .9)
@icon('velvet_ward', '0c0818', '40307c', 50, 40)
def _(L, c):
    m = cut(L, lambda c: curve(c, [(0, -38), (30, -28), (29, 8), (0, 40), (-29, 8), (-30, -28)], k=.6), 50, 50); L.lit(m, '3c2470', 'velvet', 12, 1.2, a=.9); L.bloom(m, '8a60e8', .5); curve(c, [(50, 12), (80, 22), (79, 58), (50, 90), (21, 58), (20, 22)], k=.6); energy(L, L.stroke(2.2), 'c0a0ff', .9)
    c.arc(47, 50, 13, math.radians(40), math.radians(320)); c.arc_negative(53, 50, 10, math.radians(300), math.radians(60)); c.close_path(); L.lit(L.fill(), 'e0cfa0', 'gold', 3, 1)
@icon('midnight_bankruptcy', '060410', '3a1a74', 50, 34)
def _(L, c):
    c.arc(50, 34, 22, 0, T); m = L.fill(); L.bloom(m, 'a060ff', 1.3, (1.5, 5, 14)); L.flat(m, '06030c'); halo(L, 50, 34, 22, 'e0c0ff', 1.1, 1.6); 
    for x, y, r, s, a in ((24, 82, 9, .5, 20), (48, 88, 11, .4, 0), (74, 82, 10, .5, -20)): coin(L, x, y, r, s, a); line(L, [(x, y - 6), ((x + 50) / 2, 66), (50, 50)], 3, 'c090ff', .7)
@icon('compound_interest', '08140a', '2c6a34', 50, 50)
def _(L, c):
    P = [(50, 50), (22, 26), (78, 26), (20, 76), (80, 76)]
    for p in P[1:]: line(L, [P[0], ((p[0] + 50) / 2 + 4, (p[1] + 50) / 2 - 4), p], 3, 'a8ff80', .8)
    for i, p in enumerate(P): coin(L, *p, 14 if i == 0 else 9, col='a8b060'); halo(L, *p, 17 if i == 0 else 12, 'b8ff90', .7, 1.2)
@icon('shadow_loan', '0a0616', '4a2c8c', 50, 40)
def _(L, c):
    m = cut(L, lambda c: poly_(c, [(-20, -30), (20, -30), (20, 28), (-20, 28)]), 48, 48, -8); L.lit(m, 'cbbd98', 'paper', 3, 1)
    for y in (-18, -10, -2, 6): L.flat(pen(L, lambda c: (c.move_to(-14, y), c.line_to(13 - (y % 5), y)), 1.8, 48, 48, -8), '3a2c40', .8)
    c.arc(62, 72, 12, 0, T); L.lit(L.fill(), '7a1c2a', 'enamel', 5, 1); c.arc(62, 72, 7, 0, T); L.lit(L.stroke(2), 'b03a48', 'enamel', 1, 1); L.c.rectangle(4, 60, 92, 36); smoke(L, L.fill() * (1 - blur(m, 6)), '6a40c0', .55); motes(L, 12, 'c8a0ff', 2)
@icon('umbral_audit', '0c0a14', '584a7c', 50, 44)
def _(L, c):
    m = cut(L, lambda c: ell(c, 0, 0, 23, 23), 44, 42); L.lit(m, '4a4068', 'glass', 12, .8, a=.8); coin(L, 44, 42, 13); L.lit(pen(L, lambda c: ell(c, 0, 0, 23, 23), 5, 44, 42), 'c0a468', 'gold', 2.4, 1); c.move_to(60, 60); c.line_to(84, 86); L.lit(L.stroke(8), '4a3426', 'leather', 4, 1); line(L, [(28, 34), (34, 27), (42, 24)], 3, 'ffffff', .7)
@icon('hostile_takeover', '0a0818', '4a2c94', 50, 34, 84, 1.1)
def _(L, c):
    slash(L, 50, -8, 66, 160, 20, 22, '8a40ff', .7, .62); q = rng(3)
    for x, h, w in ((90, 50, 13), (10, 44, 15), (74, 62, 14), (26, 56, 13), (58, 46, 13), (42, 74, 16)):
        c.rectangle(x - w / 2, 100 - h, w, h); L.lit(L.fill(), '2a2440', 'stone', 2.4, .8, shadow=.5); k = 0
        for yy in range(int(104 - h), 98, 6):
            for xx in range(int(x - w / 2 + 2.5), int(x + w / 2 - 2), 4):
                if q.random() < .55: c.rectangle(xx, yy, 1.8, 2.8); k = np.maximum(k, L.fill() * q.uniform(.4, 1))
        L.light(k, 'ffd890', .8)
    for x in (24, 48, 78): bolt(L, (x + 6, 14), (x, 50), 'c090ff', .7, x, 6, 1.6, 1)


# --- magical intern: paper, ink and starlight ------------------------------------------
def starlit(L, x, y, r, col='ffdf90', rot=0, k=1.0, n=5, kk=.45):
    m = cut(L, lambda c: star(c, 0, 0, r, n, kk), x, y, rot); L.lit(m, col, 'gold', r * .4, 1, shadow=.4, tex=.2); L.bloom(m, col, .5 * k)


def paper(L, x, y, w, h, rot, col='d8cfb8', lines=3, ink='4a4458'):
    m = cut(L, lambda c: c.rectangle(-w / 2, -h / 2, w, h), x, y, rot); L.lit(m, col, 'paper', 1.6, .9)
    for i in range(lines): yy = -h / 2 + h * (i + 1) / (lines + 1); L.flat(pen(L, lambda c: (c.move_to(-w * .36, yy), c.line_to(w * (.36 - .1 * (i % 2)), yy)), 1.4, x, y, rot), ink, .75)
    return m


@icon('star_memo', '160a18', '7a3a6c', 60, 38)
def _(L, c): line(L, [(4, 88), (34, 70), (62, 40)], 12, 'ffa0d0', .5, core=.2); paper(L, 58, 44, 34, 38, 18, 'e6d49a'); starlit(L, 66, 34, 15, rot=12); motes(L, 14, 'ffe0f0', 4, (4, 40, 60, 96))
@icon('sparkle_invoice', '18120a', '94703a', 50, 40)
def _(L, c): paper(L, 46, 54, 44, 56, -10, lines=5); starlit(L, 70, 28, 14, 'ffe6a0', 0, 1.2, 4, .22); starlit(L, 28, 22, 8, 'ffe6a0', 0, 1.2, 4, .22); coin(L, 66, 74, 10)
@icon('glitter_sheet', '061420', '2c6c8c', 50, 46)
def _(L, c):
    for i in range(6): c.move_to(12, 16 + i * 13.6); c.line_to(88, 16 + i * 13.6); c.move_to(12 + i * 15.2, 16); c.line_to(12 + i * 15.2, 84)
    energy(L, L.stroke(1.2), 'a0e4ff', .6); q = rng(4)
    for i in range(9): x, y = 19.6 + 15.2 * q.integers(0, 5), 22.8 + 13.6 * q.integers(0, 5); star(c, x, y, 7, 4, .2); energy(L, L.fill(), 'd8f6ff', .9)
@icon('ribbon_binding', '18060c', '8a2440', 50, 46)
def _(L, c):
    figure(L, 'stand', 50, 50, .84, '1a1216', ('ff9ab0', 1.0))
    for y, s in ((34, 1), (48, -1), (62, 1), (76, -1)): curve(c, [(20, y + 6 * s), (38, y - 3), (62, y + 3), (80, y - 6 * s)], False); L.lit(L.stroke(6), 'b82c4a', 'velvet', 3, 1.1); 
    line(L, [(80, 28), (92, 16), (84, 6)], 5, 'ff6a90', .7)
@icon('coffee_break', '160e08', '7a5030', 50, 36)
def _(L, c):
    for x in (38, 50, 62): line(L, [(x, 46), (x + 6, 34), (x - 5, 22), (x + 3, 8)], 5, 'f0dcc0', .5, core=.4)
    m = cut(L, lambda c: (c.move_to(-24, -14), c.line_to(24, -14), c.curve_to(24, 14, 14, 26, 0, 26), c.curve_to(-14, 26, -24, 14, -24, -14), c.close_path()), 47, 64); L.lit(pen(L, lambda c: (c.move_to(22, -8), c.curve_to(42, -10, 40, 14, 16, 14)), 5.5, 47, 64), 'd9d2c4', 'marble', 2.6, 1); L.lit(m, 'e2dccf', 'marble', 13, 1.1); L.lit(cut(L, lambda c: ell(c, 0, -14, 24, 6), 47, 64), '3a2214', 'gem', 5, .5, shadow=.4); starlit(L, 47, 70, 8, 'c9a050', 0, .3); L.lit(cut(L, lambda c: ell(c, 0, 29, 32, 5), 47, 64), 'cfc6b4', 'marble', 4, 1)
@icon('reply_all', '180a14', '84386c', 20, 50)
def _(L, c):
    for i, (x, y, r, s) in enumerate(((36, 50, 0, .8), (58, 30, -22, .95), (62, 66, 16, 1.0), (84, 20, -30, .8), (86, 50, -4, .9), (82, 82, 26, .85))):
        line(L, [(4, 50), ((x + 4) / 2, (y + 50) / 2), (x, y)], 3, 'ffb0e0', .5); m = cut(L, lambda c: c.rectangle(-13, -9, 26, 18), x, y, r, s); L.lit(m, 'e0d6c8', 'paper', 2, 1); L.flat(pen(L, lambda c: poly(c, [(-12, -8), (0, 3), (12, -8)], False), 1.5, x, y, r, s), '7a3a5c', .9)
@icon('emergency_cape', '160816', '7c3a78', 40, 44)
def _(L, c):
    m = cut(L, lambda c: curve(c, [(62, 30), (40, 34), (8, 20), (14, 44), (4, 66), (24, 72), (34, 88), (58, 62)], k=.7)); L.lit(m, '8a2c5c', 'velvet', 12, 1.3, tex=.6); figure(L, 'leap', 60, 48, .8, '15101a', ('ffc8f0', 1.8), skirt=False); motes(L, 12, 'ffd0f0', 3)
def clock(L, x, y, r, h, m_, face='d8ceb8', rim='c0a468'):
    c = L.c; c.arc(x, y, r, 0, T); L.lit(L.fill(), rim, 'gold', r * .16, 1); c.arc(x, y, r * .82, 0, T); L.lit(L.fill(), face, 'marble', r * .3, -.4, shadow=.6); k = 0
    for i in range(12): a = i * T / 12; c.move_to(x + r * .66 * math.sin(a), y - r * .66 * math.cos(a)); c.line_to(x + r * .76 * math.sin(a), y - r * .76 * math.cos(a))
    L.flat(L.stroke(r * .055), '2a2428', .9)
    for a, l, w in ((h * T / 12, .42, .10), (m_ * T / 60, .62, .07)): c.move_to(x, y); c.line_to(x + r * l * math.sin(a), y - r * l * math.cos(a)); L.lit(L.stroke(r * w), '1c181c', 'iron', 1, 1, shadow=.5, soft=1)
@icon('unpaid_overtime', '160f08', '8a6430', 50, 40)
def _(L, c): slash(L, 50, 50, 43, -80, 230, 7, 'ffd890', .7); clock(L, 50, 50, 31, 11.9, 58); motes(L, 12, 'ffe8b0', 6)
@icon('transformation', '180a1c', '94488c', 50, 48)
def _(L, c):
    for i in range(3): slash(L, 50, 30 + i * 22, 34 - i * 3, 20 + i * 90, 280 + i * 90, 6, 'ffb0f0', .8, .34, -8)
    figure(L, 'arms_up', 50, 52, .82, 'c890c0', ('ffffff', 2.0), light=.18); burst(L, 50, 14, 'ffe0ff', 12, 4, 26, .8, 3, 3); motes(L, 20, 'ffe0ff', 7)
@icon('heart_laser', '18060e', '8a1c44', 40, 50)
def _(L, c):
    line(L, [(-6, 74), (40, 52), (106, 20)], 20, 'ff5a90', .45, core=.05); c.move_to(20, 62); c.line_to(106, 21); energy(L, L.stroke(6), 'ffb0c8', 1.3, .9); m = cut(L, lambda c: (c.move_to(0, 16), c.curve_to(-26, -2, -16, -22, 0, -9), c.curve_to(16, -22, 26, -2, 0, 16), c.close_path()), 26, 58, 0, .95); L.lit(m, 'c02c58', 'gem', 8, 1.1, tex=.4); L.bloom(m, 'ff5a90', .6)
@icon('motivational_poster', '0a160e', '3a7c50', 50, 40)
def _(L, c):
    m = cut(L, lambda c: c.rectangle(-27, -34, 54, 68), 50, 50, -3); L.lit(m, '14181a', 'enamel', 2, 1); m2 = cut(L, lambda c: c.rectangle(-22, -29, 44, 42), 50, 50, -3); L.over(ramp(np.clip((L.Y - 18) / 46, 0, 1), ('24506c', '6aa0a8', 'f0c078')), m2)
    L.lit(m2 * cut(L, lambda c: poly_(c, [(-22, 13), (-22, 2), (-8, -14), (2, 0), (10, -8), (22, 6), (22, 13)]), 50, 50, -3), '1e3a34', 'stone', 5, 1, shadow=.2); L.lit(cut(L, lambda c: c.rectangle(-18, 18, 36, 3.4), 50, 50, -3), 'e6dcc0', 'plain', 1, .5, shadow=0); L.lit(cut(L, lambda c: c.rectangle(-12, 24, 24, 2), 50, 50, -3), 'a8a294', 'plain', 1, .5, shadow=0); L.radial(50, 20, 40, 'c0ffc8', .25)
@icon('deadline', '180606', '8a1c18', 50, 44)
def _(L, c): burst(L, 50, 48, 'ff6050', 18, 28, 58, .6, 3, 6); clock(L, 50, 50, 29, 11.95, 59.4, 'b8a898', '6a2c26'); line(L, [(18, 80), (50, 50), (84, 16)], 3, 'ff8070', .9)
@icon('quarterly_miracle', '0e0c20', '4a4a94', 60, 30)
def _(L, c):
    for x, y, r in ((62, 40, 20), (30, 60, 11), (80, 74, 9)): line(L, [(x + r * 2.2, y - r * 2.6), (x + r, y - r * 1.2), (x, y)], r * 1.1, 'ffe090', .7, core=.3); starlit(L, x, y, r, 'ffe39a', 18)
    motes(L, 24, 'fff0c0', 8)


# --- grillmaster: iron and coal ---------------------------------------------------------
def spatula(L, x, y, rot, s=1.0, hot=False):
    m = cut(L, lambda c: poly_(c, [(-13, -44), (13, -44), (15, -14), (8, -8), (-8, -8), (-15, -14)]), x, y, rot, s); L.lit(m, 'b4b8bc', 'steel', 2.4 * s, 1.1, core=('ff5a18', .7, 14) if hot else None)
    k = 0
    for q in (-7, 0, 7): k = np.maximum(k, cut(L, lambda c: rr(c, q - 1.5, -38, 3, 20, 1.5), x, y, rot, s))
    L.flat(k, '0a0a0c', .85); L.lit(pen(L, lambda c: (c.move_to(0, -8), c.line_to(0, 14)), 4, x, y, rot, s), '9a9ea2', 'steel', 2, 1); L.lit(cut(L, lambda c: rr(c, -4, 12, 8, 34, 3.5), x, y, rot, s), '5a3a24', 'wood', 4, 1)
@icon('spatula_slap', '180c08', '8a4020', 60, 36)
def _(L, c): slash(L, 10, 100, 74, -80, -14, 24, 'ff9a50', .6); spatula(L, 44, 58, 40, 1.05)
@icon('flip_it', '180c08', '8a4020', 50, 40)
def _(L, c):
    slash(L, 50, 60, 36, 190, 400, 9, 'ffb060', .8, 1, 0); spatula(L, 44, 84, 74, .8); m = cut(L, lambda c: ell(c, 0, 0, 20, 8), 58, 30, -22); L.lit(m, '5a2c1a', 'ember', 7, 1.2); k = 0
    for q in (-9, 0, 9): k = np.maximum(k, pen(L, lambda c: (c.move_to(q - 3, -6), c.line_to(q + 3, 6)), 1.8, 58, 30, -22))
    L.flat(k * m, '140a08', .8); motes(L, 10, 'ffb060', 3, (30, 40, 80, 70))
@icon('medium_rare', '180604', '94301a', 50, 60)
def _(L, c):
    c.rectangle(6, 78, 88, 20); fire(L, L.fill(), k=.8, rise=26); m = cut(L, lambda c: curve(c, [(-30, 2), (-18, -20), (10, -18), (32, -4), (24, 16), (-6, 14), (-22, 18)], k=.7), 50, 48); L.lit(m, 'd8c0a8', 'bone', 5, 1, shadow=.6); m2 = cut(L, lambda c: curve(c, [(-25, 1), (-15, -15), (9, -13), (26, -3), (19, 11), (-5, 10), (-19, 13)], k=.7), 50, 48); L.lit(m2, '9a2c24', 'gem', 6, .7, shadow=.3, tex=.2); k = 0
    for q in (-14, -2, 10): k = np.maximum(k, pen(L, lambda c: (c.move_to(q - 5, -14), c.line_to(q + 5, 12)), 2.6, 50, 48))
    L.flat(k * m2, '1a0806', .8)
@icon('tongs_throw', '101418', '5a6a7c', 60, 40)
def _(L, c):
    line(L, [(2, 86), (30, 70), (52, 52)], 10, 'c8d4e0', .45, core=.3)
    for s in (-1, 1): m = pen(L, lambda c: (c.move_to(0, 34), c.curve_to(s * 14, 10, s * 14, -10, s * 7, -34)), 5, 58, 46, 52); L.lit(m, 'b8bec4', 'steel', 2.5, 1.1); L.lit(cut(L, lambda c: ell(c, s * 6, -35, 4.5, 6), 58, 46, 52), 'b8bec4', 'steel', 2, 1)
    L.lit(cut(L, lambda c: ell(c, 0, 34, 6, 6), 58, 46, 52), '8a5a34', 'bronze', 4, 1)
@icon('apron_authority', '180808', '84301f', 50, 36)
def _(L, c):
    m = cut(L, lambda c: curve(c, [(-13, -36), (13, -36), (16, -14), (28, -4), (26, 38), (-26, 38), (-28, -4), (-16, -14)], k=.35), 50, 52); L.bloom(m, 'ff7040', .5); L.lit(pen(L, lambda c: (c.move_to(-12, -36), c.curve_to(-10, -50, 10, -50, 12, -36)), 3.4, 50, 52), '5a3a28', 'leather', 1.6, 1); L.lit(m, '84281e', 'leather', 6, 1.1); L.lit(cut(L, lambda c: rr(c, -15, 6, 30, 20, 3), 50, 52), '6a2018', 'leather', 3, .9); k = 0
    for x, y in ((-10, -31), (10, -31), (-24, 0), (24, 0), (-12, 9), (12, 9)): k = np.maximum(k, cut(L, lambda c: ell(c, x, y, 2, 2), 50, 52))
    L.lit(k, 'd8b87a', 'bronze', 2, 1)
@icon('grease_fire', '180804', 'a0400f', 50, 66)
def _(L, c): c.new_path(); ell(c, 50, 82, 44, 9); fire(L, L.fill(), k=1.0, rise=52, seed=3, scale=24); figure(L, 'roar', 50, 56, .62, '160a06', ('ffc070', 2.0)); c.new_path(); ell(c, 50, 92, 46, 6); fire(L, L.fill(), k=.8, rise=18, seed=12)
@icon('dad_joke', '161208', '8a743a', 40, 46)
def _(L, c):
    m = cut(L, lambda c: (ell(c, 0, 0, 33, 24), None)[1], 46, 44); m = np.maximum(m, cut(L, lambda c: poly_(c, [(-16, 14), (-26, 40), (4, 22)]), 46, 44)); L.lit(m, 'd8cba8', 'paper', 9, .9)
    for x in (32, 46, 60): c.arc(x, 44, 4, 0, T); L.lit(L.fill(), '3a3020', 'plain', 3, 1, shadow=.4)
    for x, y, r in ((82, 26, 8), (88, 56, 6), (74, 76, 7)): star(c, x, y, r, 4, .3); energy(L, L.fill(), 'fff0b0', .9)
@icon('cold_one', '06121c', '2c6284', 50, 40)
def _(L, c):
    m = cut(L, lambda c: rr(c, -16, -20, 32, 52, 4), 46, 50); L.lit(pen(L, lambda c: (c.move_to(15, -10), c.curve_to(36, -12, 36, 22, 15, 20)), 6, 46, 50), 'b8d8e4', 'glass', 3, 1); L.lit(m, 'd8a040', 'gem', 10, .8, tex=.2, a=.95); L.light(m * blur(m, 10), 'ffb040', .3)
    k = 0
    for x, y, r in ((-12, -22, 8), (0, -26, 10), (12, -22, 8), (18, -14, 5), (-18, -14, 5)): k = np.maximum(k, cut(L, lambda c: ell(c, x, y, r, r * .85), 46, 50))
    L.lit(k, 'f4f0e4', 'plain', 7, 1); L.light(pen(L, lambda c: (c.move_to(-11, -8), c.line_to(-11, 24)), 2.2, 46, 50), 'ffffff', .6); motes(L, 16, 'd8f4ff', 5, (26, 30, 70, 86), k=.5)
@icon('propane', '060e1a', '1c4c8c', 50, 40)
def _(L, c):
    c.rectangle(34, 20, 32, 12); fire(L, L.fill(), BLUE, 1.1, 24, 4); m = cut(L, lambda c: rr(c, -19, -22, 38, 48, 13), 50, 64); L.lit(m, 'b0b6ba', 'steel', 11, 1.1, tex=.6); L.lit(cut(L, lambda c: rr(c, -8, -32, 16, 11, 3), 50, 64), 'a07c48', 'bronze', 4, 1); L.lit(cut(L, lambda c: c.rectangle(-19, -4, 38, 9), 50, 64), '9a2c24', 'enamel', 5, .7, shadow=.2)
@icon('charcoal_dash', '120e0c', '5c4a40', 66, 46)
def _(L, c): c.rectangle(-4, 30, 58, 50); smoke(L, L.fill(), '4a4440', .95); figure(L, 'lunge', 58, 50, .86, '14100e', ('ffa060', 1.7)); motes(L, 26, 'ff8a40', 4, (2, 26, 62, 90), k=.9, streak=(-7, 1))
@icon('thermostat', '18120a', '9a7a38', 50, 44)
def _(L, c):
    halo(L, 50, 50, 42, 'ffe0a0', .9, 2); c.arc(50, 50, 32, 0, T); L.lit(L.fill(), 'b4a078', 'bronze', 5, 1); c.arc(50, 50, 25, 0, T); L.lit(L.fill(), 'd8cfb8', 'marble', 5, -.5, shadow=.7); k = 0
    for i in range(13): a = math.radians(-120 + i * 20); c.move_to(50 + 19 * math.sin(a), 50 - 19 * math.cos(a)); c.line_to(50 + 23 * math.sin(a), 50 - 23 * math.cos(a))
    L.flat(L.stroke(1.4), '2a2420', .9); c.move_to(50, 50); c.line_to(62, 36); L.lit(L.stroke(3), '9a2c20', 'enamel', 1.5, 1); c.arc(50, 50, 4.5, 0, T); L.lit(L.fill(), 'c0a468', 'gold', 4, 1)
@icon('smoke_screen', '101014', '60606c', 50, 40)
def _(L, c): figure(L, 'guard', 50, 50, .8, '101014', ('c8d0e0', 1.2)); c.new_path(); ell(c, 50, 70, 46, 24); smoke(L, L.fill(), '9a9aa6', .95, 4); c.new_path(); ell(c, 34, 46, 24, 14); smoke(L, L.fill(), '8a8a98', .7, 9)
@icon('summer_cookout', '1a0a04', 'c06a1c', 50, 50, 74, 1.1)
def _(L, c):
    burst(L, 50, 40, 'ffd070', 26, 20, 64, .5, 6, 6); c.rectangle(20, 50, 60, 14); fire(L, L.fill(), k=1.0, rise=36); m = cut(L, lambda c: (c.move_to(-34, 0), c.line_to(34, 0), c.curve_to(30, 26, 14, 30, 0, 30), c.curve_to(-14, 30, -30, 26, -34, 0), c.close_path()), 50, 58); L.lit(m, '2a2a2e', 'iron', 9, 1.1)
    for x in (30, 70): c.move_to(x, 84); c.line_to(x + (x - 50) * .3, 98)
    L.lit(L.stroke(4), '2a2a2e', 'iron', 2, 1)


# --- shared actions ---------------------------------------------------------------------
@icon('potion', '1c0606', '7a1c18', 50, 44)
def _(L, c): flask(L, 50, 56, 1.08, 'd0281e', .8); L.radial(50, 40, 44, 'ff6040', .18)
@icon('tonic', '060e1c', '1c4484', 50, 44)
def _(L, c): flask(L, 50, 56, 1.08, '2a78e0', .8); L.radial(50, 40, 44, '60a0ff', .18)
@icon('dodge', '081014', '2c6470', 40, 50)
def _(L, c):
    for x, a in ((24, .35), (38, .55)): figure(L, 'slide', x, 50, .74, '1c4a54', ('70d8e8', a)); L.col *= .9
    figure(L, 'slide', 58, 50, .84, '101518', ('c0f8ff', 1.8)); 
    for y in (36, 54, 72): line(L, [(2, y), (22, y), (44, y - 1)], 3, 'a0f0ff', .5)
@icon('limit', '16100a', 'a87a30', 50, 46, 74, 1.1)
def _(L, c):
    burst(L, 50, 50, 'ffd070', 20, 24, 62, .7, 5, 7); m = cut(L, lambda c: poly_(c, [(0, -36), (26, 0), (0, 36), (-26, 0)]), 50, 50); L.lit(m, 'a8803f', 'bronze', 6, 1.2); m = cut(L, lambda c: poly_(c, [(0, -26), (19, 0), (0, 26), (-19, 0)]), 50, 50); L.lit(m, 'e0862c', 'gem', 14, 1.2, profile='chisel', core=('ffb040', .8)); L.bloom(m, 'ffa030', .7)
@icon('sprint', '0c1216', '4c6470', 60, 46)
def _(L, c):
    figure(L, 'run', 54, 50, .92, '14181a', ('e8f4f8', 1.7))
    for y in (30, 48, 66): line(L, [(0, y), (18, y), (36, y)], 3, 'e0f0f8', .5)
@icon('mount', '14100a', '80602c', 50, 40)
def _(L, c):
    c.arc(50, 46, 26, math.radians(140), math.radians(400)); L.lit(L.stroke(13), 'a5a9ac', 'steel', 6, 1.1); k = 0
    for i in range(7): a = math.radians(150 + i * 40); k = np.maximum(k, cut(L, lambda c: ell(c, 50 + 26 * math.cos(a), 46 + 26 * math.sin(a), 2.2, 2.2)))
    L.flat(k, '101214', .9); L.radial(50, 30, 40, 'ffe0a0', .15)


# --- statuses ----------------------------------------------------------------------------
@icon('comedown', '10141c', '54688a', 50, 30)
def _(L, c): figure(L, 'kneel', 50, 52, .84, '101218', ('90a8c8', 1.0)); motes(L, 24, 'a0b8d0', 4, (6, 4, 94, 90), (.5, 1), .5, (-2, 12))
@icon('crashed', '120f18', '5e5274', 50, 40)
def _(L, c):
    figure(L, 'land', 50, 50, .8, '14121a', ('a898c0', 1.0)); 
    for x, y, r in ((28, 22, 7), (50, 14, 8), (72, 22, 7)): star(c, x, y, r, 4, .28); energy(L, L.fill(), 'ffe8a0', .9)
@icon('stun', '161008', '7a642c', 50, 40)
def _(L, c):
    halo(L, 50, 46, 34, 'ffe090', .6, 1.4, .4)
    for i in range(5): a = i * T / 5 - .6; star(c, 50 + 34 * math.cos(a), 46 + 14 * math.sin(a), 9, 5, .45); energy(L, L.fill(), 'ffe8a0', .9)
    slash(L, 50, 66, 20, 0, 320, 6, 'fff0c0', .6, .5)
@icon('slow', '06121c', '2c6890', 50, 44)
def _(L, c):
    figure(L, 'moonw', 50, 46, .86, '10181f', ('b8e4ff', 1.6))
    for x, h, r, w in ((20, 36, -18, 11), (36, 50, -6, 13), (56, 44, 6, 14), (72, 52, 12, 12), (86, 30, 24, 10)): L.lit(cut(L, lambda c: poly_(c, [(-w * .5, 0), (-w * .5, -h * .7), (0, -h), (w * .5, -h * .7), (w * .5, 0)]), x, 98, r), 'a0d8f0', 'ice', 7, 1, a=.78, profile='chisel')
    motes(L, 14, 'd8f4ff', 6)
@icon('enraged', '1a0604', '94240f', 50, 56)
def _(L, c): c.rectangle(16, 66, 68, 30); fire(L, L.fill(), k=.9, rise=46); figure(L, 'roar', 50, 52, .86, '160806', ('ff9a50', 2.2))
@icon('you_got_change', '14100a', '6e583a', 50, 40)
def _(L, c):
    m = cut(L, lambda c: curve(c, [(-26, -10), (0, -18), (26, -10), (30, 18), (0, 26), (-30, 18)], k=.6), 50, 62); L.lit(m, '5a3f2a', 'leather', 9, 1.1); L.lit(cut(L, lambda c: ell(c, 0, -10, 22, 6), 50, 62), '0c0806', 'plain', 2, shadow=0); line(L, [(50, 48), (54, 34), (46, 24)], 3, 'c8b898', .5); coin(L, 70, 28, 6, .5, 20, 'a07a50')
@icon('inked', '141022', '7a6a94', 50, 44)
def _(L, c):
    m = cut(L, lambda c: curve(c, [(-26, -8), (-10, -28), (14, -24), (28, -4), (18, 20), (-6, 26), (-24, 14)], k=.8), 50, 46); m = np.maximum(m, cap(L, (38, 60), (37, 84), 4, 2.4)); m = np.maximum(m, cap(L, (58, 64), (59, 94), 5, 2.6)); c.arc(84, 76, 5, 0, T); m = np.maximum(m, L.fill()); c.arc(16, 26, 4, 0, T); m = np.maximum(m, L.fill()); L.lit(m, '100c1c', 'enamel', 10, 1.3); L.rim = None


# --- emotes: one person, one gesture -------------------------------------------------------
def emote(name, pose, dark, light, rim, extra=None, **k):
    @icon('emote_' + name, dark, light, 50, 40)
    def _(L, c):
        if extra: extra(L, c)
        figure(L, pose, 50, 50, .92, '15161a', (rim, 1.8), **k)
emote('wave', 'wave', '101820', '4a7084', 'ffe8c0', lambda L, c: [halo(L, 72, 14, r, 'ffe8c0', .5, 1.4) for r in (9, 15)])
emote('cheer', 'arms_up', '1a140a', 'a07a30', 'fff0c0', lambda L, c: motes(L, 20, 'ffe8a0', 3, (6, 4, 94, 50)))
emote('sit', 'sit', '10140e', '56683a', 'f0f0c0', lambda L, c: L.lit(cut(L, lambda c: rr(c, 24, 63, 48, 8, 2)), '9a8e78', 'stone', 3, 1))
emote('talk', 'talk', '141018', '5e4a74', 'f0e0ff')
emote('victory', 'high', '180e0a', 'a05a2c', 'ffe0b0', lambda L, c: burst(L, 50, 12, 'ffd890', 12, 4, 40, .5, 2, 4))
emote('ultimate', 'land', '14100c', '86683c', 'ffe0a0', lambda L, c: halo(L, 50, 90, 40, 'ffd890', .8, 2.4, .2))


# --- menu, money, small things ----------------------------------------------------------------
@icon('stardust', '0a0c1c', '3a4a8c', 50, 50)
def _(L, c): star(c, 50, 50, 38, 4, .22); m = L.fill(); L.lit(m, 'bcd4f4', 'gem', 10, 1.2, profile='chisel', tex=0); L.bloom(m, '80b0ff', .7); star(c, 50, 50, 20, 4, .3, -45); energy(L, L.fill(), 'e8f4ff', .6)
@icon('xp', '161008', '8a6c30', 50, 46)
def _(L, c): starlit(L, 50, 50, 34, 'e8c878', 0, .6, 8, .55)
@icon('achievement', '160e08', '8a6430', 50, 40)
def _(L, c):
    burst(L, 50, 44, 'ffe0a0', 18, 24, 56, .35, 3, 6); starlit(L, 50, 44, 20, 'e8c878')
    for s in (-1, 1):
        for i in range(8): a = math.radians(84 - i * 21); x, y = 50 + s * 34 * math.cos(a), 48 + 34 * math.sin(a); L.lit(cut(L, lambda c: ell(c, x, y, 8, 3.4, math.degrees(a) * s + (0 if s > 0 else 180) - 62 * s)), 'c0a468', 'gold', 2.4, 1)
@icon('aetherstone', '081418', '2a6a78', 50, 46)
def _(L, c):
    c.save(); c.translate(50, 46); c.rotate(-.35); c.scale(1, .36); c.new_path(); c.arc(0, 0, 38, 0, T); c.restore(); L.lit(L.stroke(5), 'b08f5c', 'bronze', 2.4, 1); m = cut(L, lambda c: poly_(c, [(0, -34), (13, -8), (0, 30), (-13, -8)]), 50, 46); L.lit(m, '7ad4e8', 'gem', 8, 1.2, profile='chisel'); L.bloom(m, '60d0f0', .8); c.save(); c.translate(50, 46); c.rotate(-.35); c.scale(1, .36); c.new_path(); c.arc(0, 0, 38, .1, math.pi - .1); c.restore(); L.lit(L.stroke(5), 'c8a874', 'bronze', 2.4, 1)
@icon('title', '140c08', '7a5a34', 50, 44)
def _(L, c):
    m = cut(L, lambda c: rr(c, -34, -13, 68, 26, 3), 50, 50); L.lit(m, 'a5865a', 'bronze', 4, 1.1); L.lit(cut(L, lambda c: rr(c, -29, -8.5, 58, 17, 2), 50, 50), '2a2622', 'enamel', 3, .6, shadow=.7); starlit(L, 50, 50, 8, 'e8cf98', 0, .2)
    for x in (-22, -14, 14, 22): L.lit(cut(L, lambda c: c.rectangle(x - 3, -1.2, 6, 2.4), 50, 50), 'd8bc84', 'gold', 1, 1)


# --- found objects -----------------------------------------------------------------------------
@icon('junk_tusk', '14120c', '5c5838', 50, 44)
def _(L, c):
    m = cut(L, lambda c: (c.move_to(-28, 26), c.curve_to(0, 30, 26, 8, 28, -34), c.curve_to(10, -6, -8, 6, -30, 10), c.close_path()), 50, 52); L.lit(m, 'cfc0a0', 'bone', 8, 1.2)
    for x, y, r in ((66, 30, 30), (76, 44, 80), (58, 48, -20), (72, 20, -10)): L.lit(cut(L, lambda c: ell(c, 0, 0, 3.6, 9), x, y, r), '7c8a4c', 'leaf', 3, 1)
@icon('junk_shard', '140c08', '6c4428', 50, 44)
def _(L, c):
    m = cut(L, lambda c: poly_(c, [(-30, -10), (-6, -32), (26, -22), (32, 10), (8, 32), (-20, 20)]), 50, 50); L.lit(m, 'a8623a', 'stone', 5, 1); k = 0
    for y in (-14, 12): k = np.maximum(k, pen(L, lambda c: (c.move_to(-34, y), c.line_to(34, y - 4)), 3, 50, 50))
    for x in range(-24, 28, 12): k = np.maximum(k, pen(L, lambda c: (c.move_to(x, 4), c.line_to(x, -7), c.line_to(x + 7, -7), c.line_to(x + 7, 0), c.line_to(x + 4, 0)), 2, 50, 50))
    L.flat(k * m, '1c1210', .85)
@icon('junk_wing', '100e0a', '5c4c2c', 50, 40)
def _(L, c):
    m = cut(L, lambda c: curve(c, [(-30, 28), (-12, -10), (20, -36), (34, -22), (22, 8), (-6, 26)], k=.6), 50, 50); L.lit(m, 'b48c50', 'bronze', 4, 1.1); k = 0
    for e in ((26, -28), (30, -12), (22, 4), (6, 16)): k = np.maximum(k, pen(L, lambda c: (c.move_to(-28, 26), c.curve_to(-10, 6, 6, -2, *e)), 1.8, 50, 50))
    L.lit(k, 'd8b87a', 'bronze', 1, 1, shadow=.6, soft=1)
@icon('junk_horn', '06121a', '2c6078', 50, 44)
def _(L, c):
    m = cut(L, lambda c: (c.move_to(-26, 28), c.curve_to(10, 32, 34, 4, 22, -34), c.curve_to(14, -8, -4, 2, -30, 4), c.close_path()), 50, 52); L.lit(m, '9ad4ec', 'ice', 9, 1.2); L.bloom(m, '70c8f0', .35); k = 0
    for i in range(6): t = i / 6; k = np.maximum(k, pen(L, lambda c: (c.move_to(-22 + t * 40, 4 - t * 24), c.line_to(-16 + t * 48, 30 - t * 40)), 1.4, 50, 52))
    L.flat(k * m, 'e8fbff', .5)
@icon('junk_feather', '12100e', '54504a', 50, 44)
def _(L, c):
    m = cut(L, lambda c: (c.move_to(-28, 30), c.curve_to(-20, -10, 6, -34, 32, -36), c.curve_to(30, -6, 6, 22, -22, 26), c.close_path()), 50, 50); L.lit(m, 'b8b4ac', 'feather', 7, 1.2); line(L, [(20, 82), (48, 52), (80, 16)], 2.2, 'fff4e0', .5); L.flat(pen(L, lambda c: (c.move_to(2, 6), c.line_to(12, 14), c.move_to(-10, 14), c.line_to(-2, 22)), 1.6, 50, 50), '14120f', .8)
@icon('junk_marble', '100f0e', '5a5650', 50, 44)
def _(L, c):
    m = cut(L, lambda c: curve(c, [(-4, -32), (8, -26), (14, 0), (28, 16), (20, 28), (0, 26), (-18, 30), (-24, 18), (-10, 2), (-12, -24)], k=.7), 50, 52); L.lit(m, 'd8d2c4', 'marble', 13, 1.3)
    for x in (-8, 12): L.lit(cut(L, lambda c: ell(c, x, 23, 4.5, 3), 50, 52), '1a1816', 'plain', 1.5, -1, shadow=0)


# --- fallback sigils ---------------------------------------------------------------------------
for i, (a, b) in enumerate((('140c08', '7a5a34'), ('08140e', '34704c'), ('080f1a', '30507c'), ('160814', '6c3460'), ('140808', '7c3028'), ('0a1416', '2c6c74'), ('14120a', '74682c'), ('0c0a16', '463c7c'))):
    @icon('sigil_%d' % i, a, b)
    def _(L, c, i=i): halo(L, 50, 50, 32, 'f0e0c0', .5, 1.4); starlit(L, 50, 50, 22, 'd8c08c', 0, .4, 3 + i, .5)


def gold():
    L = Lit(100, 100, 2.56); c = L.c; c.arc(50, 50, 44, 0, T); m = L.fill(); L.over(np.zeros(3, np.float32), np.clip(blur(m, 2.5 * L.ss) * .9, 0, .75)); coin(L, 50, 49, 41, col='d0a552')
    return L.image(px=(128, 128), grain=0)
R['gold'] = gold
