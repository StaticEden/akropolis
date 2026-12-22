"""Scanned models -> light kits. blender -b --python-exit-code 1 --python scan3.py -- [names]
Each entry: model, objects (substring list, '' = all), triangles, scale (x,y,z), turn (deg), z shift, options"""
import bpy,sys,os,math,json,shutil,subprocess
from mathutils import Matrix,Vector
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../..'); PH='/home/claude/src/world/ph/'; DST=ROOT+'/assets/models/world/'; TEX=ROOT+'/assets/textures/pbr/'
S=dict(
 lamp_iron=('street_lamp_01',[''],5200,1.0,0,0,dict(drop=['glass','bulb'])), ship=('dutch_ship_medium',[''],15000,1.0,0,0,{}), barrel=('wine_barrel_01',[''],1300,1.0,0,0,{}), chest_long=('wooden_crate_01',[''],1200,1.0,0,0,{}), chest_wide=('wooden_crate_02',[''],1300,1.0,90,0,{}), basket=('wicker_basket_01',[''],1800,1.5,0,0,{}),
 st_king=('gothic_statue',[''],9000,1.25,0,0,dict(ground=1)), st_horse=('horse_statue_01',[''],8000,10.5,0,0,dict(ground=1)), st_bust=('marble_bust_01',[''],6000,2.1,0,0,dict(ground=1)), st_lion=('lion_head',[''],7000,3.0,0,0,dict(ground=1)), vase_brass=('brass_vase_03',[''],1200,4.0,0,0,dict(ground=1)), vase_blue=('antique_ceramic_vase_01',[''],1400,2.2,0,0,dict(ground=1)), pot=('planter_pot_clay',[''],700,2.6,0,0,dict(ground=1)),
 candles=('brass_candleholders',['holder_03'],4200,1.7,0,0,dict(ground=1)), door_castle=('large_castle_door',[''],3600,1.0,0,0,dict(ground=1)), lantern_hang=('lantern_chandelier_01',[''],2600,1.0,0,0,{}), stump=('tree_stump_01',[''],1600,1.0,0,-.05,{}), trunk=('dead_tree_trunk',[''],1600,1.25,0,0,{}), fire_pit=('stone_fire_pit',[''],1600,1.05,0,0,{}),
 pier_a=('modular_wooden_pier',['section_02'],5200,1.0,0,0,dict(centre=1)), pier_b=('modular_wooden_pier',['section_03'],5200,1.0,0,0,dict(centre=1)), pier_end=('modular_wooden_pier',['section_01'],6200,1.0,0,0,dict(centre=1)),
 rock_s0=('rock_moss_set_02',['rock08'],420,.80,0,-.10,dict(centre=1)), rock_s1=('rock_moss_set_02',['rock12'],420,.68,40,-.12,dict(centre=1)), rock_m0=('rock_moss_set_01',['rock04'],1400,1.10,0,-.15,dict(centre=1)), rock_m1=('rock_moss_set_01',['rock02'],1600,(1.08,.80,1.6),20,-.2,dict(centre=1)), rock_l0=('namaqualand_boulder_03',[''],3200,(2.2,1.6,2.7),0,-.5,dict(centre=1)), rock_l1=('rock_moss_set_01',['rock05'],2600,(2.4,1.9,4.0),0,-.5,dict(centre=1)), rock_flat=('rock_moss_set_01',['rock01'],1500,(1.5,1.4,.9),0,-.35,dict(centre=1)), rock_gold=('namaqualand_boulder_02',[''],2200,1.3,0,-.15,dict(centre=1)), pebbles=('rock_moss_set_02',['rock08','rock09','rock10'],700,.28,0,0,{}),
 cliff_0=('namaqualand_cliff_02',[''],6500,(.72,1.05,1.75),0,-1.0,dict(centre=1)), cliff_1=('mountainside',[''],8500,(1.75,1.5,1.62),0,-1.0,dict(centre=1)), cliff_2=('mountainside',[''],6500,(1.02,1.3,2.1),180,-1.0,dict(centre=1)), crag=('rock_face_02',[''],4200,(3.0,3.0,4.4),0,-1.0,dict(centre=1)))
def tex(model,mat,done):
    n=mat.name.split('.')[0]
    if n in done: return done[n]
    g=json.load(open(f'{PH}{model}/{model}.gltf')); m=[x for x in g['materials'] if x['name']==mat.name or x['name']==n][0]; p=m['pbrMetallicRoughness']; img=lambda t:f"{PH}{model}/{g['images'][g['textures'][t['index']]['source']]['uri']}"; os.makedirs(TEX,exist_ok=True); out='world_'+n
    alpha=f'{PH}{model}/textures/{n}_alpha.png'; col=img(p['baseColorTexture']); has=os.path.exists(alpha)
    if has: subprocess.run(['python3','-I','-c','import sys;from PIL import Image;a=Image.open(sys.argv[1]).convert("RGB");b=Image.open(sys.argv[2]).convert("L").resize(a.size);a.putalpha(b);a.save(sys.argv[3])',col,alpha,TEX+out+'_col.png'],check=True)
    else: shutil.copy(col,TEX+out+'_col.jpg')
    if 'normalTexture' in m: shutil.copy(img(m['normalTexture']),TEX+out+'_nrm.jpg')
    if 'metallicRoughnessTexture' in p: shutil.copy(img(p['metallicRoughnessTexture']),TEX+out+'_orm.jpg')
    done[n]='Scan_'+n; return done[n]
def run(name):
    model,objs,tris,sc,turn,dz,op=S[name]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{PH}{model}/{model}.gltf'); done={}; L=[o for o in bpy.data.objects if o.type=='MESH' and any(s in o.name for s in objs)]
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o not in L]: bpy.data.objects.remove(o)
    total=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in L)
    for o in L:
        o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix(); 
        for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
        if tris<total: d=o.modifiers.new('d','DECIMATE'); d.ratio=tris/total; d.use_collapse_triangulate=True
    pts=[v.co for o in L for v in o.data.vertices]; lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)]); c=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z)); sc=(sc,)*3 if isinstance(sc,(int,float)) else sc
    M=Matrix.Translation((0,0,dz))@Matrix.Rotation(math.radians(turn),4,'Z')@Matrix.Diagonal((*sc,1))@(Matrix.Translation(-c) if op.get('centre') or op.get('ground') else Matrix())
    ex=[0,0,0]
    for o in L:
        o.data.transform(M); o.name=name if len(L)==1 else name+'_'+o.name; 
        for i,m in enumerate(o.data.materials):
            if any(d in m.name for d in op.get('drop',[])): continue
            n=tex(model,m,done) if m.node_tree and any(x.type=='TEX_IMAGE' for x in m.node_tree.nodes) else 'Scan_plain'; q=bpy.data.materials.get(n) or bpy.data.materials.new(n); o.data.materials[i]=q
        for v in o.data.vertices: ex=[max(ex[k],abs(v.co[k])) for k in range(3)]
        dr=[i for i,m in enumerate(o.data.materials) if any(d in m.name for d in op.get('drop',[]))]
        if dr:
            import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index in dr],context='FACES'); b.to_mesh(o.data); b.free()
    for o in bpy.data.objects: o.select_set(o in L)
    bpy.ops.export_scene.gltf(filepath=DST+name+'.glb',export_format='GLB',use_selection=True,export_apply=True,export_animations=False,export_yup=True,export_normals=True,export_texcoords=True,export_colors=False,export_tangents=False,export_materials='EXPORT')
    print('SCAN',name,min(tris,total),'ext',[round(ex[0],2),round(ex[2],2),round(ex[1],2)],list(done.values()),flush=True); return dict(ext=[round(ex[0],2),round(ex[2],2),round(ex[1],2)],tris=min(tris,total))
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; p=HERE+'/out3/scan.json'; J=json.load(open(p)) if os.path.exists(p) else {}
    for n in a or list(S): J[n]=run(n)
    json.dump(J,open(p,'w'))
