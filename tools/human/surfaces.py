"""Tiling character surfaces from ambientCG (CC0): colour is stored relative to its mean (0.5 = the tint itself) so every surface can be dyed. -> assets/textures/pbr/<name>_{col,nrm,orm}.jpg"""
import subprocess, os, glob, cv2, numpy as np
SRC = '/home/claude/src/lead/acg/'; OUT = __file__.rsplit('/tools/', 1)[0] + '/assets/textures/pbr/'
S = dict(leather='Leather033A', hide='Leather026', suede='Leather021', quilt='Leather034C', scale='Leather008', linen='Fabric045', cloth='Fabric030', wool='Fabric061', silk='Fabric019', cord='Fabric026', felt='Fabric084', steel='Metal055A', iron='Metal046B', brass='Metal042A', chain='Chainmail004', wood='Wood051', marble='Marble012')
for n, i in S.items():
    d = SRC + i
    if not glob.glob(d + '/*Color*'):
        subprocess.run(['curl', '-sfL', '-m', '300', '-o', d + '.zip', f'https://ambientcg.com/get?file={i}_1K-JPG.zip'], check=True); subprocess.run(['unzip', '-qo', d + '.zip', '-d', d], check=True); os.remove(d + '.zip')
    f = lambda k, fl=1: (lambda g: cv2.imread(g[0], fl) if g else None)(glob.glob(f'{d}/*_{k}.jpg'))
    c = f('Color').astype(np.float32) / 255; l = c ** 2.2; m = l.reshape(-1, 3).mean(0); g = l @ np.array([.11, .59, .30], np.float32); r = l / m; r = r * .45 + (g / g.mean())[..., None] * .55     # half of the hue variation survives
    cv2.imwrite(f'{OUT}{n}_col.jpg', np.clip((np.clip(r, 0, 4) * .2140) ** (1 / 2.2) * 255, 0, 255).astype(np.uint8), [1, 90])
    cv2.imwrite(f'{OUT}{n}_nrm.jpg', f('NormalGL'), [1, 92]); ro = f('Roughness', 0); ao = f('AmbientOcclusion', 0); me = f('Metalness', 0); z = np.full_like(ro, 255)
    cv2.imwrite(f'{OUT}{n}_orm.jpg', np.dstack([me if me is not None else z * 0, ro, ao if ao is not None else z]), [1, 90]); print(n, i, ro.mean() / 255, None if me is None else me.mean() / 255, c.reshape(-1, 3).mean(0)[::-1])
