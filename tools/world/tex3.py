"""Scanned layers -> packed arrays. python3 -I tex3.py [layers|floors]
aNN = sqrt(colour/mean/4) + height, nNN = normal xy, roughness, occlusion. Colour is stored relative to its mean, the shader multiplies it by the palette colour."""
import numpy as np, os, sys
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
SRC='/home/claude/src/world/ph/'; OUT=os.path.dirname(os.path.abspath(__file__))+'/out3/'
LAYERS=dict(lime='rock_boulder_dry',plaster='worn_mossy_plasterwall',terra='clay_plaster',wood='rough_wood',metal='metal_plate_02',rock='marble_cliff_05',pave='rock_tile_floor',path='rocky_trail',grass='leafy_grass',snow='snow_02',ice='rock_face_04',cloth='rough_linen',
 litter='forest_ground_04',sand='coast_sand_01',ashlar='sandstone_blocks_05',castle='medieval_blocks_05',thatch='reed_roof_03',moss='mossy_rock',slab='slab_tiles',tile='marble_01',bark='bark_brown_02',cobble='cobblestone_floor_08',palm='palm_bark',ripple='aerial_beach_01')
FLAT=dict(lime=.5,plaster=.25,terra=.6,wood=.5,rock=.5,path=.8,grass=.8,litter=.8,sand=.9,moss=.5,bark=.7,thatch=.7,castle=.5,ashlar=.5,palm=.8,metal=.4)   # how much of the large blotches is removed (tiling)
SAT=dict(plaster=.45,moss=.9,grass=.8,castle=.7,bark=.5,ashlar=.8,slab=.6)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
blur=lambda a,s:gaussian_filter(a,(s,s)+(0,)*(a.ndim-2),mode='wrap')
def rd(n,keys,N=1024):
    d=SRC+n+'/'
    for k in keys:
        for r in ('1k','2k'):
            for e in ('jpg','png'):
                p=f'{d}{k}_{r}.{e}'
                if os.path.exists(p): return np.asarray(Image.open(p).convert('RGB').resize((N,N),Image.LANCZOS),np.float32)/255
    print('missing',n,keys); return None
def save(i,col,h,nx,ny,ro,ao,pre=''):
    q=lambda x:(np.clip(x,0,1)*255+.5).astype(np.uint8); m=col.reshape(-1,3).mean(0); c=np.sqrt(np.clip(col/m/4,0,1))
    Image.fromarray(np.dstack([q(c),q(h)]),'RGBA').save(f'{OUT}{pre}a{i:02d}.png',compress_level=1); Image.fromarray(np.dstack([q(nx*.5+.5),q(ny*.5+.5),q(ro),q(ao)]),'RGBA').save(f'{OUT}{pre}n{i:02d}.png',compress_level=1)
def layer(i,k,n):
    c=lin(rd(n,('diffuse','col_01'))); nr=rd(n,('nor_gl',))*2-1; arm=rd(n,('arm',)); h=rd(n,('displacement',))
    h=h[...,0] if h is not None else c.mean(2); h=h-blur(h,120); lo,hi=np.percentile(h,(1,99)); h=(h-lo)/(hi-lo+1e-6)
    if k=='thatch': c=np.roll(c[250:],0,0); c=np.vstack([c,c[::-1]])[:1024]; q=np.vstack([nr[250:],nr[250:][::-1]*[1,-1,1]])[:1024]; nr=q; h=np.vstack([h[250:],h[250:][::-1]])[:1024]; arm=np.vstack([arm[250:],arm[250:][::-1]])[:1024]
    f=FLAT.get(k,.3); b=blur(c,150); c=c*(c.reshape(-1,3).mean(0)/np.maximum(b,1e-3))**f; g=c@np.array([.3,.6,.1]); s=SAT.get(k,1.0); g=g[...,None]*(c.reshape(-1,3).mean(0)/g.mean()); c=g+(c-g)*s
    if k=='slab': c=np.minimum(c,np.percentile(c,96,axis=(0,1)))
    save(i,c,h,nr[...,0],nr[...,1],arm[...,1],arm[...,0]); print(i,k,n,'rough %.2f'%arm[...,1].mean(),flush=True)
# ---------------------------------------------------------------- floors of our own: laid slabs
def noise(N,s,seed): a=gaussian_filter(np.random.default_rng(seed).normal(size=(N,N)).astype(np.float32),s,mode='wrap'); return a/a.std()
def slabs(N,metres,rows,lens,seed,wob=.012,joint=.016,round_=.05):
    """irregular coursed slabs. returns signed distance to the slab edge (m), slab id, local uv"""
    r=np.random.default_rng(seed); px=metres/N; y,x=np.mgrid[0:N,0:N].astype(np.float32)*px; w1=noise(N,.12/px,seed+1)*wob+noise(N,.03/px,seed+2)*wob*.28; w2=noise(N,.12/px,seed+3)*wob+noise(N,.03/px,seed+4)*wob*.28; X=(x+w1)%metres; Y=(y+w2)%metres
    hs=r.uniform(*rows,size=int(metres/np.mean(rows))); hs*=metres/hs.sum(); ys=np.r_[0,np.cumsum(hs)]; ys[-1]=metres+1e-3; j=np.clip(np.searchsorted(ys,Y,side='right')-1,0,len(hs)-1); D=np.zeros((N,N),np.float32); I=np.zeros((N,N),np.int32); U=np.zeros((N,N,2),np.float32); k=0
    for q in range(len(hs)):
        n=max(2,int(round(metres/np.mean(lens)))); ls=r.uniform(*lens,size=n); ls*=metres/ls.sum(); off=r.uniform(0,metres); xs=np.r_[0,np.cumsum(ls)]; xs[-1]=metres+1e-3; m=j==q; xx=(X[m]+off)%metres; e=np.clip(np.searchsorted(xs,xx,side='right')-1,0,n-1); ax=np.minimum(xx-xs[e],xs[e+1]-xx); ay=np.minimum(Y[m]-ys[q],ys[q+1]-Y[m])
        dx=np.maximum(round_-ax,0); dy=np.maximum(round_-ay,0); D[m]=np.where((ax<round_)&(ay<round_),round_-np.hypot(dx,dy),np.minimum(ax,ay))-joint; I[m]=k+e; U[m]=np.stack([xx-(xs[e]+xs[e+1])/2,Y[m]-(ys[q]+ys[q+1])/2],1); k+=n
    return D,I,U,k
def nrm(h,px,k=1.0): gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px)*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px)*k; l=np.sqrt(1+gx*gx+gy*gy); return -gx/l,gy/l
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def shifted(img,I,n,seed): r=np.random.default_rng(seed); N=I.shape[0]; ox=r.integers(0,N,n)[I]; oy=r.integers(0,N,n)[I]; y,x=np.mgrid[0:N,0:N]; return img[(y+oy)%N,(x+ox)%N]
def plaza():
    """pale worn limestone, big uneven slabs, dirt and a little grass in the joints"""
    N,M=2048,7.0; px=M/N; D,I,U,n=slabs(N,M,(.55,1.05),(.75,1.75),21,.010,.013,.045); r=np.random.default_rng(5); base=lin(rd('rock_boulder_dry',('diffuse',),N)); g=blur(base,200); base=base*(base.reshape(-1,3).mean(0)/g)**.75; det=rd('rock_boulder_dry',('displacement',),N)[...,0]; det=det-blur(det,60); det/=det.std(); nr=rd('rock_boulder_dry',('nor_gl',),N)*2-1
    c=shifted(base,I,n,7); d=shifted(det,I,n,7); k=r.normal(1,.105,n)[I]; warm=r.normal(0,.030,n)[I]; c=c*k[...,None]*np.stack([1+warm,1+.2*warm,1-1.3*warm],2)
    lum=c.mean(2); c=lum.mean()+(c-lum.mean())*.66                                     # calmer than the raw boulder
    chip=noise(N,.05/px,31); e=D-.010*np.maximum(chip-.9,0); tx=r.normal(0,.011,n)[I]; ty=r.normal(0,.011,n)[I]; lift=r.normal(0,.0022,n)[I]; top=ss(-.004,.016,e)*.016+(1-np.exp(-np.maximum(e,0)/.09))*.004; hf=top+(tx*U[...,0]+ty*U[...,1]+lift)*ss(0,.03,e)+d*.0011*ss(0,.02,e); grit=noise(N,1.2,41); hf+=grit*.0004*(1+3*(e<0))
    joint=ss(.006,-.006,e); foot=ss(.10,.0,e)*(.55+.45*ss(-.5,1,noise(N,.10/px,61))); st=ss(.8,2.2,noise(N,.35/px,71)); mg=ss(.5,1.5,noise(N,.5/px,81))
    c=c*(1-.20*foot)[...,None]*(1-.14*st)[...,None]; dirt=np.array([.20,.165,.12])*(.75+.25*np.clip(grit,-1,1))[...,None]; grass=np.array([.115,.15,.045]); dirt=dirt*(1-.65*mg[...,None])+grass*.65*mg[...,None]; c=c*(1-joint[...,None])+dirt*joint[...,None]
    crack=np.abs(noise(N,.30/px,91)); ck=ss(.016,.004,crack)*(r.random(n)<.14)[I]*(e>.01); c=c*(1-.5*ck)[...,None]; hf-=ck*.003
    nx,ny=nrm(hf,px); q=shifted(nr,I,n,7); nx=np.clip(nx+q[...,0]*.35*(1-joint),-1,1); ny=np.clip(ny+q[...,1]*.35*(1-joint),-1,1); ro=.66+.10*(1-ss(0,.15,e))+.05*d.clip(-2,2)*.5; ro=np.where(joint>.5,.95,ro); ao=1-.62*ss(.022,-.010,e); save(0,c,(hf-hf.min())/(hf.max()-hf.min()),nx,ny,ro,ao,'plaza_')
def royal():
    """polished black marble squares with white veins and a thin brass line"""
    N,M=2048,6.0; px=M/N; y,x=np.mgrid[0:N,0:N].astype(np.float32)*px; s=1.5; u=(x%s)-s/2; v=(y%s)-s/2; I=((x//s).astype(int)+4*(y//s).astype(int)); e=s/2-np.maximum(np.abs(u),np.abs(v))-.003; r=np.random.default_rng(3); n=16
    def ridge(sg,seed,p=1.0): return np.abs(noise(N,sg/px,seed)+.35*noise(N,sg*.3/px,seed+1)+.12*noise(N,sg*.08/px,seed+2))
    v1=np.exp(-(shifted(ridge(.42,3),I,n,1)/.030)**.8); v2=np.exp(-(shifted(ridge(.20,13),I,n,2)/.05)**.9)*.35; cl=ss(-1,2,shifted(noise(N,.25/px,23),I,n,3)); vein=np.clip(v1*(.35+.65*cl)+v2*cl,0,1); k=r.normal(1,.16,n)[I]
    c=(np.array([.020,.020,.026])*(1+.9*cl)[...,None]*k[...,None])*(1-vein[...,None])+np.array([.42,.40,.44])*vein[...,None]
    dia=np.abs(u)+np.abs(v); line=(np.abs(e-.10)<.011)|(np.abs(dia-.20)<.010); c[line]=[.50,.33,.13]; j=e<.0; c[j]=[.01,.01,.01]; hf=ss(-.003,.004,e)*.003+noise(N,.6/px,33)*.0006+r.normal(0,.0006,n)[I]; nx,ny=nrm(hf,px); ro=.10+.07*ss(-.5,1.5,noise(N,.3/px,43))+.10*vein; ro[line]=.26; ro[j]=.8; save(0,c,np.where(line,1.0,0.0),nx,ny,ro,1-.5*ss(.006,-.002,e),'royal_')
def waves():
    N=512; h=noise(N,14,1)+.55*noise(N,6,2)+.28*noise(N,2.6,3); y,x=np.mgrid[0:N,0:N]/N*2*np.pi; h+=.5*np.sin(6*x+3*y+noise(N,30,5)*.6); nx,ny=nrm(h*.012,1/64); q=lambda v:(np.clip(v*.5+.5,0,1)*255+.5).astype(np.uint8); Image.fromarray(np.dstack([q(nx),q(ny),np.full((N,N),255,np.uint8),np.full((N,N),255,np.uint8)]),'RGBA').save(OUT+'waves.png')
if __name__=='__main__':
    a=sys.argv[1:] or ['layers','floors']
    if 'layers' in a: [layer(i,k,n) for i,(k,n) in enumerate(LAYERS.items())]
    if 'floors' in a: plaza(); royal()
    if 'waves' in a: waves()
