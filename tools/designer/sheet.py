"""sheet.py out.png tileWxH cols cam files.. : actions sheet.  anims given as name:frame,frame;name:frame.. through --a ; --hide, --build. Fast low-sample tiles for checking poses."""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import preview
from mathutils import Vector
def main(a):
    o = {'build': 0., 'hide': '', 's': 5, 'size': 2.3, 'cz': .95, 'animfile': 'characters/anims.glb', 'weapon': ''}; pos = []; i = 0
    while i < len(a):
        if a[i].startswith('--'): o[a[i][2:]] = a[i + 1]; i += 2
        else: pos.append(a[i]); i += 1
    out, wh, cols, cams, files = pos[0], [int(x) for x in pos[1].split('x')], int(pos[2]), pos[3].split(','), pos[4:]
    pv = '/tmp/_sheet0.png'; preview.main([pv, '16x16', 'front'] + files + ['--anim', 'idle', '--animfile', o['animfile'], '--build', str(o['build']), '--hide', o['hide'], '--spp', '1']); sc = bpy.context.scene; sc.cycles.samples = int(o['s']); sc.render.resolution_x, sc.render.resolution_y = wh; sc.render.use_persistent_data = True
    rigs = [x for x in bpy.data.objects if x.type == 'ARMATURE']; acts = {x.name.split('_Rig')[0]: x for x in bpy.data.actions}; co = sc.camera; me = bpy.data.meshes.new('g'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); sc.collection.objects.link(g); gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.32, .30, .33, 1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; gm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; me.materials.append(gm)
    if o['weapon']:
        b4 = set(bpy.data.objects)
        for w in o['weapon'].split(','):
            wf, wb = w.split('@'); b4 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(preview.OUT, wf)); 
            for ob in set(bpy.data.objects) - b4:
                if ob.parent is None: ob.rotation_mode = 'XYZ'; ob.parent = rigs[0]; ob.parent_type = 'BONE'; ob.parent_bone = wb; ob.location = (0, -rigs[0].data.bones[wb].length, 0); ob.rotation_euler = (math.radians(-90), 0, 0)
    tiles = []
    for part in o['a'].split(';'):
        n, fr = part.split(':'); 
        for r in rigs: r.animation_data.action = acts[n]
        for f in fr.split(','):
            sc.frame_set(int(f)); 
            for cam in cams:
                az, el = {'front': (0, 8), 'back': (180, 8), 'side': (90, 8), 'left': (-90, 8), 'q34': (35, 12), 'q34r': (-35, 12)}.get(cam) or [float(x) for x in cam.split(':')]; a_, e_ = math.radians(az), math.radians(el); d = Vector((math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_))); co.location = Vector((0, 0, float(o['cz']))) + d * 12; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s = float(o['size']); co.data.ortho_scale = s * max(1, wh[0] / wh[1]); p = f'/tmp/_sh{len(tiles)}.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); tiles.append((p, f'{n} {f}'))
    from PIL import Image, ImageDraw
    rows = -(-len(tiles) // cols); im = Image.new('RGB', (wh[0] * cols, wh[1] * rows)); dr = ImageDraw.Draw(im)
    for i, (p, t) in enumerate(tiles): im.paste(Image.open(p).convert('RGB'), (i % cols * wh[0], i // cols * wh[1])); dr.text((i % cols * wh[0] + 3, i // cols * wh[1] + 2), t, fill=(255, 255, 255)); os.remove(p)
    im.save(out)
if __name__ == '__main__': main(sys.argv[sys.argv.index('--') + 1:])
