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
    b.tube(pts,rad,seg,c,BARK,fn=lambda a,i:1+.14*math.sin(3*a+i*1.1+tw)+.07*math.sin(5*a-i),cols=[grad(c,.62+.55*min(1,i/3)) for i in range(len(pts))])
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
def vine_row():
    b=B(242); r=b.r; L=6.0
    for i in range(3): b.box((-L/2+.1+i*(L-.2)/2,0,.8),(.10,.10,1.8),P['wood3'],WOOD,.015)
    for z in (1.0,1.5): b.tube([(-L/2,0,z),(L/2,0,z)],.012,4,P['iron'],METAL,caps=False)
    for i in range(4): x=-L/2+.8+i*1.5; bark(b,[(x,0,-.1),(x+.08,.05,.4),(x-.05,-.03,.85),(x+.3,0,1.05)],[.075,.06,.05,.035],6)
    for i in range(64): x=r.uniform(-L/2,L/2); z=r.uniform(.75,1.75); s=r.uniform(.30,.46); a=r.uniform(-.7,.7); sd=r.choice([-1,1]); b.card((x,sd*r.uniform(.05,.28),z),(math.cos(a)*s*sd*-1,0,math.sin(a)*s),(-math.sin(a)*s,-sd*.12,math.cos(a)*s),slot='Leaf_ivy',col=grad((1,1,1),.62+.45*(z-.75)),nrm=lambda v,sd=sd:(0,sd*.8,.7))
    for i in range(9):
        x=r.uniform(-L/2+.3,L/2-.3); y=r.choice([-1,1])*.27; z=r.uniform(.85,1.2)
        for k in range(10): b.lathe([(0,-.05),(.045,0),(0,.05)],5,J(P['violet'],r,.2),PLAIN,c=(x+r.uniform(-.06,.06),y+r.uniform(-.05,.05),z-k*.032))
    b.cbox((0,0,.8),(L,.35,1.7)); return b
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
