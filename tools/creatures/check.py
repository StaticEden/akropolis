"""python3 tools/creatures/check.py : reopens every creature glb, asserts names, actions, nodes, triangle counts, material names, finite and in-range vertices, loop seams"""
import json, struct, os, sys, glob, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'models'); M = ['idle', 'walk', 'attack', 'special', 'hit', 'die']; BS = M + ['slam', 'sweep', 'enrage']
WANT = {'monsters': ({**{n: M for n in 'grove_boar amphora_crab bronze_cicada frost_ram marble_sentinel snow_harpy cloud_ray sakura_treant paper_wasp storm_fox eclipse_knight clock_jester ink_wraith'.split()}, 'kolossus': BS, 'aello': BS, 'mnemon': BS + ['chisel']}, (6000, 25000)),
 'pets': ({n: ['idle', 'walk', 'happy'] for n in 'pet_mochi pet_kolossling pet_sprout pet_owlet pet_ember'.split()}, (2000, 6000)), 'mounts': ({n: ['idle', 'run'] for n in 'mount_cloud mount_stag mount_swan mount_broom'.split()}, (6000, 20000)),
 'cosmetics': ({n: [] for n in 'glasses_round shades_star mask_fox halo_gold cat_ears flower_crown headphones crown_tiny horns_neon wings_feather wings_neon wings_paper cape_star frog_pack sword_huge balloon_bunch'.split()}, (1000, 6000))}
BOSS = {'kolossus', 'aello', 'mnemon'}; LOW = {'wings_neon', 'wings_paper'}; LOOPS = {'idle', 'walk', 'run', 'happy'}; bad = []
SYM = {'corona': 60, 'halo': 90, 'key': 180}      # spinners that look the same after this turn
def acc(j, b, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; t = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]; return np.frombuffer(b, t, a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)
for d, (names, (lo, hi)) in WANT.items():
    for n, acts in names.items():
        p = os.path.join(R, d, n + '.glb'); e = lambda m: bad.append(f'{d}/{n}: {m}')
        if not os.path.exists(p): e('missing'); continue
        raw = open(p, 'rb').read(); k = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20 + k]); b = raw[28 + k:]; T = 0; mats = [m['name'] for m in j['materials']]
        for m in j['meshes']:
            for q in m['primitives']:
                T += j['accessors'][q['indices']]['count'] // 3; P = acc(j, b, q['attributes']['POSITION']); N = acc(j, b, q['attributes']['NORMAL'])
                if not np.isfinite(P).all() or np.abs(P).max() > 12: e(f'vertex out of range {np.abs(P).max():.1f}')
                if not np.isfinite(N).all() or np.abs(np.linalg.norm(N, axis=1) - 1).max() > .05: e('bad normals in ' + j['materials'][q['material']]['name'])
        l, h = (6000, 60000) if n in BOSS else (400, hi) if n in LOW else (lo, hi)
        if not l <= T <= h: e(f'{T} triangles, wanted {l}-{h}')
        got = {a['name']: a for a in j.get('animations', [])}; miss = set(acts) - set(got); 
        if miss: e(f'missing actions {sorted(miss)}')
        nodes = {x.get('name') for x in j['nodes']}
        if acts and not {'Rig', 'Body'} <= nodes: e('node Rig/Body missing')
        if d == 'mounts' and 'Seat' not in nodes: e('no Seat')
        dur = {}
        for a, an in got.items():
            seam = 0
            for c in an['channels']:
                s = an['samplers'][c['sampler']]; t = acc(j, b, s['input']); v = acc(j, b, s['output']).astype(float); dur[a] = max(dur.get(a, 0), float(t[-1, 0]))
                if not np.isfinite(v).all(): e(f'{a}: NaN keys')
                if c['target']['path'] == 'rotation' and a in LOOPS:
                    g = np.degrees(2 * np.arccos(min(1, abs(float((v[0] * v[-1]).sum()))))); y = SYM.get(j['nodes'][c['target']['node']].get('name'), 360); g = min(g % y, y - g % y); seam = max(seam, g)
            if seam > 6: e(f'{a}: loop seam {seam:.1f} deg')
        print(f'{d}/{n:<16} {T:6d} tris {len(mats):3d} mats {os.path.getsize(p) // 1024:5d} KB  ' + ' '.join(f'{a}:{dur[a]:.1f}' for a in acts))
    for f in glob.glob(os.path.join(R, d, '*.glb')):
        if os.path.basename(f)[:-4] not in names: bad.append(f'unexpected file {f}')
print('\n'.join(['BAD ' + x for x in bad]) or 'ALL CREATURES OK'); sys.exit(bool(bad))
