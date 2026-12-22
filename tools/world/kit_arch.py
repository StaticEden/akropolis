"""Architecture kits. blender -b --python-exit-code 1 --python kit_arch.py -- [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
pi=math.pi
def grad(c,k): return tuple(v*k for v in c)
# ---------- shared parts ----------
def column(b,x,y,h,r,fl=16,broken=None,base=True,col=None):
    """original order: torus base, fluted entasis shaft, collar of upright leaves, chamfered abacus"""
    col=col or P['marble']; b.push(T(x,y,0)); z0=0
    if base:
        b.box((0,0,.11*r*2),(r*2.7,r*2.7,.22*r*2),P['marble2'],ch=.03); z0=.22*r*2
        b.lathe([(r*1.28,z0),(r*1.34,z0+r*.12),(r*1.28,z0+r*.26),(r*1.10,z0+r*.32),(r*1.16,z0+r*.42),(r*1.02,z0+r*.52)],20,col); z0+=r*.50
    top=h-r*1.55 if broken is None else broken; ring=[]; n=6 if broken is None else 4
    V=[];F=[];seg=fl*3
    for i in range(n+1):
        t=i/n; z=z0+(top-z0)*t; rr=r*(1-.16*t+.03*math.sin(t*pi))
        for k in range(seg):
            a=2*pi*k/seg; q=rr*(1 if k%3==0 else .915); zz=z
            if broken is not None and i==n: zz+=r*(.55*math.sin(a+x)+.3*math.sin(3*a+y)); 
            V.append((math.cos(a)*q,math.sin(a)*q,zz))
    for i in range(n):
        for k in range(seg): k2=(k+1)%seg; F.append((i*seg+k,i*seg+k2,(i+1)*seg+k2,(i+1)*seg+k))
    if broken is not None: V.append((0,0,top-r*.25)); c=len(V)-1; F+=[(n*seg+k,n*seg+(k+1)%seg,c) for k in range(seg)]
    b.add(V,F,col,MARBLE,30)
    if broken is None:
        rt=r*.84; b.lathe([(rt,top),(rt*1.12,top+r*.06),(rt*1.12,top+r*.14),(rt,top+r*.2)],20,P['gold'],METAL)
        b.lathe([(rt*.98,top+r*.18),(rt*1.02,top+r*.6),(rt*1.35,top+r*1.0),(rt*1.62,top+r*1.18),(rt*1.5,top+r*1.24)],20,col)
        for k in range(8):
            a=2*pi*k/8; b.push(RZ(a)@T(rt*1.03,0,top+r*.2)); w=r*.27; H=r*.92
            b.add([(0,-w*.7,0),(0,w*.7,0),(.05*r,w,H*.55),(.05*r,-w,H*.55),(.34*r,w*.5,H*.9),(.34*r,-w*.5,H*.9),(.52*r,0,H*.86),(.10*r,0,0),(.17*r,0,H*.55)],[(0,7,8,3),(7,1,2,8),(3,8,4,5),(8,2,4),(5,4,6)],P['white'],MARBLE,30); b.pop()
        b.box((0,0,h-r*.17),(r*2.75,r*2.75,r*.34),P['marble'],ch=.05)
    b.pop()
def tiles(b,w,run,rise,M,sp=.42,row=.62,cols=(P['terra'],P['terra2'],P['terra3']),end=True):
    """barrel tiles on a slope: x along eave (width w), going back (+y) by run and up by rise"""
    L=math.hypot(run,rise); a=math.atan2(rise,run); b.push(M@rot(a,0,0)); n=max(2,round(w/sp)); sp=w/n; nr=max(2,round(L/row)); row=L/nr; r=sp*.5
    b.box((0,L/2,-.03),(w,L,.06),grad(P['terra2'],.62),TERRA,.01)
    for i in range(n):
        x=-w/2+sp*(i+.5); jx=b.r.uniform(-.012,.012)
        for j in range(nr):
            c=J(cols[b.r.randrange(3) if b.r.random()<.5 else 0],b.r,.12); y0=j*row-.05; y1=y0+row*1.12; lift=.035; V=[]
            for (yy,rr,zz) in ((y0,r*.86,lift),(y1,r*.70,-.0)):
                for k in range(5): t=pi*k/4; V.append((x+jx+math.cos(t)*rr,yy,zz+math.sin(t)*rr*.72))
            for k in range(5): t=pi*k/4; V.append((x+jx+math.cos(t)*r*.60,y0,lift+math.sin(t)*r*.72*.55))
            F=[(k+1,k,5+k,6+k) for k in range(4)]; 
            if j==0 or True: F+=[(k,k+1,11+k,10+k) for k in range(4)]
            b.add(V,F,c,TERRA,50)
    b.pop()
def ridge(b,p0,p1,r=.17):
    p0,p1=Vector(p0),Vector(p1); L=(p1-p0).length; n=max(2,round(L/.55)); d=(p1-p0).normalized(); q=d.to_track_quat('Y','Z').to_matrix().to_4x4()
    for i in range(n):
        b.push(T(*(p0+d*(L*i/n)))@q); l=L/n*1.12; V=[]
        for y,rr in ((0,r*1.1),(l,r*.92)):
            for k in range(6): t=-.25+(pi+.5)*k/5; V.append((math.cos(t)*rr,y,math.sin(t)*rr*.9))
        b.add(V,[(k+1,k,6+k,7+k) for k in range(5)]+[tuple(range(5,-1,-1))[::-1]],J(P['terra'],b.r,.1),TERRA,50); b.pop()
def window(b,x,z,w,h,yf,shut=P['teal'],lit=False,arch=False,box=False,open_=1.0):
    b.push(T(x,yf,z)); t=.11
    b.box((0,-.015,h/2),(w,.03,h),(P['glow'] if lit else P['dark']),PLAIN,.005,slot='Glow' if lit else 'Solid',par=.6)
    b.box((0,-.05,h/2),(.05,.06,h),P['wood2'],WOOD,.01); b.box((0,-.05,h*.55),(w,.06,.05),P['wood2'],WOODH,.01)
    for s in (-1,1): b.box((s*(w/2+t/2),-.06,h/2),(t,.14,h),P['marble2'],ch=.02)
    b.box((0,-.08,-.06),(w+t*3.2,.24,.12),P['marble2'],ch=.03)
    b.box((0,-.08,h+.08),(w+t*2.8,.20,.16),P['marble2'],ch=.03)
    if arch: b.prism([(-(w/2+t*1.6),0),((w/2+t*1.6),0),(0,.32)],.2,P['marble2'],ch=.03,M=T(0,-.09,h+.16))
    if shut:
        for s in (-1,1):
            a=open_*b.r.uniform(.85,1.0)*pi*.93; b.push(T(s*(w/2+t*.8),-.13,0)@RZ(s*(pi-a) if s>0 else -(pi-a))@T(s*w/4,0,0)); sw=w/2
            b.box((0,0,h/2),(sw,.045,h*.99),shut,WOOD,.012); 
            for k in range(int(h/.17)): b.box((0,-.03,.12+k*.17),(sw*.72,.035,.05),grad(shut,1.18),WOODH,.008,r=rot(.5,0,0))
            b.pop()
    if box:
        b.box((0,-.28,-.10),(w*1.05,.26,.22),P['terra'],TERRA,.03); flowers(b,(0,-.28,.02),w*.95,.2)
    b.pop()
def flowers(b,c,w,d,n=None,sc=1.0):
    n=n or max(3,int(w/.16))
    for i in range(n):
        x=c[0]+b.r.uniform(-w/2,w/2); y=c[1]+b.r.uniform(-d/2,d/2); s=.22*sc*b.r.uniform(.8,1.2); a=b.r.uniform(0,pi)
        for k in (0,1.57): b.card((x,y,c[2]+s*.8),(math.cos(a+k)*s,math.sin(a+k)*s,0),(0,0,s),slot=b_choice(b,['Leaf_poppy','Leaf_lavender']),nrm=lambda v:(0,-.4,1))
def b_choice(b,l): return l[b.r.randrange(len(l))]
def door(b,x,yf,w,h,col,arch=True,steps=0):
    b.push(T(x,yf,0)); t=.18
    for s in (-1,1): b.box((s*(w/2+t/2),-.09,h/2),(t,.22,h),P['marble2'],ch=.03)
    b.box((0,-.03,h/2),(w,.06,h),col,WOOD,.01)
    for k in range(4): b.box((-w/2+w*(k+.5)/4,-.065,h/2),(w/4-.03,.04,h-.08),J(col,b.r,.12),WOOD,.012)
    for z in (h*.22,h*.75): b.box((0,-.10,z),(w*.96,.03,.09),P['iron'],METAL,.01)
    b.lathe([(.0,-.03),(.055,-.02),(.055,.02),(0,.03)],8,P['gold'],METAL,c=(w*.33,-.13,h*.48),r=rot(pi/2))
    b.box((0,-.10,h+.12),(w+t*2.8,.30,.24),P['marble2'],ch=.04)
    if arch: b.prism([(-(w/2+t*1.5),0),((w/2+t*1.5),0),(0,.42)],.26,P['marble'],ch=.035,M=T(0,-.1,h+.24))
    b.pop()
def awning(b,x,y,z,w,d,c1,c2,drop=.55,poles=True,scal=.22):
    n=max(4,round(w/.45)); 
    def f(u,v): 
        yy=-d*min(v/.85,1); zz=-drop*min(v/.85,1)-.10*math.sin(min(v/.85,1)*pi)
        if v>.85: zz-=scal*(v-.85)/.15*(1.0 if (int(u*n*2+.001)%2) else .55)
        return (x+(u-.5)*w,y+yy-(.02 if v>.85 else 0),z+zz)
    b.sheet(f,n*2,7,c1,cols=lambda u,v:(c1 if int(min(u,.999)*n)%2 else c2),sway=lambda u,v:(max(0,v-.2))*.5)
    if poles:
        for s in (-1,1): b.tube([(x+s*w*.47,y-d*.97,0 if poles is True else poles),(x+s*w*.47,y-d*.97,z-drop+.02)],.045,8,P['wood'],WOOD)
        b.tube([(x-w*.5,y-d*.97,z-drop+.02),(x+w*.5,y-d*.97,z-drop+.02)],.035,6,P['wood'],WOODH)
def baluster_prof(h,r=.075): return [(r*.9,0),(r*.9,h*.08),(r*.5,h*.14),(r*.95,h*.34),(r*.75,h*.5),(r*.42,h*.8),(r*.8,h*.88),(r*.8,h)]
def balustrade(b,x0,x1,y,z,h=.95,rail=P['marble'],posts=True,sp=.30):
    L=x1-x0; n=max(1,round(L/sp)); 
    b.box(((x0+x1)/2,y,z+.06),(L,.24,.12),P['marble2'],ch=.02); b.box(((x0+x1)/2,y,z+h),(L+.06,.28,.13),rail,ch=.035)
    for i in range(n): b.lathe(baluster_prof(h-.18),8,P['marble'],c=(x0+L*(i+.5)/n,y,z+.12))
    if posts:
        for x in (x0,x1): b.box((x,y,z+h/2+.06),(.30,.30,h+.14),P['marble'],ch=.03)
def balcony(b,x,yf,z,w,d,kind='stone'):
    b.box((x,yf-d/2,z-.08),(w,d,.16),P['marble2'],ch=.04)
    for s in (-1,1): b.prism([(0,0),(0,-.5),(.12,-.5),(.55,-.10),(.6,0)],.16,P['marble2'],ch=.02,M=T(x+s*w*.36,yf,z-.16)@RZ(-pi/2))
    if kind=='stone': balustrade(b,x-w/2+.15,x+w/2-.15,yf-d+.15,z,.8)
    else:
        for i in range(int(w/.14)): b.tube([(x-w/2+.08+i*.14,yf-d+.08,z),(x-w/2+.08+i*.14,yf-d+.08,z+.85)],.014,4,P['iron'],METAL,caps=False)
        b.box((x,yf-d+.08,z+.88),(w,.07,.05),P['wood2'],WOODH,.012)
    for s in (-1,1): b.box((x+s*(w/2-.06),yf-d/2,z+.86),(.08,d,.07),P['wood2'] if kind!='stone' else P['marble'],WOOD if kind!='stone' else MARBLE,.015); 
    for s in (-1,1):
        for i in range(int(d/.2)): b.tube([(x+s*(w/2-.06),yf-.12-i*.2,z),(x+s*(w/2-.06),yf-.12-i*.2,z+.85)],.016,4,P['iron'],METAL,caps=False)
    b.lathe([(.0,0),(.12,0),(.17,.24),(.14,.26)],10,P['terra'],TERRA,c=(x+w*.32,yf-d*.45,z)); flowers(b,(x+w*.32,yf-d*.45,z+.22),.25,.25,4)
def wallbox(b,w,d,z0,z1,col,y=0,x=0): b.box((x,y,(z0+z1)/2),(w,d,z1-z0),col,PLASTER,.05)
def quoins(b,w,d,z0,z1):
    n=int((z1-z0)/.42)
    for sx in (-1,1):
        for i in range(n): l=.42 if i%2 else .28; b.box((sx*(w/2-l/2+.03),-(d/2-.13+.03),z0+.21+i*(z1-z0)/n),(l,.32,(z1-z0)/n-.03),J(P['marble2'],b.r,.05),MARBLE,.025)
def gable_roof(b,w,d,z,rise,ov=.45,side=False,x=0,y=0,wallc=None):
    """ridge along x (eaves front/back)"""
    b.push(T(x,y,z)); W=w+ov*2 if not side else w; D=d/2+ov
    k=rise*(D/(d/2)); z0=rise-k
    for s in (0,1): tiles(b,W,D,k,RZ(pi*s)@T(0,-D,z0+.06))
    ridge(b,(-W/2,0,rise+.10),(W/2,0,rise+.10))
    if wallc:
        for sx in (-1,1): b.prism([(-d/2,0),(d/2,0),(0,rise)],.12,wallc,PLASTER,.01,M=T(sx*(w/2-.06),0,-.02)@RZ(pi/2))
        for sx in (-1,1):
            for s in (-1,1): L=math.hypot(D,k); b.box((sx*(W/2-.05),s*D/2,(z0+rise)/2-.05),(.10,L,.2),P['wood'],WOODH,.02,r=rot(-s*math.atan2(k,D),0,0))
    n=int(W/.7)
    for s in (-1,1):
        for i in range(n+1): b.box((-W/2+.1+(W-.2)*i/n,s*(d/2+ov*.45),z0+.06),(.10,ov*1.2,.12),P['wood2'],WOODH,.015,r=rot(-s*math.atan2(k,D),0,0))
    b.pop()
def hip_roof(b,w,d,z,rise,ov=.45):
    W,D=w+ov*2,d+ov*2; h=D/2; k=rise
    # four slopes as clipped tile fields
    def field(width,run,M,top):
        L=math.hypot(run,k); a=math.atan2(k,run); n=max(2,round(width/.42)); sp=width/n; nr=max(2,round(L/.62)); row=L/nr; r=sp*.5; b.push(M@rot(a,0,0))
        b.add([(-width/2,0,-.02),(width/2,0,-.02),(top/2,L,-.02),(-top/2,L,-.02)] if top>.01 else [(-width/2,0,-.02),(width/2,0,-.02),(0,L,-.02)],[(0,1,2,3)] if top>.01 else [(0,1,2)],grad(P['terra2'],.62),TERRA)
        for i in range(n):
            x=-width/2+sp*(i+.5); lim=L if abs(x)<=top/2 else L*(width/2-abs(x))/max((width-top)/2,.01)
            for j in range(nr):
                y0=j*row-.05; y1=min(y0+row*1.12,lim)
                if y1-y0<.12: continue
                c=J(P[b_choice(b,['terra','terra','terra2','terra3'])],b.r,.12); V=[]
                for (yy,rr,zz) in ((y0,r*.86,.035),(y1,r*.70,0)):
                    for q in range(5): t=pi*q/4; V.append((x+math.cos(t)*rr,yy,zz+math.sin(t)*rr*.72))
                for q in range(5): t=pi*q/4; V.append((x+math.cos(t)*r*.6,y0,.035+math.sin(t)*r*.4))
                b.add(V,[(q+1,q,5+q,6+q) for q in range(4)]+[(q,q+1,11+q,10+q) for q in range(4)],c,TERRA,50)
        b.pop()
    top=max(W-D,.0)
    for s in (0,1): field(W,D/2,T(0,0,z)@RZ(pi*s)@T(0,-D/2,.05),top); field(D,D/2,T(0,0,z)@RZ(pi/2+pi*s)@T(0,-W/2,.05),0)
    zt=z+k+.1
    if top>.1: ridge(b,(-top/2,0,zt),(top/2,0,zt))
    for sx in (-1,1):
        for sy in (-1,1): ridge(b,(sx*W/2,sy*D/2,z+.12),(sx*top/2,0,zt),.15)
    b.box((0,0,z-.02),(W-.1,D-.1,.12),P['wood2'],WOODH,.02)
def flat_roof(b,w,d,z,col,perg=True):
    b.box((0,0,z+.06),(w+.3,d+.3,.16),P['marble2'],ch=.04); b.box((0,0,z+.15),(w-.4,d-.4,.04),P['terra3'],TERRA,.01)
    for s in (-1,1): b.box((0,s*(d/2-.1),z+.45),(w,.22,.7),col,PLASTER,.04); b.box((s*(w/2-.1),0,z+.45),(.22,d-.4,.7),col,PLASTER,.04); b.box((0,s*(d/2-.1),z+.83),(w+.08,.32,.1),P['terra'],TERRA,.03); b.box((s*(w/2-.1),0,z+.83),(.32,d,.1),P['terra'],TERRA,.03)
    if perg:
        for sx in (-1,1):
            for sy in (-1,1): b.tube([(sx*w*.32,sy*d*.28,z),(sx*w*.32,sy*d*.28,z+2.5)],.07,8,P['wood'],WOOD)
        for sy in (-1,1): b.box((0,sy*d*.28,z+2.55),(w*.8,.12,.14),P['wood'],WOODH,.02)
        for i in range(7): b.box((-w*.36+i*w*.12,0,z+2.67),(.08,d*.74,.1),P['wood3'],WOOD,.015)
        for i in range(34):
            x,y=b.r.uniform(-w*.38,w*.38),b.r.uniform(-d*.34,d*.34); s=b.r.uniform(.35,.6); a=b.r.uniform(0,6.3); b.card((x,y,z+2.8+b.r.uniform(-.12,.2)),(math.cos(a)*s,math.sin(a)*s,b.r.uniform(-.1,.1)),(-math.sin(a)*s,math.cos(a)*s,b.r.uniform(-.15,.15)),slot='Leaf_ivy',nrm=lambda v:(v.x*.1,v.y*.1,1))
def chimney(b,x,y,z): b.box((x,y,z+.5),(.55,.55,1.3),P['cream'],PLASTER,.04); b.box((x,y,z+1.2),(.75,.75,.14),P['terra'],TERRA,.03); b.lathe([(.16,0),(.2,.35),(.12,.45)],10,P['terra2'],TERRA,c=(x,y,z+1.27))
# ---------- houses ----------
def house(seed,w,d,fl,col,roof='gable',shut=P['teal'],bal=None,awn=None,ext=False,dado=None,stone=None):
    b=B(seed); r=b.r; fh=3.0; pl=.35; H=pl+fl*fh; yf=-d/2
    b.box((0,0,pl/2-.4),(w+.16,d+.16,pl+.8),P['marble3'],ROCK,.05); wallbox(b,w,d,pl-.05,H,col)
    if stone: b.box((0,0,pl+fh/2),(w+.07,d+.07,fh-.02),P[stone],ASHLAR,.03)
    if dado: b.box((0,0,pl+.55),(w+.05,d+.05,1.1),dado,PLASTER,.03); b.box((0,0,pl+1.13),(w+.10,d+.10,.08),P['marble2'],ch=.02)
    quoins(b,w,d,pl,H)
    for f in range(1,fl): b.box((0,0,pl+f*fh),(w+.18,d+.18,.16),P['marble2'],ch=.04)
    b.box((0,0,H-.02),(w+.26,d+.26,.2),P['marble2'],ch=.05)
    dx=r.choice([-1,1])*w*.22; door(b,dx,yf-.02,1.15,2.35,r.choice([shut,P['wood'],P['oxblood']]),arch=r.random()<.6); b.box((dx,yf-.45,.16),(1.8,.8,.34),P['marble2'],ch=.04)
    for f in range(fl):
        z=pl+f*fh+1.0; n=max(2,int(w/2.4))
        for i in range(n):
            x=-w/2+w*(i+.5)/n
            if f==0 and abs(x-dx)<1.35: continue
            window(b,x,z,.85,1.25,yf,shut,lit=r.random()<.45,arch=(f==1 and r.random()<.35),box=r.random()<.45)
        for sx in (-1,1):   # sides
            for i in range(max(1,int(d/3.2))):
                if r.random()<.75: b.push(T(sx*w/2,-d/2+d*(i+.5)/max(1,int(d/3.2)),0)@RZ(sx*pi/2)); window(b,0,z,.75,1.15,0,shut,lit=r.random()<.35,open_=r.choice([1,1,.25])); b.pop()
        b.push(RZ(pi)); 
        for i in range(2): window(b,-w/4+i*w/2,z,.8,1.15,-d/2,shut,lit=r.random()<.3)
        b.pop()
    if bal and fl>1: balcony(b,-dx*.9,yf,pl+fh+.12,2.4,1.0,bal); b.box((-dx*.9,yf-.03,pl+fh+1.2),(1.0,.08,2.2),P['wood2'],WOOD,.02)
    if awn: awning(b,-dx*.6 if fl==1 else -dx*.8,yf,pl+2.75,w*.5,1.7,awn,P['linen'],poles=True)
    if roof=='gable': gable_roof(b,w,d,H+.05,d*.24,wallc=col); chimney(b,w*.28,d*.2,H+d*.10)
    elif roof=='hip': hip_roof(b,w,d,H+.08,d*.27); chimney(b,-w*.25,d*.22,H+d*.1)
    else: flat_roof(b,w,d,H,col)
    if ext:  # lean-to
        b.box((w/2+1.1,d*.1,1.2),(2.2,d*.7,2.4),J(col,r,.08),PLASTER,.05); tiles(b,d*.7+.3,2.5,.8,T(w/2+2.45,d*.1,2.35)@RZ(pi/2)); b.cbox((w/2+1.1,d*.1,1.5),(2.2,d*.7,3))
    # wall lamp, ivy, clutter
    b.push(T(dx+1.0,yf,2.5)); b.tube([(0,0,0),(0,-.3,.1),(0,-.35,0)],.02,5,P['iron'],METAL); b.lathe([(.05,-.34),(.11,-.3),(.13,-.08),(.03,0)],6,P['glow'],PLAIN,c=(0,-.35,0),slot='Glow',par=2.0); b.lathe([(.15,-.09),(.03,.05)],6,P['bronze'],METAL,c=(0,-.35,0)); b.pop()
    if r.random()<.7:
        s0=r.choice([-1,1])
        for i in range(60):
            z=(r.random()**1.4)*(H-1); x=s0*(w/2-.3-abs(r.gauss(0,.35+.25*(1-z/H)))); s=r.uniform(.25,.42); a=r.uniform(-.6,.6); b.card((x,yf-r.uniform(.06,.16),z+.2),(math.cos(a)*s,-.06,math.sin(a)*s),(-math.sin(a)*s,-.08,math.cos(a)*s),slot='Leaf_ivy',nrm=lambda v:(v.x*.02,-1,.4))
    b.cbox((0,0,H/2),(w+.1,d+.1,H+1)); return b
C=P
@kit
def house_a(): return house(11,7.0,6.5,2,C['white'],'gable',C['teal'],bal='iron',stone='marble2')
@kit
def house_b(): return house(12,8.5,7.0,2,C['ochre'],'hip',C['oxblood'],awn=C['red'],stone='marble3')
@kit
def house_c(): return house(13,6.0,6.0,3,C['pink'],'gable',C['olive'],bal='iron',stone='marble')
@kit
def house_d(): return house(14,7.5,7.5,1,C['white'],'flat',C['blue'],dado=C['blue'],awn=C['blue'])
@kit
def house_e(): return house(15,9.0,7.0,2,C['cream'],'gable',C['blue'],bal='stone',ext=True,stone='marble2')
@kit
def house_f(): return house(16,6.5,7.0,2,C['pale'],'flat',C['violet'],bal='iron',dado=C['oxblood'])
@kit
def house_g(): return house(17,10.0,8.0,3,C['cream'],'hip',C['teal'],bal='stone',awn=C['saffron'],stone='marble2')
@kit
def house_h(): return house(18,6.0,5.5,1,C['ochre'],'gable',C['teal'],ext=True)
@kit
def tavern():
    b=house(21,13.0,9.0,2,C['cream'],'gable',C['oxblood'],stone='marble2'); b.col=[]; yf=-4.5
    b.box((0,yf-2.2,.25),(13,4.4,.5),P['marble2'],ch=.05)   # terrace, 0.5 high
    b.push(T(0,yf-4.75,0)); 
    for i in range(3): b.box((0,.35-i*.35,.21-i*.14),(6,.36,.42-i*.12),P['marble'],ch=.03)
    b.pop()
    for x in (-6.1,-3.4,3.4,6.1): column(b,x,yf-4.0,3.5,.24,12)
    b.box((0,yf-4.0,3.62),(13,.5,.28),P['marble'],ch=.05); tiles(b,13.4,4.6,1.1,T(0,yf-4.5,3.7))
    # sign: an amphora with a very satisfied face
    b.push(T(0,yf-4.35,4.05)); b.box((0,0,.45),(5.2,.14,.95),P['wood2'],WOODH,.04); b.box((0,-.05,.45),(4.9,.1,.75),P['teal'],WOODH,.03); b.text('THE LEAKY AMPHORA',.42,T(0,-.12,.45),P['gold'],METAL); b.pop()
    for x,y in ((-4.6,-2.2),(4.4,-2.4),(5.2,-1.2)):
        b.push(T(x,yf+y,.5)); b.lathe([(.05,.0),(.32,0),(.08,.08),(.06,.68),(.0,.7)],10,P['wood2'],WOOD); b.lathe([(0,.70),(.55,.70),(.57,.74),(.55,.78),(0,.78)],14,P['wood3'],WOOD); b.lathe([(0,.78),(.05,.78),(.06,.9),(.055,.9),(0,.86)],8,P['terra'],TERRA,c=(.2,.1,0))
        for a in (0,2.2,4.1): b.lathe([(.16,0),(.13,.38),(.2,.4),(.2,.45),(0,.45)],9,P['wood'],WOOD,c=(math.cos(a)*.85,math.sin(a)*.85,0))
        b.pop(); b.ccyl((x,yf+y,.9),.6,.8)
    for i in range(4): barrel(b,-6.0+i*.02,yf-.7-i*.75 if i<3 else yf-1.4,.5 if i<3 else 1.32)
    b.box((0,yf-.03,1.75),(2.0,.1,2.6),P['glow'],PLAIN,.02,slot='Glow',par=.8)
    for s in (-1,1): b.push(T(s*1.0,yf-.1,.5)@RZ(s*-2.0 if s<0 else 2.0-pi+pi)@T(0,0,0)); b.pop(); b.box((s*1.55,yf-.12,1.75),(1.0,.08,2.5),P['oxblood'],WOOD,.02)
    b.cbox((0,0,4),(13.1,9.1,8)); b.cbox((0,yf-2.2,.25),(13,4.4,.5)); ramp(b,0,yf-4.4,6.0,1.05,.5)
    for x in (-6.1,-3.4,3.4,6.1): b.ccyl((x,yf-4.0,2),.3,4)
    b.ccyl((-6.0,yf-1.4,1.1),.45,1.4); return b
def barrel(b,x,y,z,s=1.0,lie=False):
    M=T(x,y,z)@Matrix.Scale(s,4); 
    if lie: M=M@T(0,0,.34)@rot(pi/2)@T(0,0,-.4)
    b.push(M); pr=[(.27,0),(.33,.2),(.355,.4),(.33,.6),(.27,.8)]
    b.lathe(pr,14,P['wood'],WOOD,fn=lambda a,i:1); b.lathe([(.0,.77),(.26,.77)][::-1],14,P['wood3'],WOOD); 
    for z0,rr in ((.13,.315),(.40,.362),(.67,.315)): b.lathe([(rr,z0-.03),(rr+.012,z0-.03),(rr+.012,z0+.03),(rr,z0+.03)],14,P['iron'],METAL)
    b.pop()
def ramp(b,x,ytop,w,run,rise,z=0,yaw=0):
    """ramp collider descending toward -y from (x,ytop,z+rise)"""
    L=math.hypot(run,rise); a=math.atan2(rise,run); th=.6
    cy=ytop-run/2+math.sin(a)*th/2*1.0; cz=z+rise/2-math.cos(a)*th/2; b.cbox((x,cy,cz),(w,L+.02,th),yaw,a)
# ---------- temple ----------
@kit
def temple():
    b=B(5); W,D=21.0,33.0; st=1.35; h=10.0; r=.72; m=b
    for i in range(3): g=(2-i)*.55; b.box((0,0,st*(i+.5)/3-(.3 if i==0 else 0)),(W+g*2,D+g*2,st/3+(.6 if i==0 else 0)),J(P['marble'],b.r,.05),ch=.05)
    b.box((0,0,st+.01),(W-3.6,D-3.6,.03),P['marble3'],PAVE,.005)
    xs=[-W/2+1.2+i*(W-2.4)/5 for i in range(6)]; ys=[-D/2+1.2+i*(D-2.4)/9 for i in range(10)]
    b.push(T(0,0,st))
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):
            if i in (0,5) or j in (0,9): column(b,x,y,h,r,14); b.ccyl((x,y,h/2),r*1.15,h)
    b.pop(); zt=st+h
    def beam(z,hh,ov,col,kind=MARBLE,ch=.06):
        for s in (-1,1): b.box((0,s*(D/2-1.2),z+hh/2),(W-2.4+1.5+ov*2,1.5+ov*2,hh),col,kind,ch); b.box((s*(W/2-1.2),0,z+hh/2),(1.5+ov*2,D-2.4-1.5,hh),col,kind,ch)
    beam(zt,.95,0,P['marble']); beam(zt+.95,.14,.10,P['gold'],METAL,.03); beam(zt+1.09,1.05,-.04,P['blue'],PLASTER,.02); beam(zt+2.14,.32,.42,P['marble'])
    # triglyphs and rosettes
    def frieze(L,M):
        n=int(L/1.15); n+=1-n%2; b.push(M)
        for i in range(n+1):
            x=-L/2+L*i/n
            for k in (-1,0,1): b.box((x+k*.155,-.05,.52),(.12,.14,.98),P['marble'],ch=.03)
            b.box((x,-.07,1.0),(.56,.2,.1),P['white'],ch=.02)
            if i<n: 
                xc=x+L/n/2; b.lathe([(.27,0),(.24,.06),(.09,.03),(.07,.10),(0,.12)],12,P['gold'],METAL,c=(xc,.03,.52),r=rot(pi/2),fn=lambda a,i:1+.14*math.cos(6*a) if i<2 else 1)
            for k in range(3): b.box((-L/2+L*(i+k/3)/n,-.28,1.02+.03),(.17,.30,.14),P['marble2'],ch=.02)
        b.pop()
    fx,fy=W/2-1.2+.71,D/2-1.2+.71
    frieze(fx*2-.3,T(0,-fy,zt+1.09)); frieze(fx*2-.3,T(0,fy,zt+1.09)@RZ(pi)); frieze(fy*2-.3,T(fx,0,zt+1.09)@RZ(pi/2)); frieze(fy*2-.3,T(-fx,0,zt+1.09)@RZ(-pi/2))
    ze=zt+2.46; HW=W/2-.1; rise=3.3
    for s in (-1,1):   # pediments
        y=s*(D/2-1.0); b.prism([(-HW+.6,0),(HW-.6,0),(0,rise-.35)],.5,P['blue'],PLASTER,.02,M=T(0,y,ze))
        for t in (-1,1):
            L=math.hypot(HW+.45,rise+.15); b.box((t*(HW+.45)/2,y-s*.1+s*.35,ze+rise/2+.1),(L,1.3,.36),P['marble'],ch=.07,r=rot(0,t*math.atan2(rise+.15,HW+.45),0)); b.box((t*(HW+.2)/2,y+s*.62,ze+rise/2-.18),(L-.6,.5,.10),P['gold'],METAL,ch=.02,r=rot(0,t*math.atan2(rise+.15,HW+.45),0))
        b.push(T(0,y,ze)@RZ(0 if s<0 else pi)@T(0,-.3,0))   # relief: sun over waves, two very relaxed goats
        b.lathe([(.78,0),(.72,.14),(.5,.2),(0,.26)],20,P['gold'],METAL,c=(0,0,1.15),r=rot(pi/2))
        for k in range(16): a=2*pi*k/16; b.box((math.cos(a)*1.12,-.06,1.15+math.sin(a)*1.12),(.5 if k%2 else .3,.10,.10),P['gold'],METAL,.03,r=rot(0,-a,0))
        for t in (-1,1):
            for k in range(6): x=t*(2.0+k*1.05); b.tube([(x-.5,-.05,.18),(x-.2,-.1,.42),(x+.15,-.1,.50),(x+.4,-.1,.34),(x+.3,-.1,.20)],[.05,.09,.10,.07,.03],7,P['marble'],MARBLE)
            b.push(T(t*3.4,-.12,.72)@Matrix.Scale(t,4,(1,0,0)));  # goat
            b.tube([(-.75,0,.05),(-.3,0,.22),(.35,0,.20),(.75,0,.40),(.95,0,.75)],[.16,.27,.27,.20,.13],9,P['white']); b.tube([(.93,-.02,.78),(1.18,-.02,.74),(1.32,-.02,.62)],[.15,.12,.07],8,P['white'])
            for k in (-.5,-.3,.35,.55): b.tube([(k,-.03,.1),(k+.3,-.05,-.12),(k+.05,-.05,-.22)],[.08,.06,.05],6,P['white'])
            for k in (0,.06): b.tube([(.95,-.02-k,.9),(.88,-.02-k,1.15),(.68,-.02-k,1.25)],[.05,.04,.01],6,P['gold'],METAL)
            b.pop()
        b.pop()
        for x,z in ((0,ze+rise+.25),(-HW-.3,ze+.35),(HW+.3,ze+.35)):  # acroteria: bronze sails
            b.push(T(x,y,z)); b.lathe([(.3,0),(.3,.2),(.18,.26)],10,P['marble']); 
            for k in range(5): a=(k-2)*.42; b.tube([(0,0,.2),(math.sin(a)*.5,0,.2+math.cos(a)*.6),(math.sin(a)*.95,0,.25+math.cos(a)*1.05)],[.05,.13,.02],6,P['gold'],METAL)
            b.pop()
    a=math.atan2(rise,HW); 
    for s in (0,1): tiles(b,D-1.2,HW+.5,rise+.22,RZ(pi/2+pi*s)@T(0,-HW-.5,ze+.22),.62,.95,cols=(P['terra'],P['terra2'],P['terra3']))
    ridge(b,(0,-D/2+.6,ze+rise+.45),(0,D/2-.6,ze+rise+.45),.26)
    # cella with an open door
    cw,cl=W-6.6,D-9.0; ch_=h+.2; b.push(T(0,.6,st))
    for s in (-1,1): b.box((s*(cw/2-.35),0,ch_/2),(.7,cl,ch_),P['marble2'],ch=.05); b.cbox((s*(cw/2-.35),0,ch_/2),(.7,cl,ch_))
    b.box((0,cl/2-.35,ch_/2),(cw,.7,ch_),P['marble2'],ch=.05); b.cbox((0,cl/2-.35,ch_/2),(cw,.7,ch_))
    dw,dh=4.6,7.0; sw=(cw-dw)/2
    for s in (-1,1): b.box((s*(dw/2+sw/2),-cl/2+.35,ch_/2),(sw,.7,ch_),P['marble2'],ch=.05); b.cbox((s*(dw/2+sw/2),-cl/2+.35,ch_/2),(sw,.7,ch_)); b.box((s*(dw/2+.2),-cl/2+.25,dh/2),(.45,1.1,dh),P['marble'],ch=.05)
    b.box((0,-cl/2+.35,(dh+ch_)/2),(dw,.7,ch_-dh),P['marble2'],ch=.05); b.box((0,-cl/2+.2,dh+.3),(dw+1.6,1.2,.6),P['marble'],ch=.08); b.box((0,-cl/2-.05,dh+.3),(dw+.8,1.0,.12),P['gold'],METAL,.03)
    for s in (-1,1):   # bronze doors, folded open inward
        b.push(T(s*(dw/2+.02),-cl/2+.9,0)@RZ(s*1.35)@T(-s*1.1 if False else 0,0,0)); 
        b.box((0,1.1 if False else 0,dh/2),(.02,.02,dh),P['bronze2'],METAL,.005); b.pop()
        b.box((s*(dw/2-.02),-cl/2+1.75,dh/2),(.16,2.1,dh-.1),P['bronze'],METAL,.03)
        for k in range(4):
            for q in (-.5,.5): b.box((s*(dw/2-.12),-cl/2+1.75+q,.95+k*1.65),(.08,.78,1.35),P['bronze2'],METAL,.03); b.lathe([(.14,0),(.1,.07),(0,.09)],8,P['gold'],METAL,c=(s*(dw/2-.16),-cl/2+1.75+q,.95+k*1.65),r=rot(0,-s*pi/2,0))
    b.box((0,0,ch_+.02),(cw,cl,.25),P['wood2'],WOODH,.02)
    for k in range(9): b.box((0,-cl/2+1.6+k*(cl-3)/8,ch_-.2),(cw-1.4,.35,.35),P['wood'],WOODH,.04)
    b.box((0,-2,.02),(3.0,cl-7,.03),P['oxblood'],CLOTH,.01); 
    for s in (-1,1): b.box((s*1.42,-2,.035),(.12,cl-7,.02),P['gold'],CLOTH,.005)
    # inside: giant bronze owl? no - a colossal lyre-bearing sun disc on a dais
    b.box((0,cl/2-3.2,.35),(6.0,4.0,.7),P['marble'],ch=.06); b.cbox((0,cl/2-3.2,.35),(6,4,.7)); b.box((0,cl/2-3.0,.95),(3.6,2.4,.5),P['marble'],ch=.06); b.cbox((0,cl/2-3,2.5),(3.4,2.2,4))
    b.lathe([(1.9,-.12),(2.0,0),(1.9,.12),(1.6,.16),(1.5,.06),(0,.06)],32,P['gold'],METAL,c=(0,cl/2-2.6,4.3),r=rot(pi/2)); b.lathe([(1.35,0),(1.2,.10),(0,.22)],28,P['glow'],PLAIN,c=(0,cl/2-2.75,4.3),r=rot(pi/2),slot='Glow',par=1.6)
    for k in range(12): an=2*pi*k/12; b.tube([(math.cos(an)*1.9,cl/2-2.6,4.3+math.sin(an)*1.9),(math.cos(an)*2.5,cl/2-2.6,4.3+math.sin(an)*2.5),(math.cos(an+.12)*(3.1 if k%2 else 2.8),cl/2-2.6,4.3+math.sin(an+.12)*(3.1 if k%2 else 2.8))],[.13,.16,.01],6,P['gold'],METAL)
    b.tube([(0,cl/2-2.6,1.1),(0,cl/2-2.6,2.3)],[.35,.2],10,P['bronze'],METAL)
    for s in (-1,1):
        for y in (-cl/2+4.5,0,cl/2-5): brazier(b,s*(cw/2-1.7),y,0); b.ccyl((s*(cw/2-1.7),y,.7),.45,1.4)
    b.pop()
    b.cbox((0,0,st/2-.3),(W+.5,D+.5,st+.6)); ramp(b,0,-D/2-.2,W-1,1.9,st); b.push(RZ(pi)); ramp(b,0,-D/2-.2,W-1,1.9,st); b.pop()
    for s in (1,-1): b.push(RZ(s*pi/2)); ramp(b,0,-W/2-.2,D-1,1.9,st); b.pop()
    b.push(T(0,-D/2-.3,0)); 
    for i in range(6): b.box((0,-1.55+i*.29,(i+1)*st/7/1.0/2),(6,.3,(i+1)*st/7),P['white'],ch=.025)
    b.pop(); return b
def brazier(b,x,y,z,s=1.0):
    b.push(T(x,y,z)@Matrix.Scale(s,4)); b.lathe([(.32,0),(.30,.06),(.08,.14),(.055,.7),(.09,.82),(.16,.9),(.42,1.02),(.48,1.18),(.44,1.18),(.36,1.06),(0,1.04)],14,P['bronze'],METAL)
    for k in range(3): a=k*2.1; b.tube([(math.cos(a)*.3,math.sin(a)*.3,0),(math.cos(a)*.12,math.sin(a)*.12,.45),(math.cos(a)*.32,math.sin(a)*.32,1.0)],.025,6,P['bronze2'],METAL)
    b.lathe([(.36,1.10),(.24,1.22),(0,1.27)],10,P['glow'],PLAIN,slot='Glow',par=2.5,fn=lambda a,i:1+.12*math.sin(5*a)); b.pop()
@kit
def brazier_a(): b=B(); brazier(b,0,0,0); b.ccyl((0,0,.6),.42,1.2); return b
# ---------- walls, gates ----------
def ashlar(b,w,d,z0,z1,col=None,row=.75,y=0,x=0,ch=.035,jit=.05,lenr=(1.0,1.9)):
    """coursed stone facing on front/back of a core"""
    col=col or P['marble2']; b.box((x,y,(z0+z1)/2),(w-.06,d-.10,z1-z0),grad(col,.55),MARBLE,.02); n=max(1,round((z1-z0)/row)); hh=(z1-z0)/n
    for i in range(n):
        for s in (-1,1):
            q=-w/2-(.6 if i%2 else 0)
            while q<w/2-.05:
                l=b.r.uniform(*lenr); a,e=max(q,-w/2),min(q+l,w/2)
                if w/2-e<.35: e=w/2
                if e-a>.12: b.box((x+(a+e)/2,y+s*(d/2-.12+b.r.uniform(-.015,.015)),z0+hh*(i+.5)),(e-a-.02,.26,hh-.02),J(col,b.r,jit),MARBLE,ch)
                q=e if e==w/2 else q+l
def merlons(b,w,d,z,y=0,n=None):
    n=n or round(w/1.7); b.box((0,y,z+.14),(w+.02,d+.34,.28),P['marble'],ch=.05)
    for i in range(n): x=-w/2+w*(i+.5)/n; b.box((x,y-d/2+.12,z+.85),(w/n*.56,.42,1.15),P['marble2'],ch=.05); b.prism([(-w/n*.32,0),(w/n*.32,0),(0,.35)],.5,P['marble'],ch=.03,M=T(x,y-d/2+.12,z+1.42))
@kit
def wall_seg():
    b=B(31); w=12.0; ashlar(b,w,1.8,-2.5,7.2,row=.9); b.box((0,0,.25),(w,2.3,.5),P['marble3'],ROCK,.05); b.box((0,0,5.6),(w,2.0,.2),P['teal'],PLASTER,.03); merlons(b,w,1.8,7.2)
    for s in (-1,1): b.box((s*4.0,-1.05,2.6),(.9,.6,5.6),P['marble'],ch=.06,taper=.85)
    b.cbox((0,0,4),(w,2.2,13)); return b
@kit
def tower():
    b=B(32); R=3.4; z=-3.0; i=0
    while z<10.4:
        n=14; 
        for k in range(n):
            a=2*pi*(k+(.5 if i%2 else 0))/n; w=2*R*math.sin(pi/n)*.985; b.box((math.cos(a)*(R-.2),math.sin(a)*(R-.2),z+.45),(.5,w,.88),J(P['marble2'],b.r,.05),MARBLE,.04,r=RZ(a))
        z+=.9; i+=1
    b.lathe([(R-.2,-3),(R-.2,10.5)],20,grad(P['marble2'],.5)); b.lathe([(R+.05,0),(R+.35,0),(R+.35,.5),(R+.05,.8)],24,P['marble'])
    b.lathe([(R,8.2),(R+.12,8.2),(R+.12,8.7),(R,8.7)],28,P['teal'],PLASTER); b.lathe([(R,10.2),(R+.55,10.6),(R+.6,10.9),(R-.4,10.9),(0,10.9)],28,P['marble'])
    for k in range(10): a=2*pi*k/10; b.box((math.cos(a)*(R+.3),math.sin(a)*(R+.3),11.45),(.4,1.25,1.1),P['marble2'],ch=.05,r=RZ(a))
    b.lathe([(R-.5,12.6),(R+.5,12.5),(R+.55,12.65),(R*.55,14.1),(.12,15.6),(0,15.6)],20,P['terra'],TERRA,fn=lambda a,i:1+.02*math.cos(20*a)); 
    for k in range(8): a=2*pi*k/8; b.tube([(math.cos(a)*(R-.5),math.sin(a)*(R-.5),10.9),(math.cos(a)*(R-.5),math.sin(a)*(R-.5),12.7)],.12,8,P['marble'])
    b.lathe([(.1,15.5),(.1,16.3),(.22,16.5),(.0,16.9)],10,P['gold'],METAL)
    for k in range(5): a=2*pi*k/5+.3; b.box((math.cos(a)*R,math.sin(a)*R,5.5),(.12,.35,1.6),P['dark'],PLAIN,.01,r=RZ(a)); b.box((math.cos(a)*(R+.05),math.sin(a)*(R+.05),4.6),(.3,.7,.14),P['marble'],ch=.02,r=RZ(a))
    b.ccyl((0,0,5),R+.15,16); return b
def bannercol(u,v,c):
    x=(u-.5)*2.6; y=(v-.36)*6; q=math.hypot(x,y)
    if u<.08 or u>.92 or .05<v<.085 or v>.93: return P['gold']
    if .62<q<.92 or q<.30: return P['linen']                       # ring stone emblem
    if abs(x)<.13 and .92<y<2.4 or (abs(y-1.7)<.13 and abs(x)<.5): return P['linen']
    return c if v<.72 or int((v-.72)*22)%2 else grad(c,.6)
def gate(banner,emb,txt,joke):
    b=B(33); W=9.0
    for s in (-1,1):
        b.push(T(s*8.0,0,0)); ashlar(b,6.4,6.4,-3,13.0,row=.95,lenr=(1.2,2.2)); 
        b.push(RZ(pi/2)); ashlar(b,6.38,6.38,-3,13.0,row=.95,lenr=(1.2,2.2)); b.pop()
        b.box((0,0,.4),(7.0,7.0,.8),P['marble'],ch=.08); b.box((0,0,9.6),(6.7,6.7,.3),P['marble'],ch=.05); b.box((0,0,9.95),(6.55,6.55,.4),banner,PLASTER,.03)
        b.box((0,0,13.15),(7.2,7.2,.4),P['marble'],ch=.1)
        for k in range(4):
            b.push(RZ(k*pi/2)); 
            for i in range(4): b.box((-2.7+i*1.8,-3.3,13.9),(1.0,.45,1.15),P['marble2'],ch=.06); b.prism([(-.56,0),(.56,0),(0,.35)],.52,P['marble'],ch=.03,M=T(-2.7+i*1.8,-3.3,14.47))
            b.box((0,-3.22,11.3),(.9,.1,1.7),P['dark'],PLAIN,.02); b.box((0,-3.28,12.3),(1.3,.25,.25),P['marble'],ch=.04); b.box((0,-3.28,10.35),(1.4,.3,.2),P['marble'],ch=.04); b.pop()
        hip=[(4.0,15.2),(4.1,15.35),(0,18.4)]; b.push(T(0,0,0)@RZ(pi/4)); b.lathe([(4.6,15.0),(4.75,15.2),(2.3,16.9),(.25,18.9),(0,18.9)],4,P['terra'],TERRA,ang=20); b.pop()
        for sx in (-1,1):
            for sy in (-1,1): b.box((sx*2.4,sy*2.4,14.2),(.5,.5,2.0),P['marble'],ch=.05)
        b.lathe([(.2,18.8),(.14,19.4),(.34,19.7),(0,20.3)],10,P['gold'],METAL); b.cbox((0,0,6),(6.9,6.9,18)); b.pop()
        for sy in (-1,1):   # long banners on both faces
            x=s*8.0; n=3.0
            b.tube([(x-1.7,sy*3.75,9.0),(x+1.7,sy*3.75,9.0)],.07,8,P['bronze'],METAL)
            b.sheet(lambda u,v,x=x,sy=sy:(x+(u-.5)*2.6*(-sy),sy*(3.78+.10*math.sin(v*5)),8.95-6.0*v+(.7*abs(u-.5)*2 if v>.99 else 0)),20,34,banner,sway=lambda u,v:v*.8,cols=lambda u,v:bannercol(u,v,banner))
    # arch
    for y in (0,):
        n=11; R=W/2+.32; b.push(T(0,y,6.2)); 
        for i in range(n):
            a0=pi*i/n; a1=pi*(i+1)/n; r0,r1=W/2-.15,W/2+1.15; c=J(P['marble'],b.r,.05); e=.012
            b.prism([(math.cos(a0+e)*r0,math.sin(a0+e)*r0*.72),(math.cos(a0+e)*r1,math.sin(a0+e)*r1*.72),(math.cos(a1-e)*r1,math.sin(a1-e)*r1*.72),(math.cos(a1-e)*r0,math.sin(a1-e)*r0*.72)],4.2,c,ch=.05)
        b.pop()
        pts=[(math.cos(pi*i/16)*(W/2+1.0),6.2+math.sin(pi*i/16)*(W/2+1.0)*.72) for i in range(17)]
        b.prism([(5.4,6.2),(5.4,11.0),(-5.4,11.0),(-5.4,6.2)]+[p for p in pts[::-1]],3.7,P['marble2'],MARBLE,.03)
    for s in (-1,1): b.box((s*(W/2+.25),0,3.1),(.9,4.4,6.2),P['marble'],ch=.06); b.box((s*(W/2+.15),0,6.2),(1.2,4.7,.35),P['marble'],ch=.06); b.cbox((s*(W/2+.3),0,4),(.9,4.4,8))
    b.box((0,0,11.1),(10.6,4.4,.4),P['marble'],ch=.08); b.box((0,-2.0,11.75),(8.4,.3,.95),P['marble'],ch=.05); b.box((0,2.0,11.75),(8.4,.3,.95),P['marble'],ch=.05)
    b.text(txt,.80,T(0,-2.17,11.75),P['bronze2'],METAL,.03); b.text(joke,.46,T(0,2.17,11.75)@RZ(pi),P['bronze2'],METAL,.03)
    for sy in (-1,1): b.lathe([(.85,0),(.75,.14),(.3,.22),(0,.28)],18,P['gold'],METAL,c=(0,sy*2.12,10.15),r=rot(pi/2 if sy<0 else -pi/2),fn=lambda a,i:1+.10*math.cos(8*a) if i<2 else 1)
    b.cbox((0,0,10.8),(10.4,4.2,2.6))
    # bronze door leaves folded against the passage
    for s in (-1,1):
        b.push(T(s*(W/2-.26),1.9,0)); b.box((0,2.1,3.0),(.18,4.2,5.9),P['bronze'],METAL,.04)
        for k in range(4):
            for q in range(3): b.box((-s*.1,.75+q*1.35,.85+k*1.42),(.12,1.1,1.2),P['bronze2'],METAL,.04); b.lathe([(.15,0),(.1,.08),(0,.1)],8,P['gold'],METAL,c=(-s*.15,.75+q*1.35,.85+k*1.42),r=rot(0,-s*pi/2,0))
        b.pop(); b.cbox((s*(W/2-.26),4.0,3),(.25,4.2,6))
    for s in (-1,1): brazier(b,s*5.6,-4.4,0,1.15); b.ccyl((s*5.6,-4.4,.8),.5,1.6)
    return b
@kit
def gate_south(): return gate(P['olive'],0,'SOUTH GATE','WELCOME BACK. WIPE YOUR FEET')     # front faces out of town (south, +Z)
@kit
def gate_north(): return gate(P['blue'],0,'NORTH GATE','BRING A COAT')
@kit
def parapet():
    b=B(34); balustrade(b,-3,3,0,.0,1.05); b.box((0,0,-.9),(6.1,.5,1.9),P['marble3'],MARBLE,.05); b.cbox((0,0,.4),(6.2,.4,1.7)); return b
@kit
def terrace_wall():
    b=B(35); w=6.0; ashlar(b,w,1.6,-1.0,7.5,row=.85,col=P['marble']); b.box((0,-.1,.3),(w,1.9,.6),P['marble2'],ch=.06); b.box((0,-.12,7.65),(w,2.1,.34),P['marble'],ch=.08); b.box((0,-.06,7.25),(w,1.9,.18),P['gold'],METAL,.03)
    for s in (-1,1): b.box((s*w/2*.999,-.95,3.6),(.8,.55,7.2),P['marble'],ch=.06)
    b.push(T(0,-.55,0)); balustrade(b,-w/2,w/2,0,7.82,1.05); b.pop(); b.cbox((0,0,3.4),(w,1.8,8.9)); b.cbox((0,-.55,8.4),(w,.4,1.6)); return b
def stairs(b,w,rise,run,n,col=P['marble'],cheek=True):
    """top edge at y=0, descends to y=-run"""
    for i in range(n): d=run/n; z=rise*(n-i)/n; b.box((0,-(i+.5)*d+.02,z/2-.2),(w,d+.05,z+.4),J(col,b.r,.03),MARBLE,.035)
    ramp(b,0,0,w,run,rise)
    if cheek:
        for s in (-1,1):
            x=s*(w/2+.55); b.prism([(-run-.6,-.5),(.0,-.5),(.0,rise+.35),(-.4,rise+.35),(-run-.4,.75),(-run-.6,.6)][::1],1.1,P['marble2'],MARBLE,.06,M=T(x,0,0)@RZ(pi/2)@Matrix.Scale(1,4))
            L=math.hypot(run,rise); a=math.atan2(rise,run); b.cbox((x,-run/2,rise/2),(1.1,L,1.6),0,a)
@kit
def stair_grand():
    b=B(36); w,rise,run=15.0,8.0,17.0; stairs(b,w,rise,run,44); 
    for s in (-1,1):
        x=s*(w/2+.55); b.box((x,-run-.9,.75),(1.9,1.9,1.5),P['marble'],ch=.08); b.box((x,-run-.9,1.6),(2.2,2.2,.25),P['marble'],ch=.06); brazier(b,x,-run-.9,1.72,1.3); b.cbox((x,-run-.9,1.2),(1.9,1.9,2.6))
        b.box((x,.2,4.4),(1.9,1.9,9.2),P['marble'],ch=.08); b.box((x,.2,9.1),(2.2,2.2,.3),P['marble'],ch=.06); b.cbox((x,.2,5),(1.9,1.9,9.6))
    b.box((0,-run*.5,rise*.5+.17),(2.6,math.hypot(run,rise),.03),P['oxblood'],CLOTH,.005,r=rot(math.atan2(rise,run),0,0)) if False else None
    return b
@kit
def aqueduct():
    b=B(37); w=11.0
    for z0,z1,R,t in ((0,9.0,3.6,2.4),(9.0,16.0,3.6,2.0)):
        for s in (-1,1): ashlar(b,1.9,t,z0-3 if z0==0 else z0,z1-R*.9,x=s*(w/2-.95),row=.8,lenr=(.8,1.2)); b.box((s*(w/2-.95),0,z1-R*.9+.12),(2.3,t+.4,.3),P['marble'],ch=.05)
        zc=z1-R*.9+.2; n=9; 
        for i in range(n): a0,a1=pi*i/n+.01,pi*(i+1)/n-.01; r0,r1=R-.02,R+.7; b.prism([(math.cos(a0)*r0,zc+math.sin(a0)*r0*.82),(math.cos(a0)*r1,zc+math.sin(a0)*r1*.82),(math.cos(a1)*r1,zc+math.sin(a1)*r1*.82),(math.cos(a1)*r0,zc+math.sin(a1)*r0*.82)],t+.1,J(P['marble2'],b.r,.07),ch=.05)
        top=z1+.35; b.prism([(w/2,zc),(w/2,top),(-w/2,top),(-w/2,zc)]+[(-math.cos(pi*i/12)*(R+.6),zc+math.sin(pi*i/12)*(R+.6)*.82) for i in range(13)],t-.2,P['marble3'],ROCK,.03); b.box((0,0,top+.1),(w,t+.4,.3),P['marble'],ch=.05)
    for s in (-1,1): b.box((0,s*.8,16.95),(w,.3,.9),P['marble3'],ROCK,.05); b.cbox((s*(w/2-.95),0,4),(2.1,2.6,14))
    return b
@kit
def bridge():
    b=B(38); L,w=18.0,7.0; R=5.2   # spans along y, deck level z=0
    b.prism([(L/2,-4),(L/2,0),(-L/2,0),(-L/2,-4),(-R,-4)]+[(-math.cos(pi*i/14)*R,-4+math.sin(pi*i/14)*3.3) for i in range(1,14)]+[(R,-4)],w,P['marble3'],ROCK,.05,M=RZ(pi/2)@T(0,0,-.05))
    for s in (-1,1):
        for i in range(11): a0,a1=pi*i/11+.012,pi*(i+1)/11-.012; b.prism([(math.cos(a0)*R,-4+math.sin(a0)*3.3),(math.cos(a0)*(R+.65),-4+math.sin(a0)*3.95),(math.cos(a1)*(R+.65),-4+math.sin(a1)*3.95),(math.cos(a1)*R,-4+math.sin(a1)*3.3)],.3,J(P['marble'],b.r,.06),ch=.04,M=T(s*(w/2+.02),0,0)@RZ(pi/2))
        b.box((s*(w/2-.2),0,.5),(.45,L,1.0),P['marble2'],MARBLE,.05); b.box((s*(w/2-.2),0,1.03),(.65,L+.1,.16),P['marble'],ch=.05); b.cbox((s*(w/2-.2),0,.6),(.5,L,1.4))
        for q in (-1,1): b.box((s*(w/2-.2),q*L/2,.7),(.9,.9,1.6),P['marble'],ch=.07); b.lathe([(.3,1.5),(.36,1.7),(.26,1.95),(0,2.05)],10,P['bronze'],METAL,c=(s*(w/2-.2),q*L/2,0)); b.cbox((s*(w/2-.2),q*L/2,.8),(.9,.9,1.8))
    b.box((0,0,.0),(w-.6,L,.06),P['marble3'],PAVE,.01); b.cbox((0,0,-.5),(w,L+.6,1.0)); return b
if __name__=='__main__':
    a=sys.argv; main(a[a.index('--')+1:] if '--' in a else None)
