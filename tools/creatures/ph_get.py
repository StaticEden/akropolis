"""python3 ph_get.py <polyhaven id> ... : CC0 models (1k gltf) -> /home/claude/src/creatures/ph/<id>/"""
import json, subprocess, sys, os
D = '/home/claude/src/creatures/ph/'
def get(u, p): os.makedirs(os.path.dirname(p), exist_ok=True); os.path.exists(p) or subprocess.run(['curl', '-sfL', '-A', 'akropolis', '-m', '300', '-o', p, u], check=True)
for i in sys.argv[1:]:
    j = json.loads(subprocess.run(['curl', '-s', '-A', 'akropolis', f'https://api.polyhaven.com/files/{i}'], capture_output=True).stdout)
    if 'gltf' in j and 'nor_gl' not in j:
        g = j['gltf']['1k']['gltf']; get(g['url'], f'{D}{i}/{i}.gltf'); [get(v['url'], f'{D}{i}/{k}') for k, v in g['include'].items()]
    else:
        for k in ('Diffuse', 'nor_gl', 'Rough', 'AO'):
            if k in j: get(j[k]['1k']['jpg']['url'], f'{D}{i}/{k}.jpg')
    print(i, 'ok')
