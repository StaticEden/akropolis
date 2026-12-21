"""Bakes every character animation: key poses -> splines -> FK/IK solve -> 30 fps actions. run.sh anims.py [name ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ak.animdefs import *
from ak import animlib
A_ = animlib.A_
def main():
    reset(); rig = make_rig(); want = [a for a in sys.argv[sys.argv.index('--') + 1:]] if '--' in sys.argv else []
    B = {n: np.array(rig.data.bones[n].matrix_local.to_3x3()) for n in R.NAMES}; Hd = {n: np.array(rig.data.bones[n].head_local) for n in R.NAMES}; par = {b[0]: b[1] for b in R.BONES}
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    rig.animation_data_create(); 
    for name, (fn, dur, loop) in A_.items():
        if want and name not in want: continue
        fr = fn(); act = bpy.data.actions.new(name); act.use_fake_user = True; act.id_root = 'OBJECT'; n = len(fr); Q = {b: np.zeros((n, 4)) for b in R.NAMES}; L = np.zeros((n, 3))
        for i, c in enumerate(fr):
            G, h = solve(c)
            for b in R.NAMES:
                p = par[b]; D = (G[p].T if p else np.eye(3)) @ G[b]; q = Matrix((B[b].T @ D @ B[b]).tolist()).to_quaternion(); q = np.array(q); Q[b][i] = q if i == 0 or q @ Q[b][i - 1] >= 0 else -q
            L[i] = B['hips'].T @ h
        for b in R.NAMES:
            g = act.groups.new(b)
            for k in range(4): 
                fc = act.fcurves.new(f'pose.bones["{b}"].rotation_quaternion', index=k); fc.group = g; fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co', np.stack([np.arange(n), Q[b][:, k]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', [1] * n); fc.update()
        for k in range(3): fc = act.fcurves.new('pose.bones["hips"].location', index=k); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co', np.stack([np.arange(n), L[:, k]], 1).ravel()); fc.keyframe_points.foreach_set('interpolation', [1] * n); fc.update()
        print('anim', name, n)
        act.use_frame_range = True; act.frame_start = 0; act.frame_end = n - 1
    rig.animation_data.action = bpy.data.actions[0]; bpy.context.scene.frame_set(0); export('characters/anims.glb' if not want else '/tmp/anims_part.glb', anims=True)
if __name__ == '__main__': main()
