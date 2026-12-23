"""World layout: terrain heightmap, splat map, placement of every kit, markers, colliders. python3 layout.py
Godot axes: x east, y up, z south. Yaw 0 = kit front looks at +Z (south)."""
import numpy as np, json, os, math, random
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from scipy.interpolate import CubicSpline
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../..'); OUT=HERE+'/out'
Q=random.Random(77)   # everything new draws from its own dice, so the old town stays where it was
X0,Z0,NX,NZ=-224,-480,449,961
xs=np.arange(NX)+X0; zs=np.arange(NZ)+Z0; X,Z=np.meshgrid(xs.astype(float),zs.astype(float))
rng=np.random.default_rng(42); R=random.Random(42); pi=math.pi
def field(s,seed):
    n=gaussian_filter(np.random.default_rng(seed).normal(size=(NZ,NX)),s,mode='reflect'); return n/n.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Road:
    def __init__(s,pts,w):
        p=np.array(pts,float); s.w=w; d=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,[0,1]],axis=0).T))]; s.L=d[-1]; t=np.arange(0,s.L,.5)
        if len(p)>2 and w<0: pass
        s.xz=np.stack([CubicSpline(d,p[:,0],bc_type='natural')(t),CubicSpline(d,p[:,1],bc_type='natural')(t)],1) if len(p)>2 else np.stack([np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])],1)
        s.h=np.interp(t,d,p[:,2]) if p.shape[1]>2 else None
        if s.h is not None: s.h=gaussian_filter(s.h,14,mode='nearest')
        s.t=t
    def at(s,d): i=min(int(d*2),len(s.xz)-1); j=min(i+1,len(s.xz)-1); i0=max(j-1,0); a=s.xz[j]-s.xz[i0]; a=a/np.linalg.norm(a); return s.xz[i],a
    def dist(s,want_h=False):
        m=np.ones((NZ,NX),bool); ix=np.clip(np.round(s.xz[:,0]-X0).astype(int),0,NX-1); iz=np.clip(np.round(s.xz[:,1]-Z0).astype(int),0,NZ-1); m[iz,ix]=False
        D,(a,b)=distance_transform_edt(m,return_indices=True)
        if not want_h: return D
        hh=np.zeros((NZ,NX)); hh[iz,ix]=s.h; return D,hh[a,b]
    def pd(s,x,z): return np.hypot(s.xz[:,0]-x,s.xz[:,1]-z).min()
CY=24.0
south=Road([(0,88,24),(0,106,22.6),(0,128,18),(0,152,13),(-14,185,12),(-10,215,12),(4,243,12.6),(22,275,13),(33,310,14),(26,345,14.5),(6,372,15)],7)
north=Road([(0,-88,24),(0,-106,25),(-12,-135,28),(-8,-165,31),(18,-198,36),(22,-228,41),(8,-258,46),(-16,-290,53),(-10,-325,60),(0,-352,65),(0,-364,66),(0,-374,66)],7)
westpath=Road([(-10,215),(-45,226),(-85,262),(-95,300),(-70,322),(-25,345),(6,372)],4)
eastpath=Road([(-10,190),(35,186),(72,205),(96,245),(92,290),(64,325),(26,345)],4)
covepath=Road([(92,290),(108,300),(121,315),(131,330),(143,338)],4)
creek=Road([(-175,268,11),(-120,252,10.4),(-60,247,9.8),(0,243,9.4),(60,252,9.0),(110,246,8.4),(170,240,7)],3)
frozen=Road([(80,-262,46),(48,-250,43.6),(14,-245,41.3),(-20,-236,40.8),(-60,-225,42)],3)
city=dict(avenue=Road([(0,28),(0,90)],10),east=Road([(24,6),(82,6)],8),prom=Road([(80,8),(78,-22),(64,-48),(40,-66)],6),
 ne=Road([(22,-12),(37,-22),(40,-44),(40,-66),(22,-79),(5,-79.5),(0,-83),(0,-90)],8),west=Road([(-24,8),(-58,12),(-75,2)],6),nw=Road([(-20,-9),(-37,-20),(-41,-42),(-38,-64),(-19,-79.5),(-5,-79.5),(0,-83),(0,-90)],6),
 sw=Road([(0,62),(-30,59),(-54,42),(-60,12)],5),se=Road([(0,62),(30,59),(52,42),(60,6)],5),wn=Road([(-75,2),(-72,-26),(-58,-50),(-40,-62)],5),pe=Road([(80,6),(74,34),(52,60),(30,59)],5))
# ---------------- terrain ----------------
n1,n2,n3,n4=field(24,1),field(9,2),field(3.2,3),field(60,4)
r=np.hypot(X,Z)
coast=146+16*np.sin(Z/57)+9*np.sin(Z/23+1); coast=np.where(Z<96,np.interp(Z,[-480,-150,-112,-85,0,60,84,96],[190,170,140,100,88,92,118,coast[576,0]]),coast)
CVX,CVZ=150.0,334.0; cz_=ss(34,20,np.abs(Z-CVZ)); coast0=coast.copy(); coast=coast*(1-cz_)+187.5*cz_   # Kallisto Cove: the coast steps back behind a beach
westw=-168+13*np.sin(Z/41)+6*np.sin(Z/17)
HUNT=dict(south=(-96,143,25),north=(-60,-279,25))
southreg=(Z>100+4*np.sin(X/14))&(Z<428+8*np.sin(X/23))&(X>westw)&(X<coast)&(r>95)
dn,hn=north.dist(True); ds,hs=south.dist(True)
tN=np.interp(Z,[-374,-356,-335,-315,-292,-262,-245,-222,-195,-165,-148,-120,-92],[11,12,26,33,34,22,22,34,30,26,31,19,13])
arena=np.hypot(X,Z+400)
northreg=((dn<tN+3*n2*.6)&(Z<-90))|(arena<32)|(np.hypot(X-HUNT['north'][0],Z-HUNT['north'][1])<29+1.2*n2)|((np.abs(Z+281-.12*(X+36))<9+n2)&(X>-40)&(X<-10))
DS=distance_transform_edt(~southreg); DN=distance_transform_edt(~northreg)
hillS=12.6+1.5*n1+.5*n2+.10*n3+2.5*ss(250,420,Z)+3.0*ss(-90,-165,X)*0+ 5*ss(40,0,np.abs(X-westw))
hillS+=2.2*np.exp(-((X-95)**2+(Z-175)**2)/900)+3.0*np.exp(-((X+110)**2+(Z-200)**2)/1200)
w=ss(26,5,ds); hillS=hillS*(1-w)+hs*w
flat=[(HUNT['south'][0],HUNT['south'][1],26,12.8),(28,208,17,12.6),(-6,398,22,15.5),(-82,352,24,14.3),(6,330,15,14.4)]
for x,z,q,h in flat: k=ss(q+12,q,np.hypot(X-x,Z-z)); hillS=hillS*(1-k)+h*k
dc,hc=creek.dist(True); cut=ss(8.5,2.2,dc+n2*.4); hillS=np.where(southreg|(DS<30),hillS*(1-cut)+np.minimum(hillS,hc)*cut,hillS)
hillN=hn+.45*n2+.12*n3+.10*np.maximum(0,dn-6)+1.2*n1*ss(6,22,dn); w=ss(14,3.5,dn); hillN=hillN*(1-w)+hn*w
k=ss(22,12,np.hypot(X+22,Z+150)); hillN=hillN*(1-k)+29.4*k
k=ss(40,27,np.hypot(X-HUNT['north'][0],Z-HUNT['north'][1])); hillN=hillN*(1-k)+51.5*k
df,hf=frozen.dist(True); cut=ss(8.0,2.4,df+n2*.3)*(DN<16); hillN=hillN*(1-cut)+np.minimum(hillN,hf)*cut
k=ss(39,31.5,arena); hillN=hillN*(1-k)+66*k
ridge=1-np.abs(field(22,6))*.8; ridge2=1-np.abs(field(9,7))*.7
mount=np.interp(Z,[-480,-430,-300,-150,-88,-50,60,110,430,470],[150,140,112,78,56,60,58,44,40,60])+13*ridge+6*ridge2+7*n4
peak=np.maximum(0,1-np.hypot(X-104,Z+432)/75)*62+np.maximum(0,1-np.hypot(X+90,Z+440)/80)*40+np.maximum(0,1-np.hypot(X-0,Z+468)/50)*20
mount+=peak
# weathered mountains: gullies, ridges and ledges, only where nobody walks
def ridged(sg,seed,pw=2.0): n_=field(sg,seed); return np.clip(1-np.abs(n_)*.9,0,1)**pw
mount+=9*ridged(13,81)*ss(.1,.9,ridge)+5.5*ridged(6.5,82)+2.4*ridged(3.2,83)+.9*ridged(1.7,84)-9
st_=7.5+2*n1; f_=(mount/st_)%1.0; mount=mount+st_*.42*(ss(.30,.72,f_)-f_)*ss(-.6,.6,field(14,85))
sea=ss(0,30,X-coast+4*n2); 
O=mount*(1-sea)+(-9)*sea
eastcliff=ss(-26,2,X-coast+3*n2)
O=np.where(Z<-60,O,O)
Sx=np.clip(DS/30,0,1); Nx=np.clip(DN/30,0,1)
def blend(walk,D,steep): t=1-(1-np.clip(D/steep,0,1))**2.0; return walk*(1-t)+O*t
Hs=blend(hillS,DS,30); drop=(X>coast)&(Z>70); Hs=np.where(drop,np.maximum(-9,hillS-(X-coast)**1.0*3.6+1.4*n3+1.5*n2),Hs)
Hn=blend(hillN,DN,34)
ws=ss(-20,20,Z); H=Hn*(1-ws)+Hs*ws
# city rock: sheer sides, sea in the east, ravine in the west
q=r+1.3*n2*.8+.8*n3; ang=np.arctan2(Z,X)
base=np.where(X>0,-9+0*X,11+1.5*n1); base=base*(1-0)+0; ew=ss(-30,30,X); base=(11+1.5*n1)*(1-ew)+(-9)*ew
southside=ss(40,95,Z)*ss(150,60,X); base=base*(1-southside)+hillS*southside
outer=ss(98,122,r); northm=ss(-40,-84,Z)
west_out=np.where(X<0,ss(104,150,r),0)
Hc=base*(1-west_out)+H*west_out
Hc=np.where(X>0,np.where(Z<0,base*(1-northm)+H*northm,np.where(X>coast-0,base,base*(1-ss(80,104,Z))+H*ss(80,104,Z))),Hc)
Hc=np.where((X<=0)&(Z<0),Hc*(1-northm)+np.maximum(H,CY-6)*northm,Hc)
Hc=np.where((X<=0)&(Z>0),Hc*(1-ss(80,106,Z))+H*ss(80,106,Z),Hc)
k=ss(96.5,90.5,q); 
inzone=(np.abs(Z)>84)&(np.abs(X)<13)
H2=np.where(r<165,Hc,H); bl=ss(165,130,r); H2=H*(1-bl)+Hc*bl
H=H2*(1-k)+CY*k
c=ss(17,9.5,np.abs(X))*(np.abs(Z)>80)*ss(136,112,np.abs(Z)); road=np.where(Z>0,hs,hn); H=H*(1-c)+road*c
H=np.where(r<89.5,CY,H)
# acropolis terrace and the ramp under the great stair
TX,TZ0,TZ1,TY=27.0,-67.0,-25.0,32.0
ter=(np.abs(X)<TX)&(Z>TZ0)&(Z<TZ1); H=np.where(ter,TY,H)
st=(np.abs(X)<=8)&(Z>=TZ1)&(Z<=TZ1+17); H=np.where(st,np.maximum(CY,TY-8*(Z-TZ1)/17-.45),H)
MX,MZ=121.0,6.0; dm=np.hypot(X-MX,Z-MZ)+1.1*n3; km=ss(15.5,12.2,dm); H=np.where(dm<16,np.maximum(H,H*(1-km)+CY*km),H); H=np.where((np.hypot(X-MX,Z-MZ)<11.6)|((np.abs(Z-MZ)<5.5)&(((X>107)&(X<MX))|((X>85)&(X<91.5)))),CY,H)   # lighthouse rock
# the cove: hill, dune, beach, a long shallow shelf
bx=[100,112,124,134,142,150,158,164,172,183,188,194,224]; bh=[13.2,12.6,9.4,5.6,3.1,1.55,.62,.06,-.38,-.95,-2.7,-4.2,-9.0]; bend=.0045*(Z-CVZ)**2; beach=np.interp(X+bend,bx,bh)+.10*n3*ss(2,6,np.interp(X+bend,bx,bh))+.05*n2; side=np.abs(Z-CVZ)+1.8*n2*.5; kc=ss(33,25,side)*ss(98,116,X); H=np.where(kc>0,H*(1-kc)+beach*kc,H); COVE=(side<30)&(X>120)
dcv,_h=covepath.dist(),0; 
H=H.astype(np.float32); gx,gz=np.gradient(gaussian_filter(H,.7))[1],np.gradient(gaussian_filter(H,.7))[0]; slope=np.degrees(np.arctan(np.hypot(gx,gz)))
def gh(x,z):
    fx=min(max(x-X0,0),NX-1.001); fz=min(max(z-Z0,0),NZ-1.001); i,j=int(fx),int(fz); u,v=fx-i,fz-j; a,b,c,d=H[j,i],H[j,i+1],H[j+1,i],H[j+1,i+1]
    return float(a+(b-a)*u+(c-a)*v if u+v<=1 else d+(c-d)*(1-u)+(b-d)*(1-v))
def sl(x,z): return slope[min(max(int(round(z-Z0)),0),NZ-1),min(max(int(round(x-X0)),0),NX-1)]
def at(A,x,z): return A[min(max(int(round(z-Z0)),0),NZ-1),min(max(int(round(x-X0)),0),NX-1)]
# ---------------- splat: R paving, G path soil, B snow, A grass ----------------
dcity=np.min([ro.dist()-ro.w/2 for ro in city.values()],axis=0); plaza=np.hypot(X,Z-6)
pave=np.maximum.reduce([ss(1.2,-.4,dcity+.5*n3),ss(28.2,27,plaza),ss(29,28,np.abs(X))*(Z>TZ0-2)*(Z<TZ1+2)*1.0,ss(6,4,ds+.8*n3)*ss(128,100,Z)*(Z>84),ss(6,4,dn+.8*n3)*ss(-118,-98,Z)*(Z<-84)])
pave=np.maximum(pave,ss(33,31,arena)); pave=np.maximum(pave,(np.abs(Z-MZ)<3.2)*((X>78)&(X<92)|(X>106)&(X<118))); 
dw,de=westpath.dist(),np.minimum(eastpath.dist(),dcv)
soil=np.maximum.reduce([ss(4.6,2.6,ds+.7*n3+.4*n2)*(Z>90),ss(4.4,2.4,dn+.7*n3+.4*n2)*(Z<-90)*.85,ss(3,1.4,dw+.7*n3),ss(3,1.4,de+.7*n3),ss(9,2,dc+n3)*.9*(Z>100)])
for x,z,q in ((28,208,12),(-22,-150,12)): soil=np.maximum(soil,ss(q+3,q-4,np.hypot(X-x,Z-z)+1.4*n3)*.8)
sandm=ss(5.6,3.0,H+.5*n3+.4*n2)*ss(31,26,np.abs(Z-CVZ)+n2)*(X>118)*(Z>270)
snow=np.clip(ss(-92,-150,Z+7*n2+5*n1)+ss(52,74,H+5*n2)*(Z<60),0,1); snow=snow*(1-.75*soil*(Z<0))*np.where(arena<33,.35+.25*n2,1); snow=np.where(r<93,0,snow)
grass=(1-pave)*(1-soil)*(1-np.clip(snow*1.3,0,1))*np.where(r<90,ss(.0,.9,n2+.2)*.8,ss(-1.3,.2,n1+.6*n2+.7)); grass*=ss(47,36,slope)*(H>2.0)*(1-sandm)
soil*=1-sandm; grass=np.where((np.hypot(X-HUNT['north'][0],Z-HUNT['north'][1])<24),0,grass)
sp=np.clip(np.dstack([pave,soil*(1-pave),snow*(1-pave*.6),grass]),0,1)
hero=np.maximum.reduce([ss(29.4,28.4,plaza),ss(6.6,5.6,np.abs(X))*(Z>20)*(Z<100),(np.abs(X)<TX+1)*(Z>TZ0-2)*(Z<TZ1+20)*(np.abs(X)<29)*1.0,ss(9,8,np.hypot(X-MX,Z-MZ)),((X>76)&(X<108)&(np.abs(Z-6)<16))*1.0]); hero=np.where(Z<-90,0,hero); hero=np.maximum(hero,ss(33,31,arena))
litter=np.clip(ss(.2,1.4,field(11,41)+.35*n3)*.9,0,1)*np.where(Z>95,1,.35)*(1-pave)*(1-sandm)*(Z>-95); damp=ss(.4,1.6,field(6,51)); Image.fromarray((np.clip(np.dstack([hero,sandm,litter,damp]),0,1)*255).astype(np.uint8),'RGBA').save(OUT+'/splat2.png')
_k=ss(28,46,slope)[...,None]; _g=[np.gradient(gaussian_filter(H,q_)) for q_ in (.8,1.5)]; _n=np.dstack([-_g[0][1],np.ones_like(gx),-_g[0][0]])*(1-_k)+np.dstack([-_g[1][1],np.ones_like(gx),-_g[1][0]])*_k;   # steep rock is lit from a smoothed shape: broad planes, no comb lines
_n/=np.linalg.norm(_n,axis=2)[...,None]; _cv=np.clip(.5+(H-gaussian_filter(H,5.0))/9+(H-gaussian_filter(H,2.0))/5,0,1); Image.fromarray((np.dstack([_n*.5+.5,_cv])*255+.5).astype(np.uint8),'RGBA').save(OUT+'/tnormal.png')
Image.fromarray((sp*255).astype(np.uint8),'RGBA').save(OUT+'/splat.png'); H.tofile(OUT+'/height.f32')
# ---------------- placement ----------------
COL=json.load(open(OUT+'/colliders.json')); COL['stage']['col'][-1][1]=5.52   # ramp meets the stage without a lip
for f_ in ('nature','scan'):
    for k_,v_ in json.load(open(HERE+f'/out3/{f_}.json')).items(): COL.setdefault(k_,{}); COL[k_]=dict(COL[k_],**{a:b for a,b in v_.items() if a!='col'}); COL[k_].setdefault('col',v_.get('col',[]))
for k_ in ('sakura_0','sakura_1','sakura_2','bush_pink','maple_0','maple_1','maple_2','lamp_post','ghost_0'): COL.setdefault(k_,dict(col=[]))
COL['lamp_post']=dict(col=COL['lamp_glass']['col']); COL['pier_a']['col']=COL['pier_b']['col']=[['b',0,2.51,0,2.3,.3,3.4,0,0]]; COL['ship']['col']=[['b',0,2.5,0,20,7,4.6,0,0]]; SOC=[]
def soc(kind,x,z,yaw,y=None,**m): SOC.append((kind,float(x),float(z),float(yaw),y,m))
def loc(x,z,yaw,u,v): return x+u*math.cos(yaw)+v*math.sin(yaw),z-u*math.sin(yaw)+v*math.cos(yaw)   # kit space (u right, v front) to the world
def seat_bench(x,z,yaw):
    for u in (-.5,.5): a,b=loc(x,z,yaw,u,.03); soc('bench',a,b,yaw)
I={}; BWALL=[]; OB=[]; LIGHT=[]; DECK=[]; CHECK=[]
def put(k,x,z,yaw=0.0,s=1.0,dy=0.0,y=None,ob=None,extra=None):
    assert k in COL,k
    y=gh(x,z)+dy if y is None else y; e=[round(float(x),3),round(float(y),3),round(float(z),3),round(yaw,4),round(s,3)]
    if extra: e+=list(extra)
    I.setdefault(k,[]).append(e)
    if ob: OB.append((x,z,ob[0]/2,ob[1]/2,yaw))
def opt(k,*a,**kw):
    if k in COL: put(k,*a,**kw)
    elif kw.get('ob'): OB.append((a[0],a[1],kw['ob'][0]/2,kw['ob'][1]/2,a[2] if len(a)>2 else 0))
def corners(o,g=0): x,z,a,b,y=o; c,s=math.cos(y),math.sin(y); return [(x+u*(a+g)*c+v*(b+g)*s,z-u*(a+g)*s+v*(b+g)*c) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
def hit(o1,o2,g=0):
    A,B=corners(o1,g),corners(o2)
    for y in (o1[4],o2[4]):
        for ax in ((math.cos(y),-math.sin(y)),(math.sin(y),math.cos(y))):
            p=[a[0]*ax[0]+a[1]*ax[1] for a in A]; q=[b[0]*ax[0]+b[1]*ax[1] for b in B]
            if max(p)<min(q) or max(q)<min(p): return False
    return True
def free(o,g=0): return not any(abs(o[0]-p[0])+abs(o[1]-p[1])<40 and hit(o,p,g) for p in OB)
def lamp(x,z,h,e=1.0,rng_=9,c='w',y=None): LIGHT.append([round(x,2),round((gh(x,z) if y is None else y)+h,2),round(z,2),e,rng_,c])
def yawto(x,z,tx,tz): return math.atan2(tx-x,tz-z)
def glow(k,x,z,yaw=0,**a): put(k,x,z,yaw,**a)
# city landmarks
put('temple',0,-47,0,y=TY,ob=(23,35)); put('stair_grand',0,TZ1,0,y=CY)
for i in range(9):
    x=-24+i*6; put('terrace_wall',x,TZ0-.2,pi,y=CY)
    if abs(x)>8.5: put('terrace_wall',x,TZ1+.2,0,y=CY)
for i in range(7): z=-64+i*6; put('terrace_wall',-TX-.2,z,-pi/2,y=CY); put('terrace_wall',TX+.2,z,pi/2,y=CY)
OB.append((0,-46,29,23,0)); OB.append((0,-16,10.5,10,0))
put('fountain',0,10,0,ob=(11.4,11.4)); lamp(0,10,3,.8,10,'t')
FX=dict(player_spawn=(0,27,pi))
TX_,TZ_=-37.5,24; put('tavern',TX_,TZ_,pi/2,ob=(13.2,9.2)); OB.append((TX_+7,TZ_,3.5,6.8,0)); lamp(-29.5,24,3.2,2.0,10); lamp(-31,19,3,1.2,7); lamp(-31,29,3,1.2,7)
SX,SZ=19.0,22.0; sy=yawto(SX,SZ,2,10); put('stage',SX,SZ,sy,ob=(9.6,6.4)); [OB.append((SX+u*math.cos(sy)+v*math.sin(sy),SZ-u*math.sin(sy)+v*math.cos(sy),2.2,2.2,sy)) for u,v in ((7.4,-1),(8.6,2.6))]; lamp(SX+math.sin(sy)*1.0,SZ+math.cos(sy)*1.0,4.8,1.8,9,'v')
put('stall_pallas',-13,27.5,yawto(-13,27.5,0,14),ob=(5,3.4)); lamp(-12,25.5,2.6,1.2,6)
put('stall_fruit',-8.6,40,pi/2,ob=(4.2,3.6)); put('stall_cloth',8.6,41,-pi/2,ob=(4.2,3.4)); put('stall_fruit',8.8,49,-pi/2,ob=(4.2,3.6)); put('stall_cloth',-8.7,50,pi/2,ob=(4.2,3.4))
put('signpost',5.6,31.0,0,ob=(1,1))
opt('boutique',-33.6,-1.5,pi/2,ob=(9.4,8.4)); OB.append((-28.6,-1.5,1.6,4.4,0)); lamp(-28.8,-1.5,3.0,1.8,9,'p')
opt('notice_board',9.5,29.0,yawto(9.5,29,0,25),ob=(3.8,1.2)); opt('grill_stand',-24.6,33.0,yawto(-24.6,33,-6,16),ob=(3.2,2.6)); lamp(-23.6,31.6,2.2,1.4,7,'f')
opt('sky_gate',0,-49,0,s=1.25,y=TY+25.4)
AET=dict(city=(-16,-2,yawto(-16,-2,0,8)),south=(24,203,yawto(24,203,10,212)),north=(-27,-146,yawto(-27,-146,-14,-146)))
for k,(x,z,y) in AET.items(): put('aetherstone',x,z,y,ob=(6,6)); lamp(x,z,3,1.6,11,'t')
for k,x,z in (('statue_shrug',-23.5,-9.0),('statue_point',23.5,-3.0),('statue_headless',23.5,12.5),('statue_feet',-23,13.6)): put(k,x,z,yawto(x,z,0,8),ob=(1.8,1.8))
put('amphora_grand',10.4,-14.6,yawto(10.4,-14.6,3,6),ob=(1.4,1.4)); put('wet_marble',3.4,1.2,.4); put('scaffold_column',-13.5,-13.5,0,ob=(3,3))
for a in (35,75,205): x,z=math.cos(math.radians(a))*17.5,6+math.sin(math.radians(a))*17.5; o=(x,z,1,1,0); (put('bench',x,z,yawto(x,z,0,8),ob=(2,.8)) if free(o,.6) else None)
for a in range(0,360,30):
    x,z=math.cos(math.radians(a+15))*25.6,6+math.sin(math.radians(a+15))*25.6
    if free((x,z,.5,.5,0),.8) and all(ro.pd(x,z)>ro.w/2+.4 for ro in city.values()): put('lamp_post',x,z,yawto(x,z,0,6),ob=(.7,.7)); lamp(x,z,3.3,1.3,9)
for a in range(0,360,30):
    x,z=math.cos(math.radians(a))*25.2,6+math.sin(math.radians(a))*25.2
    if free((x,z,.7,.7,0),.8) and all(ro.pd(x,z)>ro.w/2+.8 for ro in city.values()): put('pot_tree' if a%60 else 'planter',x,z,0,ob=(1.3,1.3))
for s in (-1,1):
    put('banner_pole',s*10.6,-5.5,0 if s>0 else pi,ob=(.8,.8)); put('banner_pole',s*6.6,32.5,0 if s>0 else pi,ob=(.8,.8))
    for i in range(4): put('cypress_0',s*24.3,-31-i*9.5,i,R.uniform(.7,.85),y=TY)
    put('planter',s*13,-28,0,y=TY); put('bench',s*17,-29,0,y=TY); put('brazier_a',s*5.2,-29,0,s=1.4,y=TY); lamp(s*5.2,-29,1.9,2.2,10,'f',y=TY); lamp(s*8.05,-8.9+.0,3.6,2.0,10,'f',y=CY)
for z in (-36,-47,-58): lamp(0,z,5,1.5,12,'f',y=TY+1.35)
for x,z,k in ((-19.5,-13.5,'sakura_2'),(18.5,-15.5,'sakura_0'),(27.8,-7.5,'sakura_2'),(-9.5,34.0,'sakura_2')):
    if free((x,z,1.0,1.0,0),.1): put(k,x,z,R.uniform(0,6),.95,ob=(2.4,2.4))
# the plaza furniture: seats round trees, long curved seats with flower beds
for x,z,k,sc in ((14.6,3.6,'plane_2',.98),(-14.8,8.9,'plane_2',1.05)):
    yw=Q.uniform(0,6.28); put('tree_ring',x,z,yw,ob=(7.6,7.6)); put(k,x,z,Q.uniform(0,6.28),sc,y=CY+.72)
    for i in range(11): a=2*pi*i/11+.2; soc('bench',x+math.cos(a)*3.42,z+math.sin(a)*3.42,math.atan2(math.cos(a),math.sin(a)))
a_=math.radians(-21); EX=[(math.cos(a_)*20.6,6+math.sin(a_)*20.6,0,6),(-10.2,20.6,0,8),(10.4,20.6,0,8)]
for x,z,tx,tz in EX:
    yw=yawto(x,z,tx,tz); put('exedra',x,z,yw,ob=(7.6,3.6)); OB[-1]=(x-math.sin(yw)*1.0,z-math.cos(yw)*1.0,4.1,2.0,yw)
    for u in (-1.96,-.98,0,.98,1.96): b_=u/20.5; p_=loc(x,z,yw,math.sin(b_)*20.77,20.5-math.cos(b_)*20.77); soc('bench',p_[0],p_[1],yw-b_)
    for s_ in (-1,1): p_=loc(x,z,yw,s_*2.9,-.6); lamp(p_[0],p_[1],5.1,1.7,11)
for k in ('bench',):
    for e in I[k]: seat_bench(e[0],e[2],e[3])
# gates, walls
put('gate_south',0,90,0,y=CY,ob=(23,8)); put('gate_north',0,-90,pi,y=CY,ob=(23,8))
for s,zz in ((1,94.4),(-1,-94.4)):
    for x in (-5.6,5.6): lamp(x,zz,2.0,2.0,11,'f',y=CY)
WR=88.0
def arc(a0,a1,kind,L,rad):   # degrees, 0=east, 90=south
    n=max(1,round(math.radians(a1-a0)*rad/L)); 
    for i in range(n):
        a=math.radians(a0+(a1-a0)*(i+.5)/n); x,z=math.cos(a)*rad,math.sin(a)*rad; yaw=math.atan2(math.cos(a),math.sin(a)); ch=2*rad*math.sin(math.radians(a1-a0)/n/2)
        put(kind,x,z,yaw,1.0,y=CY,extra=[round(ch/L*1.004,4)])
g=math.degrees(math.asin(11.0/WR))
tow=[90+g,125,160,195,230,270-g]
for i,a in enumerate(tow):
    if 0<i<len(tow)-1: x,z=math.cos(math.radians(a))*WR,math.sin(math.radians(a))*WR; put('tower',x,z,a,y=CY)
    if i<len(tow)-1: arc(a,tow[i+1],'wall_seg',12,WR)
tow=[-90+g,-52]; arc(tow[0],tow[1],'wall_seg',12,WR); tow=[52,90-g]; arc(tow[0],tow[1],'wall_seg',12,WR); arc(-52,1.2,'parapet',6,WR-1.5); arc(6.7,52,'parapet',6,WR-1.5)
for a in (-52,52): put('tower',math.cos(math.radians(a))*WR,math.sin(math.radians(a))*WR,0,y=CY)
# belvedere
put('pergola',80,18,-pi/2+.22,ob=(5,10)); put('sign_view',77.2,.2,yawto(77,0,60,6)); put('bench',82.5,11.2,pi/2); put('bench',82.5,.8,pi/2); put('planter',83,-2.6); OB.append((82,6,8,3,0)); opt('flower_arch',86.6,6,pi/2)
# houses along streets
HS=dict(house_a=(7,6.5),house_b=(8.5,7),house_c=(6,6),house_d=(7.5,7.5),house_e=(9,7),house_f=(6.5,7),house_g=(10,8),house_h=(6,5.5)); ORD=list(HS)
def roadclear(o,m,skip=None):
    a=np.array(corners(o)+[((p[0]+q[0])/2,(p[1]+q[1])/2) for p,q in zip(corners(o),corners(o)[1:]+corners(o)[:1])])
    for ro in city.values():
        d=np.hypot(ro.xz[:,None,0]-a[None,:,0],ro.xz[:,None,1]-a[None,:,1]).min()
        if d<ro.w/2+m: return False
    return True
OB.append((0,-83,9,9,0)); OB.append((0,83,9,8,0)); nh=0; last=[]
def house(x,z,yaw,ks,m=.35):
    global nh
    for k in ks:
        w_,d_=HS[k]; ex=2.4 if k in('house_e','house_h') else 0; o=(x+math.cos(yaw)*ex/2,z-math.sin(yaw)*ex/2,(w_+ex)/2+.25,d_/2+.25,yaw)
        if max(math.hypot(*c_) for c_ in corners(o))>84.0 or min(math.hypot(c_[0],c_[1]-6) for c_ in corners(o,0))<28.2 or min(math.hypot(o[0]+(c_[0]-o[0])*.0+0,1e9) for c_ in corners(o))<0: continue
        if not free(o,.12) or not roadclear(o,m): continue
        put(k,x,z,yaw); OB.append(o); nh+=1; last.append((k,x,z,yaw)); lamp(x+math.sin(yaw)*(d_/2+.5),z+math.cos(yaw)*(d_/2+.5),2.5,.8,6); return True
    return False
for name in ('avenue','ne','west','nw','sw','se','east','wn','pe','prom'):
    ro=city[name]
    for side in (-1,1):
        d=3.0; 
        while d<ro.L-2:
            p,a=ro.at(d); nrm=np.array([-a[1],a[0]])*side; ks=ORD[:]; R.shuffle(ks)
            if name in('avenue',): ks.sort(key=lambda k:-HS[k][0]*0+(k in('house_h','house_d')))
            if name in('prom',) and side>0: break
            ok=False
            for k in ks:
                c_=p+nrm*(ro.w/2+.75+HS[k][1]/2); yaw=math.atan2(-nrm[0],-nrm[1])
                if house(c_[0],c_[1],yaw,[k]): ok=True; d+=HS[k][0]*.5; break
            d+=3.0 if ok else 1.0
for t in range(900):   # second row infill
    a=R.uniform(0,2*pi); q=80*math.sqrt(R.random()); x,z=math.cos(a)*q,math.sin(a)*q; best=min(city.values(),key=lambda ro:ro.pd(x,z)); i=np.hypot(best.xz[:,0]-x,best.xz[:,1]-z).argmin(); yaw=round(yawto(x,z,*best.xz[i])/(pi/12))*pi/12; house(x,z,yaw,R.sample(ORD,3),1.0)
print('houses',nh)
def cfree(x,z,a,g=.25,m=.2): return free((x,z,a,a,0),g) and all(ro.pd(x,z)>ro.w/2+m-0.0 for ro in city.values()) and math.hypot(x,z-6)>27.6 and math.hypot(x,z)<84.5
# clutter against houses, lamps on streets, washing lines across lanes
for k,x,z,yaw in last:
    w_,d_=HS[k]
    for s in (-1,1):
        if R.random()<.62:
            lx=s*(w_/2-.6); lz=d_/2+.62; px,pz=x+lx*math.cos(yaw)+lz*math.sin(yaw),z-lx*math.sin(yaw)+lz*math.cos(yaw); kk=R.choice(['amphora_a','amphora_b','planter','amphora_a','planter','amphora_group'])
            if all(ro.pd(px,pz)>ro.w/2-.25 for ro in city.values()) and free((px,pz,.4,.4,0),0) and math.hypot(px,pz-6)>27: put(kk,px,pz,R.uniform(0,6.3),R.uniform(.7,.95) if kk!='amphora_group' else .8,ob=(.8,.8))
for name,ro in city.items():
    d=5.0; s=1
    while d<ro.L-3:
        p,a=ro.at(d); s=-s
        for sg in (s,-s):
            c_=p+np.array([-a[1],a[0]])*sg*(ro.w/2+.05)
            if free((c_[0],c_[1],.3,.3,0),.15) and math.hypot(*c_)<83 and math.hypot(c_[0],c_[1]-6)>28.5 and all(o2 is ro or o2.pd(*c_)>o2.w/2+.2 for o2 in city.values()): put('lamp_post',c_[0],c_[1],math.atan2(a[0],a[1])+pi/2,ob=(.6,.6)); lamp(c_[0],c_[1],3.3,1.3,9); break
        d+=13
    if ro.w<=6.5 and name!='prom':
        d=9.0
        while d<ro.L-8:
            p,a=ro.at(d); n_=np.array([-a[1],a[0]]); 
            if all(any(hit((p[0]+n_[0]*sg*(ro.w/2+1.6),p[1]+n_[1]*sg*(ro.w/2+1.6),.3,.3,0),o) for o in OB) for sg in (-1,1)): put('laundry',p[0],p[1],math.atan2(-n_[1],n_[0]),1.0,y=CY+5.6)
            d+=11
for t in range(2600):  # gardens and clutter in the gaps
    a=R.uniform(0,2*pi); q=83*math.sqrt(R.random()); x,z=math.cos(a)*q,math.sin(a)*q; k=R.choice(['cypress_0','cypress_1','sakura_2','sakura_2','olive_0','bush_a','bush_b','bush_pink','lavender','daisy','poppy','crates_a','crates_b','cart','well','pot_tree','amphora_group','drystone'])
    rad=dict(sakura_2=2.6,bush_pink=1,daisy=.5,poppy=.5,cypress_0=1.0,cypress_1=.9,olive_0=2.3,bush_a=1,bush_b=.9,lavender=.5,crates_a=1.2,crates_b=1.3,cart=1.6,well=1.4,pot_tree=.8,amphora_group=.8,drystone=2.4)[k]
    if len(I.get('well',[]))>=3 and k=='well' or len(I.get('cart',[]))>=5 and k=='cart' or len(I.get('drystone',[]))>=6 and k=='drystone': continue
    if cfree(x,z,rad,.2,.6): put(k,x,z,R.uniform(0,6.3),R.uniform(.85,1.05),ob=(rad*2,rad*2) if k not in('lavender','daisy','poppy') else (.5,.5))
# ---------------- south ----------------
def clear(x,z,m): return covepath.pd(x,z)>m*.6 and south.pd(x,z)>m and westpath.pd(x,z)>m*.7 and eastpath.pd(x,z)>m*.7
CAMPS=[(28,208,15),(-22,-150,15)]; SP=[('grove_boar',-40,166,12,4,1),('grove_boar',42,158,11,4,1),('amphora_crab',98,160,12,4,2),('bronze_cicada',-58,232,11,3,2),('grove_boar',66,232,12,4,3),('amphora_crab',112,276,12,4,3),('bronze_cicada',-112,296,12,4,3),('amphora_crab',62,352,12,4,4),('bronze_cicada',-46,372,11,3,4),('grove_boar',96,392,13,4,5),('bronze_cicada',34,402,10,3,5),
 ('frost_ram',12,-186,9,3,5),('frost_ram',34,-216,11,3,6),('snow_harpy',7,-208,9,2,6),('snow_harpy',-32,-296,11,3,7),('frost_ram',2,-302,10,3,7),('marble_sentinel',-24,-322,9,2,8),('marble_sentinel',2,-336,8,2,9),('kolossus',0,-406,1,1,10)]
def spd(x,z): return min(math.hypot(x-s[1],z-s[2])-s[3] for s in SP)
def nocamp(x,z,m=0): return math.hypot(x-HUNT['south'][0],z-HUNT['south'][1])>HUNT['south'][2]+3 and at(sandm,x,z)<.2 and all(math.hypot(x-c[0],z-c[1])>c[2]+m for c in CAMPS)
put('colossus_legs',2,330,pi+0.0*pi,y=14.6+1.0,ob=(20,19)); I['colossus_legs'][-1][3]=pi   # toes point back at the city
opt('smile_head',-21,313,yawto(-21,313,26,284),y=gh(-21,313)-1.0,ob=(16,13)); opt('great_olive',-21,146,yawto(-21,146,0,132),1.3,dy=-.3,ob=(19,19)); [lamp(-21+math.cos(a)*7,146+math.sin(a)*7,4.6,1.8,13,'w') for a in (0,1.57,3.14,4.71)]
OB.append((-9,298,9,10,.3)); put('ruin_temple',-8,399,pi-.12,ob=(19,25)); put('theatre',-84,352,pi*.5+.5 - .0,ob=(36,24)); put('ruin_arch',6,376,.0,ob=(8.5,4)); put('sign_ruin',12.5,370,pi,ob=(2,1))
for i,x in enumerate(range(-140,-22,11)): 
    if i!=6: put('aqueduct',x,292+.0*x,0,y=gh(x,292)-.6,ob=(11,3))
for x in (52,63,74,85): put('aqueduct',x,292,0,y=gh(x,292)-.6,ob=(11,3))
for k,x,z in (('ruin_fallen',-19,291),('ruin_wall',44,294),('ruin_column_a',-20,384),('ruin_column_b',16,392),('ruin_column_c',20,384),('ruin_fallen',25,388),('ruin_column_a',-60,336),('ruin_column_b',-55,345),('ruin_wall',-36,356),('ruin_wall',30,362),('ruin_arch',88,348),('ruin_column_b',80,355),('ruin_fallen',74,340),('ruin_column_a',-120,180),('ruin_fallen',-112,186),('ruin_column_c',-126,188),('ruin_wall',124,222)):
    if south.pd(x,z)>5: put(k,x,z,R.uniform(0,6.3),dy=-.1,ob=(5,5))
put('bridge',4.2,243.2,-math.atan2(*(south.at(np.hypot(south.xz[:,0]-4,south.xz[:,1]-243).argmin()/2)[1][[0,1]]))*-1,y=12.75,ob=(7,18)); bs=I['bridge'][-1]
opt('yard_hand',98,212,yawto(98,212,80,216),ob=(4.5,5)); opt('yard_crane',90,223,yawto(90,223,84,212),ob=(4.5,7)); put('scaffold_column',102,221,.4,ob=(3,3)); put('statue_feet',84,222.5,yawto(84,222,80,214),ob=(1.8,1.8)); put('ruin_fallen',104,214,1.2,dy=-.1,ob=(5,4)); put('crates_a',88,208.5,.3,ob=(2.6,2)); OB.append((92,215,7,6,0))
put('sign_boar',5.5,150,.0+pi*.92,ob=(2,1)); put('sign_crab',84,176,yawto(84,176,70,200),ob=(2,1))
cx,cz=28,208
for k,x,z,t in (('tent_a',38,212,None),('tent_a',33,218,None),('campfire',27,212,None),('weapon_rack',36,203,None),('crates_b',41,206,None),('crates_a',26,219.5,None)): put(k,x,z,yawto(x,z,cx-1,cz+3),ob=(5,5) if 'tent' in k else (2.4,2.0))
for a in (200,310,60): x,z=27+math.cos(math.radians(a))*2.6,212+math.sin(math.radians(a))*2.6; put('log_seat',x,z,yawto(x,z,27,212),ob=(2,1))
put('banner_pole',17,207,0,ob=(1,1)); put('olive_press',52,190,.4,ob=(6,6)); put('cart',44,196,2.2,ob=(4,2)); lamp(27,212,1.2,2.4,12,'f'); 
for ro,k in ((creek,2),): pass
# vineyard
for i in range(9):
    for j in range(7):
        x,z=-128+j*7.0+(i%2)*.4,206+i*4.2
        if at(southreg,x,z) and sl(x,z)<20 and clear(x,z,6) and creek.pd(x,z)>9 and spd(x,z)>-2 and free((x,z,3.2,.4,0)): put('vine_row',x,z,R.uniform(-.03,.03),ob=(6.4,.8))
# cypress avenue out of the gate
for i in range(9):
    for s in (-1,1): z=108+i*8.5; x=np.interp(z,south.xz[:,1],south.xz[:,0]) if z<185 else 0; (put('cypress_0',x+s*8.2,z,R.uniform(0,6),R.uniform(.8,1.05),dy=-.1,ob=(1.4,1.4)) if s>0 or z<116 or z>170 else None)
for i in range(26):   # drystone and fences along the road
    d=70+i*5.2
    if d>south.L-10: break
    p,a=south.at(d); s=1 if (i//5)%2 else -1; c_=p+np.array([-a[1],a[0]])*s*6.4
    if i%5!=4 and creek.pd(*c_)>10 and free((c_[0],c_[1],2.4,.3,math.atan2(-a[1],a[0])),.2) and westpath.pd(*c_)>4 and eastpath.pd(*c_)>4 and nocamp(*c_,-3): put('drystone' if i%2 else 'fence',c_[0],c_[1],math.atan2(-a[1],a[0]),ob=(5,1))
def scatter(n,kinds,ok,rad,sc=(.85,1.15),dy=-.08,box=(-215,100,200,440),near=0,ob=True,slopemax=30):
    c=0
    for t in range(n*14):
        x,z=R.uniform(box[0],box[2]),R.uniform(box[1],box[3])
        if sl(x,z)>slopemax or not ok(x,z) or not free((x,z,rad,rad,0),near): continue
        put(R.choice(kinds),x,z,R.uniform(0,6.3),R.uniform(*sc),dy=dy,ob=(rad*2,rad*2) if ob else None); c+=1
        if c>=n: break
    return c
inS=lambda x,z:at(southreg,x,z)
grove=field(20,11)
print('olives',scatter(330,['olive_0','olive_1','olive_2'],lambda x,z:inS(x,z) and at(grove,x,z)>-.35 and clear(x,z,8.5) and creek.pd(x,z)>7 and spd(x,z)>-1 and nocamp(x,z,1),2.5,(.85,1.25)))
print('olives2',scatter(60,['olive_0','olive_1','olive_2'],lambda x,z:inS(x,z) and clear(x,z,8.5) and creek.pd(x,z)>7 and spd(x,z)>-7 and spd(x,z)<0 and nocamp(x,z,1),4.0,(.9,1.2)))
scatter(60,['cypress_0','cypress_1'],lambda x,z:(inS(x,z) or at(DS,x,z)<14) and at(grove,x,z)<.1 and clear(x,z,8) and creek.pd(x,z)>7 and spd(x,z)>0 and nocamp(x,z,2),1.5,slopemax=38)
scatter(190,['bush_a','bush_b','bush_a','bush_pink'],lambda x,z:(inS(x,z) or at(DS,x,z)<12) and clear(x,z,6) and spd(x,z)>-1 and nocamp(x,z),1.1,(.7,1.3),slopemax=42)
scatter(46,['sakura_0','sakura_1','sakura_2'],lambda x,z:inS(x,z) and at(grove,x,z)<.9 and clear(x,z,9) and creek.pd(x,z)>7 and spd(x,z)>0 and nocamp(x,z,2),3.2,(.85,1.15))
ff=field(7,33); fk=field(30,34)
for ks,lo,hi in ((['lavender'],-9,-.35),(['poppy','poppy','daisy'],-.35,.45),(['daisy','daisy','lavender'],.45,9)):   # drifts of one kind each, along the roads and in the clearings
    scatter(520,ks,lambda x,z:inS(x,z) and clear(x,z,4) and at(ff,x,z)>.55 and lo<at(fk,x,z)<hi and nocamp(x,z,-4),.35,(.85,1.45),ob=False,slopemax=28)
scatter(300,['rock_s0','rock_s1'],lambda x,z:(inS(x,z) or at(DS,x,z)<8) and clear(x,z,4.2),.6,(.4,1.1),ob=False,slopemax=45)
scatter(60,['rock_m0','rock_m1'],lambda x,z:(inS(x,z)) and clear(x,z,8) and spd(x,z)>0 and nocamp(x,z,2) and (at(coast,x,z)-x<14 or x-at(westw,x,z)<16 or creek.pd(x,z)<9),1.6,(.7,1.4),dy=-.3)
# Kallisto Cove
def shore(z): return float(np.interp(.05,-np.array(bh),bx))-.0045*(z-CVZ)**2
PIER_Y=1.12; PX=[]; pz=346.0; x0=float(np.interp(-1.05,-np.array(bh),bx))-.0045*(pz-CVZ)**2+1.6; DK_=2.66   # deck of the scanned pier above its feet
for i in range(9): x=x0+i*3.34; put(('pier_a','pier_b')[i%2],x,pz,pi/2,y=PIER_Y-DK_); PX.append(x)
DECK.append([round((PX[0]+PX[-1])/2,3),pz,1.15,round((PX[-1]-PX[0])/2+1.68,3),pi/2,PIER_Y,PIER_Y]); OB.append(((PX[0]+PX[-1])/2,pz,16,1.8,0))
put('ship',PX[-1]+1.7+3.9,pz-4.5,pi/2,y=-1.6)
HUTS=[(131.0,352.0,1.05),(139.5,319.0,.95),(127.5,341.0,1.0)]
for x,z,sc in HUTS: put('hut',x,z,yawto(x,z,152,335),sc,dy=-.15,ob=(8.4,8.4)); lamp(x+math.sin(yawto(x,z,152,335))*3.4,z+math.cos(yawto(x,z,152,335))*3.4,2.5,1.7,9)
put('fire_pit',146.5,331.5,.4,ob=(2,2)); put('camp_fire',146.5,331.5,0,ob=None,dy=.05); lamp(146.5,331.5,1.0,2.6,12,'f')
for a in (20,110,200,290): x,z=146.5+math.cos(math.radians(a))*2.7,331.5+math.sin(math.radians(a))*2.7; put('log_seat',x,z,yawto(x,z,146.5,331.5),ob=(2,1)); [soc('campfire',*loc(x,z,yawto(x,z,146.5,331.5),u,.02),yawto(x,z,146.5,331.5)) for u in (-.45,.45)]
for x,z,k,yw in ((143,346.5,'crates_b',.5),(141,344.5,'crates_a',1.9),(151.5,339.0,'boat_beach',2.2),(148.5,320.5,'boat_beach',-.6),(137,336.5,'parasol',0),(143.5,324.5,'parasol',1),(152,327.5,'mat',.3),(150.5,337.5,'mat',-.5)): put(k,x,z,yw,ob=(2.6,2.4))
palms=[(136,327),(133.5,333),(140.5,312.5),(146,310.5),(137,358),(143.5,357),(126,325),(124,350),(150,308.5),(128,360),(121,333),(134,315),(146,354.5),(119,343)]
for i,(x,z) in enumerate(palms):
    if free((x,z,1,1,0),.2): put(('palm_0','palm_1','palm_2')[i%3],x,z,Q.uniform(0,6.3),Q.uniform(.85,1.15),dy=-.15,ob=(1.6,1.6))
for i in range(40):
    x,z=Q.uniform(112,150),Q.uniform(304,364)
    if gh(x,z)>1.4 and covepath.pd(x,z)>2.6 and free((x,z,.8,.8,0),.1): put(Q.choice(['palm_young','fern_0','fern_1','bush_b','palm_young','bush_a']),x,z,Q.uniform(0,6.3),Q.uniform(.8,1.3),dy=-.05,ob=(1.2,1.2))
for i in range(60):   # rocks at the waterline and out in the shallows, big ones on the headlands
    sd=Q.choice([-1,1]); z=CVZ+sd*Q.uniform(23,33); x=Q.uniform(140,190); k=Q.choice(['rock_m0','rock_m1','rock_flat','rock_gold','rock_l1','rock_l0']); sc=Q.uniform(.7,1.3)*(1 if k[5] in 'mfg' else .75)
    if free((x,z,1.6,1.6,0),-.4): put(k,x,z,Q.uniform(0,6.3),sc,dy=-.25*sc,ob=(2.4,2.4))
for x,z,k,sc in ((166,321,'rock_flat',1.0),(170,325,'rock_m0',.8),(163,316,'rock_gold',.9),(177,331,'rock_flat',1.2),(160,325.5,'rock_s0',1.2),(168,350.5,'rock_m1',.7)): put(k,x,z,Q.uniform(0,6),sc,dy=-.3)
soc('pier',PX[-1]+.9,pz-.45,pi/2,-.0+PIER_Y); soc('pier',PX[4],pz-1.0,pi,PIER_Y); soc('pier',PX[6],pz-1.0,pi,PIER_Y)
for x,z,t in ((158.5,332,'circle'),(160.2,334.4,'circle'),(157.4,335.6,'circle'),(152.4,327.5,'stand'),(150.5,337.3,'stand'),(154,322,'dance'),(155.8,323.2,'dance'),(130.5,331,'lean')): soc(t,x,z,yawto(x,z,158.6,334) if t=='circle' else (yawto(x,z,170,z) if t!='dance' else yawto(x,z,146,331)))
# hunting ground of the south: an open ring of trampled meadow between crags
hx_,hz_,hr=HUNT['south']
for i in range(26):
    a=2*pi*i/26+Q.uniform(-.06,.06); q=hr+Q.uniform(5.5,10); x,z=hx_+math.cos(a)*q,hz_+math.sin(a)*q
    if at(southreg,x,z) and clear(x,z,6) and free((x,z,2,2,0),.1): k=Q.choice(['crag','rock_l0','rock_l1','maple_1','bush_autumn','maple_2','rock_m1','bush_autumn','rock_gold']); put(k,x,z,yawto(x,z,hx_,hz_)+Q.uniform(-.4,.4),Q.uniform(.75,1.1)*(1 if k!='crag' else .62),dy=-.4,ob=(4,4) if k[:3] in('cra','roc') else (2.4,2.4))
UG=field(9,61)   # undergrowth in drifts
for i in range(1500):
    x,z=Q.uniform(-165,195),Q.uniform(102,426)
    if at(southreg,x,z) and sl(x,z)<30 and clear(x,z,4) and at(sandm,x,z)<.1 and nocamp(x,z,-3) and math.hypot(x-hx_,z-hz_)>22 and at(UG,x,z)>.35 and free((x,z,.3,.3,0),0): put(Q.choice(['fern_0','fern_1','wild','heather','wild','heather','bush_a']) if creek.pd(x,z)>14 else Q.choice(['fern_0','fern_1','fern_0','wild']),x,z,Q.uniform(0,6.3),Q.uniform(.8,1.4),dy=-.04)
# ---------------- north ----------------
OB.append((HUNT['north'][0],HUNT['north'][1],26,26,0))
opt('frozen_wave',41,-250,-pi/2,y=gh(33,-250)-.6,ob=(34,24))
inN=lambda x,z:at(northreg,x,z) and z<-94
nc=lambda x,z,m:north.pd(x,z)>m
fd=[abs(v) for v in (0,)]
put('bridge',*(lambda i:(north.xz[i,0],north.xz[i,1]))(np.hypot(north.xz[:,0]-frozen.xz[:,None,0],north.xz[:,1]-frozen.xz[:,None,1]).min(0).argmin()),0,y=0,ob=(7,18)); bn=I['bridge'][-1]
for br,ro in ((bs,south),(bn,north)):
    i=int(np.hypot(ro.xz[:,0]-br[0],ro.xz[:,1]-br[2]).argmin()); a=ro.at(i/2)[1]; br[0],br[2]=[round(float(v),3) for v in ro.xz[i]]; br[3]=round(math.atan2(a[0],a[1]),4); br[1]=round(float(ro.h[i])+.06,3)
    f0,f1=[gh(br[0]+a[0]*9.4*s,br[2]+a[1]*9.4*s) for s in (-1,1)]; pitch=math.atan2(f1-f0,18.8); br[1]=round((f0+f1)/2-.05,3); br+= [1.0,round(-pitch,4)]; DECK.append([br[0],br[2],3.2,9.2,br[3],round(f0-.02,3),round(f1-.02,3)]); print('bridge',br,f0,f1)
for k,x,z in (('tent_a',-32,-153),('tent_a',-29,-160),('campfire',-22,-153),('weapon_rack',-19,-161),('crates_a',-34,-146),('crates_b',-24,-163),('snowman',-13.5,-157)): put(k,x,z,yawto(x,z,-21,-151),ob=(5,5) if 'tent' in k else (2.4,2.0))
for a in (20,150,265): x,z=-22+math.cos(math.radians(a))*2.6,-153+math.sin(math.radians(a))*2.6; put('log_seat',x,z,yawto(x,z,-22,-153),ob=(2,1))
lamp(-22,-153,1.2,2.6,13,'f'); put('sign_cold',6.2,-108,.0,ob=(2,1)); put('sign_arena',8.6,-352,-.1,ob=(2,1)); put('banner_pole',-15,-141,0,ob=(1,1))
for i in range(22):   # old processional pillars up the pass
    d=26+i*13.5
    if d>north.L-20: break
    p,a=north.at(d); s=1 if i%2 else -1; c_=p+np.array([-a[1],a[0]])*s*7.6
    if frozen.pd(*c_)>9 and free((c_[0],c_[1],1.2,1.2,0),.3) and nocamp(*c_,-6): k=('ruin_column_b','lamp_post','ruin_column_a','lamp_post','ruin_column_b')[i%5]; put(k,c_[0],c_[1],math.atan2(a[0],a[1])+(pi/2 if k=='lamp_post' else i),dy=-.05,ob=(2,2)); (lamp(c_[0],c_[1],3.3,1.8,12) if k=='lamp_post' else None)
put('arena_gate',0,-367.6,0,y=66,ob=(19,5)); 
for s in (-1,1): lamp(s*6.6,-364.6,2.6,2.4,13,'f',y=66)
for i in range(12):
    a=math.radians(90+15+i*(330/11)); x,z=math.cos(a)*30.4,-400+math.sin(a)*30.4; put('arena_pillar' if i not in (3,8,9) else 'arena_pillar_broken',x,z,yawto(x,z,0,-400),R.uniform(.95,1.1),y=66,ob=(3,3)); lamp(x*.96,-400+(z+400)*.96,3.6,1.5,11,'i',y=66)
for i in range(9): a=math.radians(100+i*42); x,z=math.cos(a)*34.5,-400+math.sin(a)*34.5; put('ice_big',x,z,i*1.3,R.uniform(.45,.9),dy=-.5) if abs(x)>12 or z<-400 else None
put('ice_big',104,-430,.4,5.2,y=gh(104,-430)-5); put('ice_big',114,-424,2.0,3.2,y=gh(114,-424)-4); put('ice_big',95,-424,4.0,2.6,y=gh(95,-424)-4); put('ice_big',0,-452,1.0,2.4,dy=-2)
pd_=field(14,12)
print('pines',scatter(250,['pine_0','pine_1','pine_2'],lambda x,z:inN(x,z) and nc(x,z,8.5) and spd(x,z)>-.5 and nocamp(x,z,1) and frozen.pd(x,z)>6 and math.hypot(x,z+400)>36,1.7,(.8,1.25),dy=-.15,box=(-75,-372,75,-94),slopemax=38))
print('pines slopes',scatter(620,['pine_0','pine_1','pine_2','pine_0'],lambda x,z:not inN(x,z) and at(DN,x,z)<75 and at(H,x,z)<150 and math.hypot(x,z)>104 and math.hypot(x,z+400)>40 and at(pd_,x,z)>-1.0,2.0,(.8,1.4),dy=-.35,box=(-215,-476,160,-70),slopemax=52))
print('pines west',scatter(170,['pine_0','cypress_0','olive_1','cypress_1'],lambda x,z:at(H,x,z)>14 and math.hypot(x,z)>110,2.4,(.9,1.3),dy=-.3,box=(-218,-80,-96,110),slopemax=48))
print('woods',scatter(620,['ash_0','pine_0','cypress_1','olive_0','pine_1','ash_0'],lambda x,z:not inS(x,z) and at(DS,x,z)>6 and at(H,x,z)>15 and at(pd_,x,z)>-.9 and x<150 and math.hypot(x,z)>112,2.0,(.9,1.5),dy=-.35,box=(-218,-60,150,478),slopemax=46))
scatter(420,['bush_a','bush_autumn','bush_b','bush_a'],lambda x,z:(at(DS,x,z)>1 or at(DN,x,z)>1) and at(H,x,z)>12 and z>-150 and math.hypot(x,z)>100,1.0,(1.2,2.4),dy=-.3,box=(-218,-150,150,478),slopemax=50)
scatter(120,['rock_s0','rock_s1'],lambda x,z:inN(x,z) and nc(x,z,4.4),.6,(.5,1.2),box=(-75,-372,75,-94),ob=False,slopemax=45)
scatter(46,['rock_m0','rock_m1','rock_l0'],lambda x,z:inN(x,z) and nc(x,z,9.5) and spd(x,z)>1 and nocamp(x,z,2) and at(DN,x,z)<1,2.2,(.6,1.0),box=(-75,-366,75,-94),dy=-.35)
scatter(34,['ice_0','ice_1','ice_0'],lambda x,z:inN(x,z) and nc(x,z,7.5) and spd(x,z)>-2 and nocamp(x,z,2) and z<-170,1.4,(.7,1.4),box=(-75,-366,75,-94),dy=-.1)
scatter(14,['dead_tree'],lambda x,z:inN(x,z) and nc(x,z,7.5) and spd(x,z)>-3 and nocamp(x,z,2),1.6,(.8,1.2),box=(-75,-366,75,-94))
# ---------------- cliffs: rock kits on the steep borders ----------------
def border(D,lo,hi,step,kinds,ok,sc,face):
    m=np.argwhere((D>lo)&(D<hi)); R2=np.random.default_rng(5); R2.shuffle(m); P=[]; gz_,gx_=np.gradient(gaussian_filter(D,2))
    for j,i in m:
        x,z=X0+i,Z0+j
        if not ok(x,z) or any((x-a)**2+(z-b)**2<step*step for a,b in P): continue
        P.append((x,z)); g_=(gx_[j,i],gz_[j,i]); yaw=math.atan2(-g_[0],-g_[1])+R.uniform(-.25,.25); s=R.uniform(*sc); y=gh(x-g_[0]*2.5,z-g_[1]*2.5); put(R.choice(kinds),x,z,yaw,s,y=y-2.0*s)
    return len(P)
Dcity=np.maximum(0,r-91.5)
print('cliffsN',border(DN,4.0,6.5,11.5,['cliff_0','cliff_1','cliff_2'],lambda x,z:z<-97 and abs(x)<120 and not(z<-352 and abs(x)<17 and z>-372),(.75,1.25),1))
print('cliffsS',border(DS,5.0,7.5,14,['cliff_0','cliff_1'],lambda x,z:z>104 and (x<at(coast,x,z)-6) and math.hypot(x,z)>112 and at(H,x,z)>11,(.7,1.15),1))
print('cliffsC',border(np.maximum(0,X-coast),2.5,5,17,['cliff_0','cliff_2'],lambda x,z:z>104 and abs(z-CVZ)>37,(.55,.85),1))
print('cliffsCity',border(Dcity,1.6,3.4,13,['cliff_1','cliff_2'],lambda x,z:abs(x)>17 and z<104,(.8,1.0),1))
for e in I['cliff_0']+I['cliff_1']+I['cliff_2']:
    if math.hypot(e[0],e[2])<97: e[1]=round(24-17*e[4]-R.uniform(.5,2),2)
# coast hedge
d=104
while d<424:
    c_=float(coast[int(d-Z0),0]); x=c_-3.0
    if creek.pd(x,d)>7 and abs(d-CVZ)>36: put(R.choice(['rock_m0','rock_m1','bush_a','rock_m1']),x,d,R.uniform(0,6),R.uniform(.7,1.0),dy=-.3)
    d+=3.4
# sea dressing
for x,z,s in ((236,-40,1.6),(262,60,1.3),(300,150,2.0),(215,130,.9),(330,-120,2.4)): put('cliff_1',x,z,s*3,s,y=-6*s); put('cliff_2',x+8*s,z+5*s,s*5,s*.8,y=-6*s)
opt('lighthouse2',MX+1.5,MZ,-pi/2,y=CY,ob=(9,9)); lamp(MX+1.5,MZ,23.5,4,30,'f',y=CY)
a0,b0=89.6,109.4; put('bridge',(a0+b0)/2,6,pi/2,y=CY-.05); DECK.append([(a0+b0)/2,6,3.2,10.4,pi/2,CY,CY])
for i in range(30):
    a=2*pi*i/30; x,z=MX+math.cos(a)*10.6,MZ+math.sin(a)*10.6
    if not(x<MX-9 and abs(z-MZ)<3.8): BWALL.append([round(x,2),CY,round(z,2),round(math.atan2(math.cos(a),math.sin(a)),4),6,2.7])
for zz in (6-3.75,6+3.75): BWALL.append([99.25,CY+1.5,zz,0.0,5,26.5])
for x,z,k in ((MX-6,MZ+7,'bush_pink'),(MX+3,MZ+8.2,'bush_a'),(MX+7,MZ-5,'bush_pink'),(MX-5,MZ-7.6,'bush_b')): put(k if k in COL else 'bush_b',x,z,1.0)
for x,z,y_ in ((168,12,.4),(205,-18,2.0),(190,70,4.0),(230,20,1.0),(180,190,2.6)): put('boat',x,z,y_,1.3,y=-.2)
# ---------------- npcs ----------------
def off(k,dx,dz): return dx,dz
NPC=dict(captain_ione=(4.6,17.2,yawto(4.6,17.2,0,26)),merchant_pallas=(0,0,0),old_kostas=(-25.8,21.0,yawto(-25.8,21,0,18)),sage_theano=(-5.0,-5.6,yawto(-5,-5.6,0,8)),guard_south=(3.9,83.0,pi-.3),guard_north=(-3.6,-83.0,.3),dj_orpheus=(0,0,0),scout_lykos=(-17.5,-147.5,yawto(-17.5,-147.5,-9,-138)),
 madame_chroma=(-27.4,-1.5,pi/2),chef_thermos=(-22.9,31.2,yawto(-22.9,31.2,-6,18)),intern_mira=(8.9,26.2,yawto(8.9,26.2,0,24)),bounty_board=(8.6,28.6,yawto(9.5,29,0,25)),rival_kassandros=(5.6,-5.4,yawto(5.6,-5.4,0,8)))
e=I['stall_pallas'][0]; NPC['merchant_pallas']=(e[0]+2.6*math.sin(e[3])-3.1*math.cos(e[3])*.0,e[2]+2.6*math.cos(e[3]),e[3])
DECK.append([SX,SZ,4.4,2.9,sy,CY+1.1,CY+1.1]); NPC['dj_orpheus']=(SX-math.sin(sy)*.45,SZ-math.cos(sy)*.45,sy)
DECK+= [[0,-47,10.6,16.75,0,TY+1.35,TY+1.35],[0,-29.4,9.9,1.0,0,TY+1.35,TY],[0,TZ1+8.5,7.5,8.5,0,TY,CY],[TX_+4.5+2.2,TZ_,2.2,6.4,pi/2,CY+.5,CY+.5]]
def dh(x,z):
    y=gh(x,z)
    for cx_,cz_,a,b,yw,y0,y1 in DECK:
        dx,dz=x-cx_,z-cz_; c_,s_=math.cos(yw),math.sin(yw); u=dx*c_-dz*s_; v=dx*s_+dz*c_
        if abs(u)<=a and abs(v)<=b: y=max(y,y0+(y1-y0)*(v+b)/(2*b))
    return y
# ---------------- invisible border walls (2.6 m): coarse cells around the playable mask ----------------
S=4; walls=[]; play=((southreg&(X<coast-2.2))|(DS<7)&(X<coast-2.2)&(Z>106)&~((X>coast-2.2))|(northreg)|((DN<8)&(Z<-104))|((np.abs(X)<9)&(np.abs(Z)>84)&(np.abs(Z)<112))|(r<86.0)); play&=~((X>coast-2.2)&(Z>90))
cell=lambda j,i:bool(play[min(j*S+S//2,NZ-1),min(i*S+S//2,NX-1)]); nj,ni=NZ//S,NX//S; C_=np.array([[cell(j,i) for i in range(ni)] for j in range(nj)])
for j in range(nj):
    for i in range(ni):
        if not C_[j,i]: continue
        for dj,di in ((0,1),(0,-1),(1,0),(-1,0)):
            a,b=j+dj,i+di
            if 0<=a<nj and 0<=b<ni and C_[a,b]: continue
            x,z=X0+i*S+S/2+di*S/2,Z0+j*S+S/2+dj*S/2
            if math.hypot(x,z)<92: continue
            hs_=[gh(x+dj*k,z+di*k) for k in (-2,0,2)]; walls.append([x,round((min(hs_)+max(hs_))/2,2),z,1 if di else 0,round(max(hs_)-min(hs_)+6,2)])
for i in range(72):   # city ring
    a=2*pi*i/72; x,z=math.cos(a)*86.4,math.sin(a)*86.4
    if abs(x)>10 and not (x>0 and abs(z-6)<6.5): walls.append([round(x,2),CY,round(z,2),round(math.atan2(math.cos(a),math.sin(a)),4),6,7.7])
for zz in (6-6.1,6+6.1): walls.append([86.0,CY,zz,1.571+.0,6,5.4])
walls+=BWALL
# old names, new plants
I.pop('snowman',0); I['ice_big']=[e for e in I['ice_big'] if e[4]<2]   # no giant crystals on the summits
def rename(a,f):
    for e in I.pop(a,[]):
        k_,sc=f(e); e[4]=round(e[4]*sc,3); I.setdefault(k_,[]).append(e)
def plane_or(e):
    inn=math.hypot(e[0],e[2])<92; d_=Q.random(); return (('plane_2',.80) if inn else (('maple_0','maple_1','maple_2')[int(d_*1.5*3)],.92) if d_<.6 else (('plane_1',.92) if d_<.8 else ('ash_0',1.1)))
for a in ('sakura_0','sakura_1'): rename(a,plane_or)
rename('sakura_2',lambda e:(('bush_autumn',1.4) if abs(e[0])<30 and e[2]<-60 else ('plane_2',.72)) if math.hypot(e[0],e[2])<92 else (('maple_2',.95) if Q.random()<.6 else ('ash_0',1.0)))
rename('bush_pink',lambda e:('bush_autumn',.95) if e[2]>95 or Q.random()<.4 else ('bush_b',1.0)); rename('lavender',lambda e:(Q.choice(['heather','heather','lavender','wild','fern_1']),1.0) if e[2]>95 else ('lavender',1)); rename('olive_1',lambda e:('ash_0',1.05) if e[2]>95 and Q.random()<.22 else ('olive_1',1))
for i_,e in list(enumerate(I['banner_pole'])):
    if i_%2: I.setdefault('banner_pole2',[]).append(e)
I['banner_pole']=I['banner_pole'][::2]
for k_ in list(I):
    if k_ not in COL: COL[k_]=dict(col=[])
print('border walls',len(walls),'instances',sum(len(v) for v in I.values()),'lights',len(LIGHT))
json.dump(dict(origin=[X0,Z0,NX,NZ],kits=I,colliders={k:v['col'] for k,v in COL.items() if k in I},lights=LIGHT,decks=DECK,walls=walls,creek=[[round(float(a),2),round(float(h)+.42,2),round(float(b),2)] for (a,b),h in list(zip(creek.xz,creek.h))[::6] if a<at(coast,a,b)-.5],frozen=[[round(float(a),2),round(float(h)+.35,2),round(float(b),2)] for (a,b),h in list(zip(frozen.xz,frozen.h))[::6]],
 roads=dict(south=[[round(float(v),1) for v in p] for p in south.xz[::8]],north=[[round(float(v),1) for v in p] for p in north.xz[::8]],**{k:[[round(float(v),1) for v in p] for p in ro.xz[::8]] for k,ro in dict(city,westpath=westpath,eastpath=eastpath,covepath=covepath).items()})),open(ROOT+'/assets/models/world/layout.json','w'),separators=(',',':'))
# ---------------- scene file ----------------
def tf(x,y,z,yaw): c_,s_=math.cos(yaw),math.sin(yaw); return f'Transform3D({c_:.5f}, 0, {s_:.5f}, 0, 1, 0, {-s_:.5f}, 0, {c_:.5f}, {x:.3f}, {y:.3f}, {z:.3f})'
L=['[gd_scene load_steps=2 format=3]\n','[ext_resource type="Script" path="res://scripts/world/world.gd" id="1"]\n','[node name="World" type="Node3D"]\nscript = ExtResource("1")\n','[node name="Markers" type="Node3D" parent="."]\n']
def mark(n,g,x,z,yaw,meta): L.append(f'[node name="{n}" type="Marker3D" parent="Markers" groups=["{g}"]]\ntransform = {tf(x,dh(x,z)+.02,z,yaw)}\n'+''.join(f'metadata/{k} = {json.dumps(v)}\n' for k,v in meta.items()))
x,z,y=FX['player_spawn']; mark('PlayerSpawn','player_spawn',x,z,y,{})
for k,(x,z,y) in NPC.items(): mark('Npc_'+k,'npc_spawn',x,z,y,dict(npc_id=k))
for i,(k,x,z,q,c_,lv) in enumerate(SP): mark(f'Spawn_{i:02d}_{k}','monster_spawn',x,z,yawto(x,z,0,0),dict(monster_id=k,count=c_,radius=float(q),level=lv))
for k,(x,z,y) in AET.items(): mark('Stone_'+k,'aetherstone',x,z,y,dict(stone_id=k))
def snap(x,z,q=.7):   # nearest free spot
    for r_ in np.arange(0,14,.5):
        for a in np.arange(0,2*pi,.5):
            u,v=x+math.cos(a)*r_,z+math.sin(a)*r_
            if free((u,v,q,q,0),.25) and sl(u,v)<26: return u,v
    raise SystemExit(f'no room at {x},{z}')
def extra(n,g,x,z,yaw,meta,find=True,q=.7):
    if find: x,z=snap(x,z,q)
    mark(n,g,x,z,yaw,meta)
extra('Portal_skylands','portal',0,-52,0,dict(to_map='skylands',to_marker='arrival'),False)
for k,(x,z,y) in dict(temple=(0,-27.5,0),city=(0,27,pi),south=(0,104,0),lighthouse=(108.5,6,pi/2)).items(): extra('Entry_'+k,'map_entry',x,z,y,dict(entry_id=k),False)
for k,x,z,q in (('temple_top',0,-31,9),('lighthouse',112.5,6,9),('ruin_arch',6,376,9),('sculptor_yard',92,215,9),('great_olive',-14,140,10),('smiling_head',-12,305,11),('frozen_wave',22,-250,11)): extra('Landmark_'+k,'landmark',x,z,0,dict(landmark_id=k,radius=float(q)),False)
SH=[(22,-61),(80,-14),(115,14),(-11,151),(-100,232),(-1,262),(14,384),(30,-250)]; JR=[(-55,340),(20,388),(-12,411),(32,356)]; PO=[(-33,12.5),(31,10.5),(11,57),(-37,-33),(41,-30)]
for i,(x,z) in enumerate(SH): extra(f'Shard_{i}','object_spawn',x,z,i,dict(object_id='star_shard',count=1,radius=0.0),i not in (0,2))
for i,(x,z) in enumerate(JR): extra(f'Jar_{i}','object_spawn',x,z,i,dict(object_id='wine_jar',count=1,radius=0.0))
for i,(x,z) in enumerate(PO): extra(f'Poster_{i}','object_spawn',x,z,yawto(x,z,0,6),dict(object_id='lost_poster',count=1,radius=0.0))
for k,(x,z,q) in HUNT.items(): extra('Hunt_'+k,'hunt_spot',x,z,yawto(x,z,*(south if k=='south' else north).xz[int(np.hypot((south if k=='south' else north).xz[:,0]-x,(south if k=='south' else north).xz[:,1]-z).argmin())]),dict(hunt_id='hunt_'+k,radius=float(q)),False)
def spot(kind,x,z,yaw,y=None,n=[0]):
    n[0]+=1; yy=dh(x,z) if y is None else y; L.append(f'[node name="Social_{n[0]:03d}_{kind}" type="Marker3D" parent="Markers" groups=["social_spot"]]\ntransform = {tf(x,yy+.02,z,yaw)}\nmetadata/kind = "{kind}"\n'+('metadata/seat = 0.46\n' if kind in('bench','campfire') else ''))
# standing about in the city: talking rings, leaning on lamps and piers, watching the stage
for cx_,cz_,n_ in ((-5.5,18.2,4),(8.6,-1.5,3),(-7.6,1.6,4),(-3.2,34.5,3),(17.6,11.8,4)):
    for i in range(n_): a=2*pi*i/n_+.4; x,z=cx_+math.cos(a)*1.0,cz_+math.sin(a)*1.0; soc('circle',x,z,yawto(x,z,cx_,cz_))
for i in range(5): x,z=loc(SX,SZ,sy,-2.6+i*1.3,5.4+(i%2)*1.1); soc('dance',x,z,sy+pi)
for e in I['lamp_post']:
    if math.hypot(e[0],e[2]-6)<27.5: x,z=loc(e[0],e[2],yawto(e[0],e[2],0,6),0,.50); soc('lean',x,z,yawto(e[0],e[2],0,6))
for e in I['banner_pole']:
    if math.hypot(e[0],e[2]-6)<30: x,z=loc(e[0],e[2],yawto(e[0],e[2],0,6),0,1.32); soc('lean',x,z,yawto(e[0],e[2],0,6))
for x,z,tx,tz in ((-2.6,26.0,0,10),(2.4,23.8,0,10),(6.4,14.4,0,10),(-6.0,5.0,0,10),(-23.8,2.2,-34,-1.5),(-24.2,-3.6,-34,-1.5),(7.4,26.6,9.5,29),(84.6,8.8,120,8),(84.6,3.6,120,4),(83.5,14.5,120,16)): soc('stand',x,z,yawto(x,z,tx,tz))
for cx_,cz_,seats in ((27,212,'log_seat'),(-22,-153,'log_seat')):   # the two camps
    for e in I[seats]:
        if math.hypot(e[0]-cx_,e[2]-cz_)<4: [soc('campfire',*loc(e[0],e[2],e[3],u,.02),e[3]) for u in (-.45,.45)]
    for a in (30,): x,z=cx_+5.5,cz_-3.5; [soc('circle',x+math.cos(q_)*.9,z+math.sin(q_)*.9,yawto(x+math.cos(q_)*.9,z+math.sin(q_)*.9,x,z)) for q_ in (0,2.1,4.2)]
def clearspot(k,x,z): return k in('bench','campfire','pier') or free((x,z,.30,.30,0),0)
SOC=[q_ for q_ in SOC if clearspot(q_[0],q_[1],q_[2])]; [spot(*q_[:5]) for q_ in SOC]; from collections import Counter; print('social',Counter(q_[0] for q_ in SOC),'city',sum(math.hypot(q_[1],q_[2])<90 for q_ in SOC),'cove',sum(abs(q_[2]-CVZ)<32 and q_[1]>115 for q_ in SOC))
CH=[('temple',-18.5,-63,0,0,.8),('belvedere',81,26,-pi/2,0,.8),('lighthouse',127,10.5,-2.0,2,.8),('olive',-27,152,.6,0,.8),('head',-29,321,.8,1,.9),('theatre',-84,352,1.2,1,.9),('aqueduct',-136,284,1.0,0,.9),('ruin_temple',-3,418,pi,1,.9),('coast',116,214,-1.2,0,.9),('arena',0,-425,0,2,.9)]
for k,x,z,y,t,q in CH: extra('Chest_'+k,'chest_spawn',x,z,y,dict(chest_id='ak_'+k,tier=t),k not in ('temple','theatre','lighthouse'),q)
open(ROOT+'/scenes/world.tscn','w').write('\n'.join(L))
# ---------------- overview picture ----------------
sh=np.clip(.75+(-gx+gz)*.25,.25,1.25)[...,None]; C1=np.array([170,160,140])*np.ones((NZ,NX,3)); 
for i,cc in enumerate(((225,212,185),(176,140,96),(240,245,252),(150,158,90))): C1=C1*(1-sp[...,i:i+1])+np.array(cc)*sp[...,i:i+1]
C1=np.where((H<0)[...,None],(40,110,130),C1*sh); im=Image.fromarray(np.clip(C1,0,255).astype(np.uint8)).resize((NX*2,NZ*2)); from PIL import ImageDraw; d=ImageDraw.Draw(im)
for w_ in walls: d.point([(2*(w_[0]-X0),2*(w_[2]-Z0))],fill=(255,0,255)); d.ellipse([2*(w_[0]-X0)-1,2*(w_[2]-Z0)-1,2*(w_[0]-X0)+1,2*(w_[2]-Z0)+1],fill=(255,0,200))
for o in OB: d.polygon([(2*(a-X0),2*(b-Z0)) for a,b in corners(o)],outline=(60,30,30))
for k,v in I.items():
    if 'cliff' in k: [d.ellipse([2*(e[0]-X0)-4,2*(e[2]-Z0)-4,2*(e[0]-X0)+4,2*(e[2]-Z0)+4],outline=(120,60,0)) for e in v]
for s in SP: d.ellipse([2*(s[1]-s[3]-X0),2*(s[2]-s[3]-Z0),2*(s[1]+s[3]-X0),2*(s[2]+s[3]-Z0)],outline=(255,0,0),width=2)
for k,(x,z,y) in NPC.items(): d.ellipse([2*(x-X0)-3,2*(z-Z0)-3,2*(x-X0)+3,2*(z-Z0)+3],fill=(0,0,255))
im.save('/tmp/map.png'); im.crop((224,730,672,1190)).resize((1000,1027)).save('/tmp/city.png')
