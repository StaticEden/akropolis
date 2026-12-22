"""Tiny GLB writer and card rasteriser shared by the nature tools. Everything in Blender axes (Z up), written Y up."""
import numpy as np, json, struct, ctypes, os
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); DST=os.path.abspath(HERE+'/../../assets/models/world')+'/'; OUT=HERE+'/out3/'; SRC='/home/claude/src/world/'
_L=ctypes.CDLL(SRC+'tools/raster.so') if os.path.exists(SRC+'tools/raster.so') else None
class Mesh:
    """parts[name] = list of (V,N,U,C,F)"""
    def __init__(s): s.p={}
    def add(s,mat,V,N,U,C,F):
        V=np.asarray(V,np.float32); C=np.asarray(C,np.float32); C=np.tile(C,(len(V),1)) if C.ndim==1 else C
        if C.shape[1]==3: C=np.hstack([C,np.ones((len(C),1),np.float32)])
        N=np.asarray(N,np.float32); N=np.tile(N,(len(V),1)) if N.ndim==1 else N; N=N/(np.linalg.norm(N,axis=1)[:,None]+1e-9); s.p.setdefault(mat,[]).append((V,N.astype(np.float32),np.asarray(U,np.float32),C,np.asarray(F,np.int64)))
    def solid(s,V,F,kind,col,ao=None,N=None):
        V=np.asarray(V,float); F=np.asarray(F)
        if N is None:
            N=np.zeros_like(V); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(N,F[:,c],fn) for c in range(3)]
        C=np.asarray(col,float); C=np.tile(C,(len(V),1)) if C.ndim==1 else C; C=np.hstack([C[:,:3],np.ones((len(V),1)) if ao is None else np.asarray(ao)[:,None]]); s.add('Solid',V,N,np.tile([(kind+.5)/32,0.0],(len(V),1)),C,F)
    def tris(s): return sum(len(q[4]) for v in s.p.values() for q in v)
    def write(s,name,node=None):
        write_glb(DST+name+'.glb',[(node or name,s)]); return s.tris()
def write_glb(path,objs):
    bufs=[];views=[];acc=[];mats=[];meshes=[];nodes=[]; off=0
    def push(a,target):
        nonlocal off
        b=a.tobytes(); b+=b'\0'*(-len(b)%4); views.append(dict(buffer=0,byteOffset=off,byteLength=len(b),target=target)); bufs.append(b); off+=len(b); return len(views)-1
    for nm,m in objs:
        pr=[]
        for mat,L in m.p.items():
            if mat not in mats: mats.append(mat)
            V=np.concatenate([q[0] for q in L]); N=np.concatenate([q[1] for q in L]); U=np.concatenate([q[2] for q in L]); C=np.concatenate([q[3] for q in L]); k=0; F=[]
            for q in L: F.append(q[4]+k); k+=len(q[0])
            F=np.concatenate(F).astype(np.uint32); V=np.stack([V[:,0],V[:,2],-V[:,1]],1).astype(np.float32); N=np.stack([N[:,0],N[:,2],-N[:,1]],1).astype(np.float32); C=(np.clip(C,0,1)*65535+.5).astype(np.uint16); at={}
            for key,a,t,ct,nrm in (('POSITION',V,'VEC3',5126,False),('NORMAL',N,'VEC3',5126,False),('TEXCOORD_0',U.astype(np.float32),'VEC2',5126,False),('COLOR_0',C,'VEC4',5123,True)):
                d=dict(bufferView=push(a,34962),componentType=ct,count=len(a),type=t); 
                if nrm: d['normalized']=True
                if key=='POSITION': d['min']=V.min(0).tolist(); d['max']=V.max(0).tolist()
                acc.append(d); at[key]=len(acc)-1
            acc.append(dict(bufferView=push(F.ravel(),34963),componentType=5125,count=F.size,type='SCALAR')); pr.append(dict(attributes=at,indices=len(acc)-1,material=mats.index(mat)))
        meshes.append(dict(name=nm,primitives=pr)); nodes.append(dict(name=nm,mesh=len(meshes)-1))
    j=json.dumps(dict(asset=dict(version='2.0',generator='akropolis glb3'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=[dict(name=m,pbrMetallicRoughness=dict(roughnessFactor=.9,metallicFactor=0)) for m in mats],accessors=acc,bufferViews=views,buffers=[dict(byteLength=off)]),separators=(',',':')).encode(); j+=b' '*(-len(j)%4); b=b''.join(bufs)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(b),0x004E4942)+b)
def load_tex(model,mat,N=1024):
    g=json.load(open(f'{SRC}ph/{model}/{model}.gltf')); m=[x for x in g['materials'] if x['name']==mat][0]; u=g['images'][g['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']; assert '..' not in u; t=np.asarray(Image.open(f'{SRC}ph/{model}/{u}').convert('RGBA'),np.uint8).copy(); a=f'{SRC}ph/{model}/textures/{mat}_alpha.png'
    if os.path.exists(a): t[...,3]=np.asarray(Image.open(a).convert('L').resize((t.shape[1],t.shape[0])),np.uint8)
    return t
class Card:
    """collects coloured, normal mapped pictures of real geometry"""
    def __init__(s,px,ss=3): s.n=px*ss; s.px=px; s.ss=ss; s.z=np.full((s.n,s.n),-1e9,np.float32); s.c=np.zeros((s.n,s.n,4),np.float32); s.nr=np.zeros((s.n,s.n,3),np.float32); s.nr[...,2]=1
    def draw(s,P,U,tex,x0,y0,size):
        """P (t,3,3) in card space, U (t,3,2) or colours when tex is None"""
        P=np.ascontiguousarray(P,np.float32); f=ctypes.POINTER(ctypes.c_float); 
        if tex is None: U=np.ascontiguousarray(np.repeat(np.asarray(U,np.float32).reshape(-1,1,3),2,1).reshape(-1,6),np.float32)
        else: U=np.ascontiguousarray(U,np.float32)
        p=lambda a:a.ctypes.data_as(f); _L.raster(p(P),p(U),len(P),tex.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)) if tex is not None else None,tex.shape[1] if tex is not None else 0,tex.shape[0] if tex is not None else 0,ctypes.c_float(x0),ctypes.c_float(y0),ctypes.c_float(s.n/size),s.n,s.n,p(s.z),p(s.c),p(s.nr))
    def done(s):
        k,n=s.ss,s.px; c=s.c.reshape(n,k,n,k,4).sum((1,3)); nr=s.nr*s.c[...,3:]; nr=nr.reshape(n,k,n,k,3).sum((1,3)); a=c[...,3]; q=np.maximum(a,1e-6)[...,None]; col=np.where(a[...,None]>0,c[...,:3]/q,0); nr=np.where(a[...,None]>0,nr/q,[0,0,1]); al=a/(k*k)
        m=al>.02
        from scipy.ndimage import distance_transform_edt
        if m.any(): idx=distance_transform_edt(~m,return_distances=False,return_indices=True); col=col[idx[0],idx[1]]; nr=nr[idx[0],idx[1]]
        # coverage boost so that thin blades survive the mip chain
        return np.dstack([col,np.clip(al*1.35,0,1)]),nr
def save_leaf(name,cards,cols=2):
    """cards [(rgba,nrm)] -> leaf_<name>.png and leaf_<name>_n.png atlas; returns uv rects (u0,v0,u1,v1) with v down"""
    n=cards[0][0].shape[0]; rows=-(-len(cards)//cols); A=np.zeros((rows*n,cols*n,4)); M=np.zeros((rows*n,cols*n,4)); M[...,:]=[.5,.5,1,1]; R=[]
    for i,(c,nr) in enumerate(cards): y,x=divmod(i,cols); A[y*n:(y+1)*n,x*n:(x+1)*n]=c; M[y*n:(y+1)*n,x*n:(x+1)*n,:3]=nr*.5+.5; e=.5/n; R.append(((x+e)/cols,(y+e)/rows,(x+1-e)/cols,(y+1-e)/rows))
    q=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8); Image.fromarray(q(A),'RGBA').save(f'{OUT}leaf_{name}.png'); Image.fromarray(q(M),'RGBA').save(f'{OUT}leaf_{name}_n.png'); return R
def quad(m,mat,c,right,up,uv,nrm,col):
    """nrm(points)->normals"""
    V=np.array([c-right-up,c+right-up,c+right+up,c-right+up]); u0,v0,u1,v1=uv; m.add(mat,V,nrm(V),[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],col,[(0,1,2),(0,2,3)])
def tube(pts,rad,seg=8,wob=None):
    pts=np.array(pts,float); V=[];F=[]; pr=None; n=len(pts)
    for i in range(n):
        t=pts[min(i+1,n-1)]-pts[max(i-1,0)]; t/=np.linalg.norm(t)+1e-9
        if pr is None: pr=np.cross(t,[0,0,1] if abs(t[2])<.9 else [1,0,0])
        pr=pr-t*(pr@t); pr/=np.linalg.norm(pr); bi=np.cross(t,pr)
        for k in range(seg): a=2*np.pi*k/seg; q=rad[i]*(wob(a,i) if wob else 1); V.append(pts[i]+(pr*np.cos(a)+bi*np.sin(a))*q)
    for i in range(n-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg; F+=[(a,b,b+seg),(a,b+seg,a+seg)]
    return np.array(V),np.array(F)
