"""Mesh authoring helpers for the Akropolis world kits (Blender 4.0). Blender axes: Z up, building fronts face -Y."""
import bpy, bmesh, math, random, os, json
import numpy as np
from mathutils import Vector, Matrix, Euler, noise as mnoise
from mathutils.bvhtree import BVHTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
DST=os.path.join(ROOT,'assets/models/world'); OUT=os.path.join(ROOT,'tools/world/out')
MARBLE,PLASTER,TERRA,WOOD,METAL,ROCK,PAVE,SOIL,GRASS,SNOW,ICE,CLOTH,WOODH,PLAIN=range(14)
def hx(s):
    s=s.lstrip('#'); c=[int(s[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
P=dict(marble=hx('f0e6d4'),marble2=hx('dccdb4'),marble3=hx('c9b698'),white=hx('f7f1e4'),cream=hx('f3e6cc'),ochre=hx('e8c58d'),pink=hx('e6b79c'),pale=hx('d5e0dd'),
 terra=hx('c76a42'),terra2=hx('b2573a'),terra3=hx('d98a58'),wood=hx('8a6242'),wood2=hx('5d412c'),wood3=hx('b08a5e'),teal=hx('2c7f86'),blue=hx('335a96'),olive=hx('72803f'),
 oxblood=hx('8f3d34'),bronze=hx('b07c42'),bronze2=hx('7d5630'),gold=hx('eab54c'),red=hx('b8443a'),saffron=hx('e0a03a'),linen=hx('eadcc0'),violet=hx('6a4a8a'),
 dark=hx('2b2430'),rock=hx('b9a68c'),rockn=hx('8b8f9c'),snow=hx('eef3fa'),ice=hx('9fd4ea'),leaf=hx('7f9450'),iron=hx('4a4a52'),water=hx('2c8f98'),rope=hx('c2a470'),glow=hx('ffc36b'))
def J(c,rng,j=.06):
    k=1+rng.uniform(-j,j); return tuple(max(0,v*k*(1+rng.uniform(-j,j)*.3)) for v in c)
def RZ(a): return Matrix.Rotation(a,4,'Z')
def T(x=0,y=0,z=0): return Matrix.Translation((x,y,z))
def rot(x=0,y=0,z=0): return Euler((x,y,z)).to_matrix().to_4x4()
class B:
    """Collects geometry with explicit split normals. Slots: Solid, Cloth, Glow, Leaf_*, Ice."""
    def __init__(s,seed=1): s.V=[];s.N=[];s.C=[];s.U=[];s.F=[];s.M=[];s.n=0;s.slots=[];s.r=random.Random(seed);s.stack=[Matrix()];s.col=[];s.noao=[]
    @property
    def m(s): return s.stack[-1]
    def push(s,m): s.stack.append(s.m@m)
    def pop(s): s.stack.pop()
    def raw(s,V,N,F,col,kind=MARBLE,par=0.0,slot='Solid',uv=None):
        """V,N lists (one normal per vertex); col colour or per-vertex list"""
        if slot not in s.slots: s.slots.append(slot)
        si=s.slots.index(slot); m=np.array(s.m); V=np.asarray(V,float); N=np.asarray(N,float)
        V=V@m[:3,:3].T+m[:3,3]; q=np.linalg.inv(m[:3,:3]).T; N=N@q.T; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
        flip=np.linalg.det(m[:3,:3])<0
        s.V.append(V); s.N.append(N); k=len(V)
        c=np.asarray(col,float); c=np.tile(c,(k,1)) if c.ndim==1 else c; s.C.append(c[:,:3])
        if uv is None: uv=np.tile([(kind+.5)/16.0,par],(k,1)) if np.isscalar(par) else np.stack([np.full(k,(kind+.5)/16.0),par],1)
        s.U.append(np.asarray(uv,float))
        for f in F: s.F.append(tuple(i+s.n for i in (f[::-1] if flip else f))); s.M.append(si)
        s.n+=k
    def add(s,V,F,col,kind=MARBLE,ang=40,par=0.0,slot='Solid',cols=None):
        """polygons with automatic smoothing below `ang` degrees; cols = per-vertex colours"""
        V=np.asarray(V,float); fn=[]
        for f in F:
            p=V[list(f)]; q=np.roll(p,-1,0); n=np.cross(p,q).sum(0); fn.append(n)
        fn=np.array(fn); un=fn/(np.linalg.norm(fn,axis=1)[:,None]+1e-12); inc=[[] for _ in V]; ca=math.cos(math.radians(ang))
        for i,f in enumerate(F):
            for v in f: inc[v].append(i)
        OV=[];ON=[];OF=[];OC=[];OP=[];mp={}
        for i,f in enumerate(F):
            nf=[]
            for v in f:
                n=np.zeros(3)
                for j in inc[v]:
                    if un[j]@un[i]>=ca: n+=fn[j]
                key=(v,round(n[0],5),round(n[1],5),round(n[2],5))
                if key not in mp:
                    mp[key]=len(OV); OV.append(V[v]); ON.append(n)
                    if cols is not None: OC.append(cols[v])
                    if not np.isscalar(par): OP.append(par[v])
                nf.append(mp[key])
            OF.append(tuple(nf))
        s.raw(OV,ON,OF,np.array(OC) if cols is not None else col,kind,np.array(OP) if len(OP) else par,slot)
    def box(s,c,size,col=P['marble'],kind=MARBLE,ch=.03,r=None,par=0.0,slot='Solid',taper=1.0):
        """chamfered box, flat faces with rounded-looking edges. taper scales the top"""
        hx_,hy,hz=[v/2 for v in size]; ch=min(ch,hx_*.45,hy*.45,hz*.45); h=(hx_,hy,hz); V=[];N=[];idx={}
        for ax in range(3):
            for sg in (-1,1):
                for a in (-1,1):
                    for b in (-1,1):
                        o=[(ax+1)%3,(ax+2)%3]; p=[0,0,0]; n=[0,0,0]; p[ax]=sg*h[ax]; n[ax]=sg; p[o[0]]=a*(h[o[0]]-ch); p[o[1]]=b*(h[o[1]]-ch)
                        sgn=[0,0,0]; sgn[ax]=sg; sgn[o[0]]=a; sgn[o[1]]=b; idx[(ax,tuple(sgn))]=len(V); V.append(p); N.append(n)
        F=[]
        def add(ids):
            p=[Vector(V[i]) for i in ids]; n=(p[1]-p[0]).cross(p[2]-p[0]); c0=sum(p,Vector())/len(p)
            F.append(tuple(ids) if n.dot(c0)>0 else tuple(ids[::-1]))
        for ax in range(3):
            o=[(ax+1)%3,(ax+2)%3]
            for sg in (-1,1):
                def g(a,b): q=[0,0,0]; q[ax]=sg;q[o[0]]=a;q[o[1]]=b; return idx[(ax,tuple(q))]
                add([g(-1,-1),g(1,-1),g(1,1),g(-1,1)])
            for a in (-1,1):
                for b in (-1,1):
                    def e(k,t): q=[0,0,0]; q[ax]=t;q[o[0]]=a;q[o[1]]=b; return idx[(o[k],tuple(q))]
                    add([e(0,-1),e(0,1),e(1,1),e(1,-1)])
        for a in (-1,1):
            for b in (-1,1):
                for c1 in (-1,1): add([idx[(k,(a,b,c1))] for k in range(3)])
        if taper!=1.0:
            for v in V:
                if v[2]>0: v[0]*=taper; v[1]*=taper
        M=T(*c)@(r if r is not None else Matrix()); s.push(M); s.raw(V,N,F,col,kind,par,slot); s.pop()
    def lathe(s,prof,seg=16,col=P['marble'],kind=MARBLE,c=(0,0,0),ang=38,r=None,a0=0,a1=2*math.pi,par=0.0,cols=None,slot='Solid',fn=None):
        """prof [(radius,z)] bottom to top; fn(angle,i)->radius multiplier"""
        full=abs(a1-a0-2*math.pi)<1e-6; n=seg if full else seg+1; V=[];F=[];CC=[]
        for i,(rr,z) in enumerate(prof):
            for k in range(n):
                a=a0+(a1-a0)*k/seg; q=rr*(fn(a,i) if fn else 1); V.append((math.cos(a)*q,math.sin(a)*q,z)); 
                if cols: CC.append(cols[i])
        for i in range(len(prof)-1):
            for k in range(seg):
                k2=(k+1)%n; f=[i*n+k,i*n+k2,(i+1)*n+k2,(i+1)*n+k]
                if prof[i][0]<1e-5: f=[f[0],f[2],f[3]]
                elif prof[i+1][0]<1e-5: f=[f[0],f[1],f[2]]
                F.append(tuple(f))
        s.push(T(*c)@(r if r is not None else Matrix())); s.add(V,F,col,kind,ang,par,slot,CC if cols else None); s.pop()
    def prism(s,poly,depth,col=P['marble'],kind=MARBLE,ch=.03,M=None,ang=30,par=0.0,slot='Solid'):
        """poly 2D (x,z) CCW seen from the front (-Y); extruded in y from -depth/2 to depth/2 with chamfered rims"""
        n=len(poly); p=np.array(poly,float); e=np.roll(p,-1,0)-p; l=np.linalg.norm(e,axis=1)[:,None]; nn=np.stack([e[:,1],-e[:,0]],1)/l
        pn=np.roll(nn,1,0); m=nn+pn; m/=np.maximum((m*nn).sum(1),.25)[:,None]; inn=p-m*ch; h=depth/2; V=[]
        for q,y in ((inn,-h),(p,-h+ch),(p,h-ch),(inn,h)): V+= [(a,y,b) for a,b in q]
        F=[tuple(range(n)),tuple(range(4*n-1,3*n-1,-1))]
        for k in range(3):
            for i in range(n): j=(i+1)%n; F.append((k*n+j,k*n+i,(k+1)*n+i,(k+1)*n+j))
        s.push(M if M is not None else Matrix()); s.add(V,F,col,kind,ang,par,slot); s.pop()
    def tube(s,pts,rad,seg=8,col=P['wood'],kind=WOOD,caps=True,par=0.0,slot='Solid',fn=None,cols=None,ang=60):
        pts=[Vector(p) for p in pts]; n=len(pts); V=[];F=[];CC=[]; up=Vector((0,0,1)); pr=None
        for i,p in enumerate(pts):
            t=(pts[min(i+1,n-1)]-pts[max(i-1,0)]).normalized()
            if pr is None: pr=t.cross(up if abs(t.z)<.9 else Vector((1,0,0))).normalized()
            pr=(pr-t*pr.dot(t)).normalized(); bi=t.cross(pr); r0=rad[i] if hasattr(rad,'__len__') else rad
            for k in range(seg):
                a=2*math.pi*k/seg; q=r0*(fn(a,i) if fn else 1); V.append(p+(pr*math.cos(a)+bi*math.sin(a))*q)
                if cols: CC.append(cols[i])
        for i in range(n-1):
            for k in range(seg): k2=(k+1)%seg; F.append((i*seg+k,i*seg+k2,(i+1)*seg+k2,(i+1)*seg+k))
        if caps: F+= [tuple(range(seg-1,-1,-1)),tuple(range((n-1)*seg,n*seg))]
        s.add(V,F,col,kind,ang,par,slot,CC if cols else None)
    def sheet(s,fn,nu,nv,col,kind=CLOTH,slot='Cloth',sway=None,cols=None,two=False):
        """parametric surface fn(u,v)->(x,y,z)"""
        V=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; F=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
        par=0.0 if sway is None else np.array([sway(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)])
        cc=None if cols is None else [cols(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
        if cols is not None and nv<15:   # crisp stripes: one colour per quad, shared smooth normals
            A=np.array([tuple(v) for v in V]).reshape(nv+1,nu+1,3); du=np.gradient(A,axis=1); dv=np.gradient(A,axis=0); Nn=np.cross(du,dv).reshape(-1,3); A=A.reshape(-1,3); OV=[];ON=[];OC=[];OP=[];OF=[]
            for f in F:
                j,i=divmod(f[0],nu+1); c=cols((i+.5)/nu,(j+.5)/nv); k=len(OV); OF.append((k,k+1,k+2,k+3))
                for v in f: OV.append(A[v]); ON.append(Nn[v]); OC.append(c); OP.append(par[v] if not np.isscalar(par) else par)
            s.raw(OV,ON,OF,np.array(OC),kind,np.array(OP),slot); return
        s.add(V,F,col,kind,70,par,slot,cc)
    def card(s,c,right,up,uv=(0,0,1,1),slot='Leaf_olive',col=(1,1,1),nrm=None,sway=1.0,bend=None):
        """leaf quad; colour alpha comes from AO, sway in second uv set is not needed: stored in colour later"""
        c=Vector(c);right=Vector(right);up=Vector(up); V=[c-right-up,c+right-up,c+right+up,c-right+up]; n=right.cross(up)
        N=[(Vector(nrm(v)) if nrm else n) for v in V]; u0,v0,u1,v1=uv
        s.raw([tuple(v) for v in V],[tuple(x) for x in N],[(0,1,2,3)],col,slot=slot,uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    def text(s,txt,size,M,col,kind=PLAIN,depth=.02,align='CENTER',par=0.0,slot='Solid'):
        cu=bpy.data.curves.new('t','FONT'); cu.body=txt; cu.size=size; cu.extrude=depth; cu.align_x=align; cu.align_y='CENTER'; cu.resolution_u=2; cu.space_line=.92
        o=bpy.data.objects.new('t',cu); me=o.to_mesh(); V=[tuple(v.co) for v in me.vertices]; F=[tuple(p.vertices) for p in me.polygons]
        s.push(M@rot(math.pi/2)); s.add(V,F,col,kind,20,par,slot); s.pop(); o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    def bm(s,bm,col,kind=MARBLE,ang=45,cols=None,par=0.0,slot='Solid'):
        bm.verts.index_update(); s.add([tuple(v.co) for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces],col,kind,ang,par,slot,None if cols is None else [cols(v) for v in bm.verts])
    # colliders in GODOT local space (x right, y up, z = -blender y)
    def cbox(s,c,size,yaw=0.0,pitch=0.0): p=s.m@Vector(c); a=s.m.to_euler().z; s.col.append(['b',round(p.x,3),round(p.z,3),round(-p.y,3),round(size[0],3),round(size[2],3),round(size[1],3),round(yaw+a,4),round(pitch,4)])
    def ccyl(s,c,r,h): p=s.m@Vector(c); s.col.append(['c',round(p.x,3),round(p.z,3),round(-p.y,3),round(r,3),round(h,3)])
    def mesh(s,name,ao=True,ground=True,reach=2.2,rays=18,smooth_ao=.85):
        V=np.concatenate(s.V);N=np.concatenate(s.N);C=np.concatenate(s.C);U=np.concatenate(s.U); A=np.ones(len(V))
        if ao:
            tr=BVHTree.FromPolygons([Vector(v) for v in V],s.F); g=random.Random(3); dirs=[]
            for i in range(rays): z=(i+.5)/rays; a=i*2.39996; q=math.sqrt(1-z*z); dirs.append((q*math.cos(a),q*math.sin(a),z))
            zmin=V[:,2].min()-.01; cache={}
            for i in range(len(V)):
                key=(round(V[i][0],2),round(V[i][1],2),round(V[i][2],2),round(N[i][0],1),round(N[i][1],1),round(N[i][2],1))
                if key in cache: A[i]=cache[key]; continue
                n=Vector(N[i]); t=n.orthogonal().normalized(); b=n.cross(t); o=Vector(V[i])+n*.02; hit=0;tot=0
                for d in dirs:
                    w=t*d[0]+b*d[1]+n*d[2]; h=tr.ray_cast(o,w,reach); tot+=d[2]
                    if h[0] is not None: hit+=d[2]*(1-h[3]/reach*.7)
                    elif ground and w.z<-.05:
                        dd=(o.z-zmin)/-w.z
                        if dd<reach: hit+=d[2]*(1-dd/reach*.7)*.8
                A[i]=1-hit/tot*smooth_ao; cache[key]=A[i]
        me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],s.F); 
        ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.concatenate([C,A[:,None]],1).astype(np.float32).ravel())
        uv=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',U[li].astype(np.float32).ravel())
        for q in s.slots: me.materials.append(mat(q))
        me.polygons.foreach_set('material_index',s.M); me.polygons.foreach_set('use_smooth',[True]*len(s.F)); me.use_auto_smooth=True; me.auto_smooth_angle=math.pi
        me.normals_split_custom_set_from_vertices(N.tolist()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def mat(n):
    m=bpy.data.materials.get(n)
    if m: return m
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=.8
    a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; nt.links.new(a.outputs['Color'],bs.inputs['Base Color'])
    if n=='Glow': nt.links.new(a.outputs['Color'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=2
    if n.startswith('Leaf_'):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f"{OUT}/{n.lower()}.png",check_existing=True); nt.links.new(t.outputs['Color'],bs.inputs['Base Color']); nt.links.new(t.outputs['Alpha'],bs.inputs['Alpha'])
        m['tex']=1
    return m
KITS={}; COL={}
def kit(fn): KITS[fn.__name__]=fn; return fn
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def export(name,objs):
    # leaf images are bound in Godot, never embedded
    for m in bpy.data.materials:
        if m.get('tex'):
            nt=m.node_tree
            for l in [l for l in nt.links if l.from_node.type=='TEX_IMAGE']: nt.links.remove(l)
            v=[x for x in nt.nodes if x.type=='VERTEX_COLOR'][0]; nt.links.new(v.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    for o in bpy.data.objects: o.select_set(o in objs)
    bpy.ops.export_scene.gltf(filepath=f'{DST}/{name}.glb',export_format='GLB',use_selection=True,export_apply=False,export_animations=False,export_yup=True,export_normals=True,export_texcoords=True,export_colors=True,export_materials='EXPORT',export_skins=False,export_morph=False)
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def main(only=None,sheet=None):
    import sys,time
    cf=f'{OUT}/colliders.json'; allc=json.load(open(cf)) if os.path.exists(cf) else {}
    for n,fn in KITS.items():
        if only and n not in only: continue
        reset(); t=time.time(); r=fn(); objs=r if isinstance(r,list) else [r]
        for b in objs: assert isinstance(b,(B,tuple))
        os_=[]; cols=[]
        for i,b in enumerate(objs):
            nm,b,kw=(n,b,{}) if isinstance(b,B) else (b[0],b[1],b[2] if len(b)>2 else {})
            os_.append(b.mesh(nm,**kw)); cols+=b.col
        export(n,os_); bb=[max(abs(v.co[k]) for o in os_ for v in o.data.vertices) for k in range(3)]
        allc[n]=dict(col=cols,ext=[round(bb[0],2),round(bb[2],2),round(bb[1],2)],tris=sum(tris(o) for o in os_)); print(f'KIT {n} tris={allc[n]["tris"]} surf={sum(len(o.data.materials) for o in os_)} ext={allc[n]["ext"]} {time.time()-t:.1f}s',flush=True)
    json.dump(allc,open(cf,'w'),separators=(',',':'))
