"""Kits of the Hesperid Skylands. flock /tmp/bl.lock blender -b --python-exit-code 1 --python kit_sky.py -- [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
import kit_anime as A
from kit_anime import puff,ball,trunk,lantern,ribbon,awning,K,LC,NA
KITS.clear(); pi=math.pi
P.update(roofb=hx('5aa6ee'),roofp=hx('ff8fb4'),roofm=hx('5fd0b8'),roofy=hx('ffc857'),wall=hx('fff6ea'),wall2=hx('ffe9dc'),stone=hx('e6dff0'),stone2=hx('c8bfe0'),night=hx('4a3f78'),night2=hx('352c5c'),bolt=hx('ffe45c'),cloud=hx('ffffff'))
def g_(c,k): return tuple(v*k for v in c)
def roof(b,x,y,z,r,h,c,tw=.35,seg=26):
    """a hat of a roof: wide curled brim, leaning tip"""
    n=9; V=[];F=[];C=[]
    for i in range(n+1):
        t=i/n; q=r*(1.22-.22*min(1,t*6))*(1-t)**.72 if i<n else .03; zz=z+h*(t**1.15)-.28*math.exp(-t*14); ox=tw*t**3*r
        for k in range(seg): a=2*pi*k/seg; V.append((x+ox+math.cos(a)*q,y+math.sin(a)*q,zz)); C.append(g_(c,(.86 if (i%2) else 1.0)))
    for i in range(n):
        for k in range(seg): k2=(k+1)%seg; F.append((i*seg+k,i*seg+k2,(i+1)*seg+k2,(i+1)*seg+k))
    F.append(tuple(range(seg-1,-1,-1))); b.add(V,F,c,TERRA,50,cols=C); tx=x+tw*r; ball(b,(tx,y,z+h+.12),.16,P['goldb'],METAL); return tx,y,z+h
def rwin(b,x,y,z,r,yaw):
    b.push(T(x,y,z)@RZ(yaw)); b.lathe([(r*1.28,-.05),(r*1.28,.10),(r,.12),(r,-.05)],18,P['white'],PLAIN,r=rot(pi/2,0,0),ang=30); b.lathe([(r,.0),(r,.05),(0,.05)],18,P['glow'],PLAIN,r=rot(pi/2,0,0),slot='Glow',par=.7); b.box((0,-.08,0),(.06,.06,r*2),P['white'],PLAIN,.01); b.box((0,-.08,0),(r*2,.06,.06),P['white'],PLAIN,.01); b.pop()
def rdoor(b,y,c):
    b.prism([(-.62,0),(.62,0),(.62,1.25)]+[(math.cos(pi*k/10)*.62,1.25+math.sin(pi*k/10)*.62) for k in range(1,10)]+[(-.62,1.25)],.18,c,WOOD,.03,M=T(0,y-.02,.35)); b.tube([(-.70,y-.05,.3),(-.70,y-.05,1.6)]+[(math.cos(pi-pi*k/10)*.70,y-.05,1.6+math.sin(pi*k/10)*.70) for k in range(1,10)]+[(.70,y-.05,1.6),(.70,y-.05,.3)],.11,7,P['white'],PLAIN); ball(b,(.38,y-.18,1.3),.07,P['goldb'],METAL,8); rwin(b,0,y-.12,1.72,.20,0); b.box((0,y-.55,.14),(1.9,1.0,.28),P['stone'],ch=.05)
def drum(b,x,y,r,h,c,z=0): b.lathe([(r*1.06,z-.6),(r*1.08,z+.25),(r*1.0,z+.42),(r*1.01,z+h*.6),(r*.94,z+h)],26,c,PLASTER,c=(x,y,0),ang=50); b.lathe([(r*1.075,z+.22),(r*1.10,z+.30),(r*1.03,z+.46)],26,P['stone2'],c=(x,y,0))
def boxes(b,x,y,z,yaw,leaf='sakura'): b.push(T(x,y,z)@RZ(yaw)); b.box((0,-.16,0),(1.0,.32,.24),P['wood3'],WOODH,.03); [puff(b,((k-1)*.32,-.18,.24),.24,leaf,6,.9,card=.65,h0=0,h1=.5) for k in range(3)]; b.pop()
def neph(fn): K(fn.__name__,fn,rays=9,reach=1.6); return fn
@neph
def neph_a():
    b=B(501); drum(b,0,0,3.1,3.4,P['wall']); roof(b,0,0,3.2,3.7,4.2,P['roofb']); rdoor(b,-3.12,P['roofp']); [rwin(b,math.sin(a)*3.1,-math.cos(a)*3.1,2.0,.42,a) for a in (.95,-.95,2.2,-2.2)]; [boxes(b,math.sin(a)*3.15,-math.cos(a)*3.15,1.35,a) for a in (.95,-.95)]
    b.tube([(-1.6,1.2,4.6),(-1.7,1.3,6.4)],[.34,.30],9,P['stone2'],ROCK); b.lathe([(.42,6.3),(.46,6.5),(.30,6.55)],10,P['stone'],c=(-1.7,1.3,0)); lantern(b,(1.25,-3.45,2.7),.2,P['lantp'],.5); b.ccyl((0,0,2),3.3,5); return b
@neph
def neph_b():
    b=B(502); drum(b,-1.1,0,2.9,4.6,P['wall2']); drum(b,2.3,.3,2.0,2.7,P['wall']); roof(b,-1.1,0,4.4,3.5,4.4,P['roofp'],-.25); roof(b,2.3,.3,2.5,2.5,2.7,P['roofy'],.4); b.push(T(-1.1,0,0)); rdoor(b,-2.92,P['roofm']); b.pop(); [rwin(b,-1.1+math.sin(a)*2.9,-math.cos(a)*2.9,3.4,.40,a) for a in (0,-1.1,2.4)]; rwin(b,2.3+.5,.3-1.95,1.6,.36,.25); boxes(b,2.8,-1.72,1.05,.25,'broad')
    b.lathe([(1.35,2.72),(1.45,2.78),(1.45,2.9),(0,2.9)],16,P['stone'],c=(-1.1,-2.6,0)); [b.tube([(-1.1+math.sin(a)*1.38,-2.6-math.cos(a)*1.38,2.9),(-1.1+math.sin(a)*1.38,-2.6-math.cos(a)*1.38,3.5)],.04,5,P['white'],PLAIN) for a in [-1.4+.35*k for k in range(9)]]; b.tube([(-1.1+math.sin(a)*1.38,-2.6-math.cos(a)*1.38,3.5) for a in [-1.4+.35*k for k in range(9)]],.05,6,P['white'],PLAIN); lantern(b,(.4,-3.1,2.3),.2,P['lantt'],.5); b.ccyl((-1.1,0,2),3.1,5); b.ccyl((2.3,.3,2),2.2,5); return b
@neph
def neph_c():
    b=B(503); drum(b,0,0,2.3,6.6,P['wall']); roof(b,0,0,6.4,2.9,4.0,P['roofm'],.45); rdoor(b,-2.3,P['roofb']); [rwin(b,math.sin(a)*2.25,-math.cos(a)*2.25,z,.36,a) for a,z in ((0,3.9),(1.3,2.2),(-1.3,3.0),(1.0,5.1),(-.8,5.4),(2.8,4.4))]; boxes(b,0,-2.3,3.3,0); b.lathe([(2.36,3.0),(2.44,3.06),(2.36,3.2)],24,P['roofm'],TERRA)
    for k in range(6): a=1.6+k*.33; b.box((math.cos(a)*2.75,math.sin(a)*2.75,.5+.45*k),(1.0,.55,.16),P['stone'],ch=.04,r=RZ(a)); 
    lantern(b,(-1.2,-2.55,2.6),.2,P['goldb'],.5); b.ccyl((0,0,3),2.5,7); return b
def petals(b,n,r0,r1,cs,cup=.18,tw=.34):
    """a paper wheel in the xz plane, facing -y, centred on the origin"""
    for k in range(n):
        a=2*pi*k/n; b.push(rot(0,a,0)); c=P[cs[k%len(cs)]]; V=[(0,-.02,r0*.4),(-tw*r1,-cup,r0+(r1-r0)*.45),(-tw*.45*r1,-cup*.6,r1*.98),(tw*.50*r1,0,r1*.86),(tw*.35*r1,.02,r0+(r1-r0)*.35)]; b.add(V,[(0,4,3,2,1)],c,PLAIN,40); b.add([(x,y+.03,z) for x,y,z in V],[(0,1,2,3,4)],g_(c,.86),PLAIN,40); b.pop()
def windmill():
    b=B(504); b.lathe([(2.9,-.5),(2.9,.3),(2.5,.5),(2.1,4.2),(1.7,8.4)],26,P['wall'],PLASTER,ang=50); roof(b,0,0,8.2,2.2,3.4,P['roofp'],.2); rdoor(b,-2.62,P['roofb']); [rwin(b,math.sin(a)*q,-math.cos(a)*q,z,.34,a) for a,z,q in ((.0,5.6,1.98),(1.6,3.4,2.2),(-1.7,4.6,2.1))]; b.tube([(0,-1.2,7.4),(0,-2.6,7.4)],.18,8,P['wood3'],WOOD); b.ccyl((0,0,4),2.7,9)
    s=B(505)
    for k in range(6):
        s.push(rot(0,2*pi*k/6,0)); s.box((0,0,2.6),(.12,.10,5.0),P['wood3'],WOOD,.02); c=P[('white','roofb','white','roofp','white','roofy')[k]]; s.sheet(lambda u,v:(.08+u*1.35*(.55+.45*v),-.05-.22*math.sin(u*pi),1.1+v*3.9),4,5,c,sway=lambda u,v:u*.3); s.pop()
    ball(s,(0,-.12,0),.34,P['goldb'],METAL); return [('body',b,dict(rays=9,reach=1.6)),('spin',s,NA)]
KITS['windmill']=windmill
def pinwheel():
    b=B(506); b.tube([(0,0,-.2),(.04,0,2),(0,0,3.9)],[.09,.07,.06],7,P['white'],PLAIN); ribbon(b,(0,.05,3.6),1.6,.16,P['coral'],.4); b.ccyl((0,0,1.5),.2,3); s=B(507); petals(s,8,.2,1.25,('roofp','goldb','roofb','white')); ball(s,(0,-.12,0),.16,P['goldb'],METAL,9); return [('body',b,NA),('spin',s,NA)]
KITS['pinwheel']=pinwheel
def great_sakura():
    b=B(510); r=b.r; W=P['char']; W2=hx('86688a')
    for k in range(10):
        a0=2*pi*k/10; p=[];rad=[]
        for i in range(11): t=i/10; z=-1.2+t*21; q=9.6*(1-min(1,t*3.4))**2+2.9-1.1*t+.45*math.sin(t*8+k); a=a0+t*2.2; p.append((math.cos(a)*q,math.sin(a)*q,z)); rad.append((1.75-.75*t+(.2 if i<2 else 0))*(.45 if i==0 else 1))
        trunk(b,p,rad,9,W if k%2 else W2,k)
    PF=[(.03,17,25,8.6),(.14,15,31,8.2),(.26,18,24.5,8.4),(.38,15,32,8.8),(.50,18,25.5,8.6),(.62,14.5,32.5,8.4),(.74,17.5,25,8.8),(.87,15.5,31,8.4),(.1,6,38.5,9.4),(.45,6.5,39,9.0),(.78,6,38,9.6),(.2,24,20.5,5.6),(.56,24.5,21,5.4),(.93,23.5,20,5.6)]; tips=[]
    for t,d,z,q in PF:
        a=t*2*pi; e=Vector((math.cos(a)*d,math.sin(a)*d,z)); m=Vector((math.cos(a-.35)*d*.42,math.sin(a-.35)*d*.42,19+(z-20)*.38)); trunk(b,[(math.cos(a-.7)*1.6,math.sin(a-.7)*1.6,16.5),tuple(m),tuple(e)],[1.6,1.0,.35],8,W); puff(b,e,q,'sakura',100,.66,(0,0,14),card=.19,sub=3,h0=15,h1=45); tips.append((e,q))
    for i in range(54): e,q=tips[i%14]; a=r.uniform(0,6.28); s=r.uniform(.15,.85)*q; z=e.z-q*.58-r.uniform(1.0,6.5); lantern(b,(e.x+math.cos(a)*s,e.y+math.sin(a)*s,max(7.5,z)),r.uniform(.34,.62),P[LC[i%4]],5)
    for i in range(34): e,q=tips[i%14]; a=r.uniform(0,6.28); s=r.uniform(.4,.95)*q; ribbon(b,(e.x+math.cos(a)*s,e.y+math.sin(a)*s,e.z-q*.42),r.uniform(4,8),r.uniform(.25,.45),P[('coral','white','lantt','goldb','lantp')[i%5]],a,.6,i)
    for a,z,s in ((-1.57,0,1.0),(.6,0,.8),(2.5,0,.85)): b.push(RZ(a+pi/2)@T(0,-6.2,.2)@Matrix.Scale(1.5*s,4)); rdoor(b,0,P['roofb']); rwin(b,1.35,.4,2.2,.3,.1); b.pop()   # people live in here
    b.lathe([(4.6,9.0),(7.2,9.1),(7.3,9.5),(4.6,9.5)],28,P['wood3'],WOODH); [b.tube([(math.cos(a)*7.1,math.sin(a)*7.1,9.5),(math.cos(a)*7.1,math.sin(a)*7.1,10.5)],.07,5,P['white'],PLAIN) for a in [2*pi*k/26 for k in range(26)]]; b.lathe([(7.04,10.45),(7.18,10.45),(7.18,10.58),(7.04,10.58),(7.04,10.45)],28,P['white'],PLAIN); b.push(T(4.9,-2.4,9.5)@RZ(.9)); b.lathe([(1.7,0),(1.7,2.2)],16,P['wall'],PLASTER); roof(b,0,0,2.1,2.2,2.4,P['roofy'],.3); rwin(b,0,-1.7,1.3,.32,0); b.pop()
    for h,c in ((6.2,'white'),(6.9,'coral')): b.lathe([(4.15,h-.3),(4.4,h),(4.15,h+.3)],26,P[c],CLOTH)
    b.ccyl((0,0,6),5.4,14)
    for k in range(10): a=2*pi*k/10+.35; b.ccyl((math.cos(a)*7.4,math.sin(a)*7.4,.6),1.5,2.4)
    return b
K('great_sakura',great_sakura,ao=False)
def wind_shrine():
    b=B(512); [b.lathe([(R,z-.25),(R,z),(R-.3,z+.02),(0,z+.02)],30,c,MARBLE) for R,z,c in ((4.8,.22,P['stone2']),(4.0,.44,P['stone']))]
    for s in (-1,1): b.tube([(s*3.0,0,.4),(s*3.35,0,2.6),(s*3.0,0,5.0),(s*2.0,0,6.8)],[.46,.40,.36,.30],12,P['wall'],PLASTER); [b.lathe([(.50,z),(.56,z+.12),(.50,z+.24)],14,P['coral'],PLAIN,c=(s*q,0,0)) for z,q in ((.8,3.1),(1.2,3.18))]
    cr=[(math.cos(a)*(3.7),math.sin(a)*3.7) for a in [pi*(-.06+1.12*k/22) for k in range(23)]]+[(math.cos(a)*2.75,math.sin(a)*2.75+.55) for a in [pi*(1.06-1.12*k/22) for k in range(1,22)]]; b.prism([(x,z) for x,z in cr],.5,P['goldb'],METAL,.06,M=T(0,0,5.4)); r=b.r
    for k in range(13): x=-2.6+5.2*k/12; z=5.9+1.9*math.sqrt(max(0,1-(x/3.0)**2))-.3; L=r.uniform(.8,2.0); b.tube([(x,0,z),(x,0,z-L)],.015,4,P['white'],PLAIN,caps=False); b.lathe([(.20,z-L-.34),(.16,z-L-.1),(.06,z-L)],10,P[('roofb','goldb','roofp','roofm')[k%4]],METAL,c=(x,0,0)); b.sheet(lambda u,v,x=x,z=z,L=L:(x+(u-.5)*.14,0,z-L-.34-v*.55),1,3,P['white'],sway=lambda u,v:v)
    b.lathe([(.9,.44),(.7,.6),(.5,1.2),(.75,1.35),(0,1.35)],18,P['stone'],c=(0,1.4,0)); ball(b,(0,1.4,1.85),.42,P['lantt'],slot='Glow',par=1.2,seg=16); [b.box((s*4.1,-2.2,.9),(.10,.10,1.9),P['white'],PLAIN,.02) for s in (-1,1)]
    for s in (-1,1): b.push(T(s*4.1,-2.3,1.95)); petals(b,6,.12,.75,('roofb','white','roofp')); b.pop()
    [b.ccyl((s*3.1,0,2.5),.6,5) for s in (-1,1)]; b.ccyl((0,1.4,.9),.8,1.8); return b
K('wind_shrine',wind_shrine,rays=8,reach=1.4)
def bridge_seg():
    b=B(513)
    for i in range(4): b.box((0,-.75+.5*i,-.12),(6.3,.46,.20),J(P['wall2'] if i%2 else P['wall'],b.r,.05),WOODH,.04)
    for s in (-1,1):
        b.box((s*2.7,0,-.42),(.5,2.06,.5),P['stone2'],ROCK,.08); b.box((s*3.1,0,.10),(.34,2.06,.34),P['stone'],ch=.06); b.box((s*3.1,-.98,.70),(.20,.20,1.1),P['white'],PLAIN,.04); ball(b,(s*3.1,-.98,1.34),.15,P['goldb'],METAL,9); b.tube([(s*3.1,-.98+2.0*k/6,1.15-.28*math.sin(pi*k/6)) for k in range(7)],.05,6,P['coral'],CLOTH,caps=False)
    return b
K('bridge_seg',bridge_seg,ao=False)
def sky_lamp():
    b=B(514); b.lathe([(.36,-.2),(.36,.16),(.2,.26)],12,P['stone']); b.tube([(0,0,.1),(0,0,2.4),(0,-.15,3.2),(0,-.55,3.65),(0,-.95,3.55),(0,-1.05,3.25)],[.10,.08,.07,.06,.05,.04],8,P['white'],PLAIN); lantern(b,(0,-1.05,2.75),.27,P['goldb'],.45,1.1); b.ccyl((0,0,1.5),.26,3); return b
K('sky_lamp',sky_lamp,ao=False)
def sign_sky():
    b=B(515); [b.box((s*.9,.06,.85),(.12,.12,2.2),P['white'],WOOD,.02) for s in (-1,1)]; b.box((0,0,1.55),(2.3,.08,1.1),P['roofb'],WOODH,.04); b.box((0,.02,1.55),(2.45,.06,1.24),P['white'],WOODH,.04); b.text('GRAVITY:\nMOSTLY OPTIONAL',.21,T(0,-.06,1.55),P['white'],PLAIN,.01); ball(b,(-.95,0,2.25),.12,P['goldb'],METAL); ball(b,(.95,0,2.25),.12,P['goldb'],METAL); b.ccyl((0,.05,1),.3,2); return b
K('sign_sky',sign_sky)
def stall_sky():
    b=B(516); b.box((0,-.4,.5),(4.0,.9,1.0),P['wall'],WOODH,.05); b.box((0,-.45,1.04),(4.3,1.15,.10),P['white'],ch=.03); [b.box((x,y,1.5),(.12,.12,3.0),P['white'],WOOD,.02) for x in (-1.95,1.95) for y in (-.8,1.1)]; awning(b,-2.3,2.3,1.3,3.45,2.7,.55,9,P['white'],P['roofb']); awning(b,-2.3,2.3,1.2,3.45,-.6,.4,9,P['white'],P['roofb'])
    for k in range(5): b.push(T(-1.6+k*.8,-.5,1.1)); [petals(b,6,.05,.3,('roofp','white','goldb')) if k%2 else ball(b,(0,0,.22),.22,P[LC[k%4]],slot='Glow',par=.8,seg=10)]; b.pop()
    [lantern(b,(x,-1.35,2.4),.2,P[c],.45) for x,c in ((-1.95,'lantp'),(0,'goldb'),(1.95,'lantt'))]; [b.box((x,.9,.35),(.7,.6,.7),P['wood3'],WOODH,.03) for x in (-1.2,-.3,1.1)]; b.cbox((0,-.3,.8),(4.2,1.2,1.6)); return b
K('stall_sky',stall_sky,rays=8,reach=1.4)
def great_bell():
    b=B(517); [b.lathe([(R,z-.3),(R,z),(0,z)],6,c,ROCK,c=(0,0,0)) for R,z,c in ((5.0,.25,P['stone2']),(4.4,.5,P['stone']))]
    for s in (-1,1): b.tube([(s*3.6,0,.4),(s*3.4,0,4.5),(s*2.7,0,8.2)],[.62,.52,.46],10,P['stone'],ROCK)
    b.tube([(-4.4,0,8.3),(-2.6,0,8.7),(0,0,8.85),(2.6,0,8.7),(4.4,0,8.3)],[.30,.44,.5,.44,.30],10,P['coral'],WOOD); b.lathe([(2.05,2.5),(2.15,2.62),(1.75,3.0),(1.55,4.4),(1.35,5.6),(.85,6.3),(.35,6.5),(.3,6.9),(0,6.9)],32,P['goldb'],METAL,ang=50); b.lathe([(1.9,2.5),(1.6,3.0),(1.4,4.4)],32,P['bronze2'],METAL); [b.lathe([(q,z),(q+.07,z+.06),(q,z+.14)],32,P['bronze'],METAL) for z,q in ((3.3,1.70),(4.9,1.47),(5.2,1.42))]; b.tube([(0,0,6.8),(0,0,8.6)],.12,7,P['iron'],METAL); b.tube([(0,0,3.4),(0,0,2.2)],[.12,.32],9,P['bronze2'],METAL)
    for k in range(6): a=2*pi*k/6; ball(b,(math.cos(a)*1.62,math.sin(a)*1.62,4.05),.16,P['roofb'],seg=9)
    [ribbon(b,(s*x,-.45,8.4),L,.34,P[c],0,.4,x) for s in (-1,1) for x,L,c in ((3.9,4.2,'white'),(3.2,3.2,'roofb'))]; b.ccyl((-3.5,0,3),.8,8); b.ccyl((3.5,0,3),.8,8); b.cbox((0,0,.2),(7,7,.55)); return b
K('great_bell',great_bell,rays=8,reach=1.6)
def isle_bit():
    b=B(518); r=b.r; H=[(0,-3.6),(.5,-2.6),(1.2,-1.4),(1.9,-.5),(2.3,-.05),(2.1,.25),(1.1,.42),(0,.46)]; b.lathe(H,11,P['rock'],ROCK,ang=50,fn=lambda a,i:1+.14*math.sin(3*a+i)+.09*math.sin(5*a+2*i)); [puff(b,(x,y,.6),R,'sakura' if x>0 else 'broad',8,.8,card=.6,h0=.1,h1=1.4) for x,y,R in ((.7,.3,.7),(-.7,-.4,.5))]; return b
K('isle_bit',isle_bit,ao=False)
def cloud(seed,n,w,h):
    def f():
        b=B(seed); r=b.r
        for i in range(n):
            u=r.uniform(-1,1); y=r.uniform(-.45,.45)*w*.8; q=h*(.30+.42*(1-abs(u)**1.5))*r.uniform(.75,1.1); c=Vector((u*w,y*(1-abs(u)*.5),q*.35+h*.55*r.random()*(1-u*u))); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1.0); V=[];C=[]
            for v in bm.verts: d=v.co*(1+.07*mnoise.noise(v.co*2+c)); p=c+d*q; p.z=max(p.z,-h*.10+(p.z+h*.10)*.12) if p.z<-h*.10 else p.z; V.append(tuple(p)); t=min(1,max(0,(p.z+h*.1)/(h*1.35))); C.append((t,t,t))
            bm.verts.index_update(); b.raw(V,[tuple(v.co) for v in bm.verts],[tuple(v.index for v in f_.verts) for f_ in bm.faces],np.array(C),slot='Cloud'); bm.free()
        return b
    return f
K('cloud_0',cloud(521,13,11,6.5),ao=False); K('cloud_1',cloud(522,17,15,8),ao=False); K('cloud_2',cloud(523,10,8,4.5),ao=False)
def sky_balloon():
    b=B(524); seg=24; pr=[(.5,0),(1.3,1.0),(2.7,2.9),(3.3,4.8),(2.9,6.6),(1.6,7.9),(0,8.3)]
    for k in range(12): b.lathe(pr,2,P[('white','roofp','white','roofb')[k%4]],CLOTH,c=(0,0,2.4),a0=2*pi*k/12,a1=2*pi*(k+1)/12,ang=70)
    b.box((0,0,.35),(1.5,1.5,1.0),P['wood3'],WOODH,.08); b.box((0,0,.9),(1.65,1.65,.14),P['coral'],WOOD,.04); [b.tube([(x*.7,y*.7,.9),(x*.42,y*.42,2.5)],.03,4,P['wood2'],WOOD) for x in (-1,1) for y in (-1,1)]; ball(b,(0,0,2.0),.25,P['lant'],slot='Glow',par=1.2,seg=9); [ribbon(b,(math.cos(a)*.95,math.sin(a)*.95,.95),1.6,.2,P[c],a,.3,a) for a,c in ((0,'goldb'),(1.6,'lantt'),(3.1,'coral'),(4.7,'white'))]; return b
K('sky_balloon',sky_balloon,ao=False)
def whale():
    """an island that decided to be a whale: rock and meadow back, cream belly, garden, a house, and a spout"""
    b=B(530); n=26; seg=30; V=[];F=[];C=[]; L=64.0
    def prof(t): return 12.5*(math.sin(pi*min(1,.10+t*.62))**.75 if t<.65 else max(.10,(1-(t-.65)/.35)**1.15*.97))
    def axis(t): return Vector((0,-L*.5+L*t,-1.5*math.sin(t*pi)+9.0*max(0,t-.62)**1.4*2.2))
    for i in range(n+1):
        t=i/n; R=prof(t); c=axis(t)
        for k in range(seg):
            a=2*pi*k/seg; w=1.0+.10*max(0,-math.sin(a)); h=.80 if math.sin(a)>0 else .86; q=R*(1+.03*mnoise.noise(Vector((math.cos(a)*2,math.sin(a)*2,t*6)))*2); 
            if math.sin(a)<-.25 and t<.62: q*=1+.018*math.cos(a*26)
            V.append((c.x+math.cos(a)*q*w,c.y,c.z+math.sin(a)*q*h)); C.append(P['cream2'] if math.sin(a)<-.30 and t<.70 else P['rockn'])
    for i in range(n):
        for k in range(seg): k2=(k+1)%seg; F.append((i*seg+k,i*seg+k2,(i+1)*seg+k2,(i+1)*seg+k))
    F.append(tuple(range(seg))[::-1]); fr=[f for f in F]; belly=[f for f in fr if sum(C[v][0] for v in f)/len(f)>.6]; back=[f for f in fr if f not in set(belly)]; Vb=[(x,y,z) for x,y,z in V]; b.add(Vb,[f[::-1] for f in back],P['rock'],ROCK,60); b.add(Vb,[f[::-1] for f in belly],P['cream2'],PLASTER,60)
    for s in (-1,1):
        ball(b,(s*11.2,-22.5,1.0),1.25,P['night2'],seg=16); ball(b,(s*12.1,-23.0,1.5),.42,P['white'],seg=10); b.tube([(s*9.6,-26.5,-3.2),(s*11.6,-22.0,-4.2),(s*12.4,-16.5,-3.4)],[.12,.35,.12],8,P['night'],PLAIN)
        W=[(s*10.5,-10,-5),(s*20,-6,-8.5),(s*27,2,-10),(s*25,6,-9.6),(s*17,3,-7),(s*10.5,0,-4.5)]; [b.add([(x,y,z+o) for x,y,z in W],[tuple(range(6))[::(1 if (o>0)==(s>0) else -1)]],P['rock'],ROCK,30) for o in (.55,-.55)]; b.tube([(x,y,z) for x,y,z in W]+[W[0]],.62,7,P['rock'],ROCK)
        tl=axis(1.0); Q=[(0,-1.5,0),(s*7,1.0,2.0),(s*15,7,5.0),(s*13,10,4.6),(s*6,7,2.4),(0,5.5,.4)]; [b.add([(tl.x+x,tl.y+y,tl.z+z+o) for x,y,z in Q],[tuple(range(6))[::(1 if (o>0)==(s>0) else -1)]],P['rock'],ROCK,30) for o in (.5,-.5)]; b.tube([(tl.x+x,tl.y+y,tl.z+z) for x,y,z in Q],.55,7,P['rock'],ROCK)
    for i in range(9): a=i*2.4; t=.22+.045*i; c=axis(t); x=math.sin(a)*5.0; z=c.z+prof(t)*.80*math.sqrt(max(0,1-(x/prof(t))**2)); trunk(b,[(x,c.y,z-.5),(x+.3,c.y,z+2.6)],[.45,.25],6,P['char']); puff(b,(x+.3,c.y,z+4.2),2.5,'sakura' if i%3 else 'broad',14,.8,card=.55,h0=z+2,h1=z+6.5)
    c=axis(.42); b.push(T(-1.5,c.y+2,c.z+prof(.45)*.80-.3)@RZ(.6)); drum(b,0,0,2.2,2.6,P['wall']); roof(b,0,0,2.4,2.8,3.2,P['roofp']); rdoor(b,-2.2,P['roofb']); b.pop(); return b
K('whale',whale,ao=False)
def speaker_tower():
    b=B(540); r=b.r; b.box((0,0,.4),(4.2,3.6,1.0),P['stone2'],ROCK,.10); b.box((0,0,5.0),(3.3,2.7,8.4),P['night'],PLASTER,.16); b.box((0,-.02,9.35),(3.7,3.1,.5),P['goldb'],METAL,.08); b.box((0,-.02,1.0),(3.6,3.0,.35),P['goldb'],METAL,.06)
    for z,R,c in ((2.75,1.25,'lantt'),(5.5,1.25,'lantp'),(7.75,.75,'lantt')): b.push(T(0,-1.36,z)@rot(pi/2,0,0)); b.lathe([(R*1.12,-.05),(R*1.12,.22),(R*.98,.26),(R*.92,.10),(R*.42,-.28),(R*.40,-.10),(0,.02)],26,P['night2'],PLAIN,ang=35); b.lathe([(R*.96,.24),(R*1.08,.28),(R*1.08,.20)],26,P[c],PLAIN,slot='Glow',par=1.3); b.lathe([(R*.40,-.06),(0,.06)],16,P[c],PLAIN,slot='Glow',par=.9); b.pop()
    for s in (-1,1): b.box((s*1.68,0,5.0),(.12,2.2,7.6),P['stone'],ch=.03)
    puff(b,(1.0,.6,9.7),.9,'sakura',9,.6,card=.6,h0=9.3,h1=10.5); ribbon(b,(-1.2,-1.5,9.2),3.4,.4,P['lantp'],0,.3,1); b.tube([(1.3,-1.3,9.2),(2.2,-2.0,6),(1.9,-2.4,2.0),(2.8,-3.0,.3)],.07,6,P['night2'],PLAIN); b.cbox((0,0,5),(3.8,3.2,10)); return b
K('speaker_tower',speaker_tower,rays=8,reach=1.6)
def stage_aello():
    b=B(541); Wd=19.0; N=16; top=[(-Wd,-4.0)]+[(-Wd+2*Wd*k/N,-4.0-3.0*math.sin(pi*k/N)) for k in range(1,N)]+[(Wd,-4.0),(Wd,5),(-Wd,5)]; Zt=1.7
    b.add([(x,y,Zt) for x,y in top]+[(x,y,-.3) for x,y in top],[tuple(range(len(top)))]+[((i+1)%len(top),i,len(top)+i,len(top)+(i+1)%len(top)) for i in range(len(top))],P['night'],PLASTER,30); fr=[(x,y-.02,Zt-.05) for x,y in top[:N+1]]; b.tube(fr,.16,7,P['goldb'],METAL)
    for k in range(1,N): x,y=top[k]; ball(b,(x,y-.12,Zt-.75),.26,P[('lantt','lantp')[k%2]],slot='Glow',par=1.3,seg=9)
    for s in (-1,1): [b.box((s*7.5,-6.3-.55*i,Zt-.28-.33*i),(3.4,.8,.36),P['stone'],ch=.04) for i in range(5)]
    b.push(T(0,3.2,13.0)); R=11.2   # broken halo behind the singer
    for k in range(30):
        if k in (4,5,21): continue
        a=2*pi*k/30; b.push(rot(0,-a,0)@T(0,0,R)); b.box((0,0,0),(2.45,.8,1.4),P['white'] if k%3 else P['goldb'],PLASTER if k%3 else METAL,.08); b.box((0,-.42,0),(1.9,.06,.40),P[('lantt','lantp')[k%2]],PLAIN,.02,slot='Glow',par=1.3); b.pop()
    for k in range(8):
        a=2*pi*k/8+.2; b.push(rot(0,-a,0)@T(0,.05,R+.9)); z=[(-.55,0),(.25,1.6),(-.15,1.6),(.75,3.4+(k%2)*1.4),(.10,2.0),(.50,2.0),(.30,0)]; b.prism([(x,q) for x,q in (z[0],z[6],z[5],z[4],z[3],z[2],z[1])] if False else [(-.5,0),(.5,0),(.75,1.7),(.35,1.6),(.55,3.4+(k%2)*1.4),(-.35,1.3),(.0,1.4)],.28,P['bolt'],PLAIN,.03); b.pop()
    b.pop()
    for s in (-1,1):   # leaning towers with a torn curtain
        b.push(T(s*15.5,2.5,Zt)@rot(0,s*.10,0)); [b.box((x,y,6.5),(.28,.28,13),P['stone'],METAL,.04) for x in (-1,1) for y in (-1,1)]; [b.box((0,y,1.2+2.2*i),(2.9,.14,.14),P['stone2'],METAL,.03,r=rot(0,(.7 if i%2 else -.7),0)) for i in range(6) for y in (-1,1)]; b.box((0,0,13.1),(3.2,3.2,.5),P['goldb'],METAL,.08); [b.push(T(x,-1.4,12.2)@rot(-.5,0,x*.2)) or b.lathe([(.55,-.6),(.62,.3),(.5,.32)],14,P['night2'],PLAIN,r=rot(pi/2,0,0)) or b.lathe([(.48,.25),(0,.30)],14,P[c],PLAIN,r=rot(pi/2,0,0),slot='Glow',par=1.4) or b.pop() for x,c in ((-.9,'lantt'),(.9,'lantp'))]; b.pop()
        for k in range(4): b.sheet(lambda u,v,k=k,s=s:(s*(9.2+k*1.35+u*1.3),4.0+.35*math.sin(u*6+k),14.5-v*(10.5-2.2*(k%3))),4,8,P['lantp'] if k%2 else P['plum'],sway=lambda u,v:v*1.2)
    b.tube([(-16.6,4.0,14.6),(-8,4.0,15.4),(0,4.0,15.7),(8,4.0,15.4),(16.6,4.0,14.6)],.22,8,P['stone'],METAL)
    b.lathe([(.5,0),(.55,.12),(.08,.2),(.07,1.9)],12,P['goldb'],METAL,c=(0,-4.5,Zt)); b.cbox((0,.5,.7),(38,9,2)); b.cbox((0,-5.4,.7),(24,2.6,2)); [b.cbox((s*7.5,-7.4,.72),(3.4,3.2,.3),0,.54) for s in (-1,1)]; return b
K('stage_aello',stage_aello,rays=8,reach=2)
# ---------------------------------------------------------------- pickups (lit by toon_char, not by the world shader)
def obj(name):
    def d(fn): KITS['obj_'+name]=lambda:[('obj_'+name,fn(),NA)]; return fn
    return d
SL=dict(slot='Primary')
@obj('wind_bell')
def _():
    b=B(550); b.tube([(-.55,0,0),(-.5,0,1.3),(-.2,0,1.75),(.15,0,1.75)],[.07,.06,.05,.04],7,P['white'],PLAIN,**SL); b.lathe([(.30,1.02),(.33,1.05),(.24,1.18),(.20,1.38),(.08,1.52),(0,1.54)],16,P['sky'],PLAIN,c=(.15,0,0),**SL); b.lathe([(.345,1.03),(.36,1.07),(.33,1.10)],16,P['goldb'],PLAIN,c=(.15,0,0),**SL); b.tube([(.15,0,1.2),(.15,0,.92)],.02,5,P['goldb'],PLAIN,**SL); b.box((.15,0,.68),(.20,.02,.46),P['pinkw'],PLAIN,.005,**SL); ball(b,(-.55,0,0),.16,P['stone'],**SL); return b
@obj('star_shard')
def _():
    b=B(551); V=[]; 
    for k in range(10): a=pi/2+2*pi*k/10; q=.42 if k%2==0 else .19; V.append((math.cos(a)*q,0,1.0+math.sin(a)*q))
    V+=[(0,-.15,1.0),(0,.15,1.0)]; b.add(V,[((k+1)%10,k,10) for k in range(10)]+[(k,(k+1)%10,11) for k in range(10)],P['goldb'],PLAIN,5,**SL); return b
@obj('wine_jar')
def _():
    b=B(552); pr=[(.10,0),(.14,.04),(.24,.22),(.30,.48),(.24,.72),(.11,.84),(.10,.94),(.15,.98),(0,.97)]; b.lathe(pr,18,P['terra'],PLAIN,**SL); b.lathe([(.302,.40),(.312,.44),(.312,.54),(.298,.58)],18,P['cream2'],PLAIN,**SL); [b.tube([(s*.10,0,.92),(s*.25,0,.92),(s*.27,0,.68)],.025,6,P['wood2'],PLAIN,**SL) for s in (-1,1)]; ball(b,(0,0,1.0),.09,P['plum'],**SL); return b
@obj('lost_poster')
def _():
    b=B(553); [b.box((s*.42,.05,.75),(.07,.07,1.5),P['wood3'],PLAIN,.01,**SL) for s in (-1,1)]; b.box((0,0,1.05),(.86,.03,1.0),P['cream2'],PLAIN,.01,**SL); b.box((0,-.025,1.36),(.62,.02,.14),P['coral'],PLAIN,.004,**SL); ball(b,(0,-.02,1.02),.17,P['char'],**SL); [b.box((0,-.025,.76-.09*k),(.56-.1*k,.02,.035),P['char'],PLAIN,.002,**SL) for k in range(2)]; return b
@obj('cherry_bento')
def _():
    b=B(554); b.box((0,0,.17),(.62,.46,.30),P['oxblood'],PLAIN,.05,**SL); b.box((0,0,.31),(.54,.38,.06),P['white'],PLAIN,.03,**SL); [ball(b,(x,y,.38),.085,P['lantp'],**SL) for x,y in ((-.14,-.06),(.02,.08))]; b.box((.17,0,.37),(.12,.28,.08),P['goldb'],PLAIN,.03,**SL); b.box((-.04,-.12,.36),(.2,.05,.06),P['mint'],PLAIN,.02,**SL); [b.tube([(-.36,-.10+.05*k,.40),(.40,.02+.05*k,.42)],.012,5,P['wood3'],PLAIN,**SL) for k in range(2)]; return b
@obj('ink_seal')
def _():
    b=B(555); b.box((0,0,.45),(.62,.62,.9),hx('3a2c5c'),PLAIN,.06,**SL); b.box((0,0,.95),(.76,.76,.12),P['white'],PLAIN,.03,**SL); b.lathe([(.26,1.0),(.30,1.2),(.12,1.5),(0,1.52)],12,P['coral'],PLAIN,**SL); [b.box((0,s*.32,.5),(.34,.02,.5),P['white'],PLAIN,.01,**SL) for s in (-1,1)]; [b.box((0,s*.335,.5),(.20,.02,.34),P['coral'],PLAIN,.01,**SL) for s in (-1,1)]; return b
if __name__=='__main__':
    a=sys.argv; main(a[a.index('--')+1:] if '--' in a else None)
