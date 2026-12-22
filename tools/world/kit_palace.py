"""Kits of the Eclipse Palace. flock /tmp/bl.lock blender -b --python-exit-code 1 --python kit_palace.py -- [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
import kit_anime, kit_sky
from kit_anime import puff,ball,trunk,lantern,ribbon,K,NA
KITS.clear(); pi=math.pi
P.update(bk=hx('43325f'),bk2=hx('302348'),wh=hx('f6efff'),wh2=hx('d9cdee'),au=hx('ffc94f'),au2=hx('d99a34'),vio=hx('a87dff'),ros=hx('ff6f9c'),fire=hx('ff9a5a'),ice2=hx('9fe8ff'))
S9=dict(rays=8,reach=1.8)
def striped(b,x,y,z0,z1,w,d,n,ch=.06):
    for i in range(n): h=(z1-z0)/n; b.box((x,y,z0+h*(i+.5)),(w*(1.0 if i%2 else 1.03),d*(1.0 if i%2 else 1.03),h),P['wh'] if i%2 else P['bk'],MARBLE,ch)
def eclipse(b,x,y,z,r,rays=16):
    """the emblem: a black disc with a gold crown of rays, facing -Y"""
    b.push(T(x,y,z)@rot(pi/2,0,0)); b.lathe([(r,.0),(r,.14),(0,.18)],36,P['bk2'],PLAIN,ang=30); b.lathe([(r*1.02,-.02),(r*1.16,.05),(r*1.02,.16)],36,P['au'],PLAIN,slot='Glow',par=1.2); b.pop()
    for k in range(rays): a=2*pi*k/rays; L=r*(.75 if k%2 else 1.25); b.push(T(x,y,z)@rot(0,a,0)); b.add([(-r*.12,-.05,r*1.15),(r*.12,-.05,r*1.15),(0,-.05,r*1.15+L),(0,-.16,r*1.2)],[(0,1,3),(1,2,3),(2,0,3)],P['au'],METAL,10); b.pop()
def spire(b,x,y,z,r,h,c):
    b.lathe([(r*1.25,z),(r*1.3,z+.2),(r*.95,z+.5),(r*.45,z+h*.45),(.10,z+h),(0,z+h)],8,c,TERRA,c=(x,y,0),ang=20); ball(b,(x,y,z+h+.25),.28,P['au'],METAL,10); b.lathe([(.55,0),(.62,.0),(.62,.10),(.55,.10),(.55,0)],20,P['au'],METAL,c=(x,y,z+h+1.0),r=rot(pi/2,0,0))
def palace_gate():
    b=B(601); r=b.r
    for s in (-1,1):
        striped(b,s*9.0,0,0,17,6.4,6.0,9,.10); b.box((s*9.0,0,17.4),(7.2,6.8,.9),P['au'],METAL,.12); striped(b,s*9.0,0,17.8,23,5.0,4.8,3,.10); spire(b,s*9.0,0,23,3.1,11,P['bk']); striped(b,s*15.6,1.0,0,12,4.6,4.4,6,.10); b.box((s*15.6,1.0,12.3),(5.2,5.0,.7),P['au'],METAL,.1); spire(b,s*15.6,1.0,12.6,2.5,8,P['bk'])
        for z in (5.5,11.5,20.0): b.prism([(-.7,0),(.7,0),(.7,1.9),(0,3.0),(-.7,1.9)],.12,P['fire'],PLAIN,.01,M=T(s*9.0,-3.1 if z<17 else -2.5,z-1.4),slot='Glow',par=.95); b.tube([(s*9.0-.75,-3.15 if z<17 else -2.55,z-1.45),(s*9.0-.75,-3.15 if z<17 else -2.55,z+.5),(s*9.0,-3.15 if z<17 else -2.55,z+1.7),(s*9.0+.75,-3.15 if z<17 else -2.55,z+.5),(s*9.0+.75,-3.15 if z<17 else -2.55,z-1.45)],.10,6,P['au'],METAL)
        b.sheet(lambda u,v,s=s:(s*(6.9+4.2*u)-(0 if s>0 else 0),-3.35-.12*math.sin(v*5),9.2-v*6.5+(.9*abs(u-.5)*2 if v>.95 else 0)),4,9,P['plum'],sway=lambda u,v:v*.7,cols=lambda u,v:P['au'] if (u<.13 or u>.87 or v<.06 or v>.94) else P['ros']) if False else None
    n=11
    for k in range(n):   # striped pointed arch between the towers
        a0,a1=pi*k/n,pi*(k+1)/n; f=lambda a,R:(math.cos(a)*R,9.0+math.sin(a)*R*1.12); c=P['wh'] if k%2 else P['bk']; b.prism([f(a0,5.0),f(a0,7.2),f(a1,7.2),f(a1,5.0)],4.4,c,MARBLE,.08)
    b.box((0,0,18.2),(13.6,4.6,3.6),P['bk'],MARBLE,.12); b.box((0,0,20.2),(14.4,5.2,.6),P['au'],METAL,.1); eclipse(b,0,-2.45,18.1,1.9)
    for s in (-1,1): b.push(T(s*5.0,1.6,0)@RZ(s*-1.15)); b.box((-s*2.3,0,4.6),(4.6,.35,9.0),P['bk'],WOOD,.05); [b.box((-s*2.3,-.22,z),(4.4,.10,.30),P['au'],METAL,.03) for z in (1.2,4.6,8.0)]; ball(b,(-s*4.1,-.35,4.6),.28,P['au'],METAL); b.pop()
    for i,x in enumerate((-6,-3,0,3,6)): b.box((x,-.2,21.2+(1.0 if x==0 else .4)),(1.6,3.8,1.6+(2.0 if x==0 else 0)),P['wh'] if i%2 else P['bk'],MARBLE,.10)
    [b.cbox((s*9.0,0,8),(6.6,6.2,17)) for s in (-1,1)]; [b.cbox((s*15.6,1,6),(4.8,4.6,13)) for s in (-1,1)]; [b.cbox((s*5.55,0,5),(1.1,4.4,10)) for s in (-1,1)]; b.cbox((0,0,18),(13,4.6,3.5)); return b
K('palace_gate',palace_gate,**S9)
def palace_wall():
    b=B(602); L=8.0
    for i in range(5): b.box((0,0,.55+1.1*i),(L,1.1-.04*i,1.1),P['wh'] if i%2 else P['bk'],MARBLE,.05)
    b.box((0,0,5.65),(L+.1,1.5,.36),P['au'],METAL,.05); [b.lathe([(.42,5.8),(.34,6.3),(.12,7.3),(0,7.6)],6,P['bk'],TERRA,c=(-3+2*k,0,0),ang=15) for k in range(4)]; b.prism([(-1.0,1.4),(1.0,1.4),(1.0,3.2),(0,4.4),(-1.0,3.2)],1.24,P['bk2'],PLAIN,.03); eclipse(b,0,-.62,2.8,.42,10); b.cbox((0,0,4),(L,1.3,8)); return b
K('palace_wall',palace_wall,**S9)
def hall_column():
    b=B(603); b.box((0,0,.35),(2.4,2.4,.7),P['bk'],MARBLE,.08); b.lathe([(1.12,.7),(1.18,.85),(1.0,1.1)],22,P['au'],METAL); n=9; [b.lathe([(.95-.02*i,1.1+1.2*i),(.95-.02*i,2.3+1.2*i)],22,P['wh'] if i%2 else P['bk'],MARBLE,fn=lambda a,j:1+.035*math.cos(a*11)) for i in range(n)]; b.lathe([(.80,11.9),(1.0,12.0),(.85,12.2),(1.35,13.1),(1.5,13.2)],22,P['au'],METAL); b.box((0,0,13.45),(3.0,3.0,.5),P['wh'],MARBLE,.06); b.ccyl((0,0,6),1.05,13); return b
K('hall_column',hall_column,**S9)
def hall_rib():
    b=B(604); n=17; W=13.0
    for k in range(n): a0,a1=pi*k/n,pi*(k+1)/n; f=lambda a,R:(math.cos(a)*R,math.sin(a)*R*.72); b.prism([f(a0,W-.75),f(a0,W+.75),f(a1,W+.75),f(a1,W-.75)],1.3,P['wh'] if k%2 else P['bk'],MARBLE,.06)
    b.lathe([(0,-1.1),(.75,-.4),(.9,.2),(0,.7)],12,P['au'],METAL,c=(0,0,W*.72-.9)); lantern(b,(0,0,W*.72-3.6),.7,P['vio'],2.4,1.1); return b
K('hall_rib',hall_rib,ao=False)
def hall_window():
    b=B(605); L=9.0; b.box((0,0,1.0),(L,1.2,2.0),P['bk'],MARBLE,.08); b.box((0,-.05,2.15),(L,1.5,.3),P['au'],METAL,.05); [b.box((s*(L/2-.6),0,7),(1.2,1.3,10),P['wh'] if s>0 else P['bk'],MARBLE,.08) for s in (-1,1)]; b.box((0,0,12.6),(L,1.5,1.4),P['bk'],MARBLE,.08); b.box((0,-.02,13.5),(L+.1,1.8,.4),P['au'],METAL,.06)
    cs=[P['vio'],P['ros'],P['fire'],P['ice2'],P['au']]; r=b.r; W=L-2.4
    for i in range(6):
        for j in range(9):
            x0,x1=-W/2+W*i/6,-W/2+W*(i+1)/6; z0,z1=2.3+9.6*j/9,2.3+9.6*(j+1)/9; cx,cz=(x0+x1)/2,(z0+z1)/2; d=math.hypot(cx,cz-7.6); c=P['bk2'] if d<1.5 else (P['au'] if d<2.4 else cs[(i*2+j*3+(i*j)%4)%4]); b.box((cx,0,cz),(x1-x0-.10,.10,z1-z0-.10),c,PLAIN,.01,slot='Glow',par=.72 if d>=1.5 else .15)
    [b.box((-W/2+W*i/6,0,7.1),(.10,.22,9.7),P['bk2'],METAL,.01) for i in range(7)]; [b.box((0,0,2.3+9.6*j/9),(W,.22,.10),P['bk2'],METAL,.01) for j in range(10)]; b.cbox((0,0,6.8),(L,1.3,13.6)); return b
K('hall_window',hall_window,ao=False)
def gear():
    b=B(606); R=5.0; n=20; pts=[]
    for k in range(n): a=2*pi*k/n; w=2*pi/n; pts+= [(math.cos(a-w*.26)*R*.86,math.sin(a-w*.26)*R*.86),(math.cos(a-w*.17)*R,math.sin(a-w*.17)*R),(math.cos(a+w*.17)*R,math.sin(a+w*.17)*R),(math.cos(a+w*.26)*R*.86,math.sin(a+w*.26)*R*.86)]
    m=len(pts); inn=[(x*.66/.9 if False else math.cos(math.atan2(y,x))*R*.62,math.sin(math.atan2(y,x))*R*.62) for x,y in pts]; h=.45
    V=[(x,-h,z) for x,z in pts]+[(x,-h,z) for x,z in inn]+[(x,h,z) for x,z in pts]+[(x,h,z) for x,z in inn]; F=[]
    for k in range(m): k2=(k+1)%m; F+= [(k,k2,m+k2,m+k),(2*m+k2,2*m+k,3*m+k,3*m+k2),(k2,k,2*m+k,2*m+k2),(m+k,m+k2,3*m+k2,3*m+k)]
    b.add(V,F,P['au2'],METAL,20)
    for k in range(6): b.push(rot(0,2*pi*k/6,0)); b.box((0,0,R*.36),(.7,.6,R*.62),P['au'],METAL,.05); b.pop()
    b.lathe([(1.1,-.7),(1.1,.7),(0,.8)],20,P['bk'],MARBLE,r=rot(pi/2,0,0)); b.lathe([(0,-.8),(.6,-.8),(.6,.8)],16,P['au'],METAL,r=rot(pi/2,0,0)); return [('spin',b,NA)]
KITS['gear']=gear
def pendulum():
    b=B(607); b.tube([(0,0,0),(0,0,-9.5)],.16,8,P['au2'],METAL); b.lathe([(1.7,-.22),(1.9,0),(1.7,.22),(0,.32)],30,P['au'],METAL,c=(0,0,-10.6),r=rot(pi/2,0,0)); b.lathe([(0,-.32),(1.7,-.22)],30,P['au'],METAL,c=(0,0,-10.6),r=rot(pi/2,0,0)); eclipse(b,0,-.38,-10.6,.85,12); return [('swing',b,NA)]
KITS['pendulum']=pendulum
def chess(name,fn):
    def f():
        b=B(608); c=P['wh'] if 'w' in name[-1] else P['bk']; d=P['wh2'] if 'w' in name[-1] else P['bk2']; b.lathe([(1.45,0),(1.5,.35),(1.15,.55),(1.2,.75),(.85,1.0)],24,d,MARBLE); b.lathe([(1.16,.55),(1.22,.62),(1.16,.72)],24,P['au'],METAL); fn(b,c); b.ccyl((0,0,2.5),1.25,5); return b
    K(name,f,**S9)
def king(b,c): b.lathe([(.85,1.0),(.62,2.2),(.55,3.4),(.95,3.7),(.60,3.9),(.70,4.8),(.95,5.6),(.60,5.8),(0,6.0)],22,c,MARBLE,ang=50); b.lathe([(.96,3.62),(1.02,3.72),(.96,3.82)],22,P['au'],METAL); [b.box((0,0,6.5),s,P['au'],METAL,.04) for s in ((.22,.22,1.1),(.8,.22,.24))]
def knight(b,c):
    b.lathe([(.85,1.0),(.70,1.5),(.75,1.9)],22,c,MARBLE); pr=[(-.75,1.8),(.70,1.8),(.62,2.6),(.35,3.2),(.55,3.35),(1.25,3.05),(1.45,3.35),(1.15,4.05),(.55,4.75),(.35,5.25),(.10,4.95),(-.45,4.7),(-.85,4.0),(-1.0,3.0)]; b.prism(pr,.95,c,MARBLE,.16,ang=50); [ball(b,(.55,s*-.48,4.05),.13,P['fire'],slot='Glow',par=1.2,seg=9) for s in (-1,1)]; [b.box((-.55-.12*k,0,4.6-.5*k),(.34,.40,.42),P['au'],METAL,.08,r=rot(0,.4*k,0)) for k in range(4)]
chess('king_w',king); chess('king_b',king); chess('knight_w',knight); chess('knight_b',knight)
def hedge():
    b=B(609); L=5.0; [puff(b,(-L/2+.45+k*.68,0,.75),.62,'broad',7,1.15,(0,0,-1),card=.55,h0=0,h1=1.6,sub=1) for k in range(7)]; b.box((0,0,.18),(L+.3,1.3,.36),P['wh2'],MARBLE,.05); b.cbox((0,0,.8),(L,1.1,1.7)); return b
K('hedge',hedge,ao=False)
def pal_lamp():
    b=B(610); b.lathe([(.5,0),(.5,.25),(.2,.4),(.12,.7),(.10,3.0),(.30,3.3),(.42,3.55)],14,P['bk'],METAL); b.lathe([(.0,3.5),(.30,3.7),(.26,4.0),(.0,4.7)],12,P['vio'],PLAIN,slot='Glow',par=1.3); [b.tube([(math.cos(a)*.36,math.sin(a)*.36,3.5),(math.cos(a)*.52,math.sin(a)*.52,4.1),(math.cos(a)*.22,math.sin(a)*.22,4.8)],.045,5,P['au'],METAL) for a in [2*pi*k/4 for k in range(4)]]; b.ccyl((0,0,1.5),.3,3); return b
K('pal_lamp',pal_lamp,ao=False)
def sundial():
    b=B(611); [b.lathe([(R,z-.3),(R,z),(R-.4,z+.03),(0,z+.03)],40,c,MARBLE) for R,z,c in ((6.6,.3,P['bk']),(5.8,.6,P['wh']))]; b.lathe([(4.6,.62),(4.9,.70),(5.2,.62)],40,P['au'],METAL)
    for k in range(12): a=2*pi*k/12; b.push(RZ(a)); b.box((0,-4.1,.66),(.34 if k%3 else .6,1.0,.10),P['bk'],PLAIN,.02); b.pop()
    b.add([(-.35,3.6,.6),(.35,3.6,.6),(.35,-3.0,.6),(-.35,-3.0,.6),(-.2,3.6,8.2),(.2,3.6,8.2)],[(0,1,5,4),(1,2,5),(3,0,4),(2,3,4,5),(3,2,1,0)],P['au'],METAL,10); eclipse(b,0,3.2,8.9,.9,12); b.ccyl((0,0,.2),5.9,.9); b.cbox((0,.5,3),(.9,6.8,5)); return b
K('sundial',sundial,**S9)
def throne():
    b=B(612); W=9.0
    for i in range(4): b.box((0,-4.2+1.0*i,.3+.6*i),(W+9-2.4*i,9-2.0*i,.6),P['wh'] if i%2 else P['bk'],MARBLE,.08)
    striped(b,0,1.6,2.4,20,W,2.2,9,.12); b.box((0,-1.4,3.9),(W-.6,4.4,1.4),P['ros'],CLOTH,.35); [striped(b,s*(W/2+.2),-1.2,2.4,6.6,1.7,5.6,3,.12) for s in (-1,1)]; [ball(b,(s*(W/2+.2),-3.9,7.0),1.0,P['au'],METAL,16) for s in (-1,1)]; [spire(b,s*(W/2+.3),1.6,20,1.4,6.5,P['bk']) for s in (-1,1)]; eclipse(b,0,.35,15.2,3.1,24)
    for s in (-1,1):   # unfinished hands growing out of the back, still holding their chisels
        for q,(x,z,l) in enumerate(((6.2,9.5,5.2),(6.6,14.5,6.0),(5.2,19.0,5.0))): d=Vector((s*(.95-.12*q),-.35,.25+.16*q)).normalized(); p0=Vector((s*(W/2-.5),1.8,z)); p1=p0+d*l; b.tube([tuple(p0),tuple(p0.lerp(p1,.5)+Vector((0,0,.5))),tuple(p1)],[1.0,.8,.62],12,P['wh'],MARBLE); ball(b,tuple(p1+d*.5),.95,P['wh'],MARBLE,12); [b.tube([tuple(p1+d*.9+Vector((0,-.2,(k-1.5)*.42))),tuple(p1+d*1.7+Vector((0,-.7,(k-1.5)*.46)))],[.26,.18],7,P['wh'],MARBLE) for k in range(4)]; b.tube([tuple(p1+d*1.2+Vector((0,-.6,-2.2))),tuple(p1+d*1.2+Vector((0,-.6,1.6)))],[.16,.24],7,P['au'],METAL)
    b.cbox((0,0,1.2),(W+8,8,2.4)); b.cbox((0,1.4,10),(W+1,3,20)); return b
K('throne',throne,**S9)
def sun_clock():
    """the stopped clock around the eclipse: a ring a hundred metres in radius, unlit gold"""
    b=B(613); R=100.0; G=dict(slot='Glow'); b.lathe([(R,-1.5),(R+7,-1.5),(R+7,1.5),(R,1.5),(R,-1.5)],120,P['au'],PLAIN,r=rot(pi/2,0,0),par=.62,ang=20,**G); b.lathe([(R-26,1.2),(R,1.2)],100,P['bk2'],PLAIN,r=rot(pi/2,0,0),par=.62,**G); b.lathe([(R-27,-.6),(R-25,-.6),(R-25,.6),(R-27,.6),(R-27,-.6)],100,P['au'],PLAIN,r=rot(pi/2,0,0),par=.55,ang=20,**G); b.lathe([(R+12,-.6),(R+13.4,-.6),(R+13.4,.6),(R+12,.6),(R+12,-.6)],120,P['ros'],PLAIN,r=rot(pi/2,0,0),par=.55,ang=20,**G)
    for k in range(60): b.push(rot(0,2*pi*k/60,0)); b.box((0,0,R-3.2 if k%5 else R-5),(.7 if k%5 else 1.6,1.2,4.5 if k%5 else 8),P['au'],PLAIN,.05,par=.6,**G); b.pop()
    N=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
    for k,t in enumerate(N): a=2*pi*k/12; b.push(T(math.sin(a)*(R-16),0,math.cos(a)*(R-13))@rot(0,a,0)); b.text(t,17,Matrix(),P['au'],PLAIN,.6,par=.66,**G); b.pop()
    for k in range(24): b.push(rot(0,2*pi*(k+.5)/24,0)); L=15 if k%2 else 26; b.add([(-2.2,0,R+15),(2.2,0,R+15),(0,0,R+15+L)],[(0,1,2)],P['fire'],PLAIN,10,par=.62,**G); b.pop()
    for a,L,w in ((-.46,58,3.0),(.12,84,2.0)):   # five to midnight, forever
        b.push(rot(0,a,0)); b.add([(-w*.4,-2,20),(w*.4,-2,20),(w,-2,L*.72),(w*2.1,-2,L*.78),(0,-2,L),(-w*2.1,-2,L*.78),(-w,-2,L*.72)],[(0,1,2,3,4,5,6)],P['wh'],PLAIN,10,par=.7,**G); b.pop()
    return b
K('sun_clock',sun_clock,ao=False)
def pal_bridge_seg():
    b=B(614)
    for i in range(2):
        for j in range(4): b.box((-2.62+1.75*j,-.5+i,-.12),(1.74,.98,.24),P['wh'] if (i+j)%2 else P['bk'],MARBLE,.03)
    for s in (-1,1): b.box((s*3.4,0,-.40),(.5,2.06,.7),P['bk2'],MARBLE,.06); b.box((s*3.65,0,.55),(.34,2.06,.9),P['wh'],MARBLE,.05); b.box((s*3.65,0,1.05),(.46,2.08,.14),P['au'],METAL,.03)
    return b
K('pal_bridge_seg',pal_bridge_seg,ao=False)
if __name__=='__main__':
    a=sys.argv; main(a[a.index('--')+1:] if '--' in a else None)
