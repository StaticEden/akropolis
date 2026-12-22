"""Kits of the grounded look: plaza pieces, landmarks, storefronts. flock /tmp/bl.lock blender -b --python-exit-code 1 --python kit_v3.py -- [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
from kit_arch import grad,KITS as _K,window,tiles,column,ashlar,flowers,brazier
from kit_props import crate,amphora,barrel,pedestal,leafball
_K.clear(); pi=math.pi; NA=dict(ao=False)
P.update(coral=hx('6e2a22'),cream2=hx('cfc3a6'),goldb=hx('b48a45'),pinkw=hx('c9bda0'),mint=hx('b9b69e'),sky=hx('c2b793'),plum=hx('34262c'),lantt=hx('6fa0a8'),lantp=hx('b98a5a'),lant=hx('ffa850'),trunk=hx('8d8271'),trunkd=hx('6e6457'),char=hx('4a443c'),lilac=hx('8a8298'))
def K(name,fn,**kw): KITS[name]=lambda:[(name,fn(),kw)]
def ball(b,c,r,col,kind=PLAIN,seg=12,slot='Solid',par=0.0,sq=1.0):
    n=max(5,seg//2); b.lathe([(math.sin(pi*i/n)*r if 0<i<n else 0,-math.cos(pi*i/n)*r*sq) for i in range(n+1)],seg,col,kind,c=c,ang=80,slot=slot,par=par)
def puff(b,c,R,leaf,n,flat=.8,tree=None,card=.5,far=False,tone=1.0,sub=2,h0=None,h1=None):
    """a loose cluster of leaf cards. Normals bulge from the cluster, a little from the whole crown"""
    leaf={'sakura':'autumn','broad':'ivy'}.get(leaf,leaf); c=Vector(c); tree=Vector(tree) if tree is not None else c-Vector((0,0,R)); r=b.r; lo=h0 if h0 is not None else c.z-R; hi=h1 if h1 is not None else c.z+R; Q=__import__('mathutils').Quaternion; n=int(n*1.6)
    for i in range(n):
        z=1-1.8*(i+.5)/n; a=i*2.39996+r.uniform(-.3,.3); q=math.sqrt(max(0,1-z*z)); d=Vector((q*math.cos(a),q*math.sin(a),z)); dd=r.uniform(.45,1.0); p=c+Vector((d.x*R,d.y*R,d.z*R*flat))*dd; n1=(d+Vector((r.uniform(-.6,.6),r.uniform(-.6,.6),r.uniform(-.3,.5)))).normalized()
        t=n1.orthogonal().normalized(); t.rotate(Q(n1,r.uniform(0,6.28))); u=n1.cross(t); k=R*card*r.uniform(.8,1.2); w=(.45+.55*min(1,max(0,(p.z-lo)/max(.1,hi-lo))))*(.55+.45*dd); b.card(p,t*k,u*k,slot='Leaf_'+leaf,col=(w,w,w),nrm=lambda v:((v-c).normalized()*.6+(v-tree).normalized()*.4+Vector((0,0,.2))))
def trunk(b,pts,rad,seg=9,c=None,tw=0.0):
    c=c or P['trunk']; b.tube(pts,rad,seg,c,BARK,fn=lambda a,i:1+.12*math.sin(3*a+i*1.1+tw)+.06*math.sin(5*a-i),cols=[grad(c,.72+.36*min(1,i/3)) for i in range(len(pts))])
def lantern(b,p,r,col,rope=0.0,e=1.6):
    """small iron lantern"""
    x,y,z=p; b.lathe([(r*.55,-r),(r*.62,-r*.9),(r*.80,r*.55),(r*.70,r*.62)],6,P['glow'],PLAIN,c=(x,y,z),slot='Glow',par=e,ang=10)
    b.lathe([(0,-r*1.25),(r*.70,-r*1.12),(r*.72,-r*.95)],6,P['iron'],METAL,c=(x,y,z),ang=20); b.lathe([(r*1.0,r*.55),(r*.98,r*.68),(r*.35,r*1.15),(r*.12,r*1.4),(0,r*1.45)],6,P['iron'],METAL,c=(x,y,z),ang=20)
    for k in range(6): a=pi/3*k; b.tube([(x+math.cos(a)*r*.64,y+math.sin(a)*r*.64,z-r),(x+math.cos(a)*r*.86,y+math.sin(a)*r*.86,z+r*.58)],r*.06,4,P['iron'],METAL,caps=False)
    if rope: b.tube([(x,y,z+r*1.4),(x,y,z+rope)],.012,4,P['iron'],METAL,caps=False)
# ---------------------------------------------------------------- the stone furniture of the plaza
def scroll(b,F,u0,u1,z,h,step=.52,rad=.016,col=None):
    """running wave relief. F(u,dz,out)->point on the face"""
    n=max(1,round((u1-u0)/step)); s=(u1-u0)/n
    for i in range(n):
        c=u0+(i+.5)*s; P_=[]
        for k in range(15): t=k/14; a=-pi*.5+t*pi*2.6; q=h*.46*(1-t*.80); P_.append(F(c+math.cos(a)*q*1.15,math.sin(a)*q,.006))
        P_=[F(c-s*.5,-h*.46,.006)]+P_; b.tube(P_,[rad]*2+[rad*(1-.4*k/14) for k in range(14)],4,col or P['marble'],MARBLE,caps=False)
def arcstone(b,R0,R1,z0,z1,a0,a1,n,col,cy=0.0,kind=MARBLE,ch=.03,joint=.006):
    """a curved course of stones between two radii, chamfered; centre (0,cy), angle 0 = towards -Y"""
    for i in range(n):
        t0=a0+(a1-a0)*i/n+joint/R1; t1=a0+(a1-a0)*(i+1)/n-joint/R1; m=max(1,int((t1-t0)*R1/.45)); pr=[(R0,z0),(R1,z0),(R1,z1-ch),(R1-ch,z1),(R0+ch,z1),(R0,z1-ch)]; V=[];F=[]; k=len(pr); c=J(col,b.r,.06)
        for j in range(m+1): a=t0+(t1-t0)*j/m; V+=[(math.sin(a)*r,cy-math.cos(a)*r,z) for r,z in pr]
        for j in range(m): F+=[(j*k+q,(j+1)*k+q,(j+1)*k+(q+1)%k,j*k+(q+1)%k)[::1] for q in range(k)]
        F+=[tuple(range(k)),tuple(range(m*k,(m+1)*k))[::-1]]; V=np.array(V); cen=V.mean(0)
        G=[]
        for f in F:   # outward faces
            p=V[list(f)]; nn=np.cross(p[1]-p[0],p[2]-p[0]); mid=p.mean(0); rm=(R0+R1)/2; am=math.atan2(mid[0],-(mid[1]-cy)); ref=np.array([math.sin(am)*rm,cy-math.cos(am)*rm,(z0+z1)/2]) if len(f)==4 else cen; G.append(f if nn@(mid-ref)>=0 else f[::-1])
        b.add(V,G,c,kind,35)
def pier(b,x,y,h=1.25,r=.74,yaw=pi/8,top=True):
    """eight-sided stone pier with a flaring foot and a carved band"""
    b.push(T(x,y,0)@RZ(yaw)); k=r/.74; pr=[(1.06*k,-.4),(1.06*k,.10),(1.0*k,.16),(.98*k,.24),(.80*k,.40),(.75*k,.50),(.75*k,h-.34),(.82*k,h-.28),(.86*k,h-.20),(.98*k,h-.12),(.98*k,h-.02),(.92*k,h+.03),(.62*k,h+.12)]+([(.50*k,h+.34),(.44*k,h+.40),(0,h+.40)] if top else [(0,h+.12)])
    b.lathe(pr,8,P['marble'],MARBLE,ang=20); q=.75*k*math.cos(pi/8)
    for i in range(8):
        b.push(RZ(pi/8+i*pi/4)@T(q,0,0)@RZ(pi/2)); w=.75*k*math.sin(pi/8)*2-.10; z=(.50+h-.34)/2; hh=h-.34-.50-.08
        if hh>.12: b.box((0,-.004,z),(w,.02,hh),P['marble3'],MARBLE,.008); scroll(b,lambda u,dz,o:(u,-.018-o,z+dz),-w/2+.02,w/2-.02,z,hh*.72,.26,.011)
        b.pop()
    b.pop()
def ironpost(b,z0,h,r=.075):
    """turned iron column: collars, a long waist, a fluted middle"""
    q=[(r*2.6,0),(r*2.7,.05),(r*2.2,.10),(r*1.5,.18),(r*1.9,.26),(r*1.2,.34),(r*1.05,.5)]; n=max(2,int((h-1.4)/.8))
    for i in range(n): z=.55+(h-1.35)*i/n; d=(h-1.35)/n; q+=[(r*(1.0-.12*i/n),z+d*.1),(r*(.95-.12*i/n),z+d*.78),(r*1.55,z+d*.84),(r*1.7,z+d*.88),(r*1.55,z+d*.92),(r*.95,z+d*.97)]
    q+=[(r*.9,h-.5),(r*1.6,h-.42),(r*1.9,h-.34),(r*1.2,h-.26),(r*.9,h-.1),(r*1.4,h-.03),(0,h+.05)]; b.lathe([(a,z0+c) for a,c in q],12,P['iron'],METAL,ang=40,fn=lambda a,i:1+(.05*math.cos(6*a)))
def curl(b,p,s,k,rad=.018,axis=1,up=1,turns=1.4,col=None):
    """iron scroll in the xz plane from p, size s"""
    pts=[]
    for i in range(20): t=i/19; a=pi*(1-t*turns*1.6); q=s*(1-.78*t); pts.append((p[0]+k*(s+math.cos(a)*q),p[1],p[2]+up*math.sin(a)*q))
    b.tube(pts,[rad*(1-.5*i/19) for i in range(20)],5,col or P['iron'],METAL)
def heavybanner(b,x0,w,L,ztop,y,col,emb=0,yaw=0.0):
    """heavy cloth with a woven border, a device and a forked, weighted end"""
    gold=P['gold']; dark=grad(col,.55)
    def fn(u,v): z=ztop-L*v-(.42*(1-abs(u-.5)*2)*(-1) if False else 0)+(.38*(1-abs(abs(u-.5)*4-1)) if v>.985 else 0)*-1; return (x0+(u-.5)*w*(1-.02*math.sin(v*3)),y+.055*math.sin(v*5.5+u*3)+.03*math.sin(u*9+v*2),z)
    def cc(u,v):
        x=(u-.5)*w; yy=(v-.36)*L; q=math.hypot(x,yy); R=w*.30
        if u<.045 or u>.955: return dark
        if .055<u<.085 or .915<u<.945 or .965<v<.985: return gold
        if abs(q-R)<w*.022 or abs(q-R*.80)<w*.010: return gold
        if emb==0 and (abs(x)<w*.018 and abs(yy)<R*.74 or abs(abs(x)-w*.11)<w*.016 and -R*.55<yy<R*.40 or abs(yy-R*.42)<w*.018 and abs(x)<w*.13): return gold     # a small trident-lyre
        if emb==1 and (q<R*.26 or q<R*.70 and abs(math.sin(4*math.atan2(yy,x)))>.93): return gold                                                        # an eight-rayed star
        if .80<v<.93 and int((u*14+ (v-.80)*30))%4==0: return dark
        return col
    b.push(RZ(yaw)); b.sheet(fn,26,54,col,sway=lambda u,v:.10+v*.75,cols=cc); b.tube([(x0-w*.56,y,ztop+.02),(x0+w*.56,y,ztop+.02)],.028,7,P['iron'],METAL); [ball(b,(x0+s*w*.58,y,ztop+.02),.055,P['bronze'],METAL,8) for s in (-1,1)]; b.pop()
def _pole(col,emb):
    b=B(71); pier(b,0,0); ironpost(b,1.6,5.4,.085); b.tube([(0,0,6.35),(.35,0,6.45),(1.55,0,6.35)],[.04,.034,.022],7,P['iron'],METAL); curl(b,(.08,0,6.05),.17,1,.016); curl(b,(.45,0,6.22),.10,1,.012,up=-1); heavybanner(b,.86,1.15,3.7,6.28,0,col,emb); b.lathe([(.07,7.0),(.12,7.1),(.05,7.25),(.09,7.35),(0,7.75)],10,P['bronze'],METAL); lantern(b,(-.52,0,5.55),.16,P['glow'],.62,2.2); b.tube([(0,0,6.15),(-.30,0,6.32),(-.52,0,6.2)],[.03,.025,.018],6,P['iron'],METAL); b.ccyl((0,0,.7),.86,1.7); b.ccyl((0,0,4),.2,6); return b
K('banner_pole',lambda:_pole(P['oxblood'],0)); K('banner_pole2',lambda:_pole(P['blue'],1))
def lamp_glass():
    b=B(70); b.lathe([(.36,-.3),(.36,.10),(.32,.15),(.27,.17),(0,.17)],8,P['marble2'],MARBLE,ang=20); b.lathe([(.075,3.12),(.085,3.14),(.135,3.42),(.12,3.44)],6,P['glow'],PLAIN,slot='Glow',par=2.0,ang=10); b.ccyl((0,0,1.5),.24,3); return b
K('lamp_glass',lamp_glass,ao=False)
@kit
def bench():
    b=B(72)
    b.box((0,0,.40),(2.06,.56,.12),P['marble'],ch=.035); b.box((0,.02,.315),(1.90,.44,.05),P['marble2'],ch=.015)
    for s in (-1,1): b.box((s*.72,.01,.15),(.26,.42,.30),P['marble2'],ch=.03,taper=.88); b.box((s*.72,.01,.03),(.34,.50,.08),P['marble3'],ch=.02); scroll(b,lambda u,dz,o:(s*.72+u,-.212-o,.17+dz),-.10,.10,.17,.17,.2,.012)
    b.cbox((0,0,.23),(2.04,.54,.46)); return b
@kit
def tree_ring():
    """round planter with a stone seat all the way round; the tree is a kit of its own"""
    b=B(420); arcstone(b,2.72,3.10,-.3,.92,0,2*pi,22,P['marble2']); arcstone(b,2.64,3.20,.92,1.05,0,2*pi,18,P['marble'],ch=.035); arcstone(b,3.08,3.62,-.3,.10,0,2*pi,20,P['marble3']); arcstone(b,3.08,3.50,.10,.34,0,2*pi,20,P['marble2']); arcstone(b,3.08,3.74,.34,.46,0,2*pi,20,P['marble'],ch=.03)
    scroll(b,lambda u,dz,o:(math.sin(u/3.5)*(3.505+o),-math.cos(u/3.5)*(3.505+o),.22+dz),0,2*pi*3.5,.22,.20,.55,.013)
    b.lathe([(2.74,.86),(1.6,.93),(0,.98)],24,hx('4a3a28'),SOIL)
    for i in range(52): a=b.r.uniform(0,6.28); q=2.55*math.sqrt(b.r.uniform(.06,1)); s=b.r.uniform(.22,.36); sl=b.r.choice(['Leaf_poppy','Leaf_daisy','Leaf_wild','Leaf_poppy','Leaf_grass','Leaf_grass','Leaf_grass']); t=b.r.uniform(0,pi); [b.card((math.cos(a)*q,math.sin(a)*q,.90+s),(math.cos(t+k)*s,math.sin(t+k)*s,0),(0,0,s),slot=sl,nrm=lambda v:(v.x*.05,v.y*.05,1)) for k in (0,1.57)]
    b.ccyl((0,0,.23),3.74,.46); b.ccyl((0,0,.55),3.18,1.1); return b
@kit
def exedra():
    """long curved seat with a flower bed behind it and a pier at each end. faces -Y, bends round a point 20.5 m in front"""
    b=B(421); R=20.5; A=.170
    def arc(r0,r1,z0,z1,n,c,ch=.03): b.push(T(0,-R,0)@RZ(pi)); arcstone(b,r0,r1,z0,z1,-A,A,n,c,0.0,MARBLE,ch); b.pop()
    arc(R-.02,R+.60,-.3,.10,9,P['marble3']); arc(R+.06,R+.60,.10,.34,8,P['marble2']); arc(R-.06,R+.60,.34,.46,7,P['marble']); arc(R+.60,R+.92,-.3,.94,9,P['marble2']); arc(R+.54,R+1.0,.94,1.07,7,P['marble'],.035); arc(R+2.3,R+2.6,-.3,.80,8,P['marble2']); arc(R+2.24,R+2.68,.80,.92,7,P['marble'])
    cy=-R
    F=lambda u,dz,o:(math.sin(u/R)*(R+.05-o),cy+math.cos(u/R)*(R+.05-o)*1.0,.22+dz)
    scroll(b,F,-A*R+.7,A*R-.7,.22,.20,.55,.013); L=A*R
    b.sheet(lambda u,v:(math.sin((u-.5)*2*A)*(R+.9+1.45*v),cy+math.cos((u-.5)*2*A)*(R+.9+1.45*v),.80+.05*math.sin(u*9)*math.sin(v*3)),14,3,hx('4a3a28'),SOIL,'Solid')
    for i in range(62): a=b.r.uniform(-A*.93,A*.93); q=R+b.r.uniform(1.08,2.2); s=b.r.uniform(.20,.34); sl=b.r.choice(['Leaf_poppy','Leaf_daisy','Leaf_wild','Leaf_poppy','Leaf_grass','Leaf_grass','Leaf_grass']); t=b.r.uniform(0,pi); [b.card((math.sin(a)*q,cy+math.cos(a)*q,.80+s),(math.cos(t+k)*s,math.sin(t+k)*s,0),(0,0,s),slot=sl,nrm=lambda v:(0,-.1,1)) for k in (0,1.57)]
    for s in (-1,1):
        x=math.sin(s*A)*(R+.75); y=cy+math.cos(A)*(R+.75); pier(b,x+s*.35,y,1.35,.80); b.push(T(x+s*.35,y,0)); ironpost(b,1.7,3.1,.07); curl(b,(.05,0,4.55),.13,1,.014); curl(b,(-.05,0,4.55),.13,-1,.014); lantern(b,(0,0,5.15),.24,P['glow'],0,2.4); b.lathe([(.05,5.45),(.03,5.6),(.06,5.66),(0,5.85)],8,P['iron'],METAL); b.pop(); b.ccyl((x+s*.35,y,.8),.95,1.7); xx=math.sin(s*A)*(R+1.6); yy=cy+math.cos(A)*(R+1.6); b.box((xx,yy,.30),(.34,1.75,1.0),P['marble2'],ch=.03,r=RZ(-s*A)); b.box((xx,yy,.86),(.44,1.80,.12),P['marble'],ch=.03,r=RZ(-s*A))
    for k in range(6): a=A*(-1+(2*k+1)/6); b.cbox((math.sin(a)*(R+.27),cy+math.cos(a)*(R+.27),.23),(2*A*R/6*1.03,.66,.46),-a); b.cbox((math.sin(a)*(R+1.6),cy+math.cos(a)*(R+1.6),.53),(2*A*R/6*1.05,2.05,1.06),-a)
    return b
@kit
def boutique():
    """Chroma's: two bays of dressed stone, tall shop windows between timber posts, a deep oxblood awning"""
    b=B(407); W,D,H=9.0,7.0,5.4; y=-D/2; b.box((0,0,H/2),(W,D,H),P['cream'],PLASTER,.05); b.box((0,-.02,1.55),(W+.10,D+.10,3.1),P['marble2'],ASHLAR,.04); b.box((0,0,.25),(W+.36,D+.36,.6),P['marble3'],ch=.06); b.box((0,0,3.18),(W+.34,D+.34,.20),P['marble'],ch=.05); b.box((0,-.05,H+.10),(W+.62,D+.70,.26),P['marble'],ch=.07); b.box((0,-.05,H-.10),(W+.36,D+.36,.14),P['marble2'],ch=.04)
    for i in range(16): b.box((-W/2+.3+i*(W-.6)/15,y-.22,H-.10),(.16,.22,.18),P['marble2'],ch=.02)
    for s in (0,1): tiles(b,W+.7,D/2+.45,1.35,T(0,0,H+.22)@RZ(pi*s)@T(0,-D/2-.45,0))
    for x in (-4.35,-1.45,1.45,4.35): b.box((x,y-.14,1.62),(.34,.26,3.0),P['wood2'],WOOD,.03); b.box((x,y-.16,.55),(.44,.34,.7),P['marble'],ch=.03); b.box((x,y-.20,2.98),(.50,.40,.20),P['wood'],WOOD,.03)
    b.box((0,y-.20,3.14),(W+.1,.38,.22),P['wood2'],WOODH,.03)
    for s in (-1,1):
        cx=s*2.9; w=2.5; b.box((cx,y-.02,1.85),(w,.06,2.0),P['glow'],PLAIN,.01,slot='Glow',par=.35); b.box((cx,y-.42,.80),(w+.1,.85,.16),P['wood'],WOODH,.02); b.box((cx,y-.40,.40),(w-.1,.70,.75),P['wood2'],WOOD,.02)
        for k in range(4): b.box((cx-w/2+k*w/3,y-.10,1.85),(.06,.09,2.05),P['wood2'],WOOD,.01)
        for z in (1.45,2.25,2.86): b.box((cx,y-.10,z),(w,.08,.05),P['wood2'],WOODH,.01)
        for q,c,c2 in ((-.62,'oxblood','linen') if s<0 else (-.62,'blue','gold'),(.62,'olive','saffron') if s<0 else (.62,'violet','bone')):
            b.push(T(cx+q,y-.44,.88)); b.lathe([(.16,0),(.18,.03),(.03,.06),(.025,.62)],10,P['iron'],METAL); b.lathe([(.30,.42),(.27,.55),(.155,.93),(.20,1.16),(.215,1.28),(.15,1.40),(.065,1.44),(.055,1.54),(0,1.56)],14,P[c],CLOTH,fn=lambda a,i:1+(.07*math.sin(7*a) if i<2 else -.12*abs(math.sin(a))) ); b.lathe([(.165,.90),(.178,.93),(.165,.97)],14,P[c2],CLOTH,fn=lambda a,i:1-.12*abs(math.sin(a))); b.lathe([(0,1.54),(.05,1.57),(0,1.64)],8,P['wood3'],WOOD); b.pop()
    b.box((0,y-.05,1.42),(1.5,.10,2.4),P['wood2'],WOOD,.02); [b.box((s*.37,y-.12,1.40),(.68,.07,2.3),P['oxblood'],WOOD,.02) for s in (-1,1)]; [b.box((s*.37,y-.16,1.85),(.44,.03,1.0),P['glow'],PLAIN,.01,slot='Glow',par=.5) for s in (-1,1)]; [ball(b,(s*.08,y-.20,1.25),.04,P['bronze'],METAL,8) for s in (-1,1)]
    for i in range(2): b.box((0,y-.45-.34*i,.20-.13*i),(2.1+.3*i,.60,.26),P['marble'],ch=.03)
    awning2(b,0,y-.25,3.95,W-.3,1.75,P['oxblood'],P['linen'],.75)
    b.box((0,y-.30,4.42),(4.4,.12,.72),P['wood2'],WOODH,.04); b.box((0,y-.27,4.42),(4.6,.10,.88),P['bronze'],METAL,.04); b.text('CHROMA',.50,T(0,y-.38,4.42),P['gold'],METAL,.02)
    for x in (-3.2,3.2): window(b,x,3.75,.8,1.1,y,P['oxblood'],lit=True)
    for s in (-1,1): lantern(b,(s*4.35,y-.55,3.35),.15,P['glow'],.40,2.0); b.tube([(s*4.35,y-.1,3.75),(s*4.35,y-.55,3.78)],.018,5,P['iron'],METAL)
    for s in (-1,1): b.box((s*4.0,y-.95,.28),(.70,.70,.56),P['marble2'],ch=.04); puff(b,(s*4.0,y-.95,1.05),.50,'ivy',26,1.1,card=.42,h0=.5,h1=1.6)
    b.cbox((0,0,H/2),(W+.2,D+.3,H)); b.cbox((0,y-.35,.6),(8.6,.9,1.2)); return b
def awning2(b,x,y,z,w,d,c1,c2,drop):
    n=max(4,round(w/.55))
    def f(u,v):
        q=min(v/.86,1); sag=.05*math.sin(q*pi)+.03*math.sin(u*n*2*pi)*q; zz=z-drop*q-sag-(.24*(v-.86)/.14*(1 if v>.86 else 0)*(.75+.25*abs(math.sin(u*n*pi))) if v>.86 else 0); return (x+(u-.5)*w,y-d*q-(.02 if v>.86 else 0),zz)
    b.sheet(f,n*4,8,c1,cols=lambda u,v:(c2 if (v>.955 or int(u*n)%2 and False) else (grad(c1,.72) if int(u*n)%2 else c1)),sway=lambda u,v:max(0,v-.3)*.35)
    for s in (-1,1): b.tube([(x+s*w*.49,y,z-drop-.35),(x+s*w*.49,y-d*.98,z-drop+.02)],.022,6,P['iron'],METAL)
    b.tube([(x-w*.5,y-d,z-drop),(x+w*.5,y-d,z-drop)],.022,6,P['iron'],METAL)
def awning(b,x0,x1,y,z,out,drop,n,c1,c2): awning2(b,(x0+x1)/2,y,z,x1-x0,out,c1,c2,drop)
LC=('glow',)*4
def great_olive():
    b=B(401); r=b.r
    for k in range(8):   # intertwined strands, flaring into roots
        a0=2*pi*k/8; p=[]; rad=[]
        for i in range(9): t=i/8; z=-0.6+t*8.2; q=4.6*(1-min(1,t*3.2))**2+1.35-.35*t+.25*math.sin(t*7+k); a=a0+t*1.9; p.append((math.cos(a)*q,math.sin(a)*q,z)); rad.append(.95-.30*t+(.25 if i<2 else 0)-(.55 if i==0 else 0))
        trunk(b,p,rad,8,P['wood3'] if k%2 else P['trunk'],k)
    PF=[(.02,7.2,9.4,3.7),(.15,6.6,11.6,3.6),(.29,7.6,9.0,3.6),(.43,6.4,11.8,3.9),(.57,7.6,9.6,3.6),(.71,6.8,12.0,3.7),(.86,7.4,9.8,3.7),(.3,2.0,14.4,4.4),(.8,2.4,14.0,4.0)]; tips=[]
    for t,d,z,q in PF:
        a=t*2*pi; e=Vector((math.cos(a)*d,math.sin(a)*d,z)); m=Vector((math.cos(a-.3)*d*.45,math.sin(a-.3)*d*.45,7.4+(z-8)*.35)); trunk(b,[(math.cos(a-.6)*.8,math.sin(a-.6)*.8,6.2),tuple(m),tuple(e)],[.85,.55,.22],7); puff(b,e,q,'olive',120,.70,(0,0,6),card=.27,h0=6,h1=17.5); tips.append((e,q))
    for i in range(9):   # lanterns under the crown
        e,q=tips[i%7]; a=r.uniform(0,6.28); s=r.uniform(.2,.85)*q; x,y=e.x+math.cos(a)*s,e.y+math.sin(a)*s; z=e.z-q*.62-r.uniform(.6,2.4); lantern(b,(x,y,max(4.0,z)),r.uniform(.16,.22),P['glow'],2.4)
    b.box((0,-4.6,.35),(2.6,.9,.22),P['marble2'],ch=.05); [b.box((s*1.0,-4.6,.12),(.35,.7,.5),P['marble3'],ch=.04) for s in (-1,1)]
    amphora(b,(-.7,-4.6,.46),.55,P['ochre'],P['teal']); lantern(b,(.75,-4.6,.78),.26,P['goldb']); 
    b.ccyl((0,0,3),2.5,7.0); b.cbox((0,-4.6,.3),(2.6,.9,.8)); return b
K('great_olive',great_olive)
def smile_head():
    b=B(402); r=b.r; nu,nv=168,120; V=[];C=[];F=[]; g=lambda x,s: math.exp(-(x/s)**2); MO=Vector((3,1,7))
    for j in range(nv+1):
        v=-pi/2+pi*j/nv
        for i in range(nu):
            u=2*pi*i/nu; u=u if u<pi else u-2*pi   # u=0 looks at -Y
            d=Vector((math.sin(u)*math.cos(v),-math.cos(u)*math.cos(v),math.sin(v))); q=1.0; dark=0.0; blush=0.0; f=math.cos(u)>0
            if f:
                au=abs(u); eu=(au-.40)/.21; q+=.055*g(au-.52,.26)*g(v+.17,.20); q+=.045*g(u,.55)*g(v+.80,.22)                       # cheeks, chin
                q+=.17*g(u,.085)*(max(0,min(1,(.22-v)/.34))**1.2 if v>-.13 else g(v+.13,.055))                                  # nose
                q+=.05*g(v-(.36-.10*((au-.42)/.35)**2),.055)*(1 if .08<au<.80 else 0)                                          # brows
                q-=.045*g(au-.42,.20)*g(v-.12,.13)   # sockets
                if abs(eu)<1.0: e_=max(0,1-eu*eu); hi_=.12+.085*e_; lo_=.12-.060*e_; q+=.030*max(0,1-((v-.13)/.10)**2)*e_; q+=.020*(g(v-hi_,.016)+.7*g(v-lo_,.014)); dark=max(dark,.42*g(v-hi_-.020,.012))   # blank almond eyes between heavy lids
                if au<.30: c0=-.43+.55*u*u; f_=max(0,1-(au/.30)**2); q+=.030*g(v-c0-.036,.030)*f_*(1-.35*g(u,.03))+.036*g(v-c0+.045,.036)*f_; k=g(v-c0,.012); q-=.030*k*f_**.4; dark=max(dark,.5*k)   # closed lips, turned up at the corners
                q-=.03*g(au-.53,.05)*g(v+.28,.06); blush=0
            jaw=1-.16*max(0,-math.sin(v))**1.3*(1 if f else .4); p=Vector((d.x*3.35*jaw*q,d.y*3.7*q,d.z*4.35)); V.append(tuple(p)); w=mnoise.noise(Vector(p)*.55); cr=abs(mnoise.noise(Vector(p)*.42+MO))
            c=Vector(P['marble']).lerp(Vector(P['marble2']),.5+.5*w); c=c.lerp(Vector(hx('ff9eae')),.55*blush); c=c.lerp(Vector(hx('6b6256')),.6*min(1,dark)); c=c.lerp(Vector(hx('6f675b')),.75*(cr<.012)); mo=p.z/4.35+.28*mnoise.noise(Vector(p)*.8+MO)
            if mo>.78 or (mo<-.52 and w>-.2): c=c.lerp(Vector(hx('5d6338')),.7)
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
        a=pi*(-.02+1.04*i/19); s=1 if i%2 else -1; x,y=math.cos(a)*3.55,-math.sin(a)*3.85; z=2.05+.75*math.sin(a); b.push(T(x,y,z)@RZ(math.atan2(y,x)-pi/2)@rot(-.2,.55*s,0)); b.add([(0,0,-.1),(.24,.10,.45),(0,.16,1.05),(-.24,.10,.45),(0,.20,.45)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,3),(1,3,2)],P['bronze'],METAL,60); b.pop()
    b.pop()
    for c,R in (((.4,.6,7.3),1.0),((-1.2,.9,6.9),.8),((1.6,1.5,6.6),.75)): puff(b,c,R,'ivy',34,.7,(0,0,5),card=.42,h0=6,h1=8.2)
    b.push(T(-6.2,-2.2,-.2)@RZ(.5))   # a hand resting in the grass beside it
    for k in range(4): x=(k-1.5)*.62; L=(1.5,1.8,1.7,1.35)[k]; b.tube([(x,.9,.45),(x,.2,.85),(x,-L*.45,.80),(x,-L,.30)],[.30,.30,.27,.20],9,P['marble'],MARBLE)
    b.tube([(1.2,1.2,.4),(1.75,.5,.75),(1.8,-.2,.55)],[.34,.30,.22],9,P['marble'],MARBLE); b.lathe([(1.35,-.3),(1.45,.3),(1.1,.75),(0,.9)],14,P['marble2'],c=(0,1.7,0),fn=lambda a,i:1+.08*math.sin(2*a)); b.pop()
    b.ccyl((0,0,3),3.3,8); b.cbox((-6.2,-1.6,.6),(3.4,4.2,1.8),.5); return b
K('smile_head',smile_head,rays=10,reach=1.6)
def frozen_wave():
    b=B(403); r=b.r; prof=[(9.5,-.6),(7.2,3.0),(4.8,7.6),(1.8,11.6),(-2.2,14.2),(-6.4,14.6),(-9.6,12.6),(-11.2,9.4),(-10.2,10.4),(-7.4,11.6),(-3.8,10.6),(-1.2,7.6),(-.2,3.6),(-.6,-.6)]; m=len(prof); ns=54; V=[];C=[];F=[]; top=[]
    ev=lambda s:.40+.60*math.cos(s*pi*.46)**1.2
    for i in range(ns+1):
        s=-1+2*i/ns; e=ev(s); x=s*17
        for j,(y,z) in enumerate(prof):
            k=e*(1+.05*math.sin(s*9)+.04*mnoise.noise(Vector((s*6,j*.3,2)))); f=1+.13*math.sin(s*46)+.09*math.sin(s*29+1) if j in (6,7,8) else 1.0
            V.append((x+.7*math.sin(j*.8+s*3),y*(k if y<0 else (.5+.5*k))*(f if y<0 else 1),z*k)); h=max(0,z)/14.6; c=Vector(hx('2f8fd8')).lerp(Vector(hx('bfeeff')),h**1.3)
            if j in (5,6,7): c=Vector((.8,.85,.9))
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
    b.sheet(lambda u,v:(.05+math.sin(u*pi)*.35,.3+(u*1.6-.1)*(1-v*.15),3.4-v*2.2),4,6,P['linen'],sway=lambda u,v:u*.8,cols=lambda u,v:P['oxblood'] if int(v*6)%2 else P['linen']); b.box((0,.3,.5),(1.7,.35,.07),P['wood3'],WOODH); b.pop()
    for i in range(5): x=-12.8+i*6.4; e=ev(x/17); b.cbox((x,4.2,5.2*e),(6.5,8.4,10.4*e))
    return b
K('frozen_wave',frozen_wave,ao=False)
def sky_gate(R=4.0):
    """an old bronze ring set in worn stone, twelve notches, a still disc of water inside"""
    a=B(404); X=rot(pi/2,0,0)
    for k in range(16):
        a.push(rot(0,2*pi*k/16,0)); n=5; w=.375
        V=[];F=[]
        for i in range(n+1):
            t=-w/2+w*i/n; 
            for r,y in ((R-.36,-.34),(R+.46,-.42),(R+.62,-.20),(R+.62,.20),(R+.46,.42),(R-.36,.34)): V.append((math.sin(t)*r,y,math.cos(t)*r))
        for i in range(n): F+=[(i*6+q,i*6+(q+1)%6,(i+1)*6+(q+1)%6,(i+1)*6+q) for q in range(6)]
        F+=[tuple(range(6))[::-1],tuple(range(n*6,n*6+6))]; a.add(V,F,J(P['marble2'],a.r,.10),MARBLE,30); a.pop()
    a.lathe([(R-.44,-.40),(R-.30,-.46),(R-.10,-.46),(R-.10,.46),(R-.30,.46),(R-.44,.40),(R-.44,-.40)],64,P['bronze'],METAL,r=X,ang=30)
    for k in range(12): a.push(rot(0,2*pi*k/12,0)); a.box((0,-.44,R+.18),(.20 if k%3 else .34,.12,.42 if k%3 else .60),P['bronze'],METAL,.03); a.lathe([(.09,0),(.07,.05),(0,.07)],8,P['lantt'],PLAIN,c=(0,-.50,R+.18),r=rot(pi/2),slot='Glow',par=.9) if k%3==0 else None; a.pop()
    for s in (-1,1): a.box((s*1.5,0,-R-.55),(1.6,1.5,1.2),P['marble3'],ch=.10); a.box((s*2.6,0,-R-.1),(1.0,1.3,1.5),P['marble2'],ch=.10)
    d=B(405); N=48; d.raw([(math.cos(2*pi*k/N)*(R-.4),0,math.sin(2*pi*k/N)*(R-.4)) for k in range(N)],[(0,-1,0)]*N,[tuple(range(N))],(1,1,1),slot='Portal',uv=[(.5+.5*math.cos(2*pi*k/N),.5+.5*math.sin(2*pi*k/N)) for k in range(N)])
    o=B(406)
    for k in range(7): o.push(rot(0,2*pi*k/7,0)@T(0,0,R+1.7+.4*(k%2))@rot(k*1.3,k*.7,k*2.1)); o.box((0,0,0),(.55,.42,.5),J(P['marble3'],o.r,.1),MARBLE,.07); o.pop()
    return [('frame',a),('disc',d,NA),('outer',o,NA)]
KITS['sky_gate']=sky_gate
@kit
def notice_board():
    b=B(408); r=b.r
    for s in (-1,1): b.box((s*1.55,0,1.4),(.18,.18,2.9),P['wood2'],WOOD,.03); ball(b,(s*1.55,0,2.95),.14,P['goldb'],METAL)
    b.box((0,0,1.55),(3.0,.10,1.7),P['wood3'],WOODH,.02); b.box((0,-.03,2.48),(3.3,.16,.16),P['wood'],WOODH,.03); b.box((0,-.03,.66),(3.3,.16,.14),P['wood'],WOODH,.03); b.prism([(-1.95,2.75),(1.95,2.75),(1.75,2.95),(0,3.35),(-1.75,2.95)],.95,P['terra'],TERRA,.04)
    for i,(x,z,c) in enumerate(((-1.1,1.95,'cream2'),(-.35,2.0,'pinkw'),(.45,1.95,'cream2'),(1.1,1.9,'mint'),(-1.05,1.15,'goldb'),(-.2,1.2,'cream2'),(.55,1.1,'sky'),(1.15,1.2,'cream2'))): b.box((x,-.075,z),(.55+.1*(i%2),.015,.64),P[c],PLAIN,.004,r=rot(0,r.uniform(-.09,.09),0)); [b.box((x,-.09,z+q),(w,.01,h),P['char'],PLAIN,.002) for q,w,h in ((.12,.34,.05),(0,.40,.03),(-.09,.36,.03))]; ball(b,(x,-.10,z+.27),.035,P['coral'],seg=6)
    lantern(b,(-1.95,-.1,2.35),.15,P['glow'],.4); b.cbox((0,0,1.4),(3.4,.5,2.8)); return b
@kit
def grill_stand():
    b=B(409); b.box((0,0,.5),(2.6,1.0,1.0),P['terra'],ROCK,.06); b.box((0,-.02,1.04),(2.8,1.15,.10),P['marble'],ch=.03); b.box((-.45,0,1.12),(1.5,.8,.08),P['iron'],METAL,.02); [b.box((-.45,-.34+.11*k,1.19),(1.5,.03,.03),P['iron'],METAL,.005) for k in range(7)]; b.box((-.45,0,1.10),(1.4,.7,.06),P['glow'],PLAIN,.01,slot='Glow',par=1.3)
    for k in range(4): x=-1.0+k*.36; b.tube([(x,-.6,1.24),(x,.3,1.24)],.014,5,P['wood3'],WOOD); [b.box((x,-.35+.17*j,1.26),(.12,.12,.10),P[('oxblood','coral','olive')[j%3]],PLAIN,.03) for j in range(4)]
    b.lathe([(.18,0),(.24,.02),(.24,.30),(.20,.30),(.18,.05),(0,.05)],14,P['bronze'],METAL,c=(.9,0,1.08)); [b.box((s*1.35,.45,1.55),(.10,.10,3.0),P['wood2'],WOOD,.02) for s in (-1,1)]; awning(b,-1.6,1.6,.6,3.05,1.7,.45,8,P['cream2'],P['coral']); [b.box((s*1.35,-.95,1.3),(.09,.09,2.6),P['wood2'],WOOD,.02) for s in (-1,1)]
    lantern(b,(-1.35,-1.1,2.2),.2,P['glow'],.3); lantern(b,(1.35,-1.1,2.2),.2,P['glow'],.3); b.cbox((0,0,.7),(2.8,1.1,1.4)); return b
@kit
def yard_hand():
    """a hand the size of a cart, half freed from its block"""
    b=B(410); b.box((0,0,1.1),(3.6,3.2,2.2),P['marble2'],ROCK,.12); b.box((.3,.2,2.5),(2.4,2.2,.8),P['marble3'],ROCK,.12,r=RZ(.2)); b.tube([(0,0,2.4),(0,-.1,4.0),(0,-.1,4.6)],[.72,.62,.80],12,P['marble'],MARBLE); b.lathe([(.80,4.4),(1.02,5.0),(.98,5.7),(.7,6.0),(0,6.1)],16,P['marble'],fn=lambda a,i:1-.28*abs(math.sin(a)))
    for k in range(4): x=(k-1.5)*.46; L=(1.35,1.7,1.6,1.2)[k]; f=.0 if k in(1,2) else .25; b.tube([(x,0,5.6),(x*1.12,-.05-f*.4,5.9+L*.45),(x*1.2,-.12-f,5.8+L)],[.23,.22,.16],9,P['marble'],MARBLE)
    b.tube([(.8,-.1,5.0),(1.35,-.35,5.45),(1.45,-.55,6.0)],[.27,.24,.17],9,P['marble'],MARBLE); [b.box((b.r.uniform(-2.6,2.6),-2.1-b.r.uniform(0,.8),.12),(.4,.35,.25),J(P['marble'],b.r),ROCK,.05,r=RZ(b.r.uniform(0,3))) for i in range(9)]; b.cbox((0,0,1.5),(3.6,3.2,3.4)); return b
@kit
def yard_crane():
    b=B(411); [b.tube([(x,y,0),(0,.2,6.2)],.13,7,P['wood'],WOOD) for x,y in ((-1.6,-1.2),(1.6,-1.2),(0,2.2))]; b.tube([(0,2.6,5.0),(0,-3.4,7.2)],.14,7,P['wood3'],WOOD); b.lathe([(0,-.12),(.35,-.12),(.35,.12),(0,.12)],14,P['wood2'],WOOD,c=(0,-3.2,7.1),r=rot(0,pi/2,0)); b.tube([(0,-3.35,7.0),(0,-3.35,3.4)],.035,5,P['rope'],CLOTH,caps=False); b.box((0,-3.35,2.7),(1.5,1.2,1.2),P['marble'],ROCK,.06,r=RZ(.3)); [b.box((0,-3.35,2.7),s,P['rope'],CLOTH,.02,r=RZ(.3)) for s in ((1.56,.12,1.26),(.12,1.26,1.26))]; b.lathe([(.5,-.8),(.62,-.75),(.42,-.7),(.42,.7),(.62,.75),(.5,.8)],12,P['wood3'],WOOD,c=(0,.9,1.4),r=rot(0,pi/2,0)); b.cbox((0,0,1.5),(3.0,3.0,3.0)); return b
@kit
def lighthouse2():
    """pale stone and slate bands, a glass crown, a gallery; the beam is added at runtime"""
    b=B(412); H=22.0; n=7; R=lambda z:3.0-1.25*(z/H); b.lathe([(4.4,-1.2),(4.3,.4),(3.6,.6),(3.5,1.0)],28,P['marble2'],ROCK)
    for i in range(n): z0=1.0+(H-1.0)*i/n; z1=1.0+(H-1.0)*(i+1)/n; b.lathe([(R(z0),z0),(R(z1),z1)],32,P['cream'] if i%2==0 else P['slate'],ASHLAR if i%2==0 else PLASTER)
    b.lathe([(1.85,H),(2.7,H+.25),(2.75,H+.5),(1.6,H+.5)],28,P['white']); [b.tube([(math.cos(a)*2.6,math.sin(a)*2.6,H+.5),(math.cos(a)*2.6,math.sin(a)*2.6,H+1.4)],.05,5,P['goldb'],METAL) for a in [2*pi*k/16 for k in range(16)]]; b.lathe([(2.56,H+1.36),(2.64,H+1.36),(2.64,H+1.46),(2.56,H+1.46),(2.56,H+1.36)],28,P['goldb'],METAL)
    b.lathe([(1.35,H+.5),(1.35,H+2.9)],16,P['glow'],PLAIN,slot='Glow',par=1.3,ang=10); [b.tube([(math.cos(a)*1.42,math.sin(a)*1.42,H+.5),(math.cos(a)*1.42,math.sin(a)*1.42,H+2.9)],.07,5,P['char'],METAL) for a in [2*pi*k/8 for k in range(8)]]
    b.lathe([(2.1,H+2.85),(2.0,H+3.0),(1.3,H+3.9),(.35,H+4.7),(.2,H+5.2),(0,H+5.6)],24,P['teal'],TERRA); ball(b,(0,0,H+5.8),.32,P['goldb'],METAL)
    b.box((0,-3.35,1.9),(1.5,.7,2.6),P['white'],ch=.08); b.box((0,-3.72,1.75),(1.0,.10,2.1),P['teal'],WOOD,.03); b.box((0,-4.1,.55),(2.4,1.2,.3),P['marble'],ch=.05); b.box((0,-4.7,.30),(2.8,.8,.3),P['marble2'],ch=.05)
    for z,a in ((6.5,-.5),(11.5,.4),(16.0,-.2)): b.push(RZ(a)); q=R(z); b.box((0,-q-.02,z),(.75,.2,1.2),P['white'],ch=.05); b.box((0,-q-.10,z),(.5,.1,.9),P['glow'],PLAIN,.02,slot='Glow',par=.8); b.pop()
    b.ccyl((0,0,6),3.5,14); b.cbox((0,-3.5,1.5),(1.6,1.0,3)); return b
@kit
def flower_arch():
    b=B(413); pts=[(2.6,0,-.1)]+[(math.cos(pi*k/14)*2.6,0,1.6+math.sin(pi*k/14)*2.4) for k in range(15)]+[(-2.6,0,-.1)]
    for y in (-.22,.22): b.tube([(p[0],y,p[2]) for p in pts],.035,6,P['iron'],METAL)
    for i in range(1,16): p=pts[i]; b.tube([(p[0],-.22,p[2]),(p[0],.22,p[2])],.018,5,P['iron'],METAL,caps=False)
    for i in range(17): p=pts[i]; (puff(b,(p[0],p[1],max(.35,p[2])),b.r.uniform(.30,.46),'ivy',16,.9,(0,0,0),card=.50,h0=0,h1=4.4) if b.r.random()<.8 else None)
    [b.ccyl((s*2.6,0,1.5),.4,3) for s in (-1,1)]; return b
# ---------------------------------------------------------------- Kallisto Cove
@kit
def hut():
    """round beach house on short posts: woven walls, a heavy thatch with a cloth collar and a tuft of palm on top"""
    b=B(430); r=b.r; R=2.7; z0=.55
    for k in range(10): a=2*pi*k/10+.31; b.tube([(math.cos(a)*(R+.1),math.sin(a)*(R+.1),-1.4),(math.cos(a)*(R+.05),math.sin(a)*(R+.05),3.0)],.085,7,P['wood'],BARK)
    b.lathe([(R+.75,z0-.16),(R+.80,z0-.12),(R+.80,z0),(0,z0+.01)],20,P['wood3'],WOOD,ang=20)
    for i in range(17): x=-R-.6+i*(2*R+1.2)/16; w=math.sqrt(max(.05,(R+.78)**2-x*x)); b.box((x,0,z0+.025),(.36,2*w,.04),J(P['wood3'],r,.12),WOOD,.008)
    for k in range(20):   # panels of split cane, the front stays open
        a=2*pi*(k+.5)/20-pi/2
        if abs(((a+pi/2+pi)%(2*pi))-pi)<.62: continue
        b.push(RZ(a)@T(R,0,0)@RZ(pi/2)); hh=2.0 if k%4 else 1.05; b.box((0,0,z0+hh/2),(.86,.05,hh),J(P['rope'],r,.12),THATCH,.01); [b.tube([(-.43,-.04,z0+q),(.43,-.04,z0+q)],.022,5,P['wood'],WOODH,caps=False) for q in (.1,hh*.5,hh-.04)]; b.pop()
    prof=[(R+1.35,2.35),(R+1.40,2.50),(R+.9,2.95),(R*.72,3.95),(R*.42,4.75),(R*.40,4.80)]
    b.lathe(prof,40,hx('a48a58'),THATCH,ang=50,fn=lambda a,i:1+(.030*math.sin(20*a)+.02*math.sin(33*a) if i<2 else .012*math.sin(20*a))); b.lathe([(R*.5,3.2),(R+1.30,2.36)],40,hx('5a4a30'),THATCH)
    for k in range(80): a=2*pi*k/80+r.uniform(-.03,.03); q=R+1.33; b.box((math.cos(a)*q,math.sin(a)*q,2.30),(.05,.15,.30+r.uniform(0,.14)),J(hx('9a8252'),r,.2),THATCH,.01,r=RZ(a))
    b.sheet(lambda u,v:(math.cos(u*2*pi)*(R*.46-.62*v*.9),math.sin(u*2*pi)*(R*.46-.62*v*.9),4.62+2.3*v),24,6,P['linen'],sway=lambda u,v:.05,cols=lambda u,v:P['blue'] if v<.16 else P['linen'])
    for s in (-1,1): b.tube([(s*.45,0,4.6),(-s*.12,0,8.2)],[.06,.035],6,P['wood'],WOOD)
    for k in range(9): a=2*pi*k/9; d=Vector((math.cos(a),math.sin(a),0)); c=Vector((0,0,6.95)); V=[c,c+d*.7+Vector((0,0,.45))+Vector((-d.y,d.x,0))*.16,c+d*1.45+Vector((0,0,.12)),c+d*.7+Vector((0,0,.45))-Vector((-d.y,d.x,0))*.16]; b.add([tuple(v) for v in V],[(0,1,2,3),(3,2,1,0)],J(hx('55632a'),r,.2),PLAIN,30)
    for i in range(3): b.box((0,-R-.95-.30*i,z0-.12-.18*i),(1.5,.30,.07),P['wood3'],WOODH,.01)
    b.box((-1.2,1.2,z0+.30),(1.8,.8,.45),P['linen'],CLOTH,.10); b.box((-1.7,1.2,z0+.58),(.6,.6,.20),P['oxblood'],CLOTH,.08); crate(b,(1.4,1.3,z0+.05),.7,.3); amphora(b,(1.7,.4,z0+.05),.8,P['terra']); lantern(b,(0,-R-.5,2.62),.17,P['glow'],.3,2.2)
    b.cbox((0,0,z0/2-.2),(2*R+1.1,2*R*.72,z0+.4)); b.cbox((0,0,z0/2-.2),(2*R*.72,2*R+1.1,z0+.4)); b.push(T(0,0,0)); ramp_(b,0,-R-.7,1.7,1.15,z0); b.pop()
    for k in range(9): a=2*pi*(k+.5)/9-pi/2; (b.cbox((math.cos(a)*R,math.sin(a)*R,1.6),(1.85,.2,2.4),a+pi/2) if abs(((a+pi/2+pi)%(2*pi))-pi)>.62 else None)
    b.lathe([(R+.2,z0-.05),(R+.2,z0)],8,P['wood'],WOOD); return b
def ramp_(b,x,y,w,run,rise): from kit_arch import ramp; ramp(b,x,y,w,run,rise)
def camp_fire():
    b=B(431)
    for k in range(6): a=2*pi*k/6+.2; b.tube([(math.cos(a)*.42,math.sin(a)*.42,.02),(math.cos(a)*.05,math.sin(a)*.05,.40)],.055,6,P['wood2'],BARK)
    b.lathe([(.26,.03),(.20,.12),(0,.16)],10,P['glow'],PLAIN,slot='Glow',par=2.6,fn=lambda a,i:1+.2*math.sin(5*a))
    for k in range(5): a=2*pi*k/5; b.lathe([(.07,.1),(.10,.24),(.05,.46),(0,.62+.1*(k%2))],6,P['glow'],PLAIN,c=(math.cos(a)*.10,math.sin(a)*.10,0),slot='Glow',par=2.8)
    return b
K('camp_fire',camp_fire,ao=False)
def rowboat(tilt=.14,oars=True):
    b=B(432); n=13; H=[]
    for i in range(n):
        t=i/(n-1); y=-2.3+4.6*t; w=.88*math.sin(pi*min(1,.10+t*.84))**.55; z=.30*abs(2*t-1)**2.4; H.append([(-w,y,.62+z),(-w*.92,y,.34+z*.9),(-w*.55,y,.06+z*.7),(0,y,-.06+z*.6),(w*.55,y,.06+z*.7),(w*.92,y,.34+z*.9),(w,y,.62+z)])
    b.push(rot(0,tilt,0)); V=[p for r in H for p in r]; F=[(i*7+k,i*7+k+1,(i+1)*7+k+1,(i+1)*7+k) for i in range(n-1) for k in range(6)]; b.add(V,F,P['teal'],WOODH,40); b.add([(x*.94,y*.97,z+.02) for x,y,z in V],[f[::-1] for f in F],P['wood3'],WOODH,40)
    for s in (0,6): b.tube([H[i][s] for i in range(n)],.035,6,P['wood'],WOODH)
    for y in (-1.0,.1,1.2): b.box((0,y,.42),(1.45,.24,.05),P['wood3'],WOODH,.01)
    if oars:
        for s in (-1,1): b.tube([(s*.35,-1.9,.52),(s*.45,1.4,.60)],.022,6,P['wood3'],WOOD); b.box((s*.46,1.7,.61),(.14,.55,.02),P['wood3'],WOOD,.008)
    b.tube([(math.cos(k*.7)*.22,-1.65+math.sin(k*.7)*.2,.40+.006*k) for k in range(26)],.018,5,P['rope'],CLOTH); b.pop(); b.cbox((0,0,.4),(1.7,4.4,.9)); return b
K('boat_beach',rowboat)
@kit
def parasol():
    b=B(433); r=b.r; b.tube([(0,0,-.4),(.03,0,1.3),(0,0,2.55)],.05,7,P['wood'],BARK); b.lathe([(1.55,1.92),(1.58,2.0),(.9,2.38),(.12,2.80),(0,2.82)],24,hx('a08656'),THATCH,ang=50,fn=lambda a,i:1+.04*math.sin(9*a)+.03*math.sin(17*a)); b.lathe([(.1,2.6),(1.5,1.93)],24,hx('54452c'),THATCH)
    for k in range(44): a=2*pi*k/44; b.box((math.cos(a)*1.54,math.sin(a)*1.54,1.90),(.04,.17,.22+r.uniform(0,.1)),J(hx('968050'),r,.2),THATCH,.008,r=RZ(a))
    b.box((.95,.1,.24),(.62,1.75,.06),P['wood3'],WOOD,.015); b.box((.95,.1,.31),(.56,1.65,.07),P['linen'],CLOTH,.03); b.box((.95,.72,.40),(.5,.3,.12),P['blue'],CLOTH,.05); [b.box((.95+s*.25,.1+q,.10),(.06,.06,.24),P['wood'],WOOD,.01) for s in (-1,1) for q in (-.7,.7)]; b.ccyl((0,0,1),.16,2); return b
@kit
def mat():
    b=B(434); b.box((0,0,.03),(1.3,2.1,.03),P['rope'],THATCH,.01); [b.box((0,s*.92,.05),(1.3,.10,.012),P['oxblood'],CLOTH,.004) for s in (-1,1)]; amphora(b,(.75,.7,0),.55,P['terra']); b.lathe([(0,.05),(.16,.05),(.20,.10),(.18,.11)],12,P['wood3'],WOOD,c=(.3,.55,0)); [b.lathe([(0,-.05),(.05,-.02),(.05,.03),(0,.05)],8,J(P['saffron'],b.r,.2),PLAIN,c=(.3+math.cos(k*2)*.07,.55+math.sin(k*2)*.07,.13)) for k in range(4)]; return b
if __name__=='__main__':
    a=sys.argv; main(a[a.index('--')+1:] if '--' in a else None)
