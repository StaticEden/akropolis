"""Paints the cloud panoramas used by world_sky.gdshader. python3 sky_bake.py [preview]
Clouds are piles of spheres rendered as a normal buffer, so the shader can light them flat from wherever the sun is.
R,G = normal x,y  B = crevice (1 open, 0 deep fold)  A = coverage (soft ramp, sharpened in the shader)."""
import numpy as np, cv2, math, os, sys
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out')
def canvas(W,H): return dict(W=W,H=H,z=np.full((H,W),-1e9,np.float32),n=np.zeros((H,W,3),np.float32),big=np.zeros((H,W,3),np.float32),a=np.zeros((H,W),np.float32))
def ball(c,x,y,z,r,base,bn,flat=1.0):
    """x wraps; y grows upward; base = flat bottom height of this cloud; bn = (cx,cy,cr) of the parent mass"""
    W,H=c['W'],c['H']; R=int(math.ceil(r))+1; x0=int(round(x)); y0=int(round(y)); lo=max(0,y0-R); hi=min(H,y0+R+1)
    if lo>=hi: return
    ys=np.arange(lo,hi); xs=np.arange(x0-R,x0+R+1); X,Y=np.meshgrid(xs,ys); dx=(X-x)/r; dy=(Y-y)/r; d2=dx*dx+dy*dy; m=d2<1
    # soft flat bottom: the lower part is squashed against the base line
    m&=(Y>base-2)
    nz=np.sqrt(np.clip(1-d2,0,1)); zz=z+nz*r; xi=xs%W; sub=np.ix_(ys,xi); zo=c['z'][sub]; w=m&(zz>zo)
    zo[w]=zz[w]; c['z'][sub]=zo; n=c['n'][sub]; n[w]=np.stack([dx,dy,nz],-1)[w]; c['n'][sub]=n
    bx=np.clip((X-bn[0])/bn[2],-1.2,1.2); by=np.clip((Y-bn[1])/bn[2],-1.2,1.2); b=c['big'][sub]; b[w]=np.stack([bx,by,np.sqrt(np.clip(1.6-bx*bx-by*by,.05,2))],-1)[w]; c['big'][sub]=b
    a=c['a'][sub]; a[m]=1; c['a'][sub]=a
def cauli(c,rng,x,y,z,r,lev,base,bn,minr):
    ball(c,x,y,z,r,base,bn)
    if lev<=0 or r<minr: return
    n=int(rng.integers(6,10))
    for i in range(n):
        a=rng.uniform(-.35,math.pi+.35); el=rng.uniform(0,1.15); k=rng.uniform(.40,.62); q=rng.uniform(.72,.92)
        cauli(c,rng,x+math.cos(a)*math.cos(el*.9)*r*q,y+math.sin(a)*math.cos(el*.9)*r*q+math.sin(el)*r*.08,z+math.sin(el)*r*q,r*k,lev-1,base,bn if lev<3 else (x,y,r*1.5),minr)
def cumulus(c,rng,x,base,w,h,tower=.5,lev=3,minr=3.5):
    """a pile w wide and h high standing on base; tower: how much of the mass rises in the middle"""
    n=max(4,int(w/h*5)+3); lean=rng.uniform(-.25,.25)
    peaks=[(rng.uniform(-.28,.28),1.0)]+[(rng.uniform(-.45,.45),rng.uniform(.35,.75)) for _ in range(2)]
    def top(u): return max([p*math.exp(-((u-q)/(.15+.12*(1-p)))**2) for q,p in peaks]+[.26*(1-abs(u*2)**2.4)])
    for i in range(n*2):
        u=((i+.5)/(n*2)-.5)*rng.uniform(.94,1.0); t=top(u)*h
        if t<h*.05: continue
        y=base; r0=max(h*.13,t*.31)
        while y<base+t:
            f=(y-base)/max(t,1); r=r0*(1-.30*f+.16*math.sin(f*7+u*9))*rng.uniform(.85,1.12); cx=x+u*w*(1-.12*f)+lean*f*h*.4+rng.uniform(-.2,.2)*r0
            cauli(c,rng,cx,y+r*.45,rng.uniform(-.4,.4)*r0-abs(u)*h*.3,r,lev,base,(x+u*w*.55+lean*h*.2,base+t*.42,max(w*.30,h*.5)),minr); y+=r*rng.uniform(.75,1.0)
def finish(c,soft=2.2):
    a=c['a']; W=c['W']; pad=64
    def wrapf(f,x): p=np.concatenate([x[:,-pad:],x,x[:,:pad]],1); return f(p)[:,pad:-pad]
    n=c['n']*.40+c['big']/np.maximum(np.linalg.norm(c['big'],axis=2,keepdims=True),1e-3)*.80; n[a<.5]=0
    # fold darkness: how far a pixel lies behind its neighbourhood
    z=np.where(a>.5,c['z'],0); 
    def nb(img,s): 
        g=wrapf(lambda q:cv2.GaussianBlur(q,(0,0),s),img); w=wrapf(lambda q:cv2.GaussianBlur(q,(0,0),s),a); return g/np.maximum(w,1e-3)
    cre=np.clip(1-(nb(z,5)-z)/14-(nb(z,16)-z)/60,0,1)
    m=wrapf(lambda q:cv2.GaussianBlur(q,(0,0),1.1),(n).astype(np.float32)); w=wrapf(lambda q:cv2.GaussianBlur(q,(0,0),1.1),a); n=m/np.maximum(w[...,None],1e-3); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-3)
    # bleed normals out of the silhouette so filtering never sees grey
    for s in (2,5,12,30):
        ww=wrapf(lambda q:cv2.GaussianBlur(q,(0,0),s),a); g=wrapf(lambda q:cv2.GaussianBlur(q,(0,0),s),(n*a[...,None]).astype(np.float32))/np.maximum(ww[...,None],1e-4); k=(a<.5)&(ww>1e-3)&(np.abs(n).sum(2)<1e-3) if s==2 else (a<.5)&(ww>1e-3)&(np.abs(n).sum(2)<1e-3); n[k]=g[k]
    cre=nb(np.where(a>.5,cre,0).astype(np.float32),1.2); al=wrapf(lambda q:cv2.GaussianBlur(q,(0,0),soft),a)
    out=np.dstack([n[...,0]*.5+.5,n[...,1]*.5+.5,np.clip(cre,0,1),al]); return (np.clip(out,0,1)*255+.5).astype(np.uint8)[::-1]
def light_preview(img,l=(.55,.6,.58)):
    f=img.astype(np.float32)/255; nx,ny=f[...,0]*2-1,f[...,1]*2-1; nz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1)); L=(nx*l[0]+ny*l[1]+nz*l[2])*.9+(f[...,2]-.6)*.22; 
    ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); t1=ss(.30,.36,L)[...,None]; t2=ss(.66,.72,L)[...,None]; H=img.shape[0]; g=np.linspace(0,1,H)[:,None,None]; sky=np.array([40,120,225])*(1-g)+np.array([170,225,250])*g
    c=np.array([140,170,225])*(1-t1)+(np.array([205,222,246])*(1-t2)+np.array([255,255,252])*t2)*t1; al=ss(.42,.58,f[...,3])[...,None]; return (sky*(1-al)+c*al).astype(np.uint8)
if __name__=='__main__':
    S=.5 if 'preview' in sys.argv else 1.0
    # near: giants, 6144 x 1024 = 360 deg x 60 deg (17 px per degree), bottom row = horizon - 2 deg
    W,H=int(6144*S),int(1024*S); c=canvas(W,H); rng=np.random.default_rng(23); D=W/360.0
    # azimuth 0 = north, 90 = east (sea), 180 = south, 270 = west
    for az,w,h,b,t in ((18,34,30,1,.8),(62,46,20,2,.4),(98,40,46,0,1),(128,30,22,1,.5),(158,26,16,3,.5),(196,44,40,1,1),(238,34,20,2,.5),(276,48,34,1,.8),(318,30,18,3,.5),(344,26,24,2,.6)):
        cumulus(c,rng,az*D,(b+2)*D,w*.86*D,h*.80*D,t,3,3.4*S)
    # small floaters higher up
    for i in range(16): az=rng.uniform(0,360); w=rng.uniform(5,13); cumulus(c,rng,az*D,rng.uniform(26,46)*D,w*D,w*rng.uniform(.26,.42)*D,.4,2,3*S)
    a=finish(c,1.8*S); cv2.imwrite(OUT+'/clouds_near.png',cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)); cv2.imwrite('/tmp/near.png',light_preview(a)[...,::-1])
    # far: a low row along the horizon, 4096 x 320 = 360 x 28 deg
    W,H=int(4096*S),int(320*S); c=canvas(W,H); D=W/360.0
    for i in range(46): az=i/46*360+rng.uniform(-3,3); w=rng.uniform(9,22); cumulus(c,rng,az*D,rng.uniform(.5,3.0)*D,w*D,rng.uniform(4,12)*D,.6,2,2.6*S)
    a=finish(c,1.4*S); cv2.imwrite(OUT+'/clouds_far.png',cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)); cv2.imwrite('/tmp/far.png',light_preview(a)[...,::-1])
