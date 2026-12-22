"""python3 -m human.anims [m f] : bakes every character animation for both bodies -> assets/models/characters/anims_<sex>.glb"""
import sys, numpy as np
from . import body, glbw, animlib, animdefs, poses
OUT = __file__.rsplit('/tools/', 1)[0] + '/assets/models/characters/'
def main(sexes, only=()):
    for sex in sexes:
        animlib.use(sex); g = glbw.Glb(); g.skeleton(body.rest(sex))
        for name, (fn, dur, loop) in animlib.A_.items():
            if only and name not in only: continue
            fr = [animlib.solve(c) for c in fn()]; R = {b: np.array([f[0].get(b, f[0][p] if p else np.eye(3)) for f in fr]) for b, p, *_ in body.bones(sex) if b in fr[0][0]}; g.anim(name, 30, R, np.array([f[1] for f in fr]))
        g.save(f'{OUT}anims_{sex}.glb'); print('anims', sex, len(animlib.A_))
if __name__ == '__main__': a = sys.argv[1:]; main([x for x in a if x in 'mf'] or 'mf', [x for x in a if x not in 'mf'])
