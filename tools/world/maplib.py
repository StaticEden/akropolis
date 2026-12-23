"""Shared helpers for the sky maps: placement, collision-free scatter, islands, bridges, markers, scene file."""
import numpy as np, json, os, math, random
from PIL import Image
from scipy.ndimage import gaussian_filter
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../..'); pi=math.pi; VOID=-400.0
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def yawto(x,z,tx,tz): return math.atan2(tx-x,tz-z)
class Map:
    def __init__(s,mid,x0,z0,nx,nz,seed=3):
        s.id=mid; s.X0,s.Z0,s.NX,s.NZ=x0,z0,nx,nz; s.X,s.Z=np.meshgrid(np.arange(nx)+float(x0),np.arange(nz)+float(z0)); s.H=np.full((nz,nx),VOID,np.float64); s.sp=np.zeros((nz,nx,4)); s.R=random.Random(seed); s.rng=np.random.default_rng(seed)
        s.COL=json.load(open(HERE+'/out/colliders.json')); s.RN={}; s.Q=random.Random(seed+90); s.nsoc=0; s.MK=[]; [s.COL.setdefault(k,{}).update(dict(v,col=s.COL.get(k,{}).get('col',v.get('col',[])))) for f_ in ('nature','scan') for k,v in json.load(open(HERE+f'/out3/{f_}.json')).items()]; s.I={}; s.OB=[]; s.LIGHT=[]; s.DECK=[]; s.walls=[]; s.L=[]; s.bridges=[]; s.falls=[]; s.ponds=[]; s.streams=[]; s.roads={}; s.extra={}; s.out=HERE+'/out/'+mid; os.makedirs(s.out,exist_ok=True); os.makedirs(ROOT+'/assets/models/world/'+mid,exist_ok=True); s.missing=set()
    def field(s,sig,seed): n=gaussian_filter(np.random.default_rng(seed).normal(size=(s.NZ,s.NX)),sig,mode='reflect'); return n/n.std()
    def ij(s,x,z): return min(max(int(round(z-s.Z0)),0),s.NZ-1),min(max(int(round(x-s.X0)),0),s.NX-1)
    def at(s,A,x,z): return A[s.ij(x,z)]
    def gh(s,x,z):
        fx=min(max(x-s.X0,0),s.NX-1.001); fz=min(max(z-s.Z0,0),s.NZ-1.001); i,j=int(fx),int(fz); u,v=fx-i,fz-j; H=s.H; a,b,c,d=H[j,i],H[j,i+1],H[j+1,i],H[j+1,i+1]; return float(a+(b-a)*u+(c-a)*v if u+v<=1 else d+(c-d)*(1-u)+(b-d)*(1-v))
    def dh(s,x,z):
        y=s.gh(x,z)
        for D in s.DECK:
            dx,dz=x-D[0],z-D[1]; c_,s_=math.cos(D[4]),math.sin(D[4]); u=dx*c_-dz*s_; v=dx*s_+dz*c_
            if abs(u)<=D[2] and abs(v)<=D[3]: y=max(y,D[5]+(D[6]-D[5])*(v+D[3])/(2*D[3])+(D[7]*(1-(v/D[3])**2) if len(D)>7 else 0))
        return y
    def put(s,k,x,z,yaw=0.0,sc=1.0,dy=0.0,y=None,ob=None,sx=None,pitch=None):
        if k not in s.COL: s.missing.add(k)
        else:
            e=[round(float(x),3),round(float(s.dh(x,z)+dy if y is None else y),3),round(float(z),3),round(yaw,4),round(sc,3)]
            if sx is not None or pitch is not None: e.append(round(sx or 1.0,4))
            if pitch is not None: e.append(round(pitch,4))
            s.I.setdefault(k,[]).append(e)
        if ob: s.OB.append((x,z,ob[0]/2,ob[1]/2,yaw))
    def lamp(s,x,z,h,e=1.0,r=9,c='w',y=None): s.LIGHT.append([round(x,2),round((s.dh(x,z) if y is None else y)+h,2),round(z,2),e,r,c])
    @staticmethod
    def corners(o,g=0): x,z,a,b,y=o; c,s_=math.cos(y),math.sin(y); return [(x+u*(a+g)*c+v*(b+g)*s_,z-u*(a+g)*s_+v*(b+g)*c) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    def hit(s,o1,o2,g=0):
        A,Bb=s.corners(o1,g),s.corners(o2)
        for y in (o1[4],o2[4]):
            for ax in ((math.cos(y),-math.sin(y)),(math.sin(y),math.cos(y))):
                p=[a[0]*ax[0]+a[1]*ax[1] for a in A]; q=[b[0]*ax[0]+b[1]*ax[1] for b in Bb]
                if max(p)<min(q) or max(q)<min(p): return False
        return True
    def free(s,o,g=0): return not any(abs(o[0]-p[0])+abs(o[1]-p[1])<60 and s.hit(o,p,g) for p in s.OB)
    def road(s,name,pts,w,kind=1):
        p=np.array(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.arange(0,d[-1],1.0); q=np.stack([np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])],1)
        if len(p)>2: q=np.stack([gaussian_filter(q[:,0],3,mode='nearest'),gaussian_filter(q[:,1],3,mode='nearest')],1); q[0]=p[0]; q[-1]=p[-1]
        q=np.vstack([q,p[-1:]]); s.roads[name]=dict(p=q,w=w)
        D=np.full((s.NZ,s.NX),1e9)
        for x,z in q: D=np.minimum(D,np.hypot(s.X-x,s.Z-z))
        s.sp[...,kind]=np.maximum(s.sp[...,kind],ss(w/2+.9,w/2-.6,D+s.j1*.35)); return q
    def rd(s,x,z): return min([np.hypot(r['p'][:,0]-x,r['p'][:,1]-z).min()-r['w']/2 for r in s.roads.values()] or [99])
    def scatter(s,n,kinds,ok,rad,sc=(.85,1.15),dy=-.08,box=None,near=0,ob=True,road=1.0):
        c=0; box=box or (s.X0+4,s.Z0+4,s.X0+s.NX-4,s.Z0+s.NZ-4)
        for t in range(n*30):
            x,z=s.R.uniform(box[0],box[2]),s.R.uniform(box[1],box[3])
            if s.at(s.edge,x,z)<rad*.6+1.0 or not ok(x,z) or s.rd(x,z)<rad*.5+road or not s.free((x,z,rad,rad,0),near): continue
            s.put(s.R.choice(kinds),x,z,s.R.uniform(0,6.3),s.R.uniform(*sc),dy=dy,ob=(rad*2,rad*2) if ob else None); c+=1
            if c>=n: break
        return c
    def snap(s,x,z,q=.7):
        for r_ in np.arange(0,12,.5):
            for a in np.arange(0,2*pi,.5):
                u,v=x+math.cos(a)*r_,z+math.sin(a)*r_
                if s.at(s.edge,u,v)>q+.8 and s.free((u,v,q,q,0),.25): return u,v
        raise SystemExit(f'no room at {x},{z}')
    # ------------------------------------------------ islands
    def island(s,name,x,z,y,r,seed,amp=.8,depth=1.0,flat=None):
        g=np.random.default_rng(seed); ph=g.uniform(0,6.28,6); am=[.09,.065,.045,.03]
        def rim(th): return r*(1+sum(a*np.sin((k+2)*th+ph[k]) for k,a in enumerate(am)))
        th=np.arctan2(s.Z-z,s.X-x); d=np.hypot(s.X-x,s.Z-z); q=rim(th)-d; n=(s.n1*.75+s.n2*.25)*amp*ss(1.5,11,q)*(1 if flat is None else ss(flat,flat+10,d)); h=y+n-.5*ss(2.6,0,q)
        s.isl[name]=dict(x=x,z=z,y=y,r=r,rim=rim,depth=depth,seed=seed); m=q>-1.6; s.edge=np.where(q>0,np.maximum(s.edge,q),s.edge); s.H=np.where(m,h,s.H)
    def start(s): s.isl={}; s.edge=np.full((s.NZ,s.NX),-1.0); s.n1,s.n2,s.j1=s.field(16,1),s.field(5,2),s.field(2.2,3)
    def level(s,x,z,r,y,soft=6):
        k=ss(r+soft,r,np.hypot(s.X-x,s.Z-z))*(s.H>VOID+1); s.H=s.H*(1-k)+y*k
    def rimpt(s,a,b,inset=2.6):
        """point on island a's rim looking at island b"""
        A,Bb=s.isl[a],s.isl[b]; th=math.atan2(Bb['z']-A['z'],Bb['x']-A['x']); q=float(A['rim'](th))-inset; return A['x']+math.cos(th)*q,A['z']+math.sin(th)*q
    def bridge(s,a,b,w=6.0,arch=2.2,pa=None,pb=None,kit='bridge_seg',soft=7):
        x0,z0=pa or s.rimpt(a,b); x1,z1=pb or s.rimpt(b,a); y0,y1=s.isl[a]['y'],s.isl[b]['y']; s.level(x0,z0,5,y0,soft); s.level(x1,z1,5,y1,soft); L=math.hypot(x1-x0,z1-z0); yaw=math.atan2(x1-x0,z1-z0); ux,uz=(x1-x0)/L,(z1-z0)/L; m=3.6; l=L-2*m; arch=round(max(.2,min(arch,(.60*l-abs(y1-y0))/4)),3); print('bridge',a,b,'length %.0f rise %.0f steepest %.0f deg'%(L,y1-y0,math.degrees(math.atan((abs(y1-y0)+4*arch)/l))))
        # flat landings on both rims, the climb only between them
        s.bridges.append([round(v,3) for v in (x0+ux*m,z0+uz*m,y0,x1-ux*m,z1-uz*m,y1,w,arch,m)]); s.DECK.append([round((x0+x1)/2,3),round((z0+z1)/2,3),w/2,round(l/2,3),round(yaw,5),y0,y1,arch]); s.DECK.append([round(x0+ux*m/2,3),round(z0+uz*m/2,3),w/2,m/2+.3,round(yaw,5),y0,y0]); s.DECK.append([round(x1-ux*m/2,3),round(z1-uz*m/2,3),w/2,m/2+.3,round(yaw,5),y1,y1])
        def f(d):
            t=min(1,max(0,(d-m)/l)); return y0+(y1-y0)*t+arch*(1-(2*t-1)**2)
        d=2.4
        while d<L-2.0: e=min(2.0,L-2.0-d+.5); h0,h1=f(d),f(d+2.0); s.put(kit,x0+ux*(d+1),z0+uz*(d+1),yaw,1.0,y=(h0+h1)/2,sx=1.0,pitch=-math.atan2(h1-h0,2.0)); d+=2.0
        s.OB.append(((x0+x1)/2,(z0+z1)/2,w/2+.5,L/2+4,yaw)); s.roads[f'{a}_{b}']=dict(p=np.array([[x0,z0],[x1,z1]]),w=w); return (x0,z0),(x1,z1)
    def pond(s,x,z,r,isle,ang,width=3.4,drop=60,out=5.0):
        """a pond, a brook to the rim and a fall into nothing"""
        y=s.gh(x,z); s.level(x,z,r+2,y,5); d=np.hypot(s.X-x,s.Z-z); I_=s.isl[isle]; ex,ez=I_['x']+math.cos(ang)*float(I_['rim'](ang)),I_['z']+math.sin(ang)*float(I_['rim'](ang)); ex2,ez2=ex-math.cos(ang)*.3,ez-math.sin(ang)*.3
        t=np.clip(((s.X-x)*(ex-x)+(s.Z-z)*(ez-z))/((ex-x)**2+(ez-z)**2),0,1); dl=np.hypot(s.X-(x+(ex-x)*t),s.Z-(z+(ez-z)*t)); wl=y-.28; bed=np.where(d<r+1.5,wl-1.1*ss(r+.6,r-3,d)-.05,1e9); k=ss(width/2+2.2,width/2-.2,dl)*(d>r-2); s.H=np.where(s.H>VOID+1,np.minimum(s.H,np.where(bed<1e8,np.maximum(bed,wl-1.2),1e9)),s.H); s.H=np.where((s.H>VOID+1)&(k>0),s.H*(1-k)+np.minimum(s.H,wl-.42)*k,s.H)
        s.ponds.append([x,round(wl,3),z,r+1.2]); L=math.hypot(ex-x,ez-z); n=max(3,int(L/3)); s.streams.append([[round(x+(ex2-x)*i/n,2),round(wl-.02,3),round(z+(ez2-z)*i/n,2)] for i in range(n+1)]); s.falls.append([round(ex2,2),round(wl,2),round(ez2,2),round(math.atan2(math.cos(ang),math.sin(ang)),4),width,drop,out])
        s.sp[...,3]*=(1-ss(1.2,-.4,dl-width/2-.3))*(1-ss(1.2,-.4,d-r-.6)); s.sp[...,1]=np.maximum(s.sp[...,1],.75*ss(1.4,.2,np.abs(d-r-.7))); s.OB.append((x,z,r+1,r+1,0)); s.OB.append(((x+ex)/2,(z+ez)/2,width/2+.8,L/2,math.atan2(ex-x,ez-z)))
    def isle_meshes(s):
        """polar meshes: meadow top that follows the height map, a soft lip, a carved root of rock below"""
        out={}
        from scipy.ndimage import map_coordinates
        for nme,I_ in s.isl.items():
            r=I_['r']; K=int(2*pi*r/2.1); th=np.arange(K)*2*pi/K; R=I_['rim'](th); g=np.random.default_rng(I_['seed']+50); nr=max(6,int(r/2.1)); V=[];
            hv=lambda x,z:np.array([s.gh(a,b) for a,b in zip(x,z)])
            V.append(np.array([[I_['x'],s.gh(I_['x'],I_['z']),I_['z']]]))
            for i in range(1,nr+1): f=i/nr*.992; x=I_['x']+np.cos(th)*R*f; z=I_['z']+np.sin(th)*R*f; V.append(np.stack([x,hv(x,z),z],1))
            yr=V[-1][:,1]; D=r*.95*I_['depth']; lob=.5+.5*np.sin(th*3+g.uniform(0,6))*.6+.25*np.sin(th*7+g.uniform(0,6)); prof=[(1.012,.25),(1.004,.9),(.965,1.9)]; m=11
            for j in range(1,m+1): t=j/m; prof.append(((1-t)**.62*.95,1.9+D*t**1.12))
            tip=np.array([I_['x']+g.uniform(-.1,.1)*r,0,I_['z']+g.uniform(-.1,.1)*r])
            for j,(f,dy) in enumerate(prof[:-1]):
                t=max(0,(j-2)/m); n=1+(.10*np.sin(th*5+j*1.3+g.uniform(0,6))+.07*np.sin(th*11+j*2.1))*min(1,t*4)+(.05 if j%2 else -.05)*min(1,t*6); q=R*f*n; cx=I_['x']*(1-t)+tip[0]*t; cz=I_['z']*(1-t)+tip[2]*t; V.append(np.stack([cx+np.cos(th)*q,(yr*(1-min(1,t*3))+I_['y']*min(1,t*3))-dy*(1+(lob-.5)*.7*min(1,t*2)),cz+np.sin(th)*q],1))
            tip[1]=I_['y']-prof[-1][1]*1.05; V.append(tip[None]); V=np.concatenate(V); rings=nr+len(prof)-1; F=[]
            k=np.arange(K); k2=(k+1)%K; F.append(np.stack([np.zeros(K,int),1+k2,1+k],1))
            for i in range(rings-1): a=1+i*K; b=a+K; F.append(np.stack([a+k,a+k2,b+k2],1)); F.append(np.stack([a+k,b+k2,b+k],1))
            a=1+(rings-1)*K; F.append(np.stack([a+k,a+k2,np.full(K,len(V)-1)],1)); F=np.concatenate(F); N=np.zeros_like(V); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
            for c in range(3): np.add.at(N,F[:,c],fn)
            if N[0][1]<0: N=-N; F=F[:,::-1]
            N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; out[nme]=(V.astype(np.float32),N.astype(np.float32),F.astype(np.int32))
        np.savez(s.out+'/isles.npz',**{f'{k}_{q}':v[i] for k,v in out.items() for i,q in enumerate('VNF')}); print('isles',{k:len(v[2]) for k,v in out.items()})
    # ------------------------------------------------ markers and files
    def mark(s,n,g,x,z,yaw,meta,y=None):
        s.MK.append((x,z))
        c_,s_=math.cos(yaw),math.sin(yaw); y=(s.dh(x,z) if y is None else y)+.02; assert y>VOID/2,(n,'over the void'); s.L.append(f'[node name="{n}" type="Marker3D" parent="Markers" groups=["{g}"]]\ntransform = Transform3D({c_:.5f}, 0, {s_:.5f}, 0, 1, 0, {-s_:.5f}, 0, {c_:.5f}, {x:.3f}, {y:.3f}, {z:.3f})\n'+''.join(f'metadata/{k} = {json.dumps(v)}\n' for k,v in meta.items()))
    def soc(s,kind,x,z,yaw,y=None):
        s.nsoc+=1; m=dict(kind=kind); m.update(dict(seat=0.46) if kind in('bench','campfire') else {}); s.mark(f'Social_{s.nsoc:03d}_{kind}','social_spot',x,z,yaw,m,y)
    def ring_of(s,x,z,n,r=1.0,kind='circle'): [s.soc(kind,x+math.cos(a)*r,z+math.sin(a)*r,yawto(x+math.cos(a)*r,z+math.sin(a)*r,x,z)) for a in [2*pi*i/n+.4 for i in range(n)]]
    def seat(s,x,z,yaw,ob=(2.2,.8)): s.put('bench',x,z,yaw,ob=ob); [s.soc('bench',x+u*math.cos(yaw)+.03*math.sin(yaw),z-u*math.sin(yaw)+.03*math.cos(yaw),yaw) for u in (-.5,.5)]
    def rename(s):
        for a,f in s.RN.items():
            for e in s.I.pop(a,[]):
                k,q=f(e)
                if k and k[:4]=='rock' and any(math.hypot(e[0]-a,e[2]-b)<4.5 for a,b in s.MK): k='heather'
                if k: e[4]=round(e[4]*q,3); s.I.setdefault(k,[]).append(e)
        for k in s.I: s.COL.setdefault(k,{}).setdefault('col',[])
    def spread(s,pre,g,L,meta,q=.7):
        for i,p in enumerate(L):
            x,z=s.snap(p[0],p[1],q) if len(p)<4 or p[3] else p[:2]; s.OB.append((x,z,q,q,0)); s.mark(f'{pre}_{i}',g,x,z,p[2] if len(p)>2 else i*1.3,meta(i))
    def save(s,script,scene):
        s.rename()
        s.H.astype(np.float32).tofile(s.out+'/height.f32'); open(s.out+'/size.txt','w').write(f'{s.NX} {s.NZ}'); sp=np.clip(s.sp,0,1); sp[...,3]*=(1-sp[...,0])*(1-sp[...,1]); Image.fromarray((sp*255).astype(np.uint8),'RGBA').save(s.out+'/splat.png')
        d=dict(origin=[s.X0,s.Z0,s.NX,s.NZ],kits=s.I,colliders={k:v['col'] for k,v in s.COL.items() if k in s.I},lights=s.LIGHT,decks=s.DECK,walls=s.walls,bridges=s.bridges,falls=s.falls,ponds=s.ponds,streams=s.streams,isles=list(getattr(s,'isl',{})),roads={k:[[round(float(v),1) for v in p] for p in (r['p'][::6] if len(r['p'])>8 else r['p'])]+([[round(float(v),1) for v in r['p'][-1]]] if len(r['p'])>8 else []) for k,r in s.roads.items()},**s.extra)
        json.dump(d,open(f'{ROOT}/assets/models/world/{s.id}/layout.json','w'),separators=(',',':')); os.makedirs(ROOT+'/scenes/maps',exist_ok=True)
        open(f'{ROOT}/scenes/maps/{scene}','w').write('\n'.join(['[gd_scene load_steps=2 format=3]\n',f'[ext_resource type="Script" path="res://scripts/world/{script}" id="1"]\n',f'[node name="{s.id.title().replace("_","")}" type="Node3D"]\nscript = ExtResource("1")\n','[node name="Markers" type="Node3D" parent="."]\n']+s.L)); print(s.id,'instances',sum(len(v) for v in s.I.values()),'lights',len(s.LIGHT),'missing kits',sorted(s.missing))
