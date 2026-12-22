"""Anime kits: puffy trees, bushes, new grass, landmarks of the first map. flock /tmp/bl.lock blender -b --python-exit-code 1 --python kit_anime.py -- [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
from kit_arch import grad,KITS as _K,window,tiles,column
from kit_props import crate,amphora
_K.clear(); pi=math.pi; NA=dict(ao=False)
P.update(sak=hx('ffc2dc'),pinkw=hx('f9c6d2'),mint=hx('a9e4d2'),coral=hx('ff7f6a'),sky=hx('6cc4f0'),cream2=hx('fff2dc'),plum=hx('7a3f7e'),goldb=hx('ffce55'),lilac=hx('c9b2f0'),lant=hx('ff9a4a'),lantp=hx('ff7ab0'),lantt=hx('5fe0d8'),trunk=hx('a07a62'),trunkd=hx('7c5854'),char=hx('8f6f8e'))
def K(name,fn,**kw): KITS[name]=lambda:[(name,fn(),kw)]
def ball(b,c,r,col,kind=PLAIN,seg=12,slot='Solid',par=0.0,sq=1.0):
    n=max(5,seg//2); b.lathe([(math.sin(pi*i/n)*r if 0<i<n else 0,-math.cos(pi*i/n)*r*sq) for i in range(n+1)],seg,col,kind,c=c,ang=80,slot=slot,par=par)
def puff(b,c,R,leaf,n,flat=.8,tree=None,card=.56,far=False,tone=1.0,sub=2,h0=None,h1=None):
    """a cloud of leaves: a filled heart with cards standing on it. Normals bulge from the puff, a little from the whole crown"""
    c=Vector(c); tree=Vector(tree) if tree is not None else c-Vector((0,0,R)); r=b.r; o=Vector((r.random()*9,r.random()*9,0)); lo=h0 if h0 is not None else c.z-R; hi=h1 if h1 is not None else c.z+R
    def nr(v): return ((v-c).normalized()*.72+(v-tree).normalized()*.40)
    def tn(v): return tone*(.62+.38*min(1,max(0,(v.z-lo)/max(.1,hi-lo))))
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1 if far else sub,radius=1.0); V=[];N=[];C=[]
    for v in bm.verts: d=v.co.normalized(); q=R*(.90 if not far else 1.0)*(1+.10*mnoise.noise(d*2.2+o)); p=c+Vector((d.x*q,d.y*q,d.z*q*flat)); V.append(tuple(p)); N.append(tuple(nr(p))); t=tn(p); C.append((t,t,t))
    bm.verts.index_update(); b.raw(V,N,[tuple(v.index for v in f.verts) for f in bm.faces],np.array(C),slot='Heart_'+leaf); bm.free(); Q=__import__('mathutils').Quaternion
    for i in range(n):
        z=1-1.72*(i+.5)/n; a=i*2.39996+r.uniform(-.3,.3); q=math.sqrt(max(0,1-z*z)); d=Vector((q*math.cos(a),q*math.sin(a),z)); p=c+Vector((d.x*R,d.y*R,d.z*R*flat))*r.uniform(.86,1.0); n1=(d+Vector((r.uniform(-.55,.55),r.uniform(-.55,.55),r.uniform(-.3,.5)))).normalized()
        t=n1.orthogonal().normalized(); t.rotate(Q(n1,r.uniform(0,6.28))); u=n1.cross(t); k=R*card*r.uniform(.85,1.2); w=tn(p); b.card(p,t*k,u*k,slot='Leaf_'+leaf,col=(w,w,w),nrm=nr)
def trunk(b,pts,rad,seg=9,c=None,tw=0.0):
    c=c or P['trunk']; b.tube(pts,rad,seg,c,WOOD,fn=lambda a,i:1+.12*math.sin(3*a+i*1.1+tw)+.06*math.sin(5*a-i),cols=[grad(c,.72+.36*min(1,i/3)) for i in range(len(pts))])
def branchy(seed,leaf,H,R,puffs,flat,far,tc=None,lean=.5,cards=15,card=.56):
    """trunk that forks into one limb per puff. puffs = [(turn, distance, height, radius)]"""
    b=B(seed); r=b.r; seg=5 if far else 9; fk=Vector((lean*.6,0,H*.42)); trunk(b,[(0,0,-.3),(lean*.15,.05,H*.14),(lean*.4,-.05,H*.28),tuple(fk)],[R*.12+.12,R*.095+.05,R*.08+.03,R*.075+.02],seg,tc)
    if not far:
        for k in range(4): a=2*pi*k/4+r.uniform(-.4,.4); trunk(b,[(math.cos(a)*.1,math.sin(a)*.1,.35),(math.cos(a)*R*.17,math.sin(a)*R*.17,.10),(math.cos(a)*R*.30,math.sin(a)*R*.30,-.15)],[R*.07,R*.05,R*.02],6,tc)
    h0=min(p[2]-p[3]*flat for p in puffs); h1=max(p[2]+p[3]*flat for p in puffs)
    for i,(t,d,z,q) in enumerate(puffs):
        a=t*2*pi; e=Vector((lean+math.cos(a)*d,math.sin(a)*d,z)); m=fk.lerp(e,.5)+Vector((0,0,-.12*d)); trunk(b,[tuple(fk),tuple(m),tuple(e)],[R*.065,R*.045,R*.02],5 if far else 6,tc)
        puff(b,e,q,leaf,(5 if far else cards),flat,(lean,0,h0),card=card*(1.25 if far else 1),far=far,h0=h0,h1=h1)
    return b
OL={0:(3.4,3.0,[(.05,1.7,2.9,1.35),(.38,1.6,3.2,1.45),(.70,1.7,2.8,1.35),(.2,.4,3.9,1.55)]),1:(3.2,3.0,[(.0,1.9,2.7,1.45),(.30,1.5,3.3,1.3),(.55,1.9,2.9,1.4),(.82,1.5,3.4,1.3)]),2:(3.8,3.0,[(.12,1.6,3.3,1.4),(.45,1.8,3.0,1.45),(.80,1.5,3.5,1.35),(.5,.2,4.2,1.5)])}
for i,(H,R,pf) in OL.items(): K(f'olive_{i}',lambda i=i,H=H,R=R,pf=pf:branchy(200+i,'olive',H,R,pf,.74,False),ao=False)
K('olive_far',lambda:branchy(200,'olive',*OL[0][:2],OL[0][2],.76,True),ao=False)
SK={0:(5.6,4.6,[(.02,3.0,4.8,1.9),(.22,2.5,5.6,1.9),(.42,3.0,5.0,2.0),(.63,2.6,5.7,1.9),(.83,2.9,4.9,1.9),(.5,.5,6.9,2.2)]),1:(6.4,4.2,[(.10,2.4,5.4,1.8),(.40,2.8,5.0,1.9),(.70,2.4,6.0,1.9),(.0,.6,7.2,2.0),(.55,1.4,7.0,1.6)]),2:(4.4,3.6,[(.0,2.2,3.7,1.6),(.33,2.1,4.3,1.6),(.66,2.2,3.8,1.6),(.2,.3,5.0,1.7)])}
for i,(H,R,pf) in SK.items(): K(f'sakura_{i}',lambda i=i,H=H,R=R,pf=pf:branchy(230+i,'sakura',H,R,pf,.80,False,P['char'],.7,16),ao=False)
K('sakura_far',lambda:branchy(230,'sakura',*SK[0][:2],SK[0][2],.82,True,P['char'],.7),ao=False)
def cypress(seed,H,far=False):
    b=B(seed); r=b.r; trunk(b,[(0,0,-.2),(0,0,1.0)],[.2,.16],6); seg=8 if far else 14; nz=6 if far else 13; V=[];N=[];C=[];F=[]; Rz=lambda t:1.02*(math.sin(pi*min(1,.14+t*.86))**.75 if t<1 else 0)*(1-.25*t)+.01
    for i in range(nz+1):
        t=i/nz; z=.55+t*(H-.55); R=Rz(t)
        for k in range(seg): a=2*pi*k/seg+t*1.6; q=R*(1+.13*math.sin(3*a+t*9)+.06*math.sin(5*a-t*15)); V.append((math.cos(a)*q,math.sin(a)*q,z)); N.append((math.cos(a),math.sin(a),.28+.5*t)); w=.62+.38*t; C.append((w,w,w))
    for i in range(nz):
        for k in range(seg): k2=(k+1)%seg; F.append((i*seg+k,i*seg+k2,(i+1)*seg+k2,(i+1)*seg+k))
    b.raw(V,N,F,np.array(C),slot='Heart_cypress'); n=10 if far else 34
    for i in range(n):
        t=(i+.5)/n; z=.9+t*(H-1.3); a=i*2.39996; s=(.62 if far else .44)*(1-.35*t); d=Vector((math.cos(a),math.sin(a),0)); p=d*Rz(t)*.93+Vector((0,0,z)); w=.66+.4*t
        b.card(p,Vector((-math.sin(a),math.cos(a),0))*s*.8,(Vector((0,0,1))*.92+d*.42)*s*1.25,slot='Leaf_cypress',col=(w,w,w),nrm=lambda v,d=d:(d.x,d.y,.35))
    for v in ((.3,0,0),(0,.3,0)): b.card((0,0,H-.05),v,(0,0,.55),slot='Leaf_cypress',nrm=lambda v:(v.x,v.y,.8))
    return b
K('cypress_0',lambda:cypress(210,9.5),ao=False); K('cypress_1',lambda:cypress(211,7.2),ao=False); K('cypress_far',lambda:cypress(210,9.0,True),ao=False)
def pine(seed,H,R,far=False,tiers=6):
    """stacked skirts with drooping pointed lobes; snow settles on the flat upper sides"""
    b=B(seed); r=b.r; trunk(b,[(0,0,-.3),(0,0,H*.3),(0,0,H*.9)],[R*.13,R*.10,R*.03],6 if far else 8,P['trunkd']); L=tiers-2 if far else tiers
    for i in range(L):
        t=i/(L-1); z=H*(.15+.68*t); q=R*(1-t)**.80+.42; dz=H*(.34 if far else .27)*(1-.32*t); n=max(5,round((7 if far else 9)*(1-.35*t))); m=n*2; a0=r.uniform(0,6.28); V=[(0,0,z+dz)];N=[(0,0,1)];C=[(1,1,1)];F=[]
        for (rr,zz) in ((.34,.62),(.74,.22)):
            for k in range(m): a=a0+pi*k/n; e=1.0 if k%2==0 else .84; V.append((math.cos(a)*q*rr*e,math.sin(a)*q*rr*e,z+dz*zz)); N.append((math.cos(a)*.75,math.sin(a)*.75,.82)); w=.70+.30*t; C.append((w,w,w))
        for k in range(m): a=a0+pi*k/n; e=1.12*r.uniform(.94,1.08) if k%2==0 else .66; V.append((math.cos(a)*q*e,math.sin(a)*q*e,z-(.10*dz if k%2==0 else -.10*dz))); N.append((math.cos(a),math.sin(a),.42)); w=.52+.22*t; C.append((w,w,w))
        for k in range(m): k2=(k+1)%m; F.append((0,1+k,1+k2)); F.append((1+k,1+m+k,1+m+k2,1+k2)); F.append((1+m+k,1+2*m+k,1+2*m+k2,1+m+k2))
        b.raw(V,N,F,np.array(C),slot='Heart_pine')
        if not far: b.raw([(0,0,z+dz*.35)]+V[1+2*m:],[(0,0,-1)]*(m+1),[(0,1+(k+1)%m,1+k) for k in range(m)],(.40,.40,.40),slot='Heart_pine')
    b.lathe([(.26,H*.90),(.16,H*.96),(0,H*1.06)],7,(1,1,1),slot='Heart_pine',ang=80); return b
K('pine_0',lambda:pine(220,11.0,3.0),ao=False); K('pine_1',lambda:pine(221,8.0,2.5,tiers=5),ao=False); K('pine_2',lambda:pine(222,14.0,3.4,tiers=7),ao=False); K('pine_far',lambda:pine(220,11.0,3.0,True),ao=False)
def bush(seed,leaf,L,n=11):
    b=B(seed); [puff(b,c,R,leaf,n,.82,(0,0,-.3),card=.62,sub=2,h0=0,h1=1.3) for c,R in L]; return b
K('bush_a',lambda:bush(240,'olive',[((0,0,.45),.78),((.75,.2,.34),.55),((-.6,.3,.34),.58)]),ao=False)
K('bush_b',lambda:bush(241,'broad',[((0,0,.42),.74),((.62,-.3,.30),.52),((-.52,-.35,.28),.52)]),ao=False)
K('bush_pink',lambda:bush(243,'sakura',[((0,0,.42),.76),((.66,-.2,.30),.55),((-.55,-.25,.30),.52)]),ao=False)
def tuft(name,slot,n,w,h):
    def f():
        b=B(9)
        for k in range(n): a=pi*k/n+.2; x,y=b.r.uniform(-.12,.12),b.r.uniform(-.12,.12); b.card((x,y,h*.98),(math.cos(a)*w,math.sin(a)*w,0),(0,0,h),slot=slot,nrm=lambda v:(v.x*.3,v.y*.3,1))
        return b
    K(name,f,ao=False)
tuft('lavender','Leaf_lavender',4,.44,.44); tuft('poppy','Leaf_poppy',3,.42,.40); tuft('daisy','Leaf_daisy',3,.42,.36)
def blades(name,n,rad,hh,ww,seed):
    def f():
        b=B(seed); r=b.r
        for i in range(n):
            a=r.uniform(0,2*pi); q=rad*math.sqrt(r.random()); x,y=math.cos(a)*q,math.sin(a)*q; t=r.uniform(0,2*pi); h=hh*r.uniform(.6,1.15); w=ww*r.uniform(.8,1.25); lean=r.uniform(.25,.70)*h; s=(math.cos(t)*w,math.sin(t)*w); l=(-math.sin(t)*lean,math.cos(t)*lean); v=r.random()
            V=[(x-s[0]*.7,y-s[1]*.7,-.04),(x+s[0]*.7,y+s[1]*.7,-.04),(x+l[0]*.30-s[0],y+l[1]*.30-s[1],h*.55),(x+l[0]*.30+s[0],y+l[1]*.30+s[1],h*.55),(x+l[0],y+l[1],h)]
            b.raw(V,[(0,0,1)]*5,[(0,1,3,2),(2,3,4)],(v,v,v),slot='Grass',uv=[(v,0),(v,0),(v,.55),(v,.55),(v,1)])
        return b
    K(name,f,ao=False)
blades('grass_clump',12,.38,.40,.024,1); blades('grass_far',6,.50,.46,.050,2)
# ---------------------------------------------------------------- lanterns, ribbons
def lantern(b,p,r,col,rope=0.0,e=.95):
    x,y,z=p; ball(b,(x,y,z),r,col,seg=10,slot='Glow',par=e,sq=1.15)
    for s in (-1,1): b.lathe([(0,-.03),(r*.46,-.03),(r*.46,.04),(0,.04)],8,P['trunkd'],WOOD,c=(x,y,z+s*r*1.08))
    b.tube([(x,y,z-r*1.1),(x,y,z-r*1.9)],.022,4,P['coral'],PLAIN,caps=False)
    if rope: b.tube([(x,y,z+r*1.1),(x,y,z+rope)],.014,4,P['trunkd'],WOOD,caps=False)
def ribbon(b,p,L,w,col,yaw=0.0,curl=.25,seed=0):
    x,y,z=p; c,s=math.cos(yaw),math.sin(yaw)
    def f(u,v): o=(u-.5)*w; q=math.sin(v*5+seed)*curl*v; return (x+c*o-s*q,y+s*o+c*q,z-v*L)
    b.sheet(f,1,9,col,sway=lambda u,v:v*1.6)
LC=('lant','lantp','goldb','lantt')
def great_olive():
    b=B(401); r=b.r
    for k in range(8):   # intertwined strands, flaring into roots
        a0=2*pi*k/8; p=[]; rad=[]
        for i in range(9): t=i/8; z=-0.6+t*8.2; q=4.6*(1-min(1,t*3.2))**2+1.35-.35*t+.25*math.sin(t*7+k); a=a0+t*1.9; p.append((math.cos(a)*q,math.sin(a)*q,z)); rad.append(.95-.30*t+(.25 if i<2 else 0)-(.55 if i==0 else 0))
        trunk(b,p,rad,8,P['trunk'] if k%2 else P['trunkd'],k)
    PF=[(.02,7.2,9.4,3.7),(.15,6.6,11.6,3.6),(.29,7.6,9.0,3.6),(.43,6.4,11.8,3.9),(.57,7.6,9.6,3.6),(.71,6.8,12.0,3.7),(.86,7.4,9.8,3.7),(.3,2.0,14.4,4.4),(.8,2.4,14.0,4.0)]; tips=[]
    for t,d,z,q in PF:
        a=t*2*pi; e=Vector((math.cos(a)*d,math.sin(a)*d,z)); m=Vector((math.cos(a-.3)*d*.45,math.sin(a-.3)*d*.45,7.4+(z-8)*.35)); trunk(b,[(math.cos(a-.6)*.8,math.sin(a-.6)*.8,6.2),tuple(m),tuple(e)],[.85,.55,.22],7); puff(b,e,q,'olive',30,.70,(0,0,6),card=.40,sub=3,h0=6,h1=17.5); tips.append((e,q))
    for i in range(30):   # lanterns under the crown
        e,q=tips[i%7]; a=r.uniform(0,6.28); s=r.uniform(.2,.85)*q; x,y=e.x+math.cos(a)*s,e.y+math.sin(a)*s; z=e.z-q*.62-r.uniform(.6,2.4); lantern(b,(x,y,max(4.0,z)),r.uniform(.22,.36),P[LC[i%4]],2.4)
    for i in range(26): e,q=tips[i%7]; a=r.uniform(0,6.28); s=r.uniform(.4,.95)*q; ribbon(b,(e.x+math.cos(a)*s,e.y+math.sin(a)*s,e.z-q*.45),r.uniform(2.2,4.2),r.uniform(.14,.24),P[('coral','cream2','lantt','goldb','lantp')[i%5]],a,.35,i)
    for h,c in ((3.2,'cream2'),(3.55,'coral')): b.lathe([(1.98-.05*(h-3),h-.14),(2.06-.05*(h-3),h),(1.98-.05*(h-3),h+.14)],20,P[c],CLOTH)
    for k in range(18): a=2*pi*k/18; ball(b,(math.cos(a)*2.12,math.sin(a)*2.12,2.75-.28*abs(math.sin(a*4.5))),.13,P[('sky','goldb','white')[k%3]],seg=8)
    b.box((0,-4.6,.35),(2.6,.9,.22),P['marble2'],ch=.05); [b.box((s*1.0,-4.6,.12),(.35,.7,.5),P['marble3'],ch=.04) for s in (-1,1)]
    amphora(b,(-.7,-4.6,.46),.55,P['ochre'],P['teal']); lantern(b,(.75,-4.6,.78),.26,P['goldb']); ball(b,(0,-4.65,.60),.14,P['coral']); ball(b,(.22,-4.5,.58),.12,P['goldb'])
    b.ccyl((0,0,3),2.5,7.0); b.cbox((0,-4.6,.3),(2.6,.9,.8)); return b
K('great_olive',great_olive,ao=False)
def smile_head():
    b=B(402); r=b.r; nu,nv=132,96; V=[];C=[];F=[]; g=lambda x,s: math.exp(-(x/s)**2); MO=Vector((3,1,7))
    for j in range(nv+1):
        v=-pi/2+pi*j/nv
        for i in range(nu):
            u=2*pi*i/nu; u=u if u<pi else u-2*pi   # u=0 looks at -Y
            d=Vector((math.sin(u)*math.cos(v),-math.cos(u)*math.cos(v),math.sin(v))); q=1.0; dark=0.0; blush=0.0; f=math.cos(u)>0
            if f:
                au=abs(u); eu=(au-.40)/.21; q+=.055*g(au-.52,.26)*g(v+.17,.20); q+=.045*g(u,.55)*g(v+.80,.22)                       # cheeks, chin
                q+=.20*g(u,.105)*(max(0,min(1,(.22-v)/.34))**1.2 if v>-.13 else g(v+.13,.055))                                  # nose
                q+=.05*g(v-(.36-.10*((au-.42)/.35)**2),.055)*(1 if .08<au<.80 else 0)                                          # brows
                if abs(eu)<1.05: c0=.055+.105*(1-eu*eu); k=g(v-c0,.030); q-=.050*k; dark=max(dark,k); q+=.035*g(v-c0-.075,.05)*max(0,1-eu*eu)   # happy closed eyes
                if au<.50: c0=-.44+.62*u*u; k=g(v-c0,.030+.012*(1-(au/.5)**2)); q-=.060*k; dark=max(dark,k); q+=.03*g(v-c0+.085,.05)*g(u,.22)
                q-=.03*g(au-.53,.05)*g(v+.28,.06); blush=1.0 if g(au-.60,.15)*g(v+.155,.095)>.42 else 0
            jaw=1-.16*max(0,-math.sin(v))**1.3*(1 if f else .4); p=Vector((d.x*3.35*jaw*q,d.y*3.7*q,d.z*4.35)); V.append(tuple(p)); w=mnoise.noise(Vector(p)*.55); cr=abs(mnoise.noise(Vector(p)*.42+MO))
            c=Vector(P['marble']).lerp(Vector(P['marble2']),.5+.5*w); c=c.lerp(Vector(hx('ff9eae')),.55*blush); c=c.lerp(Vector(hx('8a6a78')),.80*(dark>.45)); c=c.lerp(Vector(hx('a88f98')),.75*(cr<.012)); mo=p.z/4.35+.28*mnoise.noise(Vector(p)*.8+MO)
            if mo>.78 or (mo<-.52 and w>-.2): c=c.lerp(Vector(hx('8fcf5c')),.85)
            C.append(tuple(c))
    for j in range(nv):
        for i in range(nu): i2=(i+1)%nu; F.append((j*nu+i,j*nu+i2,(j+1)*nu+i2,(j+1)*nu+i))
    b.push(T(0,0,2.5)@rot(-.16,.20,0)); b.add(V,F,P['marble'],MARBLE,60,cols=C)
    for s in (-1,1): b.lathe([(0,-.25),(.75,-.2),(.95,.05),(.7,.30),(.45,.12),(0,.05)],14,P['marble2'],c=(s*3.25,.1,-.1),r=rot(0,s*pi/2,0))
    for i in range(96):   # curls
        z=1-1.25*(i+.5)/96; a=i*2.39996; q=math.sqrt(max(0,1-z*z)); d=Vector((q*math.cos(a),q*math.sin(a),z))
        if d.z<-.35 or (d.y<-.15 and d.z<.66-.25*abs(d.x) and abs(d.x)<.93): continue
        R=r.uniform(.62,.86); b.push(T(d.x*3.42,d.y*3.78,d.z*4.35)@d.to_track_quat('Z','Y').to_matrix().to_4x4()); b.lathe([(R,-.35),(R*1.02,.1),(R*.72,.48),(R*.38,.55),(R*.34,.42),(0,.40)],10,J(P['marble2'],r,.05),MARBLE,ang=50); b.pop()
    for i in range(20):   # gold laurel across the brow
        a=pi*(-.02+1.04*i/19); s=1 if i%2 else -1; x,y=math.cos(a)*3.55,-math.sin(a)*3.85; z=2.05+.75*math.sin(a); b.push(T(x,y,z)@RZ(math.atan2(y,x)-pi/2)@rot(-.2,.55*s,0)); b.add([(0,0,-.1),(.24,.10,.45),(0,.16,1.05),(-.24,.10,.45),(0,.20,.45)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,3),(1,3,2)],P['goldb'],METAL,60); b.pop()
    for i in range(46):  # flowers growing on top
        a=i*2.39996; q=.62*math.sqrt((i+.5)/46); d=Vector((math.cos(a)*q,math.sin(a)*q,math.sqrt(1-q*q))); p=Vector((d.x*3.6,d.y*3.9,d.z*4.62+.25)); k=r.uniform(.75,1.15); sl=('Leaf_daisy','Leaf_poppy','Leaf_lavender')[i%3]
        for t in (0,pi/2): b.card(p+Vector((0,0,.55*k)),(math.cos(a+t)*.62*k,math.sin(a+t)*.62*k,0),(0,0,.62*k),slot=sl,nrm=lambda v:(v.x*.1,v.y*.1,1))
    b.pop()
    for c,R in (((.4,.6,7.3),1.0),((-1.2,.9,6.9),.8),((1.6,1.5,6.6),.75)): puff(b,c,R,'broad',12,.7,(0,0,5),card=.6,h0=6,h1=8.2)
    b.push(T(-6.2,-2.2,-.2)@RZ(.5))   # a hand resting in the grass beside it
    for k in range(4): x=(k-1.5)*.62; L=(1.5,1.8,1.7,1.35)[k]; b.tube([(x,.9,.45),(x,.2,.85),(x,-L*.45,.80),(x,-L,.30)],[.30,.30,.27,.20],9,P['marble'],MARBLE)
    b.tube([(1.2,1.2,.4),(1.75,.5,.75),(1.8,-.2,.55)],[.34,.30,.22],9,P['marble'],MARBLE); b.lathe([(1.35,-.3),(1.45,.3),(1.1,.75),(0,.9)],14,P['marble2'],c=(0,1.7,0),fn=lambda a,i:1+.08*math.sin(2*a)); b.pop()
    b.ccyl((0,0,3),3.3,8); b.cbox((-6.2,-1.6,.6),(3.4,4.2,1.8),.5); return b
K('smile_head',smile_head,rays=8,reach=1.2)
def frozen_wave():
    b=B(403); r=b.r; prof=[(9.5,-.6),(7.2,3.0),(4.8,7.6),(1.8,11.6),(-2.2,14.2),(-6.4,14.6),(-9.6,12.6),(-11.2,9.4),(-10.2,10.4),(-7.4,11.6),(-3.8,10.6),(-1.2,7.6),(-.2,3.6),(-.6,-.6)]; m=len(prof); ns=54; V=[];C=[];F=[]; top=[]
    ev=lambda s:.40+.60*math.cos(s*pi*.46)**1.2
    for i in range(ns+1):
        s=-1+2*i/ns; e=ev(s); x=s*17
        for j,(y,z) in enumerate(prof):
            k=e*(1+.05*math.sin(s*9)+.04*mnoise.noise(Vector((s*6,j*.3,2)))); f=1+.13*math.sin(s*46)+.09*math.sin(s*29+1) if j in (6,7,8) else 1.0
            V.append((x+.7*math.sin(j*.8+s*3),y*(k if y<0 else (.5+.5*k))*(f if y<0 else 1),z*k)); h=max(0,z)/14.6; c=Vector(hx('2f8fd8')).lerp(Vector(hx('bfeeff')),h**1.3)
            if j in (5,6,7): c=Vector((1,1,1))
            C.append(tuple(c))
        top.append((V[-m+5],V[-m+6],V[-m+7]))
    for i in range(ns):
        for j in range(m-1): F.append((i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1))
    F+= [tuple(range(m)),tuple(range(ns*m,(ns+1)*m))[::-1]]; b.add(V,[f[::-1] for f in F],P['ice'],ICE,42,cols=C,slot='Ice')
    for i in range(ns+1):   # frozen foam claws
        for q in range(3):
            p=Vector(top[i][q])+Vector((r.uniform(-.4,.4),r.uniform(-.5,.3),r.uniform(-.1,.5))); ball(b,p,r.uniform(.45,.95)*(.6+.5*ev(-1+2*i/ns)),P['snow'],SNOW,8,sq=.9)
        if i%2==0: p=Vector(top[i][2]); L=r.uniform(.8,2.4); b.lathe([(0,-L),(.10,-L*.6),(.24,-.1),(.10,.2)],6,P['ice'],ICE,c=tuple(p),slot='Ice',ang=20)
    for i in range(14): s=r.uniform(-.95,.95); a=r.uniform(0,6.3); k=r.uniform(.7,1.6); b.lathe([(k,-.3),(k*.9,k*.7),(0,k*1.7)],5,P['ice'],ICE,c=(s*17,-1.8-r.uniform(0,2.4),0),r=rot(r.uniform(-.3,.3),r.uniform(-.3,.3),a),slot='Ice',ang=10)
    b.push(T(3.5,-2.6,14.9)@rot(-.35,.25,.5)); H=[]; n=9   # the boat that nearly made it, stuck on the crest
    for i in range(n):
        t=i/(n-1); y=-2.6+5.2*t; w=1.05*math.sin(pi*min(1,.12+t*.80))**.6; z=.42*abs(2*t-1)**2.2; H+=[(-w,y,.75+z),(-w*.75,y,.15+z*.8),(0,y,-.12+z*.8),(w*.75,y,.15+z*.8),(w,y,.75+z)]
    b.add(H,[(i*5+k,i*5+k+1,(i+1)*5+k+1,(i+1)*5+k) for i in range(n-1) for k in range(4)],P['oxblood'],WOODH,50); b.add(H,[(i*5+k+1,i*5+k,(i+1)*5+k,(i+1)*5+k+1) for i in range(n-1) for k in range(4)],P['wood'],WOODH,50); b.tube([(0,.3,0),(.05,.3,3.6)],.08,6,P['wood3'],WOOD)
    b.sheet(lambda u,v:(.05+math.sin(u*pi)*.35,.3+(u*1.6-.1)*(1-v*.15),3.4-v*2.2),4,6,P['cream2'],sway=lambda u,v:u*.8,cols=lambda u,v:P['coral'] if int(v*6)%2 else P['cream2']); b.box((0,.3,.5),(1.7,.35,.07),P['wood3'],WOODH); b.pop()
    for i in range(5): x=-12.8+i*6.4; e=ev(x/17); b.cbox((x,4.2,5.2*e),(6.5,8.4,10.4*e))
    return b
K('frozen_wave',frozen_wave,ao=False)
def sky_gate(R=4.0):
    a=B(404); X=rot(pi/2,0,0); a.lathe([(R-.42,-.30),(R+.10,-.42),(R+.52,-.18),(R+.52,.18),(R+.10,.42),(R-.42,.30),(R-.42,-.30)],56,P['white'],MARBLE,r=X,ang=30)
    a.lathe([(R+.50,-.10),(R+.70,-.05),(R+.70,.05),(R+.50,.10)],56,P['goldb'],METAL,r=X); a.lathe([(R-.50,-.34),(R-.40,-.36),(R-.40,.36),(R-.50,.34),(R-.50,-.34)],56,P['goldb'],METAL,r=X)
    for k in range(12):
        a.push(rot(0,2*pi*k/12,0)); big=k%3==0; L=1.5 if big else .75
        a.add([(-.26,-.2,R+.5),(.26,-.2,R+.5),(.26,.2,R+.5),(-.26,.2,R+.5),(0,0,R+.6+L)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],P['goldb'],METAL,10); ball(a,(0,-.40,R+.06),.20 if big else .13,P['lantt'] if big else P['lantp'],seg=10,slot='Glow',par=1.2); a.pop()
    for s in (-1,1):   # paper-cut wings
        for k in range(6):
            t=k/5; an=.95-1.35*t; L=3.8-1.9*t; p0=Vector((s*(R+.7),.05*k,.6-1.5*t)); d=Vector((s*math.cos(an),0,math.sin(an))); n=Vector((-d.z*s,0,d.x*s)); w=.46-.12*t; V=[p0-n*w*.4,p0+d*L*.55-n*w,p0+d*L,p0+d*L*.55+n*w*.6,p0+n*w*.4]
            for y,fl in ((-.06,1),(.06,-1)): a.add([tuple(v+Vector((0,y,0))) for v in V],[(0,1,2,3,4)[::fl*s]],P['white'] if k%2 else P['cream2'],PLAIN,30)
    d=B(405); N=48; d.raw([(math.cos(2*pi*k/N)*(R-.4),0,math.sin(2*pi*k/N)*(R-.4)) for k in range(N)],[(0,-1,0)]*N,[tuple(range(N))],(1,1,1),slot='Portal',uv=[(.5+.5*math.cos(2*pi*k/N),.5+.5*math.sin(2*pi*k/N)) for k in range(N)])
    o=B(406)
    for k in range(9):
        o.push(rot(0,2*pi*k/9,0)@T(0,0,R+2.5+.4*(k%2))@rot(k*1.3,k*.7,k*2.1)); (o.box((0,0,0),(.8,.6,.7),J(P['marble'],o.r),MARBLE,.10) if k%3 else o.lathe([(0,-.6),(.34,0),(0,.6)],6,P['lantt'],PLAIN,ang=10,slot='Glow',par=1.2)); o.pop()
    return [('frame',a,NA),('disc',d,NA),('outer',o,NA)]
KITS['sky_gate']=sky_gate
def awning(b,x0,x1,y,z,out,drop,n,c1,c2):
    for i in range(n):
        a=x0+(x1-x0)*i/n; e=x0+(x1-x0)*(i+1)/n; c=c1 if i%2 else c2; m=(a+e)/2; w=(e-a)/2
        b.add([(a,y,z),(e,y,z),(e,y-out,z-drop),(a,y-out,z-drop)],[(3,2,1,0)],c,CLOTH,20,slot='Cloth'); arc=[(m+math.cos(pi+pi*k/6)*w,y-out,z-drop+math.sin(pi+pi*k/6)*w*.9) for k in range(7)]; b.add(arc,[tuple(range(7))],c,CLOTH,20,slot='Cloth',par=np.full(7,.25))
@kit
def boutique():
    b=B(407); W,D,H=9.0,7.0,5.4; b.box((0,0,H/2),(W,D,H),P['pinkw'],PLASTER,.06); b.box((0,0,.30),(W+.3,D+.3,.6),P['marble2'],ch=.06); b.box((0,-.05,H+.12),(W+.6,D+.7,.30),P['white'],ch=.08); b.box((0,-.05,H+.36),(W+.3,D+.4,.16),P['goldb'],METAL,.03); y=-D/2
    for x in (-4.3,-1.35,1.35,4.3): b.box((x,y-.10,H/2+.1),(.38,.30,H-.3),P['white'],ch=.06); b.box((x,y-.16,H-.30),(.56,.42,.22),P['goldb'],METAL,.04)
    for s in (-1,1):   # arched show windows with dressed forms
        cx=s*2.85; w=2.2; z0=.95; h=1.9; arc=[(cx-w/2,z0),(cx+w/2,z0)]+[(cx+math.cos(pi*k/12)*w/2,z0+h+math.sin(pi*k/12)*w*.32) for k in range(13)]
        b.prism(arc,.10,P['glow'],PLAIN,.01,M=T(0,y-.02,0),slot='Glow',par=.55); b.tube([(p[0],y-.10,p[1]) for p in arc+[arc[0]]],.09,6,P['white'],PLAIN,caps=False); b.box((cx,y-.06,z0+h*.75),(.06,.06,h*1.35),P['white'],PLAIN,.01)
        for q,c in ((-.5,'coral' if s<0 else 'lantt'),(.5,'plum' if s<0 else 'goldb')): b.push(T(cx+q,y-.30,z0-.05)); b.lathe([(.05,0),(.05,.45),(.36,.46),(.18,.95),(.24,1.25),(.10,1.42),(.05,1.5),(.11,1.62),(.11,1.75),(0,1.82)],10,P[c],CLOTH); b.lathe([(.34,1.74),(.14,1.80),(.12,1.95),(0,1.98)],10,P['cream2'],CLOTH); b.pop()
        b.box((cx,y-.42,z0-.16),(w+.3,.75,.16),P['white'],ch=.04); awning(b,cx-1.25,cx+1.25,y-.12,3.95,1.15,.55,6,P['white'],P['coral'])
        for k in range(3): puff(b,(cx-.8+k*.8,y-.62,.45),.42,('sakura','broad','sakura')[k],7,.8,card=.6,h0=.1,h1=.9)
        b.box((cx,y-.62,.22),(2.5,.6,.4),P['white'],ch=.05)
    b.box((0,y-.04,1.75),(1.7,.12,2.7),P['white'],ch=.04); [b.box((s*.40,y-.12,1.70),(.74,.08,2.5),P['lantt'],WOOD,.03) for s in (-1,1)]; [b.box((s*.40,y-.17,2.15),(.46,.04,1.0),P['glow'],PLAIN,.01,slot='Glow',par=.6) for s in (-1,1)]; [ball(b,(s*.10,y-.22,1.5),.06,P['goldb'],METAL) for s in (-1,1)]
    for i in range(2): b.box((0,y-.55-.35*i,.42-.22*i),(2.2+.4*i,.75,.24),P['marble'],ch=.04)
    b.box((0,y-.22,4.25),(4.6,.16,.80),P['plum'],WOODH,.06); b.box((0,y-.20,4.25),(4.8,.12,.98),P['goldb'],METAL,.06); b.text('CHROMA',.62,T(0,y-.32,4.24),P['goldb'],PLAIN,.03,slot='Glow',par=.9)
    # the sign everybody remembers: a sun hat the size of a cart
    b.push(T(0,-.6,H+.45)@rot(-.18,.10,0)); b.lathe([(3.0,.10),(3.05,.02),(2.6,.10),(1.7,.30),(1.55,.42),(1.50,1.25),(1.25,1.62),(.6,1.80),(0,1.84)],36,P['cream2'],CLOTH,ang=50,fn=lambda a,i:1+(.05*math.sin(5*a) if i<3 else 0)); b.lathe([(1.60,.38),(1.62,.80),(1.55,.84)],36,P['coral'],CLOTH)
    for s in (-1,1): b.add([(0,-1.62,.62),(s*.95,-1.75,1.05),(s*1.1,-1.70,.55),(s*.9,-1.80,.18),(s*.45,-1.95,.60)],[f[::s] for f in ((0,3,4),(3,2,4),(2,1,4),(1,0,4))],P['lantp'],CLOTH,30)
    ball(b,(0,-1.75,.62),.24,P['goldb'],METAL); [ball(b,(1.3+.5*math.cos(k*1.26),-1.45,.75+.5*math.sin(k*1.26)),.30,P['white'],seg=9) for k in range(5)]; ball(b,(1.3,-1.60,.75),.26,P['goldb'],seg=9); b.pop()
    for s in (-1,1): lantern(b,(s*1.05,y-.55,3.1),.22,P['lantp'],.5); b.lathe([(0,0),(.35,.0),(.40,.55),(.32,.6),(.30,.45),(0,.42)],14,P['white'],c=(s*1.7,y-1.05,0)); puff(b,(s*1.7,y-1.05,1.05),.55,'sakura',10,1.0,card=.6,h0=.5,h1=1.6)
    b.cbox((0,0,H/2),(W+.2,D+.3,H)); b.cbox((0,y-.35,.6),(8.6,.9,1.2)); return b
@kit
def notice_board():
    b=B(408); r=b.r
    for s in (-1,1): b.box((s*1.55,0,1.4),(.18,.18,2.9),P['wood2'],WOOD,.03); ball(b,(s*1.55,0,2.95),.14,P['goldb'],METAL)
    b.box((0,0,1.55),(3.0,.10,1.7),P['wood3'],WOODH,.02); b.box((0,-.03,2.48),(3.3,.16,.16),P['wood'],WOODH,.03); b.box((0,-.03,.66),(3.3,.16,.14),P['wood'],WOODH,.03); b.prism([(-1.95,2.75),(1.95,2.75),(1.75,2.95),(0,3.35),(-1.75,2.95)],.95,P['terra'],TERRA,.04)
    for i,(x,z,c) in enumerate(((-1.1,1.95,'cream2'),(-.35,2.0,'pinkw'),(.45,1.95,'cream2'),(1.1,1.9,'mint'),(-1.05,1.15,'goldb'),(-.2,1.2,'cream2'),(.55,1.1,'sky'),(1.15,1.2,'cream2'))): b.box((x,-.075,z),(.55+.1*(i%2),.015,.64),P[c],PLAIN,.004,r=rot(0,r.uniform(-.09,.09),0)); [b.box((x,-.09,z+q),(w,.01,h),P['char'],PLAIN,.002) for q,w,h in ((.12,.34,.05),(0,.40,.03),(-.09,.36,.03))]; ball(b,(x,-.10,z+.27),.035,P['coral'],seg=6)
    lantern(b,(-1.95,-.1,2.35),.2,P['goldb'],.4); b.cbox((0,0,1.4),(3.4,.5,2.8)); return b
@kit
def grill_stand():
    b=B(409); b.box((0,0,.5),(2.6,1.0,1.0),P['terra'],ROCK,.06); b.box((0,-.02,1.04),(2.8,1.15,.10),P['marble'],ch=.03); b.box((-.45,0,1.12),(1.5,.8,.08),P['iron'],METAL,.02); [b.box((-.45,-.34+.11*k,1.19),(1.5,.03,.03),P['iron'],METAL,.005) for k in range(7)]; b.box((-.45,0,1.10),(1.4,.7,.06),P['lant'],PLAIN,.01,slot='Glow',par=1.3)
    for k in range(4): x=-1.0+k*.36; b.tube([(x,-.6,1.24),(x,.3,1.24)],.014,5,P['wood3'],WOOD); [b.box((x,-.35+.17*j,1.26),(.12,.12,.10),P[('oxblood','coral','olive')[j%3]],PLAIN,.03) for j in range(4)]
    b.lathe([(.18,0),(.24,.02),(.24,.30),(.20,.30),(.18,.05),(0,.05)],14,P['bronze'],METAL,c=(.9,0,1.08)); [b.box((s*1.35,.45,1.55),(.10,.10,3.0),P['wood2'],WOOD,.02) for s in (-1,1)]; awning(b,-1.6,1.6,.6,3.05,1.7,.45,8,P['cream2'],P['coral']); [b.box((s*1.35,-.95,1.3),(.09,.09,2.6),P['wood2'],WOOD,.02) for s in (-1,1)]
    lantern(b,(-1.35,-1.1,2.2),.2,P['lant'],.3); lantern(b,(1.35,-1.1,2.2),.2,P['lant'],.3); b.cbox((0,0,.7),(2.8,1.1,1.4)); return b
@kit
def yard_hand():
    """a hand the size of a cart, half freed from its block"""
    b=B(410); b.box((0,0,1.1),(3.6,3.2,2.2),P['marble2'],ROCK,.12); b.box((.3,.2,2.5),(2.4,2.2,.8),P['marble3'],ROCK,.12,r=RZ(.2)); b.tube([(0,0,2.4),(0,-.1,4.0),(0,-.1,4.6)],[.72,.62,.80],12,P['white'],MARBLE); b.lathe([(.80,4.4),(1.02,5.0),(.98,5.7),(.7,6.0),(0,6.1)],16,P['white'],fn=lambda a,i:1-.28*abs(math.sin(a)))
    for k in range(4): x=(k-1.5)*.46; L=(1.35,1.7,1.6,1.2)[k]; f=.0 if k in(1,2) else .25; b.tube([(x,0,5.6),(x*1.12,-.05-f*.4,5.9+L*.45),(x*1.2,-.12-f,5.8+L)],[.23,.22,.16],9,P['white'],MARBLE)
    b.tube([(.8,-.1,5.0),(1.35,-.35,5.45),(1.45,-.55,6.0)],[.27,.24,.17],9,P['white'],MARBLE); [b.box((b.r.uniform(-2.6,2.6),-2.1-b.r.uniform(0,.8),.12),(.4,.35,.25),J(P['marble'],b.r),ROCK,.05,r=RZ(b.r.uniform(0,3))) for i in range(9)]; b.cbox((0,0,1.5),(3.6,3.2,3.4)); return b
@kit
def yard_crane():
    b=B(411); [b.tube([(x,y,0),(0,.2,6.2)],.13,7,P['wood'],WOOD) for x,y in ((-1.6,-1.2),(1.6,-1.2),(0,2.2))]; b.tube([(0,2.6,5.0),(0,-3.4,7.2)],.14,7,P['wood3'],WOOD); b.lathe([(0,-.12),(.35,-.12),(.35,.12),(0,.12)],14,P['wood2'],WOOD,c=(0,-3.2,7.1),r=rot(0,pi/2,0)); b.tube([(0,-3.35,7.0),(0,-3.35,3.4)],.035,5,P['rope'],CLOTH,caps=False); b.box((0,-3.35,2.7),(1.5,1.2,1.2),P['marble'],ROCK,.06,r=RZ(.3)); [b.box((0,-3.35,2.7),s,P['rope'],CLOTH,.02,r=RZ(.3)) for s in ((1.56,.12,1.26),(.12,1.26,1.26))]; b.lathe([(.5,-.8),(.62,-.75),(.42,-.7),(.42,.7),(.62,.75),(.5,.8)],12,P['wood3'],WOOD,c=(0,.9,1.4),r=rot(0,pi/2,0)); b.cbox((0,0,1.5),(3.0,3.0,3.0)); return b
@kit
def lighthouse2():
    """white and coral stripes, a glass crown, a gallery; the beam is added at runtime"""
    b=B(412); H=22.0; n=7; R=lambda z:3.0-1.25*(z/H); b.lathe([(4.4,-1.2),(4.3,.4),(3.6,.6),(3.5,1.0)],28,P['marble2'],ROCK)
    for i in range(n): z0=1.0+(H-1.0)*i/n; z1=1.0+(H-1.0)*(i+1)/n; b.lathe([(R(z0),z0),(R(z1),z1)],32,P['white'] if i%2==0 else P['coral'],PLASTER)
    b.lathe([(1.85,H),(2.7,H+.25),(2.75,H+.5),(1.6,H+.5)],28,P['white']); [b.tube([(math.cos(a)*2.6,math.sin(a)*2.6,H+.5),(math.cos(a)*2.6,math.sin(a)*2.6,H+1.4)],.05,5,P['goldb'],METAL) for a in [2*pi*k/16 for k in range(16)]]; b.lathe([(2.56,H+1.36),(2.64,H+1.36),(2.64,H+1.46),(2.56,H+1.46),(2.56,H+1.36)],28,P['goldb'],METAL)
    b.lathe([(1.35,H+.5),(1.35,H+2.9)],16,P['goldb'],PLAIN,slot='Glow',par=1.3,ang=10); [b.tube([(math.cos(a)*1.42,math.sin(a)*1.42,H+.5),(math.cos(a)*1.42,math.sin(a)*1.42,H+2.9)],.07,5,P['char'],METAL) for a in [2*pi*k/8 for k in range(8)]]
    b.lathe([(2.1,H+2.85),(2.0,H+3.0),(1.3,H+3.9),(.35,H+4.7),(.2,H+5.2),(0,H+5.6)],24,P['teal'],TERRA); ball(b,(0,0,H+5.8),.32,P['goldb'],METAL)
    b.box((0,-3.35,1.9),(1.5,.7,2.6),P['white'],ch=.08); b.box((0,-3.72,1.75),(1.0,.10,2.1),P['teal'],WOOD,.03); b.box((0,-4.1,.55),(2.4,1.2,.3),P['marble'],ch=.05); b.box((0,-4.7,.30),(2.8,.8,.3),P['marble2'],ch=.05)
    for z,a in ((6.5,-.5),(11.5,.4),(16.0,-.2)): b.push(RZ(a)); q=R(z); b.box((0,-q-.02,z),(.75,.2,1.2),P['white'],ch=.05); b.box((0,-q-.10,z),(.5,.1,.9),P['glow'],PLAIN,.02,slot='Glow',par=.8); b.pop()
    b.ccyl((0,0,6),3.5,14); b.cbox((0,-3.5,1.5),(1.6,1.0,3)); return b
@kit
def flower_arch():
    b=B(413); pts=[(2.6,0,-.1)]+[(math.cos(pi*k/14)*2.6,0,1.6+math.sin(pi*k/14)*2.4) for k in range(15)]+[(-2.6,0,-.1)]; b.tube(pts,.11,7,P['white'],WOOD)
    for i in range(17): p=pts[i]; puff(b,(p[0],p[1],max(.4,p[2])),b.r.uniform(.36,.55),'sakura' if i%3 else 'broad',7,.9,(0,0,0),card=.65,h0=0,h1=4.4)
    [b.ccyl((s*2.6,0,1.5),.4,3) for s in (-1,1)]; return b
if __name__=='__main__':
    a=sys.argv; main(a[a.index('--')+1:] if '--' in a else None)
