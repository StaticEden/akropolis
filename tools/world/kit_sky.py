"""Kits of the Hesperid Skylands. flock /tmp/bl.lock blender -b --python-exit-code 1 --python kit_sky.py -- [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
from kit_v3 import puff,ball,trunk,lantern,awning,K,LC,NA,scroll,pier,ironpost
KITS.clear(); pi=math.pi
P.update(roofb=hx('46525c'),roofp=hx('5f4a3c'),roofm=hx('55603f'),roofy=hx('7d6540'),wall=hx('a39b8c'),wall2=hx('968e80'),stone=hx('99948a'),stone2=hx('7e7a72'),night=hx('34323a'),night2=hx('1d1c21'),bolt=hx('9a7638'),coral=hx('6e2a22'))   # wind-worn highland stone, slate, old wood
def g_(c,k): return tuple(v*k for v in c)
def roof(b,x,y,z,r,h,c,tw=0,seg=36):
    """a steep cone of old thatch tied down with ropes and stones"""
    h*=.92; th=hx('8a7a55'); b.lathe([(r*1.20,z-.42),(r*1.23,z-.28),(r*1.02,z+.05),(r*.55,z+h*.52),(r*.16,z+h*.96),(r*.10,z+h),(0,z+h)],seg,th,THATCH,c=(x,y,0),ang=50,fn=lambda a,i:1+(.03*math.sin(17*a)+.02*math.sin(29*a) if i<2 else .012*math.sin(17*a))); b.lathe([(r*.9,z+.1),(r*1.19,z-.42)],seg,grad_(th,.55),THATCH,c=(x,y,0))
    for q in (.34,.68): rr=r*(1.02-.88*q)+.03; b.lathe([(rr-.03,z+h*q),(rr+.04,z+h*q+.03),(rr-.03,z+h*q+.07)],seg,P['rope'],CLOTH,c=(x,y,0))
    for k in range(9): a=2*pi*k/9+.2; b.tube([(x+math.cos(a)*r*.2,y+math.sin(a)*r*.2,z+h*.93),(x+math.cos(a)*r*.60,y+math.sin(a)*r*.60,z+h*.50),(x+math.cos(a)*r*1.24,y+math.sin(a)*r*1.24,z-.26)],.022,4,P['rope'],CLOTH,caps=False); b.box((x+math.cos(a)*r*1.26,y+math.sin(a)*r*1.26,z-.50),(.22,.22,.26),J(P['stone2'],b.r,.1),ROCK,.05)
    ball(b,(x,y,z+h+.08),.14,P['bronze'],METAL,8); return x,y,z+h
def grad_(c,k): return tuple(v*k for v in c)
def rwin(b,x,y,z,r,yaw):
    b.push(T(x,y,z)@RZ(yaw)); b.lathe([(r*1.28,-.05),(r*1.28,.10),(r,.12),(r,-.05)],18,P['wood2'],WOOD,r=rot(pi/2,0,0),ang=30); b.lathe([(r,.0),(r,.05),(0,.05)],18,P['glow'],PLAIN,r=rot(pi/2,0,0),slot='Glow',par=.7); b.box((0,-.08,0),(.06,.06,r*2),P['wood2'],WOOD,.01); b.box((0,-.08,0),(r*2,.06,.06),P['wood2'],WOOD,.01); b.pop()
def rdoor(b,y,c):
    b.prism([(-.62,0),(.62,0),(.62,1.25)]+[(math.cos(pi*k/10)*.62,1.25+math.sin(pi*k/10)*.62) for k in range(1,10)]+[(-.62,1.25)],.18,c,WOOD,.03,M=T(0,y-.02,.35)); b.tube([(-.70,y-.05,.3),(-.70,y-.05,1.6)]+[(math.cos(pi-pi*k/10)*.70,y-.05,1.6+math.sin(pi*k/10)*.70) for k in range(1,10)]+[(.70,y-.05,1.6),(.70,y-.05,.3)],.11,7,P['wood2'],WOOD); ball(b,(.38,y-.18,1.3),.07,P['goldb'],METAL,8); b.box((0,y-.55,.14),(1.9,1.0,.28),P['stone'],ch=.05)
def drum(b,x,y,r,h,c,z=0): b.lathe([(r*1.06,z-.6),(r*1.08,z+.25),(r*1.0,z+.42),(r*1.01,z+h*.6),(r*.94,z+h)],26,c,CASTLE,c=(x,y,0),ang=50); b.lathe([(r*1.075,z+.22),(r*1.10,z+.30),(r*1.03,z+.46)],26,P['stone2'],c=(x,y,0))
def boxes(b,x,y,z,yaw,leaf='sakura'): b.push(T(x,y,z)@RZ(yaw)); b.box((0,-.16,0),(1.0,.32,.24),P['wood3'],WOODH,.03); [puff(b,((k-1)*.32,-.18,.24),.24,leaf,6,.9,card=.65,h0=0,h1=.5) for k in range(3)]; b.pop()
def neph(fn): K(fn.__name__,fn,rays=9,reach=1.6); return fn
@neph
def neph_a():
    b=B(501); drum(b,0,0,3.1,3.4,P['wall']); roof(b,0,0,3.2,3.7,4.2,P['roofb']); rdoor(b,-3.12,P['roofp']); [rwin(b,math.sin(a)*3.1,-math.cos(a)*3.1,2.0,.42,a) for a in (.95,-.95,2.2,-2.2)]; [boxes(b,math.sin(a)*3.15,-math.cos(a)*3.15,1.35,a) for a in (.95,-.95)]
    b.tube([(-1.6,1.2,4.6),(-1.7,1.3,6.4)],[.34,.30],9,P['stone2'],ROCK); b.lathe([(.42,6.3),(.46,6.5),(.30,6.55)],10,P['stone'],c=(-1.7,1.3,0)); lantern(b,(1.25,-3.45,2.7),.2,P['lantp'],.5); b.ccyl((0,0,2),3.3,5); return b
@neph
def neph_b():
    b=B(502); drum(b,-1.1,0,2.9,4.6,P['wall2']); drum(b,2.3,.3,2.0,2.7,P['wall']); roof(b,-1.1,0,4.4,3.5,4.4,P['roofp'],-.25); roof(b,2.3,.3,2.5,2.5,2.7,P['roofy'],.4); b.push(T(-1.1,0,0)); rdoor(b,-2.92,P['roofm']); b.pop(); [rwin(b,-1.1+math.sin(a)*2.9,-math.cos(a)*2.9,3.4,.40,a) for a in (0,-1.1,2.4)]; rwin(b,2.3+.5,.3-1.95,1.6,.36,.25); boxes(b,2.8,-1.72,1.05,.25,'broad')
    b.lathe([(1.35,2.72),(1.45,2.78),(1.45,2.9),(0,2.9)],16,P['stone'],c=(-1.1,-2.6,0)); [b.tube([(-1.1+math.sin(a)*1.38,-2.6-math.cos(a)*1.38,2.9),(-1.1+math.sin(a)*1.38,-2.6-math.cos(a)*1.38,3.5)],.04,5,P['wood2'],WOOD) for a in [-1.4+.35*k for k in range(9)]]; b.tube([(-1.1+math.sin(a)*1.38,-2.6-math.cos(a)*1.38,3.5) for a in [-1.4+.35*k for k in range(9)]],.05,6,P['wood2'],WOOD); lantern(b,(.4,-3.1,2.3),.2,P['lantt'],.5); b.ccyl((-1.1,0,2),3.1,5); b.ccyl((2.3,.3,2),2.2,5); return b
@neph
def neph_c():
    b=B(503); drum(b,0,0,2.3,6.6,P['wall']); roof(b,0,0,6.4,2.9,4.0,P['roofm'],.45); rdoor(b,-2.3,P['roofb']); [rwin(b,math.sin(a)*2.25,-math.cos(a)*2.25,z,.36,a) for a,z in ((0,3.9),(1.3,2.2),(-1.3,3.0),(1.0,5.1),(-.8,5.4),(2.8,4.4))]; boxes(b,0,-2.3,3.3,0); b.lathe([(2.36,3.0),(2.44,3.06),(2.36,3.2)],24,P['roofm'],TERRA)
    for k in range(6): a=1.6+k*.33; b.box((math.cos(a)*2.75,math.sin(a)*2.75,.5+.45*k),(1.0,.55,.16),P['stone'],ch=.04,r=RZ(a)); 
    lantern(b,(-1.2,-2.55,2.6),.2,P['goldb'],.5); b.ccyl((0,0,3),2.5,7); return b
def windmill():
    b=B(504); b.lathe([(2.9,-.5),(2.9,.3),(2.5,.5),(2.1,4.2),(1.7,8.4)],26,P['wall'],PLASTER,ang=50); roof(b,0,0,8.2,2.2,3.4,P['roofp'],.2); rdoor(b,-2.62,P['roofb']); [rwin(b,math.sin(a)*q,-math.cos(a)*q,z,.34,a) for a,z,q in ((.0,5.6,1.98),(1.6,3.4,2.2),(-1.7,4.6,2.1))]; b.tube([(0,-1.2,7.4),(0,-2.6,7.4)],.18,8,P['wood3'],WOOD); b.ccyl((0,0,4),2.7,9)
    s=B(505)
    for k in range(6):
        s.push(rot(0,2*pi*k/6,0)); s.box((0,0,2.6),(.12,.10,5.0),P['wood3'],WOOD,.02); c=P[('linen','linen','linen','oxblood','linen','linen')[k]]; s.sheet(lambda u,v:(.08+u*1.35*(.55+.45*v),-.05-.22*math.sin(u*pi),1.1+v*3.9),4,5,c,sway=lambda u,v:u*.3); s.pop()
    ball(s,(0,-.12,0),.34,P['goldb'],METAL); return [('body',b,dict(rays=9,reach=1.6)),('spin',s,NA)]
KITS['windmill']=windmill
def great_sakura():
    b=B(510); r=b.r; W=hx('6f675c'); W2=hx('5b5349')
    for k in range(10):
        a0=2*pi*k/10; p=[];rad=[]
        for i in range(11): t=i/10; z=-1.2+t*21; q=9.6*(1-min(1,t*3.4))**2+2.9-1.1*t+.45*math.sin(t*8+k); a=a0+t*2.2; p.append((math.cos(a)*q,math.sin(a)*q,z)); rad.append((1.75-.75*t+(.2 if i<2 else 0))*(.45 if i==0 else 1))
        trunk(b,p,rad,9,W if k%2 else W2,k)
    PF=[(.03,17,25,8.6),(.14,15,31,8.2),(.26,18,24.5,8.4),(.38,15,32,8.8),(.50,18,25.5,8.6),(.62,14.5,32.5,8.4),(.74,17.5,25,8.8),(.87,15.5,31,8.4),(.1,6,38.5,9.4),(.45,6.5,39,9.0),(.78,6,38,9.6),(.2,24,20.5,5.6),(.56,24.5,21,5.4),(.93,23.5,20,5.6)]; tips=[]
    for t,d,z,q in PF:
        a=t*2*pi; e=Vector((math.cos(a)*d,math.sin(a)*d,z)); m=Vector((math.cos(a-.35)*d*.42,math.sin(a-.35)*d*.42,19+(z-20)*.38)); trunk(b,[(math.cos(a-.7)*1.6,math.sin(a-.7)*1.6,16.5),tuple(m),tuple(e)],[1.6,1.0,.35],8,W); puff(b,e,q,'plane',150,.66,(0,0,14),card=.20,h0=15,h1=45); tips.append((e,q))
    for i in range(12): e,q=tips[i%14]; a=r.uniform(0,6.28); s=r.uniform(.15,.85)*q; z=e.z-q*.58-r.uniform(1.0,6.5); lantern(b,(e.x+math.cos(a)*s,e.y+math.sin(a)*s,max(7.5,z)),r.uniform(.26,.34),P['glow'],5)
    b.lathe([(4.6,9.0),(7.2,9.1),(7.3,9.5),(4.6,9.5)],28,P['wood3'],WOODH); [b.tube([(math.cos(a)*7.1,math.sin(a)*7.1,9.5),(math.cos(a)*7.1,math.sin(a)*7.1,10.5)],.07,5,P['wood2'],WOOD) for a in [2*pi*k/26 for k in range(26)]]; b.lathe([(7.04,10.45),(7.18,10.45),(7.18,10.58),(7.04,10.58),(7.04,10.45)],28,P['wood2'],WOOD); b.push(T(4.9,-2.4,9.5)@RZ(.9)); b.lathe([(1.7,0),(1.7,2.2)],16,P['wall'],PLASTER); roof(b,0,0,2.1,2.2,2.4,P['roofy'],.3); rwin(b,0,-1.7,1.3,.32,0); b.pop()
    for h,c in ((6.2,'white'),(6.9,'coral')): b.lathe([(4.15,h-.3),(4.4,h),(4.15,h+.3)],26,P[c],CLOTH)
    b.ccyl((0,0,6),5.4,14)
    for k in range(10): a=2*pi*k/10+.35; b.ccyl((math.cos(a)*7.4,math.sin(a)*7.4,.6),1.5,2.4)
    return b
K('great_sakura',great_sakura,ao=False)
def wind_shrine():
    b=B(512); [b.lathe([(R,z-.25),(R,z),(R-.3,z+.02),(0,z+.02)],30,c,MARBLE) for R,z,c in ((4.8,.22,P['stone2']),(4.0,.44,P['stone']))]
    for s in (-1,1): b.tube([(s*3.0,0,.4),(s*3.35,0,2.6),(s*3.0,0,5.0),(s*2.0,0,6.8)],[.46,.40,.36,.30],12,P['wall'],PLASTER); [b.lathe([(.50,z),(.56,z+.12),(.50,z+.24)],14,P['coral'],PLAIN,c=(s*q,0,0)) for z,q in ((.8,3.1),(1.2,3.18))]
    cr=[(math.cos(a)*(3.7),math.sin(a)*3.7) for a in [pi*(-.06+1.12*k/22) for k in range(23)]]+[(math.cos(a)*2.75,math.sin(a)*2.75+.55) for a in [pi*(1.06-1.12*k/22) for k in range(1,22)]]; b.prism([(x,z) for x,z in cr],.5,P['goldb'],METAL,.06,M=T(0,0,5.4)); r=b.r
    for k in range(13): x=-2.6+5.2*k/12; z=5.9+1.9*math.sqrt(max(0,1-(x/3.0)**2))-.3; L=r.uniform(.8,2.0); b.tube([(x,0,z),(x,0,z-L)],.015,4,P['wood2'],WOOD,caps=False); b.lathe([(.20,z-L-.34),(.16,z-L-.1),(.06,z-L)],10,P[('roofb','goldb','roofp','roofm')[k%4]],METAL,c=(x,0,0)); b.sheet(lambda u,v,x=x,z=z,L=L:(x+(u-.5)*.14,0,z-L-.34-v*.55),1,3,P['white'],sway=lambda u,v:v)
    b.lathe([(.9,.44),(.7,.6),(.5,1.2),(.75,1.35),(0,1.35)],18,P['stone'],c=(0,1.4,0)); ball(b,(0,1.4,1.85),.42,P['lantt'],slot='Glow',par=.7,seg=16); [b.box((s*4.1,-2.2,.9),(.10,.10,1.9),P['wood2'],WOOD,.02) for s in (-1,1)]
    [b.ccyl((s*3.1,0,2.5),.6,5) for s in (-1,1)]; b.ccyl((0,1.4,.9),.8,1.8); return b
K('wind_shrine',wind_shrine,rays=8,reach=1.4)
def bridge_seg():
    b=B(513)
    for i in range(4): b.box((0,-.75+.5*i,-.12),(6.3,.46,.20),J(P['wall2'] if i%2 else P['wall'],b.r,.05),WOODH,.04)
    for s in (-1,1):
        b.box((s*2.7,0,-.42),(.5,2.06,.5),P['stone2'],ROCK,.08); b.box((s*3.1,0,.10),(.34,2.06,.34),P['stone'],ch=.06); b.box((s*3.1,-.98,.70),(.20,.20,1.1),P['wood2'],WOOD,.04); ball(b,(s*3.1,-.98,1.34),.15,P['goldb'],METAL,9); b.tube([(s*3.1,-.98+2.0*k/6,1.15-.28*math.sin(pi*k/6)) for k in range(7)],.05,6,P['coral'],CLOTH,caps=False)
    return b
K('bridge_seg',bridge_seg,ao=False)
def sky_lamp():
    b=B(514); b.lathe([(.36,-.2),(.36,.16),(.2,.26)],12,P['stone']); b.tube([(0,0,.1),(0,0,2.4),(0,-.15,3.2),(0,-.55,3.65),(0,-.95,3.55),(0,-1.05,3.25)],[.10,.08,.07,.06,.05,.04],8,P['iron'],METAL); lantern(b,(0,-1.05,2.75),.22,P['glow'],.45,2.2); b.ccyl((0,0,1.5),.26,3); return b
K('sky_lamp',sky_lamp,ao=False)
def sign_sky():
    b=B(515); [b.box((s*.9,.06,.85),(.12,.12,2.2),P['wood'],WOOD,.02) for s in (-1,1)]; b.box((0,0,1.55),(2.3,.08,1.1),P['roofb'],WOODH,.04); b.box((0,.02,1.55),(2.45,.06,1.24),P['wood'],WOODH,.04); b.text('GRAVITY:\nMOSTLY OPTIONAL',.21,T(0,-.06,1.55),P['wood2'],WOOD,.01); ball(b,(-.95,0,2.25),.12,P['goldb'],METAL); ball(b,(.95,0,2.25),.12,P['goldb'],METAL); b.ccyl((0,.05,1),.3,2); return b
K('sign_sky',sign_sky)
def stall_sky():
    b=B(516); b.box((0,-.4,.5),(4.0,.9,1.0),P['wall'],WOODH,.05); b.box((0,-.45,1.04),(4.3,1.15,.10),P['white'],ch=.03); [b.box((x,y,1.5),(.12,.12,3.0),P['wood'],WOOD,.02) for x in (-1.95,1.95) for y in (-.8,1.1)]; awning(b,-2.3,2.3,1.3,3.45,2.7,.55,9,P['white'],P['roofb']); awning(b,-2.3,2.3,1.2,3.45,-.6,.4,9,P['white'],P['roofb'])
    for k in range(5): b.push(T(-1.6+k*.8,-.5,1.1)); [ball(b,(0,0,.18),.18,P[('bronze','olive','oxblood','wood3')[k%4]],TERRA,seg=10)]; b.pop()
    [lantern(b,(x,-1.35,2.4),.2,P[c],.45) for x,c in ((-1.95,'lantp'),(0,'goldb'),(1.95,'lantt'))]; [b.box((x,.9,.35),(.7,.6,.7),P['wood3'],WOODH,.03) for x in (-1.2,-.3,1.1)]; b.cbox((0,-.3,.8),(4.2,1.2,1.6)); return b
K('stall_sky',stall_sky,rays=8,reach=1.4)
def great_bell():
    b=B(517); [b.lathe([(R,z-.3),(R,z),(0,z)],6,c,ROCK,c=(0,0,0)) for R,z,c in ((5.0,.25,P['stone2']),(4.4,.5,P['stone']))]
    for s in (-1,1): b.tube([(s*3.6,0,.4),(s*3.4,0,4.5),(s*2.7,0,8.2)],[.62,.52,.46],10,P['stone'],ROCK)
    b.tube([(-4.4,0,8.3),(-2.6,0,8.7),(0,0,8.85),(2.6,0,8.7),(4.4,0,8.3)],[.30,.44,.5,.44,.30],10,P['coral'],WOOD); b.lathe([(2.05,2.5),(2.15,2.62),(1.75,3.0),(1.55,4.4),(1.35,5.6),(.85,6.3),(.35,6.5),(.3,6.9),(0,6.9)],32,P['goldb'],METAL,ang=50); b.lathe([(1.9,2.5),(1.6,3.0),(1.4,4.4)],32,P['bronze2'],METAL); [b.lathe([(q,z),(q+.07,z+.06),(q,z+.14)],32,P['bronze'],METAL) for z,q in ((3.3,1.70),(4.9,1.47),(5.2,1.42))]; b.tube([(0,0,6.8),(0,0,8.6)],.12,7,P['iron'],METAL); b.tube([(0,0,3.4),(0,0,2.2)],[.12,.32],9,P['bronze2'],METAL)
    b.ccyl((-3.5,0,3),.8,8); b.ccyl((3.5,0,3),.8,8); b.cbox((0,0,.2),(7,7,.55)); return b
K('great_bell',great_bell,rays=8,reach=1.6)
def isle_bit():
    b=B(518); r=b.r; H=[(0,-3.6),(.5,-2.6),(1.2,-1.4),(1.9,-.5),(2.3,-.05),(2.1,.25),(1.1,.42),(0,.46)]; b.lathe(H,11,P['rock'],ROCK,ang=50,fn=lambda a,i:1+.14*math.sin(3*a+i)+.09*math.sin(5*a+2*i)); [puff(b,(x,y,.6),R,'broad' if x>0 else 'broad',8,.8,card=.6,h0=.1,h1=1.4) for x,y,R in ((.7,.3,.7),(-.7,-.4,.5))]; return b
K('isle_bit',isle_bit,ao=False)
def stage_aello():
    b=B(541); Wd=19.0; N=16; top=[(-Wd,-4.0)]+[(-Wd+2*Wd*k/N,-4.0-3.0*math.sin(pi*k/N)) for k in range(1,N)]+[(Wd,-4.0),(Wd,5),(-Wd,5)]; Zt=1.7
    b.add([(x,y,Zt) for x,y in top]+[(x,y,-.3) for x,y in top],[tuple(range(len(top)))]+[((i+1)%len(top),i,len(top)+i,len(top)+(i+1)%len(top)) for i in range(len(top))],P['night'],PLASTER,30); fr=[(x,y-.02,Zt-.05) for x,y in top[:N+1]]; b.tube(fr,.16,7,P['goldb'],METAL)
    for k in range(1,N): x,y=top[k]; ball(b,(x,y-.12,Zt-.75),.26,P['glow'],slot='Glow',par=1.0,seg=9)
    for s in (-1,1): [b.box((s*7.5,-6.3-.55*i,Zt-.28-.33*i),(3.4,.8,.36),P['stone'],ch=.04) for i in range(5)]
    b.push(T(0,3.2,13.0)); R=11.2   # broken halo behind the singer
    for k in range(30):
        if k in (4,5,21): continue
        a=2*pi*k/30; b.push(rot(0,-a,0)@T(0,0,R)); b.box((0,0,0),(2.45,.8,1.4),P['stone'] if k%3 else P['goldb'],MARBLE if k%3 else METAL,.08); b.box((0,-.42,0),(1.9,.06,.40),P['lantt'],PLAIN,.02,slot='Glow',par=.8); b.pop()
    for k in range(8):
        a=2*pi*k/8+.2; b.push(rot(0,-a,0)@T(0,.05,R+.9)); z=[(-.55,0),(.25,1.6),(-.15,1.6),(.75,3.4+(k%2)*1.4),(.10,2.0),(.50,2.0),(.30,0)]; b.prism([(x,q) for x,q in (z[0],z[6],z[5],z[4],z[3],z[2],z[1])] if False else [(-.5,0),(.5,0),(.75,1.7),(.35,1.6),(.55,3.4+(k%2)*1.4),(-.35,1.3),(.0,1.4)],.28,P['bolt'],METAL,.03); b.pop()
    b.pop()
    for s in (-1,1):   # leaning towers with a torn curtain
        b.push(T(s*15.5,2.5,Zt)@rot(0,s*.10,0)); [b.box((x,y,6.5),(.28,.28,13),P['stone'],METAL,.04) for x in (-1,1) for y in (-1,1)]; [b.box((0,y,1.2+2.2*i),(2.9,.14,.14),P['stone2'],METAL,.03,r=rot(0,(.7 if i%2 else -.7),0)) for i in range(6) for y in (-1,1)]; b.box((0,0,13.1),(3.2,3.2,.5),P['goldb'],METAL,.08); [b.push(T(x,-1.4,12.2)@rot(-.5,0,x*.2)) or b.lathe([(.55,-.6),(.62,.3),(.5,.32)],14,P['night2'],PLAIN,r=rot(pi/2,0,0)) or b.lathe([(.48,.25),(0,.30)],14,P[c],PLAIN,r=rot(pi/2,0,0),slot='Glow',par=1.4) or b.pop() for x,c in ((-.9,'lantt'),(.9,'lantp'))]; b.pop()
        for k in range(4): b.sheet(lambda u,v,k=k,s=s:(s*(9.2+k*1.35+u*1.3),4.0+.35*math.sin(u*6+k),14.5-v*(10.5-2.2*(k%3))),4,8,P['oxblood'] if k%2 else P['violet'],sway=lambda u,v:v*1.2)
    b.tube([(-16.6,4.0,14.6),(-8,4.0,15.4),(0,4.0,15.7),(8,4.0,15.4),(16.6,4.0,14.6)],.22,8,P['stone'],METAL)
    b.lathe([(.5,0),(.55,.12),(.08,.2),(.07,1.9)],12,P['goldb'],METAL,c=(0,-4.5,Zt)); b.cbox((0,.5,.7),(38,9,2)); b.cbox((0,-5.4,.7),(24,2.6,2)); [b.cbox((s*7.5,-7.4,.72),(3.4,3.2,.3),0,.54) for s in (-1,1)]; return b
K('stage_aello',stage_aello,rays=8,reach=2)
def menhir(seed,h,horn=False):
    """a standing stone with a carved spiral; the large ones carry a bronze wind horn"""
    def f():
        b=B(seed); r=b.r; n=9; V=[];F=[]; m=12
        for i in range(n+1):
            t=i/n; z=-.6+t*(h+.6); q=(1-.42*t**1.6)*h*.17
            for k in range(m): a=2*pi*k/m; w=q*(1.25*abs(math.cos(a))**.7*math.copysign(1,math.cos(a))),q*.62*abs(math.sin(a))**.7*math.copysign(1,math.sin(a)); o=1+.12*mnoise.noise(Vector((math.cos(a)*1.4,math.sin(a)*1.4,z*.5+seed))); V.append((w[0]*o+.05*h*t*t,w[1]*o,z+(.05*h*math.sin(a+seed) if i==n else 0)))
        for i in range(n): F+=[(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for k in range(m)]
        F.append(tuple(range(n*m,n*m+m))); b.add(V,F,P['stone'],ROCK,50); y=-h*.17*.64
        for c,q in ((h*.52,h*.085),(h*.30,h*.06)): pts=[(math.cos(t*.55)*q*(1-t/34),y*1.02-.012,c+math.sin(t*.55)*q*(1-t/34)) for t in range(30)]; b.tube(pts,h*.0045+.006,4,P['lantt'],PLAIN,slot='Glow',par=.55,caps=False)
        if horn: b.push(T(0,y*.6,h*.80)@rot(pi/2-.25,0,0)); b.lathe([(.16,-.9),(.20,-.2),(.34,.5),(.62,1.0),(.95,1.25),(1.0,1.27),(.60,.95),(.30,.4)],20,P['bronze'],METAL,ang=50); b.pop(); [b.lathe([(h*.16*q_,z-.12),(h*.165*q_,z),(h*.16*q_,z+.12)],12,P['bronze'],METAL) for z,q_ in ((h*.70,.92),(h*.14,1.16))] if False else None
        for k in range(5): a=r.uniform(0,6.28); b.box((math.cos(a)*h*.24,math.sin(a)*h*.18,.05),(.3+.05*h,.25+.04*h,.22+.03*h),J(P['stone2'],r,.1),ROCK,.06,r=rot(r.uniform(-.2,.2),r.uniform(-.2,.2),a))
        b.cbox((0,0,h/2),(h*.40,h*.24,h+1)); return b
    return f
K('menhir_0',menhir(560,2.7)); K('menhir_1',menhir(561,3.6)); K('wind_horn',menhir(562,9.0,True))
# ---------------------------------------------------------------- pickups (lit by toon_char, not by the world shader)
def obj(name):
    def d(fn): KITS['obj_'+name]=lambda:[('obj_'+name,fn(),NA)]; return fn
    return d
SL=dict(slot='Primary')
@obj('wind_bell')
def _():
    b=B(550); b.tube([(-.55,0,0),(-.5,0,1.3),(-.2,0,1.75),(.15,0,1.75)],[.07,.06,.05,.04],7,P['wood2'],WOOD,**SL); b.lathe([(.30,1.02),(.33,1.05),(.24,1.18),(.20,1.38),(.08,1.52),(0,1.54)],16,P['sky'],PLAIN,c=(.15,0,0),**SL); b.lathe([(.345,1.03),(.36,1.07),(.33,1.10)],16,P['goldb'],PLAIN,c=(.15,0,0),**SL); b.tube([(.15,0,1.2),(.15,0,.92)],.02,5,P['goldb'],PLAIN,**SL); b.box((.15,0,.68),(.20,.02,.46),P['pinkw'],PLAIN,.005,**SL); ball(b,(-.55,0,0),.16,P['stone'],**SL); return b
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
    b=B(554); b.box((0,0,.17),(.62,.46,.30),P['oxblood'],PLAIN,.05,**SL); b.box((0,0,.31),(.54,.38,.06),P['wood2'],WOOD,.03,**SL); [ball(b,(x,y,.38),.085,P['lantp'],**SL) for x,y in ((-.14,-.06),(.02,.08))]; b.box((.17,0,.37),(.12,.28,.08),P['goldb'],PLAIN,.03,**SL); b.box((-.04,-.12,.36),(.2,.05,.06),P['mint'],PLAIN,.02,**SL); [b.tube([(-.36,-.10+.05*k,.40),(.40,.02+.05*k,.42)],.012,5,P['wood3'],PLAIN,**SL) for k in range(2)]; return b
@obj('ink_seal')
def _():
    b=B(555); b.box((0,0,.45),(.62,.62,.9),hx('3a2c5c'),PLAIN,.06,**SL); b.box((0,0,.95),(.76,.76,.12),P['wood2'],WOOD,.03,**SL); b.lathe([(.26,1.0),(.30,1.2),(.12,1.5),(0,1.52)],12,P['coral'],PLAIN,**SL); [b.box((0,s*.32,.5),(.34,.02,.5),P['wood2'],WOOD,.01,**SL) for s in (-1,1)]; [b.box((0,s*.335,.5),(.20,.02,.34),P['coral'],PLAIN,.01,**SL) for s in (-1,1)]; return b
if __name__=='__main__':
    a=sys.argv; main(a[a.index('--')+1:] if '--' in a else None)
