"""Generates every world texture from code (tileable detail layers + leaf cards). python3 textures.py"""
import numpy as np, os, math
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.spatial import cKDTree
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); N=512
rng=np.random.default_rng(7)
fx=np.fft.fftfreq(N)*N; FX,FY=np.meshgrid(fx,fx)
def noise(beta=2.0,lo=1,hi=256,sx=1.0,sy=1.0):
    k=np.sqrt((FX*sx)**2+(FY*sy)**2); k[0,0]=1
    a=k**(-beta/2); a[(k<lo)|(k>hi)]=0
    f=np.fft.fft2(rng.normal(size=(N,N)))*a
    n=np.real(np.fft.ifft2(f)); n-=n.mean(); return n/(n.std()+1e-9)
def n01(x,s=2.2): return np.clip(x/(2*s)+.5,0,1)
def warp(img,dx,dy):
    y,x=np.mgrid[0:N,0:N].astype(float)
    return map_coordinates(img,[(y+dy)%N,(x+dx)%N],order=1,mode='grid-wrap')
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def voro(n,jit=None,ax=1.0):
    p=rng.random((n,2))*N if jit is None else jit
    y,x=np.mgrid[0:N,0:N]; q=np.stack([x.ravel()+.01,y.ravel()+.01],1)%N
    d,i=cKDTree(p%N,boxsize=N).query(q,k=2)
    return d[:,0].reshape(N,N),d[:,1].reshape(N,N),i[:,0].reshape(N,N)
def normal(h,st):
    h=gaussian_filter(h,.6,mode='wrap')
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*st; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*st
    l=np.sqrt(dx*dx+dy*dy+1); return -dx/l*.5+.5,-dy/l*.5+.5
def save(i,name,col,h,rough,st):
    """col HxWx3 around .5 = neutral; h 0..1; rough 0..1"""
    nx,ny=normal(h,st)
    a=np.dstack([np.clip(col,0,1),np.clip(h,0,1)]); b=np.dstack([nx,ny,np.clip(rough,0,1)])
    Image.fromarray((a*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/a{i:02d}.png')
    Image.fromarray((b*255+.5).astype(np.uint8),'RGB').save(f'{OUT}/n{i:02d}.png'); print(i,name)
def tint(v,warm=0.0): return np.dstack([v*(1+warm),v,v*(1-warm)])
def mixc(a,b,t): return a*(1-t[...,None])+b*t[...,None]
C=lambda r,g,b: np.ones((N,N,3))*np.array([r,g,b])

# 0 marble: warped veins, warm stains
b=noise(2.4,2,80); w=noise(2.6,1,30)
ve=np.abs(noise(3.4,1,7)+.10*noise(2,6,90)); vein=1-smooth(0,.09,ve); vein*=n01(noise(2,1,8))
v2=np.abs(noise(3.2,2,12)+.08*noise(2,8,120)); vein2=(1-smooth(0,.045,v2))*n01(noise(2,1,6))
col=tint(.5+.030*b,.012); col=mixc(col,C(.30,.30,.35),np.clip(vein*.75+vein2*.5,0,1)); col=mixc(col,C(.53,.47,.38),smooth(.6,1.8,noise(2.4,1,20))*.45)
pit=smooth(2.2,3.0,noise(.8,20,200)); h=.6+.05*b-.18*vein-.25*pit
save(0,'marble',col*(1-.2*pit[...,None]),h,.52+.05*b+.25*vein,3.0)
# 1 plaster: trowel strokes, blotches, hairline cracks, flaked spots
tr=noise(2.0,4,120,1.0,2.6); bl=noise(2.6,1,14); fine=noise(.6,40,256)
f1,f2,_=voro(26); cr=(1-smooth(.4,1.8,warp(f2-f1,noise(2,3,60)*5,noise(2,3,60)*5)))*smooth(.2,1.2,noise(2.5,1,8))
fl=smooth(1.35,1.5,noise(2.3,1,60))
col=tint(.5+.022*tr+.03*bl+.010*fine,.01); col=mixc(col,C(.44,.36,.29),fl*.75); col*=1-.25*cr[...,None]
save(1,'plaster',col,.6+.055*tr+.025*fine-.3*cr-.22*fl,.86+.04*tr,3.2)
# 2 terracotta
s=noise(1.2,8,200); bl=noise(2.6,1,20)
col=tint(.5+.035*s+.05*bl,.03); lich=smooth(1.1,1.9,noise(2.0,3,90)); col=mixc(col,C(.50,.50,.42),lich*.5)
save(2,'terracotta',col,.5+.08*s+.05*bl,.82+.05*s,2.2)
# 3 wood (grain along v)
g=warp(noise(1.8,1,200,.18,3.4) if False else noise(1.7,2,250,1.0,9.0),noise(2.6,1,8)*3,noise(2.6,1,8)*4)
ring=np.sin((np.mgrid[0:N,0:N][1]/N*2*np.pi*9)+noise(2.8,1,10,1,3)*2.2)
col=tint(.5+.05*g+.045*ring,.03); crack=smooth(1.9,2.6,g)
save(3,'wood',col*(1-.4*crack[...,None]),.55+.10*g+.05*ring-.35*crack,.72+.06*g,3.0)
# 4 bronze / metal: hammered + verdigris in recesses
f1,f2,_=voro(420); ham=np.clip(f1/18,0,1); bl=noise(2.2,1,60)
pat=smooth(.5,1.5,bl+.3*noise(1,20,200)); col=mixc(tint(.5+.03*noise(1.5,4,120),.02),C(.36,.60,.52),pat*.65)
save(4,'metal',col,.5+.10*ham,.34+.3*pat+.04*bl,3.0)
# 5 rock: fractured blocks with strata
w1,w2=noise(3.2,1,14)*9+noise(2,10,120)*1.1,noise(3.2,1,14)*8+noise(2,10,120)*1.1
f1,f2,ci=voro(60); e=warp(np.clip((f2-f1)/22,0,1),w1,w2); cell=warp((rng.random(60)[ci]),w1,w2)
f1b,f2b,cb=voro(420); e2=warp(np.clip((f2b-f1b)/8,0,1),w1,w2); cell2=warp(rng.random(420)[cb],w1,w2)
r=noise(1.9,2,250); strata=np.sin(np.mgrid[0:N,0:N][0]/N*2*np.pi*11+w1*.25)
h=.30*smooth(0,.35,e)+.14*cell+.12*smooth(0,.6,e2)+.09*cell2+.045*r+.04*strata+.12
col=tint(.40+.13*cell+.05*cell2+.03*r+.02*strata,.02)*(.62+.38*smooth(0,.3,e)*(.6+.4*e2))[...,None]
save(5,'rock',col,h,.86+.03*r,7.0)
# 6 paving slabs: running courses with uneven widths
rows=8; y,x=np.mgrid[0:N,0:N].astype(float); wx=x+noise(2.6,1,20)*1.3; wy=(y+noise(2.6,1,20)*1.3)%N
rh=N/rows; r_i=np.floor(wy/rh).astype(int)%rows; e=np.full((N,N),99.); idc=np.zeros((N,N))
for r0 in range(rows):
    n=rng.integers(4,7); c=np.sort((np.arange(n)+rng.uniform(-.26,.26,n))/n*N+rng.uniform(0,N/n))
    m=r_i==r0; xx=wx[m][:,None]-c[None]; xx=(xx+N/2)%N-N/2; d=np.abs(xx).min(1)
    k=np.searchsorted(c,wx[m]%N)%n; vals=rng.random(n); idc[m]=vals[k]
    yy=wy[m]%rh; e[m]=np.minimum(d,np.minimum(yy,rh-yy))
sl=smooth(1.0,5.5,e+noise(1.8,6,150)*.7); wear=noise(2.2,2,100); chip=smooth(1.7,2.4,noise(1.7,6,150))
col=mixc(C(.33,.29,.24),tint(.44+.13*idc+.022*wear,.018),sl); col*=1-.15*chip[...,None]*sl[...,None]
save(6,'paving',col,.12+.55*sl+.10*idc*sl+.03*wear-.12*chip*sl,.74-.14*sl+.04*wear,6.0)
# 7 soil with pebbles
f1,f2,ci=voro(900); rr=rng.uniform(.0,7.5,900)[ci]; peb=np.sqrt(np.clip(1-(f1/np.maximum(rr,.1))**2,0,1)); pc=rng.random(900)[ci]
s=noise(1.6,2,250); col=mixc(tint(.46+.05*s,.05),tint(.50+.16*pc,.0),(peb>0.05)*1.0)
save(7,'soil',col,.35+.07*s+.4*peb*np.minimum(rr/7,1),.92-.1*(peb>0),5.0)
# 8 dry grass mat: many short strokes
S=N; im=Image.new('F',(S,S),0.0); hi=np.zeros((S,S)); cc=np.zeros((S,S))
d1=ImageDraw.Draw(im); im2=Image.new('F',(S,S),.5); d2=ImageDraw.Draw(im2)
for i in range(9000):
    x0,y0=rng.random(2)*S; a=rng.uniform(0,2*math.pi); L=rng.uniform(8,24); z=.15+.8*i/9000*rng.uniform(.7,1); c=rng.random()
    for ox in (-S,0,S):
        for oy in (-S,0,S):
            if -30<x0+ox<S+30 and -30<y0+oy<S+30:
                p=[(x0+ox,y0+oy),(x0+ox+math.cos(a)*L,y0+oy+math.sin(a)*L)]; d1.line(p,fill=z,width=2); d2.line(p,fill=c,width=2)
h=np.array(im); c=np.array(im2); t=noise(2.6,1,12)
base=.34+.22*h; col=np.dstack([base+.07*c+.01*t,base+.02*c,base*.86-.03*c]); save(8,'grass',col,h*.7+.1,np.full((N,N),.95),3.5)
# 9 snow: soft drifts + sparkle
s=noise(2.6,1,60,1,1.8); f=noise(.5,60,256); col=np.dstack([.5+.012*s+.006*f,.5+.012*s+.006*f,.51+.008*s]); sp=(rng.random((N,N))>.994)
save(9,'snow',col,.5+.13*s+.02*f,.62-.5*sp+.03*f,3.0)
# 10 ice: internal fractures
f1,f2,ci=voro(34); e=1-smooth(0,2.2,warp(f2-f1,w1*.7,w2*.7)); b=noise(2.4,1,60)
col=mixc(np.dstack([.44+.04*b,.50+.04*b,.55+.03*b]),C(.72,.74,.76),e*.8); save(10,'ice',col,.5+.05*b+.15*e,.12+.35*e+.04*b,2.5)
# 11 cloth weave
u=np.sin(x/N*2*np.pi*64); v=np.sin(y/N*2*np.pi*64); we=np.where(((x//8+y//8)%2)<1,np.abs(u),np.abs(v)); b=noise(2.2,1,40)
save(11,'cloth',tint(.45+.07*we+.03*b,.01),.4+.3*we,np.full((N,N),.93),2.0)

# 12 water ripples
w_=noise(2.6,3,60)+.5*noise(2.2,8,120); cr_=1-np.abs(noise(2.8,2,24)); save(12,'water',tint(.5+.02*w_),n01(w_*.7+cr_*.9,3),np.full((N,N),.1),9.0)
sk=n01(noise(2.7,1,200)*.8+.25*(1-np.abs(noise(2.4,3,90))*2),2.0); Image.fromarray((sk*255).astype(np.uint8),'L').save(f'{OUT}/skynoise.png')
# ---- leaf cards (RGBA, supersampled) ----
SS=3
def card(fn,name,size=512):
    S=size*SS; im=Image.new('RGBA',(S,S),(0,0,0,0)); fn(im,ImageDraw.Draw(im),S)
    im=im.resize((size,size),Image.LANCZOS); a=np.array(im).astype(float); al=a[...,3:]/255
    # bleed colour outwards so mip levels have no dark halo
    rgb=a[...,:3]*al; ac=al.copy(); acc=rgb.copy(); w=al.copy()
    for s in (1,2,4,8,16,32,64):
        gb=np.dstack([gaussian_filter(rgb[...,k],s) for k in range(3)]); gw=gaussian_filter(al[...,0],s)[...,None]
        m=(w<.98); fill=gb/np.maximum(gw,1e-4); acc=np.where(m&(gw>1e-3),acc+(1-w)*fill*1.0,acc); w=np.where(m&(gw>1e-3),1,w)
    out=np.dstack([np.clip(np.where(w>0,acc,90),0,255),a[...,3]]).astype(np.uint8)
    Image.fromarray(out,'RGBA').save(f'{OUT}/leaf_{name}.png'); print(name,'cover',(al>.5).mean())
def leaf(d,x,y,ang,L,W,col,mid=None,tip=.55):
    ca,sa=math.cos(ang),math.sin(ang); pts=[]
    T=np.linspace(0,1,12)
    prof=[W*math.sin(math.pi*t**tip)**.8 for t in T]
    for t,p in zip(T,prof): pts.append((x+ca*L*t-sa*p,y+sa*L*t+ca*p))
    lo=[(x+ca*L*t+sa*p,y+sa*L*t-ca*p) for t,p in zip(T,prof)]
    d.polygon(pts+lo[::-1],fill=col)
    d.polygon(pts+[(x+ca*L*t,y+sa*L*t) for t in T[::-1]],fill=tuple(int(c*.86) for c in col[:3])+(255,))
    if mid: d.line([(x,y),(x+ca*L*.95,y+sa*L*.95)],fill=mid,width=max(2,int(W*.10)))
def jc(c,j=14): k=rng.uniform(-j,j); return tuple(int(np.clip(v+k+rng.uniform(-4,4),0,255)) for v in c)+(255,)
def sprigs(im,d,S,n,stemL,leafL,leafW,cols,step,stemc=(96,82,60,255),cent=.5,spread=2*math.pi,a0=0):
    for i in range(n):
        a=a0+spread*(i/n)+rng.uniform(-.25,.25); r0=rng.uniform(0,.10)*S; x=S*.5+math.cos(a)*r0; y=S*cent+math.sin(a)*r0
        L=stemL*S*rng.uniform(.75,1.0); cv=rng.uniform(-.7,.7); k=int(L/(step*S)); px,py=x,y; an=a
        P=[]
        for j in range(k): an+=cv/k; px+=math.cos(an)*step*S; py+=math.sin(an)*step*S; P.append((px,py,an))
        d.line([(x,y)]+[(p[0],p[1]) for p in P],fill=stemc,width=int(S*.006))
        for j,(px,py,an) in enumerate(P):
            f=1-.45*j/k
            for sgn in (-1,1): leaf(d,px,py,an+sgn*rng.uniform(.5,.95),leafL*S*f*rng.uniform(.8,1.1),leafW*S*f,jc(cols[rng.integers(len(cols))]),(150,156,120,255))
        leaf(d,P[-1][0],P[-1][1],an,leafL*S*.8,leafW*S*.7,jc(cols[0]))
card(lambda im,d,S:(sprigs(im,d,S,11,.27,.115,.019,[(98,116,70),(120,136,88),(140,152,112)],.034),sprigs(im,d,S,14,.42,.12,.019,[(122,138,86),(146,158,112),(166,176,138),(104,122,70)],.036)),'olive')
card(lambda im,d,S:(sprigs(im,d,S,15,.40,.17,.052,[(86,116,48),(112,140,58),(136,158,72),(150,140,60)],.06),),'broad')
def frond(im,d,S,cols,snow):
    # one conifer branch: stem from bottom centre upward, needles
    x,y=S*.5,S*.98; an=-math.pi/2
    for lay in range(2):
        for j in range(46):
            t=j/46; py=S*(.98-.94*t); wd=S*.44*(math.sin(math.pi*min(1,(t*.9+.12)))**.7)*(1-.55*t)
            for sg in (-1,1):
                a=an+sg*(1.05-.35*t)+rng.uniform(-.08,.08); L=wd*(rng.uniform(.95,1.12) if (j+(sg>0))%4==0 else rng.uniform(.45,.62)); ex,ey=x+math.cos(a)*L,py+math.sin(a)*L
                d.line([(x,py),(ex,ey)],fill=(70,58,44,255),width=int(S*.004))
                m=int(L/(S*.013))
                for q in range(m):
                    u=q/m; qx,qy=x+(ex-x)*u,py+(ey-py)*u
                    for s2 in (-1,1):
                        b=a+s2*.75; l2=S*.036*(1-.4*u); d.line([(qx,qy),(qx+math.cos(b)*l2,qy+math.sin(b)*l2)],fill=jc(cols[rng.integers(len(cols))],16),width=int(S*.0065))
    d.line([(x,S*.98),(x,S*.06)],fill=(74,60,46,255),width=int(S*.010))
card(lambda im,d,S:frond(im,d,S,[(44,74,60),(58,92,70),(74,110,82)],0),'pine')
def cyp(im,d,S):
    for i in range(3400):
        u=rng.uniform(-1,1); v=rng.random(); x=S*(.5+u*.44*(1-.35*v)); y=S*(.98-.90*v); a=-math.pi/2+u*.55+rng.uniform(-.25,.25)
        s=.65+.35*v+rng.uniform(-.1,.1); leaf(d,x,y,a,S*.055,S*.008,tuple(int(c*s) for c in jc([(66,92,52),(80,108,60),(92,118,66)][rng.integers(3)],10)[:3])+(255,))
card(cyp,'cypress')
def flower(im,d,S):
    for i in range(26):
        x=S*rng.uniform(.12,.88); top=S*rng.uniform(.10,.5); bx=S*.5+(x-S*.5)*.45; d.line([(bx,S),(x,top)],fill=(96,120,62,255),width=int(S*.007))
        for k in range(16): leaf(d,x+(bx-x)*k*.022,top+k*S*.012,rng.uniform(-math.pi,0),S*.034,S*.012,jc([(142,112,196),(168,138,214),(120,92,178)][rng.integers(3)],14))
    for i in range(30): leaf(d,S*rng.uniform(.35,.65),S,-math.pi/2+rng.uniform(-.7,.7),S*rng.uniform(.25,.5),S*.009,jc((112,134,80)))
card(flower,'lavender')
def flw2(im,d,S):
    for i in range(16):
        x=S*rng.uniform(.12,.88); top=S*rng.uniform(.12,.6); bx=S*.5+(x-S*.5)*.4; d.line([(bx,S),(x,top)],fill=(104,124,66,255),width=int(S*.007)); c=[(214,70,46),(226,92,54),(240,226,190)][rng.integers(3)]
        for k in range(7): leaf(d,x,top,k*2*math.pi/7+.2,S*.052,S*.021,jc(c,12))
        d.ellipse([x-S*.013,top-S*.013,x+S*.013,top+S*.013],fill=(60,40,40,255))
    for i in range(30): leaf(d,S*rng.uniform(.35,.65),S,-math.pi/2+rng.uniform(-.7,.7),S*rng.uniform(.25,.5),S*.010,jc((118,138,76)))
card(flw2,'poppy')
