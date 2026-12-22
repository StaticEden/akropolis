"""Composed icons: class tiles, menu plates, tabs, dyes and colours. Armour, weapons, hair and its colours, pets and mounts are photographed from the real
models by tools/ui/shoot_items.tscn and framed by tools/ui/frame_items.py."""
from paint import *
import icons_ui as ui

R = {}
ROLE = {'vagabond': ('1c120a', '8a5c38'), 'samurai': ('180a0a', '84302a'), 'crackhead': ('10140a', '5c6c30'), 'dancer': ('0a1420', '2f6284'), 'wizard': ('100a1e', '4e3488'), 'magical': ('1a0c16', '84446a'), 'grill': ('0e1218', '4c5c74')}


def on_ground(draw, dark, light):
    L = canvas(dark, light, 50, 44, 76, 3, .95, .6)
    L.c.save(); L.c.translate(50, 50); L.c.scale(.80, .80); L.c.translate(-50, -50); draw(L, L.c); L.c.restore()
    return save(L)


def cls(k):
    def go():
        old = ui.emblem; out = []
        ui.emblem = lambda d: d
        try:
            d = ui.R['emblem_' + k]()
        finally:
            ui.emblem = old
        return on_ground(d, *ROLE[k])
    return go


for k in ROLE:
    R['class_' + k] = cls(k)


def plate(g, dark='15110c', light='6e5636', col='d8c090'):
    """Menu actions: the engraved glyph in dull gold on dark ground."""
    def go():
        L = canvas(dark, light, 50, 40, 74, 5, .9, .6); m = np.zeros((L.ph, L.pw), np.float32)

        class P:
            def add(self, w=0):
                nonlocal m
                m = np.maximum(m, L.stroke(w) if w else L.fill())

            def cut(self, w=0):
                nonlocal m
                m = m * (1 - (L.stroke(w) if w else L.fill()))
        L.c.save(); L.c.translate(50, 50); L.c.scale(.68, .68); L.c.translate(-50, -50); ui.G[g](L.c, P()); L.c.restore()
        L.lit(m, col, 'gold', 3.4, 1.1, shadow=.8, soft=2.4, tex=.4)
        return save(L)
    return go


for a, g in (('abilities', 0), ('achievements', 0), ('bounties', 0), ('character', 0), ('classes', 0), ('inventory', 0), ('journal', 0), ('map', 0), ('wardrobe', 0), ('settings', 'pause'), ('social', 0), ('photo', 0), ('emotes', 0)):
    R['menu_' + a] = plate(g or a)
for a, g in (('aura', 'eye'), ('dye', 'dye'), ('eyes', 'eye'), ('outfit', 'wardrobe'), ('title', 'guild'), ('weapon', 'weapon'), ('pieces', 'hanger')):
    R['tab_' + a] = plate(g)
R['quest_main'] = ui.R['mark_main']; R['quest_side'] = ui.R['mark_available']

DYES = dict(black='23202b', blue='2a5ca4', brown='6a4630', gold='c8a040', green='5a7434', mint='7ab89c', orange='b8602c', pink='b8687c', red='9c2a2c', sky='7aa8c8', teal='2a7a74', violet='5a3f9c', white='e6e0d2', yellow='d0a838')


def dye(col):
    """Folded cloth beside a small pot of the colour."""
    def go():
        L = canvas('12100e', '4a4238', 50, 40, 76, 6, .9); c = L.c
        for i, (x, y, w) in enumerate(((44, 78, 62), (46, 68, 58), (43, 58, 60))):
            m = cut(L, lambda c: rr(c, -w / 2, -6.5, w, 13, 6), x, y, -2 + i * 1.6); L.lit(m, col, 'cloth', 6, 1.2, shadow=.8, tex=.8)
        m = cut(L, lambda c: curve(c, [(-31, 2), (-22, -13), (4, -17), (28, -12), (33, 0), (20, 7), (-4, 8), (-22, 9)], k=.6), 43, 48); L.lit(m, col, 'cloth', 8, 1.2, shadow=.7, tex=.8); k = 0
        for p in (((-20, -10), (-6, -2), (-10, 7)), ((2, -14), (12, -4), (8, 6)), ((18, -11), (24, -3), (20, 5))): k = np.maximum(k, pen(L, lambda c: (c.move_to(*p[0]), c.curve_to(*p[0], *p[1], *p[2])), 1.6, 43, 48))
        L.shade(k * m, .5, (0, 0), .7)
        L.lit(cut(L, lambda c: (c.move_to(-11, -10), c.line_to(11, -10), c.curve_to(15, 2, 12, 13, 0, 14), c.curve_to(-12, 13, -15, 2, -11, -10), c.close_path()), 78, 74), 'b5a68c', 'marble', 6, 1.1); L.lit(cut(L, lambda c: ell(c, 0, -10, 11.5, 4), 78, 74), 'cbbd9e', 'marble', 2, 1, shadow=.4); L.lit(cut(L, lambda c: ell(c, 0, -10, 9, 2.8), 78, 74), col, 'gem', 2, .5, shadow=.5, tex=0)
        return save(L)
    return go


for k, v in DYES.items():
    R['cos_dye_' + k] = dye(v)


def eye(col):
    def go():
        L = canvas('100d0c', '5a4638', 50, 46, 76, 7, .9); c = L.c
        m = cut(L, lambda c: curve(c, [(-38, 2), (-18, -16), (6, -19), (30, -6), (38, 4), (18, 16), (-10, 18)], k=.75), 50, 52); L.lit(m, 'd8d0c4', 'marble', 9, .8, shadow=.8, tex=0)
        i = cut(L, lambda c: ell(c, 1, -1, 17, 17), 50, 52) * m; L.lit(i, col, 'gem', 12, .9, shadow=.5, tex=.5); L.flat(cut(L, lambda c: ell(c, 1, -1, 7, 7.5), 50, 52) * m, '07070a'); L.flat(cut(L, lambda c: ell(c, 7, -7, 3, 3), 50, 52), 'ffffff', .9)
        L.lit(pen(L, lambda c: curve(c, [(-40, 3), (-18, -17), (6, -20), (32, -7), (42, 6)], False, .75), 4, 50, 52), '1a1412', 'hair', 2, 1); L.lit(pen(L, lambda c: curve(c, [(-34, -22), (-8, -34), (22, -30), (40, -18)], False, .75), 5, 50, 52), '2a1e18', 'hair', 2.4, 1, shadow=.3)
        return save(L)
    return go


for k, v in dict(ruby='a82a3c', sun='c8902c', ice='88c0d8', leaf='5c9a48', violet='7a54b0', white='d8d8e4').items():
    R['cos_ec_' + k] = eye(v)


AURA = dict(coins='ffcf4d', embers='ff7a3c', ink='7a5ac0', lightning='8fe8ff', notes='ffe45c', petals='e07a90', power='ffb84a', shadow='7a4ae0', snow='dff2ff', stars='9fb8ff')


def aura(k, col):
    def go():
        dark = tuple(lin(col) ** .45 * .10); light = tuple(np.clip(lin(col) ** .45 * .52, 0, 1))
        L = canvas(dark, light, 50, 52, 70, 9, .9); c = L.c
        c.new_path(); ell(c, 50, 88, 30, 6); fire(L, L.fill(), {'embers': FIRE, 'power': FIRE, 'coins': FIRE, 'notes': FIRE, 'petals': ROSE, 'ink': VIOLET, 'shadow': VIOLET}.get(k, BLUE), .5, 70, 6, 26)
        figure(L, 'stand', 50, 50, .84, '121216', (tuple(np.clip(lin(col) ** .45 + .15, 0, 1)), 1.8), coat=.6)
        q = rng(4)
        if k == 'coins': [coin(L, x, y, 6, s, r) for x, y, s, r in ((22, 40, .6, 20), (78, 30, .8, 0), (28, 72, .5, -20), (76, 62, .6, 30))]
        elif k == 'lightning': bolt(L, (18, 14), (30, 88), col, .8, 3); bolt(L, (84, 20), (68, 90), col, .8, 8)
        elif k == 'petals':
            import icons_abilities as A; [A.petal(L, x, y, r, .8) for x, y, r in ((22, 30, 20), (78, 40, 80), (26, 66, -40), (74, 74, 10), (62, 16, 60))]
        elif k == 'stars': [(star(c, x, y, r, 4, .2), energy(L, L.fill(), 'dce6ff', .9)) for x, y, r in ((22, 28, 8), (78, 36, 6), (28, 66, 5), (76, 70, 8))]
        else: motes(L, 26, col, 5, (10, 8, 90, 92), (.8, 1.8))
        return save(L)
    return go


for k, v in AURA.items():
    R['cos_aura_' + k] = aura(k, v)
