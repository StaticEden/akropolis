"""Contact sheet of kits: blender -b --python sheet.py -- out.png cols cell kit1 kit2 ..."""
import bpy,sys,math,os
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit_lib as K
a=sys.argv[sys.argv.index('--')+1:]; out,cols,yaw=a[0],int(a[1]),float(a[2]); names=a[3:]
K.reset(); sc=bpy.context.scene; x=y=0
rows=[names[i:i+cols] for i in range(0,len(names),cols)]; S=10
for r,row in enumerate(rows):
    for c,n in enumerate(row):
        before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{K.DST}/{n}.glb'); new=[o for o in bpy.data.objects if o not in before]
        P=[o.matrix_world@v.co for o in new if o.type=='MESH' for v in o.data.vertices]; lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
        d=max(hi[2]-lo[2],math.hypot(hi[0]-lo[0],hi[1]-lo[1])*.85); s=S*.92/d; e=bpy.data.objects.new('e',None); sc.collection.objects.link(e)
        for o in new:
            if o.parent is None: o.parent=e
        e.scale=(s,)*3; e.rotation_euler=(0,0,math.radians(yaw)); cx=(lo[0]+hi[0])/2*s; cy=(lo[1]+hi[1])/2*s; ca,sa=math.cos(e.rotation_euler[2]),math.sin(e.rotation_euler[2])
        e.location=(c*S-(cx*ca-cy*sa),-(cx*sa+cy*ca),-r*S*1.05-(lo[2]+hi[2])/2*s)
for m in bpy.data.materials:
    n=m.name.split('.')[0]; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); v=nt.nodes.new('ShaderNodeVertexColor'); v.layer_name='Color' if False else ''
    b.inputs['Roughness'].default_value=.8; nt.links.new(b.outputs[0],o.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.8
    nt.links.new(v.outputs['Color'],mx.inputs[6]); nt.links.new(v.outputs['Alpha'],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    if n=='Glow': nt.links.new(v.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.5
    if n.startswith('Leaf_'):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{K.OUT}/{n.lower()}.png',check_existing=True); nt.links.new(t.outputs['Color'],mx.inputs[6]); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
W=cols*S; H=len(rows)*S*1.05
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=max(W,H) ; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
cen=Vector(((cols-1)*S/2,0,-(len(rows)-1)*S*1.05/2)); d=Vector((0,-1,.32)).normalized(); co.location=cen+d*150; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.clip_end=500
su=bpy.data.lights.new('s','SUN'); su.energy=3.4; su.color=(1,.87,.68); su.angle=.05; so=bpy.data.objects.new('s',su); so.rotation_euler=(math.radians(52),0,math.radians(-42)); sc.collection.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.34,.42,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=False; sc.cycles.max_bounces=2; sc.cycles.transparent_max_bounces=12; sc.view_settings.view_transform='AgX' if False else 'Filmic'
f=960/max(W,H); sc.render.resolution_x=int(W*f); sc.render.resolution_y=int(H*f); sc.render.filepath=out; sc.render.threads_mode='FIXED'; sc.render.threads=2; bpy.ops.render.render(write_still=True)
