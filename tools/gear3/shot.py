"""python3 -m gear3.shot <name> <sheet> [set or slot=set_slot ...] : contact sheets of the wardrobe. Sheets: front, back, face, side, anim, build, bust, or zoom:x,y,z,dist,yaw"""
import json, subprocess, sys, os
from PIL import Image
D = os.path.abspath(os.path.dirname(__file__) + '/../../shots/armourer'); T = '/tmp/g3shots'; SL = ('head', 'body', 'hands', 'legs', 'feet')
def who(sex, sets, **k):
    from .sets import META
    g, dye = {}, {}
    for s in sets.split('+'):
        s, _, only = s.partition(':'); 
        for sl in only.split(',') if only else SL:
            if os.path.exists(f'{D}/../../assets/models/gear/{s}_{sl}_{sex}.glb'): g[sl] = f'{s}_{sl}'; dye[sl] = META.get(s, {}).get('dye', [])
    hd = g.get('head', '').rsplit('_', 1)[0]; return dict(sex=sex, gear=g, dye=dye, keep=bool(META.get(hd, {}).get('keep', False)), hair=dict(m=1, f=2)[sex], **k)
def jobs(sheet, sets):
    P = [(s, x) for s in sets for x in 'mf']; H = dict(m=1.82, f=1.70); o = []
    if sheet in ('front', 'back', 'side'):
        yaw = dict(front=18, back=195, side=95)[sheet]
        for i in range(0, len(P), 4): o.append(dict(cam=[0, 1.15, 5.2], at=[0, .93, 0], fov=24, who=[who(x, s, x=(j - (len(P[i:i + 4]) - 1) / 2) * .95, yaw=yaw) for j, (s, x) in enumerate(P[i:i + 4])]))
    elif sheet in ('face', 'bust'):
        for s, x in P: h = H[x]; o.append(dict(half=1, cam=[0, h * (.92 if sheet == 'face' else .80), 1.75 if sheet == 'face' else 2.6], at=[0, h * (.90 if sheet == 'face' else .76), 0], fov=22 if sheet == 'face' else 24, who=[who(x, s, yaw=20 if x == 'm' else -20)]))
    elif sheet == 'anim':
        for s, x in P: o.append(dict(cam=[0, 1.05, 6.6], at=[0, .85, 0], fov=22, who=[who(x, s, x=(j - 2.5) * .92, yaw=y, anim=a, t=t) for j, (a, t, y) in enumerate((('run', .15, 60), ('run', .45, 20), ('run', .45, 150), ('combat_idle', .5, 10), ('sit', .5, 25), ('attack_2', .42, 10)))]))
    elif sheet == 'build':
        for s, x in P: o.append(dict(half=1, cam=[0, 1.15, 5.2], at=[0, .93, 0], fov=24, who=[who(x, s, x=(b - .5) * .95, yaw=15, build=b) for b in (0, 1)]))
    elif sheet.startswith('zoom:'):
        v = [float(a) for a in sheet[5:].split(',')]; x, y, z, d, yaw = v[:5]; an = dict(anim=sheet.split(',')[5], t=float(sheet.split(',')[6])) if sheet.count(',') > 5 else {}
        an = {}
        for s, x_ in P: o.append(dict(half=1, cam=[x, y * H[x_] / 1.82, d], at=[x, y * H[x_] / 1.82, 0], fov=24, who=[who(x_, s, yaw=yaw, **an)]))
    return o
def main(name, sheets, sets, res='960x720', extra=()):
    os.makedirs(T, exist_ok=True); J = []; 
    for sh in sheets.split('/'): J += jobs(sh, sets)
    for i, j in enumerate(J): j['name'] = f'{name}_{i}'; [os.remove(f'{T}/{j["name"]}.png') for _ in (0,) if os.path.exists(f'{T}/{j["name"]}.png')]
    json.dump(dict(dir=T, jobs=J), open(f'{T}/{name}.json', 'w')); r = subprocess.run(['/home/claude/bin/gy', 'res://tools/gear3/look3.tscn', '--', f'jobs={T}/{name}.json', *extra], env={**os.environ, 'R': res, 'PATH': os.environ['PATH'] + ':/home/claude/bin'}, capture_output=True, text=True); print(r.stdout[-900:])
    ims = []
    for j in J:
        im = Image.open(f'{T}/{j["name"]}.png').convert('RGB')
        if j.get('half'): w, h = im.size; im = im.crop((w // 4, 0, w * 3 // 4, h))
        ims.append(im)
    rows, cur, W = [], [], 1920
    for im in ims:
        if cur and sum(a.width for a in cur) + im.width > W: rows.append(cur); cur = []
        cur.append(im)
    rows.append(cur); out = Image.new('RGB', (max(sum(a.width for a in r) for r in rows), sum(max(a.height for a in r) for r in rows))); y = 0
    for r in rows:
        x = 0
        for a in r: out.paste(a, (x, y)); x += a.width
        y += max(a.height for a in r)
    out.save(f'{D}/{name}.png'); print(f'{D}/{name}.png', out.size)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], [a for a in sys.argv[3:] if '=' not in a], extra=[a for a in sys.argv[3:] if '=' in a])
