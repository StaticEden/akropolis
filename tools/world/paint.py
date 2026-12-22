"""Painted (gouache-like) tileable layers and stylised leaf cards for the anime world. python3 paint.py
Layer index = surface kind, same order as textures.py. RGB is a multiplier around .5, alpha = height / brush edge jitter."""
import numpy as np, cv2, math, os, sys
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out'); N=512; S2=2; M=N*S2
rng=np.random.default_rng(11); fx=np.fft.fftfreq(M)*M; FX,FY=np.meshgrid(fx,fx)
def noise(beta=2.4,lo=1,hi=64,sx=1.0,sy=1.0):
    k=np.sqrt((FX*sx)**2+(FY*sy)**2); k[0,0]=1; a=k**(-beta/2); a[(k<lo)|(k>hi)]=0; n=np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(M,M)))*a)); return ((n-n.mean())/(n.std()+1e-9)).astype(np.float32)
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def stroke(img,x,y,ang,L,W,col,taper=.35):
    """one tapered brush mark, wrapped around the tile"""
    ca,sa=math.cos(ang),math.sin(ang); T=np.linspace(0,1,7); w=W*.5*np.sin(np.pi*np.clip(T*.92+.04,0,1))**taper; bend=rng.uniform(-.12,.12)*L
    cx=x+ca*(T-.5)*L-sa*bend*(4*T*(1-T)); cy=y+sa*(T-.5)*L+ca*bend*(4*T*(1-T)); P=np.concatenate([np.stack([cx-sa*w,cy+ca*w],1),np.stack([cx+sa*w,cy-ca*w],1)[::-1]])
    r=max(L,W)
    for ox in ((0,) if r<x<M-r else (-M,0,M)):
        for oy in ((0,) if r<y<M-r else (-M,0,M)): cv2.fillPoly(img,[np.round((P+[ox,oy])*8).astype(np.int32)],col,cv2.LINE_AA,3)
def paint(field,n,L,W,ang,jit=.02,ajit=.5,img=None):
    """repaint a smooth HxWxC field with n brush strokes"""
    img=np.ascontiguousarray(field.astype(np.float32).copy()) if img is None else img; pts=rng.random((n,2))*M; f=field.reshape(M,M,-1); C=f.shape[2]
    for x,y in pts:
        c=f[int(y),int(x)]+rng.normal(0,jit); a=(ang(x,y) if callable(ang) else ang)+rng.normal(0,ajit); stroke(img,x,y,a,L*rng.uniform(.6,1.3),W*rng.uniform(.6,1.3),tuple(float(v) for v in c))
    return img
def out(i,col,h):
    a=np.dstack([np.clip(col,0,1),np.clip(h,0,1)]).astype(np.float32); a=cv2.resize(a,(N,N),interpolation=cv2.INTER_AREA); cv2.imwrite(f'{OUT}/a{i:02d}.png',cv2.cvtColor((a*255+.5).astype(np.uint8),cv2.COLOR_RGBA2BGRA)); print('layer',i,a[...,:3].mean((0,1)).round(3),flush=True)
def g3(v,w=0.0): return np.dstack([v*(1+w),v,v*(1-w)]).astype(np.float32)
def mix(a,b,t): return a*(1-t[...,None])+np.asarray(b,np.float32)*t[...,None]
def jitter(): return cv2.normalize(paint(g3(.5+.16*noise(2.2,2,20)),2600,60,18,lambda x,y:y*.004,.05,.9)[...,0],None,0,1,cv2.NORM_MINMAX)
def leaves():
    SS=3
    def save(fn,name,size=512):
        S=size*SS; im=np.zeros((S,S,4),np.float32); fn(im,S); im=cv2.resize(im,(size,size),interpolation=cv2.INTER_AREA); a=im[...,3:4]; rgb=im[...,:3]; w=a.copy(); acc=rgb*a
        for s in (2,4,8,16,32,64): gb=cv2.GaussianBlur(rgb*a,(0,0),s); gw=cv2.GaussianBlur(a,(0,0),s)[...,None]; m=(w<.5)&(gw>1e-3); acc=np.where(m,gb/np.maximum(gw,1e-4),acc); w=np.where(m,1,w)
        col=np.where(a>.5,rgb/np.maximum(a,1e-3)*1.0,np.where(w>0,acc,.5)); o=np.dstack([np.clip(col,0,1),a]); cv2.imwrite(f'{OUT}/leaf_{name}.png',cv2.cvtColor((o*255+.5).astype(np.uint8),cv2.COLOR_RGBA2BGRA)); print(name,'cover',(a>.5).mean().round(3))
    def leaf(im,x,y,ang,L,W,c,tip=.6,fold=True):
        ca,sa=math.cos(ang),math.sin(ang); T=np.linspace(0,1,10); p=W*np.sin(np.pi*T**tip)**.8; A=np.stack([x+ca*L*T-sa*p,y+sa*L*T+ca*p],1); Bp=np.stack([x+ca*L*T+sa*p,y+sa*L*T-ca*p],1); mid=np.stack([x+ca*L*T,y+sa*L*T],1)
        cv2.fillPoly(im,[np.round(np.concatenate([A,Bp[::-1]])*8).astype(np.int32)],(*c,1.0),cv2.LINE_AA,3)
        if fold: cv2.fillPoly(im,[np.round(np.concatenate([A,mid[::-1]])*8).astype(np.int32)],(*[v*.88 for v in c],1.0),cv2.LINE_AA,3)
    # tone maps: R = light tone, G = hue shift, B = depth (0 back, 1 front). Colour comes from the shader.
    def clump(nl,L,W,tip,R=.36,cover=True):
        def f(im,S):
            for lay in range(4):
                q0=R*(1-.16*lay); n=int(nl*(1-.15*lay))
                for i in range(n):
                    a=rng.uniform(0,2*math.pi); q=q0*math.sqrt(rng.uniform(.0 if lay else .35,1))*S; x=S*.5+math.cos(a)*q; y=S*.5+math.sin(a)*q; an=a+rng.normal(0,.45) if lay<3 else rng.uniform(0,6.3); up=-math.sin(a)*q/(q0*S)
                    t=np.clip(.34+.15*lay+.16*up+rng.uniform(-.07,.07),0,1); leaf(im,x-math.cos(an)*L*S*.5,y-math.sin(an)*L*S*.5,an,L*S*rng.uniform(.8,1.15),W*S*rng.uniform(.8,1.1),(t,rng.uniform(.2,.8),lay/3),tip)
        return f
    save(clump(60,.17,.040,.62),'olive'); save(clump(46,.20,.070,.55),'broad'); save(clump(40,.15,.062,.75),'sakura')
    def frond(im,S):   # a scalloped fir bough, wide at the base (bottom of the picture = trunk)
        for lay in range(3):
            for j in range(15):
                t=j/14; y=S*(.97-.86*t); w=S*(.47-.05*lay)*(1-t)**.75*(1 if lay==0 else .9-.16*lay)+S*.03
                for sg in (-1,1): 
                    for k in range(4): u=(k+1)/4; leaf(im,S*.5+sg*w*u*.55,y-S*.02*u,-math.pi/2+sg*(1.15-.35*t)+rng.normal(0,.07),S*(.15+.05*u)*(1-.3*t),S*.028,(np.clip(.32+.20*lay+rng.uniform(-.06,.06)+.10*u,0,1),rng.uniform(.2,.8),lay/2),.65)
    save(frond,'pine')
    def flame(im,S):
        for lay in range(3):
            for i in range(420):
                v=rng.random(); u=rng.uniform(-1,1); wd=.44*math.sin(math.pi*min(1,.18+.80*v))**.7*(1-.10*lay); x=S*(.5+u*wd); y=S*(.98-.93*v); leaf(im,x,y+S*.05,-math.pi/2+u*.45+rng.normal(0,.12),S*rng.uniform(.09,.13),S*.017,(np.clip(.30+.17*lay+.12*v+rng.uniform(-.06,.06),0,1),rng.uniform(.2,.8),lay/2),.6)
    save(flame,'cypress')
    def flower(kind):   # these carry real colours
        def f(im,S):
            for i in range(34): leaf(im,S*rng.uniform(.30,.70),S*1.01,-math.pi/2+rng.normal(0,.38),S*rng.uniform(.28,.52),S*.013,tuple(np.array([.16,.50,.22])*rng.uniform(.75,1.15)),.8)
            H=sorted([(rng.uniform(.10,.52),rng.uniform(.12,.88)) for _ in range({'lavender':15,'poppy':11,'daisy':13}[kind])],reverse=True)
            for top,ux in H:
                x,y=S*ux,S*top; bx=S*.5+(x-S*.5)*.4; cv2.line(im,(int(bx),S),(int(x),int(y)),(.15,.42,.20,1.0),int(S*.010),cv2.LINE_AA)
                if kind=='lavender':
                    for k in range(12): yy=y+k*S*.019; r=S*(.017+.0014*k); [cv2.ellipse(im,(int(x+sg*r*.7+(bx-x)*k*.02),int(yy)),(int(r),int(r*.75)),sg*30,0,360,(*[(np.array([.62,.42,.95])+(.12 if (k+sg)%3 else -.10))][0].tolist(),1.0),-1,cv2.LINE_AA) for sg in (-1,1)]
                elif kind=='poppy':
                    c=[(1.0,.32,.22),(1.0,.45,.25),(.98,.26,.34)][rng.integers(3)]; r=S*rng.uniform(.045,.062)
                    for k in range(5): a=k*2*math.pi/5+.3+ux; cv2.ellipse(im,(int(x+math.cos(a)*r*.62),int(y+math.sin(a)*r*.52)),(int(r*.72),int(r*.60)),math.degrees(a),0,360,(*[v*(.86+.07*(k%3)) for v in c],1.0),-1,cv2.LINE_AA)
                    cv2.circle(im,(int(x),int(y)),int(r*.30),(.22,.10,.16,1.0),-1,cv2.LINE_AA)
                else:
                    c=[(1.0,.98,.96),(1.0,.86,.95),(1.0,.94,.62)][rng.integers(3)]; r=S*rng.uniform(.040,.056)
                    for k in range(9): a=k*2*math.pi/9; leaf(im,x+math.cos(a)*r*.2,y+math.sin(a)*r*.18,a,r*1.1,r*.26,c,.8,False)
                    cv2.circle(im,(int(x),int(y)),int(r*.34),(1.0,.76,.15,1.0),-1,cv2.LINE_AA)
        return f
    for k in ('lavender','poppy','daisy'): save(flower(k),k)
def layers():
    b=noise(2.8,1,10); w=noise(2.4,2,30); y,x=np.mgrid[0:M,0:M].astype(np.float32)
    # 0 marble: warm-cool wash with a few soft veins
    ve=np.abs(noise(3.4,1,6)+.06*noise(2,6,40)); vein=(1-ss(.0,.07,ve))*ss(-.2,1.0,noise(2.4,1,6)); f=mix(g3(.515+.016*np.round(b*1.2)/1.2,.008),(.44,.45,.53),vein*.55); out(0,paint(f,1500,90,30,.6,.006,.6),.5+.12*w)
    # 1 plaster: broad washes, some lifted patches
    f=g3(.505+.022*b,.012); f=mix(f,(.455,.42,.41),ss(1.2,1.5,noise(2.5,1,22))*.5); f=mix(f,(.55,.54,.52),ss(1.1,1.4,noise(2.5,1,16))*.6); out(1,paint(f,1500,110,34,1.35,.007,.35),.5+.14*w)
    # 2 terracotta: each tile zone its own warm tone
    f=g3(.50+.045*np.round(noise(2.0,3,20)*1.4)/1.4,.03); f=mix(f,(.60,.50,.40),ss(1.4,1.7,noise(2.2,2,26))*.5); out(2,paint(f,2200,46,20,1.5,.018,.4),.5+.14*w)
    # 3 wood: drawn grain lines
    g=noise(2.2,1,60,1.0,14.0); f=g3(.505+.035*np.round(g*1.5)/1.5,.03); f=paint(f,900,170,12,1.571,.012,.03); 
    for i in range(46): X=rng.random()*M; stroke(f,X,rng.random()*M,1.571+rng.normal(0,.02),rng.uniform(180,520),rng.uniform(3,6),(.36,.30,.28))
    for i in range(5): cv2.ellipse(f,(int(rng.uniform(80,M-80)),int(rng.uniform(90,M-90))),(9,20),0,0,360,(.36,.30,.28),4,cv2.LINE_AA)
    out(3,f,.5+.12*g)
    # 4 metal: smooth with patina patches
    f=mix(g3(.51+.02*b,.01),(.38,.62,.58),ss(1.15,1.35,noise(2.4,2,24))*.55); out(4,paint(f,900,60,22,.8,.008,.8),.5+.12*w)
    # 5 rock: big planes of colour, chiselled strokes, a few dark cracks
    p=rng.random((46,2))*M; d=np.full((M,M),1e9,np.float32); d2=d.copy(); idx=np.zeros((M,M),int); wx=x+noise(2.8,1,14)*16; wy=y+noise(2.8,1,14)*16
    for i,(px,py) in enumerate(p):
        dx=np.abs((wx-px+M/2)%M-M/2); dy=np.abs((wy-py+M/2)%M-M/2); e=dx*.8+dy*1.25; n=e<d; d2=np.where(n,d,np.minimum(d2,e)); idx[n]=i; d=np.where(n,e,d)
    v=rng.uniform(-1,1,46)[idx].astype(np.float32); warm=rng.uniform(-1,1,46)[idx].astype(np.float32); f=np.dstack([.50+.050*v+.016*warm,.50+.050*v,.50+.045*v-.014*warm]).astype(np.float32); f=paint(f,2600,90,26,.5,.012,.4); cr=(1-ss(3,9,d2-d))*ss(-.3,.6,noise(2.4,1,10)); f=mix(f,(.33,.31,.40),cr*.75); hi=(1-ss(9,18,np.abs(d2-d-14)))*ss(.2,.9,noise(2.4,1,10)); f=mix(f,(.62,.61,.59),hi*.45); out(5,f,.5+.2*v-.25*cr)
    # 6 paving slabs, 8 courses: flat stones, violet joints
    rows=8; wx=x+noise(2.6,1,12)*2.4; wy=(y+noise(2.6,1,12)*2.4)%M; rh=M/rows; ri=np.floor(wy/rh).astype(int)%rows; e=np.full((M,M),99.,np.float32); idc=np.zeros((M,M),np.float32); wrm=idc.copy()
    for r0 in range(rows):
        n=int(rng.integers(4,6)); c=np.sort((np.arange(n)+rng.uniform(-.24,.24,n))/n*M+rng.uniform(0,M/n))%M; c=np.sort(c); m=ri==r0; xx=wx[m][:,None]-c[None]; xx=(xx+M/2)%M-M/2; dd=np.abs(xx).min(1); k=np.searchsorted(c,wx[m]%M)%n; idc[m]=rng.random(n)[k]; wrm[m]=rng.uniform(-1,1,n)[k]; yy=wy[m]%rh; e[m]=np.minimum(dd,np.minimum(yy,rh-yy))
    sl=ss(3.5,7.0,e+noise(2.0,4,40)*1.2); base=.47+.075*idc; f=np.dstack([base*(1+.03*wrm),base,base*(1-.035*wrm)]).astype(np.float32); f=paint(f,1500,80,26,.3,.006,.6); f=mix(f,(.60,.59,.57),(1-ss(4,9,np.abs(e-12)))*ss(.0,.8,noise(2.2,2,14))*.45); f=mix(f,(.345,.315,.37),1-sl); out(6,f,.15+.5*sl+.12*idc*sl)
    # 7 soil: soft patches and a few flat pebbles
    f=g3(.50+.030*np.round(noise(2.4,2,16)*1.3)/1.3,.03); f=paint(f,2600,56,22,.2,.012,1.2); h=.45+.12*w
    for i in range(150):
        px,py,r=rng.random()*M,rng.random()*M,rng.uniform(5,14); c=rng.uniform(.52,.64)
        for ox in (-M,0,M):
            for oy in (-M,0,M):
                q=(int(px+ox),int(py+oy))
                if -20<q[0]<M+20 and -20<q[1]<M+20: cv2.ellipse(f,(q[0]+2,q[1]+3),(int(r),int(r*.7)),20*i,0,360,(.40,.37,.42),-1,cv2.LINE_AA); cv2.ellipse(f,q,(int(r),int(r*.7)),20*i,0,360,(c,c,c*.98),-1,cv2.LINE_AA); cv2.ellipse(h,q,(int(r),int(r*.7)),20*i,0,360,.85,-1)
    out(7,f,h)
    # 8 grass mat: layered soft blades, no noise
    f=g3(.47+.03*noise(2.4,1,10)); h=np.full((M,M),.2,np.float32)
    for i in range(5200): X,Y=rng.random(2)*M; z=i/5200; a=rng.uniform(0,6.3); L=rng.uniform(26,60); t=.42+.14*z+rng.uniform(-.025,.025); stroke(f,X,Y,a,L,9,(t*1.0,t,t*.96)); stroke(h,X,Y,a,L,9,(.2+.6*z,))
    out(8,f,h)
    # 9 snow: large soft drifts with blue hollows
    s=noise(2.8,1,14,1,1.8); f=mix(np.full((M,M,3),.505,np.float32),(.455,.475,.52),ss(.2,.9,s)*.55); out(9,paint(f,900,150,40,.15,.003,.25),.5+.18*s)
    # 10 ice: facets
    f=mix(g3(.50+.05*v,-.02),(.68,.70,.72),(1-ss(3,8,d2-d))*.7); out(10,f,.5+.2*v)
    # 11 cloth: soft folds
    out(11,g3(.50+.02*noise(2.2,1,20,1,5),.01),.5+.14*w)
    # 12 foam cells for the sea: alpha = distance to cell border (used for drawn foam lines)
    p=rng.random((70,2))*M; d=np.full((M,M),1e9,np.float32); d2=d.copy(); wx=x+noise(2.8,1,10)*22; wy=y+noise(2.8,1,10)*22
    for px,py in p: dx=np.abs((wx-px+M/2)%M-M/2); dy=np.abs((wy-py+M/2)%M-M/2); e=np.hypot(dx,dy); n=e<d; d2=np.where(n,d,np.minimum(d2,e)); d=np.where(n,e,d)
    out(12,g3(np.clip(.5+.18*noise(2.4,2,16),0,1)),np.clip((d2-d)/90,0,1))
def leafy():   # 13: a tile of overlapping leaves for the solid hearts of trees (R tone, G hue)
    f=np.full((M,M,3),(.30,.5,.2),np.float32)
    for i in range(3000):
        z=i/3000; X,Y=rng.random(2)*M; t=.20+.50*z+rng.uniform(-.07,.07); a=math.pi/2+rng.normal(0,.55); g=rng.uniform(.25,.75)
        stroke(f,X,Y,a,rng.uniform(62,92),rng.uniform(24,34),(t,g,.2),.8); stroke(f,X+5,Y,a,rng.uniform(46,60),9,(t*.88,g,.2),.8)
    out(13,f,np.full((M,M),.5,np.float32))
if __name__=='__main__':
    if 'leafy' in sys.argv or len(sys.argv)<2: leafy()
    if 'layers' in sys.argv or len(sys.argv)<2: layers()
    if 'leaves' in sys.argv or len(sys.argv)<2: leaves()
    a=[cv2.resize(cv2.imread(f'{OUT}/a{i:02d}.png')[:, :],(300,300)) for i in range(13)]+[np.zeros((300,300,3),np.uint8)]; cv2.imwrite('/tmp/layers.png',np.vstack([np.hstack(a[:7]),np.hstack(a[7:14])]))
    L=[]
    for k in ('olive','broad','sakura','pine','cypress','lavender','poppy','daisy'): i=cv2.imread(f'{OUT}/leaf_{k}.png',-1).astype(np.float32); al=i[...,3:]/255; L.append(cv2.resize((i[...,:3]*al+np.array([200,170,120])*(1-al)).astype(np.uint8),(260,260)))
    cv2.imwrite('/tmp/leaves.png',np.hstack(L))
