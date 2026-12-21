"""preview.py out.png WxH cam[,cam..] file.glb [file.glb..] [--anim name --frame n] [--build b] [--hide A,B] [--focus x,y,z,size] [--eevee|--spp n]
cam: front back side q34 (three-quarter) or azimuth:elev"""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
OUT = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "assets", "models")
def main(a):
    o = {'build': 0., 'spp': 10, 'frame': [], 'hide': '', 'anim': '', 'focus': None, 'bg': '0.36,0.33,0.37', 'offset': 0}; pos = []; i = 0
    while i < len(a):
        if a[i].startswith('--'): o[a[i][2:]] = a[i + 1]; i += 2
        else: pos.append(a[i]); i += 1
    out, wh, cams = pos[0], [int(x) for x in pos[1].split('x')], pos[2].split(','); files = pos[3:]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rig = None; rigs = []
    acts = {}
    if o['anim']:
        af = 'characters/anims.glb' if not o.get('animfile') else o['animfile']
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, af), bone_heuristic='BLENDER'); 
        for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
        acts = {x.name.split('_Rig')[0]: x for x in bpy.data.actions}
        for x in acts.values(): x.use_fake_user = True
    hide = o['hide'].split(',')
    for f in files:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, f), bone_heuristic='BLENDER'); new = set(bpy.data.objects) - before
        for ob in new:
            if ob.type == 'ARMATURE': rigs.append(ob)
            if ob.type == 'MESH':
                if ob.name.split('.')[0] in hide or ob.name.startswith('Icosphere'): bpy.data.objects.remove(ob); continue
                if ob.data.shape_keys and 'build' in ob.data.shape_keys.key_blocks: ob.data.shape_keys.key_blocks['build'].value = float(o['build'])
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        s = b.inputs['Base Color']; mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Color' if any('Color' in me.color_attributes for me in bpy.data.meshes) else 'Col'
        if s.is_linked: nt.links.new(s.links[0].from_socket, mu.inputs[6])
        else: mu.inputs[6].default_value = s.default_value
        nt.links.new(at.outputs[0], mu.inputs[7]); nt.links.new(mu.outputs[2], s)
        if '--col' in a: pass
    for r in rigs:
        if acts:
            r.animation_data_create(); r.animation_data.action = acts[o['anim']]
    fr = [int(x) for x in o['frame'].split(',')] if o['frame'] else [1]
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*[float(x) for x in o['bg'].split(',')], 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    def sun(d, e, c, ang=.1): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = ang; ob = bpy.data.objects.new('s', l); ob.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(ob)
    sun((.55, .75, -.65), 3.2, (1, .90, .76)); sun((-.8, .5, -.2), .8, (.62, .72, 1)); sun((.1, -1, -.35), 1.6, (.85, .80, 1))
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(o['spp']); sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.view_settings.view_transform = 'Standard'
    n = len(cams) * len(fr); cw = wh[0] // n; sc.render.resolution_x = cw; sc.render.resolution_y = wh[1]; tiles = []
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO' if 'persp' not in o else 'PERSP'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    for f in fr:
        sc.frame_set(f); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []
        for ob in bpy.data.objects:
            if ob.type == 'MESH': e = ob.evaluated_get(dg); m = e.matrix_world; P += [m @ Vector(c) for c in e.bound_box]
        P = np.array(P); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2
        if o['focus']: v = [float(x) for x in o['focus'].split(',')]; c = np.array(v[:3]); size = v[3]
        else: size = None
        for k in cams:
            az, el = {'front': (0, 4), 'back': (180, 4), 'side': (90, 4), 'q34': (35, 10), 'q34b': (215, 12), 'left': (-90, 4)}.get(k) or [float(x) for x in k.split(':')]; a_, e_ = math.radians(az), math.radians(el)
            d = Vector((math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_))); co.location = Vector(c) + d * 20; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); r = co.rotation_euler.to_matrix()
            if size is None:
                q = (P - c) @ np.array(r); sx, sy = np.abs(q[:, 0]).max() * 2, np.abs(q[:, 1]).max() * 2; s = max(sx, sy * cw / wh[1]) * 1.04
            else: s = size * cw / wh[1] if cw < wh[1] else size
            if s == 0: s = 1
            cam.ortho_scale = max(s, s * wh[1] / cw); cam.clip_end = 100; p = f'/tmp/_pv{len(tiles)}_{os.getpid()}.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); tiles.append(p)
    from PIL import Image
    im = Image.new('RGB', (cw * n, wh[1])); [im.paste(Image.open(p).convert('RGB'), (cw * i, 0)) for i, p in enumerate(tiles)]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); im.save(out); [os.remove(p) for p in tiles]
if __name__ == '__main__': main(sys.argv[sys.argv.index('--') + 1:])
