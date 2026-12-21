"""Trees, plants, rocks, ice, field props. blender -b --python kit_nature.py -- [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
from kit_arch import grad,KITS as _K
from kit_props import leafball,chunk,crate,amphora
_K.clear(); pi=math.pi; NA=dict(ao=False)
def nat(fn):
    def g(): b=fn(); return [(fn.__name__,b,NA)]
    g.__name__=fn.__name__; KITS[fn.__name__]=g; return g
def bark(b,pts,rad,seg=9,c=P['wood2'],tw=0.0):
    b.tube(pts,rad,seg,c,WOOD,fn=lambda a,i:1+.14*math.sin(3*a+i*1.1+tw)+.07*math.sin(5*a-i),cols=[grad(c,.62+.55*min(1,i/3)) for i in range(len(pts))])
def olive(seed,far=False):
    b=B(seed); r=b.r; n=3; h=r.uniform(1.5,2.0); seg=5 if far else 9
    tips=[]
    for k in range(n):
        a=2*pi*k/n+r.uniform(-.4,.4); d=lambda q,z,t:(math.cos(a+t)*q,math.sin(a+t)*q,z)
        p=[d(.42,-.15,0),d(.26,.35,.5),d(.17,.9,1.2),d(.30,h,1.7),d(.95,h+.75,1.8),d(1.55,h+1.35,1.95+r.uniform(-.3,.3))]
        bark(b,p,[.30,.23,.19,.16,.10,.05],seg); tips.append(p[-1]); m=Vector(p[3]).lerp(Vector(p[4]),.5); q=Vector(d(1.0,h+1.5,.9)); 
        if not far: bark(b,[m,(m+q)/2+Vector((0,0,.1)),q],[.10,.07,.04],6)
        tips.append(q)
    tips.append((0,0,h+1.75))
    for t in tips:
        R=r.uniform(.85,1.15); leafball(b,Vector(t)+Vector((0,0,.15)),R,8 if far else 24,'Leaf_olive',1.05 if far else .62,.72,up=.25)
    return b
for i in range(3):
    def f(i=i): return [(f'olive_{i}',olive(200+i),NA)]
    KITS[f'olive_{i}']=f
KITS['olive_far']=lambda:[('olive_far',olive(201,True),NA)]
def cypress(seed,H=9.0,far=False):
    b=B(seed); r=b.r; bark(b,[(0,0,-.2),(0,0,1.2),(.03,0,H*.5)],[.2,.15,.06],7); L=5 if far else 9
    for i in range(L):
        t=i/L; z=.35+t*(H-1.9); R=.95*math.sin(pi*min(1,(t*.82+.20)))**.8+.05; n=4 if far else 7
        for k in range(n):
            a=2*pi*(k+.5*(i%2))/n+r.uniform(-.2,.2); hh=(H/L)*(1.15 if far else .95)*r.uniform(.9,1.1); w=R*(.95 if far else .62); lean=.10; c=(math.cos(a)*R*.60,math.sin(a)*R*.60,z+hh*.9); sh=.75+.3*t
            b.card(c,(-math.sin(a)*w,math.cos(a)*w,0),(math.cos(a)*(-lean if t>.5 else .02)*hh*2,math.sin(a)*(-lean if t>.5 else .02)*hh*2,hh),slot='Leaf_cypress',col=(sh,sh,sh),nrm=lambda v:(v.x,v.y,.35))
    for a in (0,pi/2): b.card((0,0,H-1.0),(math.cos(a)*.34,math.sin(a)*.34,0),(0,0,1.15),slot='Leaf_cypress',nrm=lambda v:(v.x,v.y,.5))
    return b
KITS['cypress_0']=lambda:[('cypress_0',cypress(210,9.5),NA)]
KITS['cypress_1']=lambda:[('cypress_1',cypress(211,7.2),NA)]
KITS['cypress_far']=lambda:[('cypress_far',cypress(210,9.0,True),NA)]
def pine(seed,H,R,far=False):
    b=B(seed); r=b.r; bark(b,[(0,0,-.3),(0,0,H*.3),(.05,0,H*.65),(0,0,H*.97)],[R*.13,R*.10,R*.055,.02],6 if far else 8); L=6 if far else 11
    for i in range(L):
        t=i/(L-1); z=H*(.14+.80*t); q=R*(1-t)**.85+.22; n=(5 if far else (8 if t<.6 else 6))
        for k in range(n):
            a=2*pi*(k+.5*(i%2))/n+r.uniform(-.25,.25); l=q*r.uniform(.85,1.12); dr=-.42+.55*t; d=Vector((math.cos(a),math.sin(a),dr)).normalized(); s=Vector((-math.sin(a),math.cos(a),0)); w=l*(.60 if far else .46)*(1 if t<.8 else .8); m=d*l/2+Vector((0,0,z)); sh=.8+.25*t; up=Vector((d.x*.35,d.y*.35,1))
            # roofed branch: two half cards folded along the stem
            for sg in (-1,1):
                e=(s*sg-Vector((0,0,.38))).normalized()*w; c0=m-d*l/2; c1=m+d*l/2+Vector((0,0,-l*.10)); V=[c0,c0+e,c1+e,c1]; uv=[(.5,0),(.5+.5*sg,0),(.5+.5*sg,1),(.5,1)]
                nn=[(up+s*sg*.45)]*4; b.raw([tuple(v) for v in V],[tuple(x) for x in nn],[(0,1,2,3) if sg<0 else (3,2,1,0)],(sh,sh,sh),slot='Leaf_pine',uv=uv)
    return b
KITS['pine_0']=lambda:[('pine_0',pine(220,11.0,3.1),NA)]
KITS['pine_1']=lambda:[('pine_1',pine(221,8.0,2.5),NA)]
KITS['pine_2']=lambda:[('pine_2',pine(222,14.0,3.4),NA)]
KITS['pine_far']=lambda:[('pine_far',pine(220,11.0,3.1,True),NA)]
@nat
def dead_tree():
    b=B(230); r=b.r
    def br(p,d,l,w,k):
        q=[p]; 
        for i in range(4): d=(d+Vector((r.uniform(-.35,.35),r.uniform(-.35,.35),r.uniform(-.1,.3)))).normalized(); q.append(q[-1]+d*l/4)
        bark(b,q,[w,w*.85,w*.7,w*.55,w*.35],7 if k<1 else 5,P['wood3'])
        if k<3:
            for j in range(3 if k<2 else 2): br(q[2+j%3],(d+Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(0,.5)))).normalized(),l*.62,w*.42,k+1)
    br(Vector((0,0,-.2)),Vector((0,0,1)),4.2,.30,0); return b
@nat
def bush_a(): b=B(240); [leafball(b,c,R,18,'Leaf_olive',.5,.8,col=(.86,.98,.8)) for c,R in (((0,0,.55),.75),((.7,.2,.4),.55),((-.55,.35,.42),.55))]; return b
@nat
def bush_b(): b=B(241); [leafball(b,c,R,16,'Leaf_broad',.42,.8,col=(.8,.95,.7)) for c,R in (((0,0,.5),.7),((.6,-.3,.38),.5),((-.5,-.35,.35),.5))]; return b
@nat
def vine_row():
    b=B(242); r=b.r; L=6.0
    for i in range(3): b.box((-L/2+.1+i*(L-.2)/2,0,.8),(.10,.10,1.8),P['wood3'],WOOD,.015)
    for z in (1.0,1.5): b.tube([(-L/2,0,z),(L/2,0,z)],.012,4,P['iron'],METAL,caps=False)
    for i in range(4): x=-L/2+.8+i*1.5; bark(b,[(x,0,-.1),(x+.08,.05,.4),(x-.05,-.03,.85),(x+.3,0,1.05)],[.075,.06,.05,.035],6)
    for i in range(64): x=r.uniform(-L/2,L/2); z=r.uniform(.75,1.75); s=r.uniform(.30,.46); a=r.uniform(-.7,.7); sd=r.choice([-1,1]); b.card((x,sd*r.uniform(.05,.28),z),(math.cos(a)*s*sd*-1,0,math.sin(a)*s),(-math.sin(a)*s,-sd*.12,math.cos(a)*s),slot='Leaf_broad',col=grad((1,1,1),.62+.45*(z-.75)),nrm=lambda v,sd=sd:(0,sd*.8,.7))
    for i in range(9):
        x=r.uniform(-L/2+.3,L/2-.3); y=r.choice([-1,1])*.27; z=r.uniform(.85,1.2)
        for k in range(10): b.lathe([(0,-.05),(.045,0),(0,.05)],5,J(P['violet'],r,.2),PLAIN,c=(x+r.uniform(-.06,.06),y+r.uniform(-.05,.05),z-k*.032))
    b.cbox((0,0,.8),(L,.35,1.7)); return b
def tuft(name,slot,n,w,h):
    def f():
        b=B(9)
        for k in range(n): a=pi*k/n+.2; x,y=b.r.uniform(-.12,.12),b.r.uniform(-.12,.12); b.card((x,y,h*.98),(math.cos(a)*w,math.sin(a)*w,0),(0,0,h),slot=slot,nrm=lambda v:(v.x*.3,v.y*.3,1))
        return [(name,b,NA)]
    KITS[name]=f
tuft('lavender','Leaf_lavender',4,.42,.42); tuft('poppy','Leaf_poppy',3,.38,.36)
def blades(name,n,rad,hh,seed):
    def f():
        b=B(seed); r=b.r
        for i in range(n):
            a=r.uniform(0,2*pi); q=rad*math.sqrt(r.random()); x,y=math.cos(a)*q,math.sin(a)*q; t=r.uniform(0,2*pi); h=hh*r.uniform(.55,1.1); w=.016+.010*r.random(); lean=r.uniform(.15,.55)*h; s=(math.cos(t)*w,math.sin(t)*w); l=(-math.sin(t)*lean,math.cos(t)*lean); v=r.random()
            V=[(x-s[0],y-s[1],-.03),(x+s[0],y+s[1],-.03),(x+l[0]*.35-s[0]*.8,y+l[1]*.35-s[1]*.8,h*.6),(x+l[0]*.35+s[0]*.8,y+l[1]*.35+s[1]*.8,h*.6),(x+l[0],y+l[1],h)]
            N=[(l[0]*.8,l[1]*.8,1)]*5; b.raw(V,N,[(0,1,3,2),(2,3,4)],(v,v,v),slot='Grass',uv=[(v,0),(v,0),(v,.6),(v,.6),(v,1)])
        return [(name,b,NA)]
    KITS[name]=f
blades('grass_clump',15,.36,.46,1); blades('grass_far',6,.45,.55,2)
def cutrock(seed,size,sub=3,planes=16,rough=.06,strata=0.0):
    r=random.Random(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.0); pl=[]
    for i in range(planes): z=r.uniform(-.7,1); a=i*2.4+r.uniform(-.5,.5); q=math.sqrt(1-z*z) if abs(z)<1 else 0; pl.append((Vector((q*math.cos(a),q*math.sin(a),z)),r.uniform(.58,.86)))
    for v in bm.verts:
        for n,d in pl:
            k=v.co.dot(n)-d
            if k>0: v.co-=n*k*.97
        o=Vector((seed*3.1,0,0)); v.co+=v.co.normalized()*rough*mnoise.noise(v.co*2.6+o)+v.co.normalized()*rough*.4*mnoise.noise(v.co*7+o)
        if strata: k=math.sin(v.co.z*11+2*mnoise.noise(v.co*1.5+o)); v.co.x*=1+strata*k; v.co.y*=1+strata*k
        v.co=Vector((v.co.x*size[0]/2/.78,v.co.y*size[1]/2/.78,v.co.z*size[2]/2/.78))
    return bm
def rockkit(name,seed,size,sub=3,col='rock',box=True,**k):
    def f():
        b=B(seed); bm=cutrock(seed,size,sub,**k); z0=-size[2]*.22; 
        for v in bm.verts: v.co.z+=size[2]*.5+z0*1.2
        b.bm(bm,P[col],ROCK,32,cols=lambda v:grad(P[col],.80+.28*min(1,max(0,v.co.z/size[2]))+.10*mnoise.noise(v.co*1.3)))
        if box: b.cbox((0,0,size[2]*.36),(size[0]*.80,size[1]*.80,size[2]*.80))
        return [(name,b,dict(rays=10,reach=size[2]*.6))]
    KITS[name]=f
rockkit('rock_s0',301,(1.0,.8,.7),2,box=False); rockkit('rock_s1',302,(.8,1.1,.6),2,box=False); rockkit('rock_m0',303,(2.4,2.0,1.7)); rockkit('rock_m1',304,(3.0,2.1,2.2)); rockkit('rock_l0',305,(5.5,4.5,4.2),strata=.03); rockkit('rock_l1',306,(4.6,5.6,6.0),strata=.03)
def cliff(name,seed,size,n=9):
    def f():
        b=B(seed); r=random.Random(seed); W,D,H=size; bm=bmesh.new()
        for i in range(n):
            s=(W*r.uniform(.30,.52),D*r.uniform(.6,.95),H*r.uniform(.45,1.0)); c=cutrock(seed*20+i,s,3,14,.05,.02); x=-W/2+W*(i+.5)/n+r.uniform(-.06,.06)*W; 
            for v in c.verts: v.co+=Vector((x,r.uniform(-.0,.0)+(.12*D if i%2 else -.08*D),s[2]*.5-H*.08))
            me=bpy.data.meshes.new('t'); c.to_mesh(me); bm.from_mesh(me); c.free(); bpy.data.meshes.remove(me)
        me=bpy.data.meshes.new('c'); bm.to_mesh(me); o=bpy.data.objects.new('c',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=max(size)/42; d=o.modifiers.new('d','DECIMATE'); d.ratio=.38; bm=bmesh.new(); bm.from_object(o,bpy.context.evaluated_depsgraph_get()); bpy.data.objects.remove(o)
        bmesh.ops.triangulate(bm,faces=bm.faces); b.bm(bm,P['rock'],ROCK,38,cols=lambda v:grad(P['rock'],.74+.30*min(1,max(0,v.co.z/H))+.12*mnoise.noise(v.co*.5)+.06*math.sin(v.co.z*2.2+mnoise.noise(v.co*.3)*3))); b.cbox((0,0,H*.38),(W*.9,D*.62,H*.8)); return [(name,b,dict(rays=10,reach=5))]
    KITS[name]=f
cliff('cliff_0',311,(14,7,12)); cliff('cliff_1',312,(18,8,17),11); cliff('cliff_2',313,(10,7,22),7)
def crystal(name,seed,n,H):
    def f():
        b=B(seed); r=b.r
        for i in range(n):
            t=0 if i==0 else 1; h=H*(1 if i==0 else r.uniform(.35,.75)); w=h*r.uniform(.11,.15); a=2*pi*i/max(1,n-1)+r.uniform(-.3,.3); le=0.08 if i==0 else r.uniform(.25,.6); d=0 if i==0 else H*r.uniform(.12,.22)
            b.lathe([(w*.8,-h*.12),(w*1.05,h*.25),(w*.92,h*.74),(0,h)],6,P['ice'],ICE,c=(math.cos(a)*d,math.sin(a)*d,0),r=RZ(a)@rot(0,le,0)@RZ(r.uniform(0,1)),ang=8,slot='Ice',cols=[grad(P['teal'],1.0),grad(P['ice'],.75),P['ice'],P['snow']])
        b.ccyl((0,0,H*.35),H*.22,H*.8); return [(name,b,NA)]
    KITS[name]=f
crystal('ice_0',320,6,3.2); crystal('ice_1',321,4,1.6); crystal('ice_big',322,9,9.0)
@kit
def drystone():
    b=B(330); L=5.0; r=b.r
    for i in range(3):
        q=-L/2-(.2 if i%2 else 0)
        while q<L/2-.1:
            l=r.uniform(.3,.6); a,e=max(q,-L/2),min(q+l,L/2)
            if e-a>.1: b.box(((a+e)/2,r.uniform(-.03,.03),.02+i*.29+.12),(e-a-.02,.5-i*.05,.28),J(P['rock'],r,.13),ROCK,.07,r=rot(r.uniform(-.05,.05),r.uniform(-.04,.04),r.uniform(-.06,.06)))
            q+=l
    b.cbox((0,0,.4),(L,.5,1.1)); return b
def fence_():
    b=B(331); L=4.0
    for x in (-L/2,0): b.tube([(x,0,-.3),(x+.02,0,1.15)],.065,6,P['wood3'],WOOD)
    for z in (.45,.92): b.tube([(-L/2-.15,.0,z),(L/2+.1,.02,z+b.r.uniform(-.05,.05))],.045,6,P['wood3'],WOODH)
    b.cbox((0,0,.6),(L,.2,1.3)); return b
KITS['fence']=fence_
def sign(name,txt,c,sz=.2,w=1.9,h=1.0):
    def f():
        b=B(332); 
        for s in (-1,1): b.box((s*w*.38,.06,.85),(.10,.10,2.0),P['wood2'],WOOD,.015)
        n=max(3,round(h/.3))
        for i in range(n): b.box((b.r.uniform(-.03,.03),0,1.35+h/n*(i+.5)-.2),(w,.05,h/n-.015),J(c,b.r,.1),WOODH,.012,r=rot(0,b.r.uniform(-.012,.012),0))
        b.text(txt,sz,T(0,-.035,1.15+h/2),P['linen'],PLAIN,.006); b.ccyl((0,.05,1),.3,2); return b
    KITS[name]=f
sign('sign_boar','BOARS AHEAD\nTHEY KNOW',P['wood'],.22); sign('sign_crab','THIS AMPHORA\nIS OCCUPIED',P['oxblood'],.20); sign('sign_cold','ALTITUDE: YES',P['blue'],.23,2.1,.7); sign('sign_ruin','RUINS\n(NEW, SLIGHTLY USED)',P['olive'],.16); sign('sign_arena','NEXT OF KIN\nPARKING',P['wood'],.22); sign('sign_view','SCENIC VIEW\n2 DRACHMA PER GASP',P['teal'],.155)
@kit
def olive_press():
    b=B(333); b.lathe([(1.5,0),(1.6,.1),(1.55,.55),(1.35,.6),(1.3,.42),(0,.42)],24,P['marble3'],ROCK); b.lathe([(0,-.22),(.62,-.22),(.68,-.15),(.68,.15),(.62,.22),(0,.22)],20,P['marble2'],MARBLE,c=(.62,0,1.08),r=rot(0,pi/2,0)); b.tube([(0,0,.4),(0,0,2.0)],.09,8,P['wood2'],WOOD); b.tube([(-.4,0,1.08),(2.6,0,1.12)],.06,7,P['wood'],WOODH); crate(b,(1.6,1.6,0),.8,.3,fill=P['olive']); crate(b,(.6,2.0,0),.7,-.2,fill=P['olive']); amphora(b,(-1.7,1.2,0),1.0); b.ccyl((0,0,.8),1.6,1.6); return b
if __name__=='__main__':
    a=sys.argv; main(a[a.index('--')+1:] if '--' in a else None)
