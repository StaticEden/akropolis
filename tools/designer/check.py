"""check.py [--quiet]: reopens every exported glb (raw glTF JSON + buffers) and asserts the contract."""
import sys, os, json, struct, glob, numpy as np
ROOT = os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', '..', 'assets', 'models')
BONES = 'root hips spine chest neck head'.split() + [f'{b}_{s}' for s in 'LR' for b in 'shoulder upper_arm lower_arm hand fingers upper_leg lower_leg foot toe weapon'.split()] + 'cloth_front_1 cloth_front_2 cloth_back_1 cloth_back_2 tail_1 tail_2 tail_3'.split()
ANIMS = 'idle walk run combat_idle combat_run jump fall dash air_spin glide ride swim ultimate victory shield_bash sparkle_cast attack_1 attack_2 attack_3 cast_loop cast_release consume hit die sit talk transform iaijutsu twitch_idle dance_1 dance_2 dance_3 dance_4 dance_5 dance_6 wave cheer'.split()
SETS = 'ragged ronin tweaker hype shadow hoplite grove frost kolossus intern grill skylander eclipse royal yukata techwear cafe'.split(); NOHEAD = {'yukata', 'techwear', 'cafe'}; SLOTS = 'head body hands legs feet'.split()
WEAPONS = 'staff_branch staff_bronze katana_iron katana_dawn pipe_glass pipe_bent bat_nail boombox_small boombox_gold mic_ribbon wand_bone tome_shadow staff_moon wand_star wand_star_gold spatula_iron fork_trident spatula_inferno katana_storm pipe_comet boombox_nova staff_eclipse wand_supernova spatula_sun'.split()
MONSTERS = 'grove_boar amphora_crab bronze_cicada frost_ram marble_sentinel snow_harpy kolossus'.split()
RACEMAT = {'Skin', 'Accent', 'Cloth'}; RACEX = {'Hair', 'Face'}; HAIRMAT = {'Hair', 'HairTip', 'Accent'}; GEARMAT = {'Scarf', 'Straw', 'Primary', 'Secondary', 'Metal', 'Trim', 'Glow', 'Skin'}
CT = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}; errs = []; REST = {}
class G:
    def __init__(s, p):
        d = open(p, 'rb').read(); l = struct.unpack('<I', d[12:16])[0]; s.j = json.loads(d[20:20 + l]); s.b = d[28 + l:]; s.p = os.path.relpath(p, ROOT)
    def raw(s, v, ct, n, cnt, off=0): v = s.j['bufferViews'][v]; return np.frombuffer(s.b, np.dtype(CT[ct]), cnt * n, v.get('byteOffset', 0) + off).reshape(-1, n)
    def acc(s, i):
        a = s.j['accessors'][i]; n = NC[a['type']]; o = s.raw(a['bufferView'], a['componentType'], n, a['count'], a.get('byteOffset', 0)) if 'bufferView' in a else np.zeros((a['count'], n), np.dtype(CT[a['componentType']]))
        if 'sparse' in a: q = a['sparse']; o = o.copy(); o[s.raw(q['indices']['bufferView'], q['indices']['componentType'], 1, q['count'], q['indices'].get('byteOffset', 0)).ravel()] = s.raw(q['values']['bufferView'], a['componentType'], n, q['count'], q['values'].get('byteOffset', 0))
        return o
    def meshes(s): return {n['name']: (n, s.j['meshes'][n['mesh']]) for n in s.j['nodes'] if 'mesh' in n}
    def tris(s, m): return sum(s.j['accessors'][p['indices']]['count'] // 3 for p in m['primitives'])
    def mats(s): return {m['name'] for m in s.j.get('materials', [])}
def err(g, t): errs.append(f'{g.p if isinstance(g, G) else g}: {t}')
def common(g, skinned, build):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for n, (nd, m) in g.meshes().items():
        for p in m['primitives']:
            a = p['attributes']; P = g.acc(a['POSITION']); lo, hi = np.minimum(lo, P.min(0)), np.maximum(hi, P.max(0))
            if not np.isfinite(P).all(): err(g, f'{n} non-finite positions')
            if np.abs(P).max() > 12: err(g, f'{n} vertices far away {np.abs(P).max():.1f}')
            if 'COLOR_0' not in a: err(g, f'{n} no vertex colour')
            if 'TEXCOORD_0' not in a and not g.p.startswith('monsters'): err(g, f'{n} no uv')
            if skinned:
                if 'JOINTS_0' not in a or 'JOINTS_1' in a: err(g, f'{n} skin influences wrong'); continue
                W = g.acc(a['WEIGHTS_0']).astype(float); W = W / (255 if g.j['accessors'][a['WEIGHTS_0']]['componentType'] == 5121 else 65535 if g.j['accessors'][a['WEIGHTS_0']]['componentType'] == 5123 else 1)
                if np.abs(W.sum(1) - 1).max() > .02: err(g, f'{n} weights do not sum to 1 ({W.sum(1).min():.2f})')
            if build:
                if not p.get('targets') or m.get('extras', {}).get('targetNames', [])[:1] != ['build']: err(g, f'{n} no build shape key')
                elif not np.isfinite(g.acc(p['targets'][0]['POSITION'])).all() or np.abs(g.acc(p['targets'][0]['POSITION'])).max() > .16: err(g, f'{n} odd build key')
    return lo, hi
def rest(g, bones):
    names = {n['name']: i for i, n in enumerate(g.j['nodes'])}
    if 'Rig' not in names: err(g, 'no node Rig')
    miss = [b for b in bones if b not in names]
    if miss: err(g, f'missing bones {miss}')
    if bones is not BONES: return
    s = g.j.get('skins', [{}])[0].get('joints', []); extra = {g.j['nodes'][i]['name'] for i in s} - set(BONES)
    if s and extra: err(g, f'extra joints {extra}')
    for b in BONES:
        if b in names: n = g.j['nodes'][names[b]]; v = np.r_[n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1])]; r = REST.setdefault(b, v); 
        else: continue
        if g.j.get('animations') is None and np.abs(v - r).max() > 1e-3: err(g, f'rest pose of {b} differs')
def load(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p): errs.append(rel + ': MISSING'); return None
    return G(p)
def main():
    rows = []
    for r in 'akropolitan marmoreal fennari cindral'.split():
        g = load(f'characters/race_{r}.glb'); 
        if not g: continue
        rest(g, BONES); lo, hi = common(g, True, True); m = g.meshes(); need = 'Head Face Torso Arms Hands Legs Feet Extra'.split() + (['Ears'] if r == 'fennari' else [])
        for n in need:
            if n not in m: err(g, f'missing mesh {n}')
        for n in set(m) - set(need): err(g, f'unexpected mesh {n}')
        if not RACEMAT <= g.mats(): err(g, f'missing materials {RACEMAT - g.mats()}')
        if g.mats() - RACEMAT - RACEX: err(g, f'unexpected materials {g.mats()}')
        t = sum(g.tris(m[n][1]) for n in need if n in m); rows.append((g.p, t, '', lo, hi))
        if not 15000 <= t <= 46000: err(g, f'visible tris {t}')
    for i in range(1, 13):
        g = load(f'characters/hair_{i:02d}.glb')
        if not g: continue
        rest(g, BONES); lo, hi = common(g, True, True); m = g.meshes(); rows.append((g.p, sum(g.tris(x) for _, x in m.values()), '', lo, hi))
        if set(m) != {'Hair', 'HairUnder'}: err(g, f'meshes {set(m)}')
        if g.mats() - HAIRMAT: err(g, f'materials {g.mats() - HAIRMAT}')
    for t in ('face_atlas', 'iris'):
        if not os.path.exists(os.path.join(ROOT, '..', 'textures', 'face', t + '.png')): errs.append(t + '.png MISSING')
    g = load('characters/anims.glb')
    if g:
        rest(g, BONES); an = {a['name'] for a in g.j.get('animations', [])}
        if set(ANIMS) != an: err(g, f'anims missing {set(ANIMS) - an} extra {an - set(ANIMS)}')
        for a in g.j.get('animations', []):
            for c in a['channels']:
                if c['target']['path'] == 'translation' and g.j['nodes'][c['target']['node']]['name'] == 'root' and np.ptp(g.acc(a['samplers'][c['sampler']]['output']), 0).max() > 1e-4: err(g, a['name'] + ' has root motion')
    for s in SETS:
        tot = 0
        for l in SLOTS:
            if l == 'head' and s in NOHEAD: continue
            g = load(f'gear/{s}_{l}.glb')
            if not g: continue
            rest(g, BONES); lo, hi = common(g, True, True); tot += sum(g.tris(m) for _, m in g.meshes().values())
            if g.mats() - GEARMAT: err(g, f'materials {g.mats() - GEARMAT}')
        if tot: rows.append((f'gear/{s}_*', tot, '', lo, hi))
        if tot and not 10000 <= tot <= 52000: err(f'gear {s}', f'tris {tot}')
    for w in WEAPONS:
        g = load(f'weapons/{w}.glb')
        if g: lo, hi = common(g, False, False); rows.append((g.p, sum(g.tris(m) for _, m in g.meshes().values()), '', lo, hi)); 
        if g and not (lo[1] < .02 and hi[1] > .02): err(g, f'grip not at origin {lo} {hi}')
    for k in MONSTERS:
        g = load(f'monsters/{k}.glb')
        if not g: continue
        rest(g, []); lo, hi = common(g, True, False); t = sum(g.tris(m) for _, m in g.meshes().values()); rows.append((g.p, t, '', lo, hi)); need = {'idle', 'walk', 'attack', 'special', 'hit', 'die'} | ({'slam', 'sweep', 'enrage'} if k == 'kolossus' else set()); an = {a['name'] for a in g.j.get('animations', [])}
        if an != need: err(g, f'actions {an ^ need}')
        if not 8000 <= t <= (60000 if k == 'kolossus' else 25000): err(g, f'tris {t}')
    if '--quiet' not in sys.argv:
        for p, t, x, lo, hi in rows: print(f'{p:36s} {t:6d} tris  size {np.round(hi - lo, 2)} y {lo[1]:.2f}..{hi[1]:.2f} {x}')
    print('\n'.join(errs) or 'ALL OK'); print(len(errs), 'problems'); return 1 if errs else 0
if __name__ == '__main__': sys.exit(main())
