"""Props, statues, ruins, camps, waystone, arena. blender -b --python kit_props.py -- [names]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit_lib import *
from kit_arch import column,tiles,brazier,awning,flowers,barrel,grad,ashlar,baluster_prof,balustrade,ramp,KITS as _K
_K.clear(); pi=math.pi
def sculpt(build,vox=.035,dec=1.0,rough=.0,seed=0,smooth=2):
    """fuse overlapping parts into one carved surface. returns bmesh"""
    t=B(); build(t); V=np.concatenate(t.V).tolist(); me=bpy.data.meshes.new('s'); me.from_pydata(V,[],t.F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox
    s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
    if dec<1: d=o.modifiers.new('d','DECIMATE'); d.ratio=dec
    dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); bm.from_object(o,dg); bpy.data.objects.remove(o)
    if rough:
        for v in bm.verts: v.co+=v.normal*rough*mnoise.noise(v.co*2.2+Vector((seed,0,0)))
    return bm
def robe(t,h,w=.30,folds=9,lean=0.0,z0=0):
    pr=[(w*1.25,0),(w*1.12,h*.12),(w*.95,h*.30),(w*.80,h*.45),(w*.72,h*.55),(w*.86,h*.70),(w*.80,h*.80),(w*.34,h*.86)]
    t.lathe([(0,0)]+pr+[(0,h*.87)],48,c=(0,0,z0),fn=lambda a,i:(1+.10*math.sin(folds*a+i*.5)*max(0,1-i/7))*(1-.28*abs(math.sin(a))**2))
def head(t,c,r=.13,beard=True,hair=True):
    x,y,z=c; t.lathe([(0,-r*1.15),(r*.55,-r*.95),(r*.86,-r*.2),(r*.95,r*.35),(r*.7,r*.95),(0,r*1.18)],16,c=c,fn=lambda a,i:1); t.tube([(x,y,z-r*2.0),(x,y,z-r*.6)],r*.52,10)
    t.box((x,y-r*.98,z-r*.05),(r*.26,r*.35,r*.55),ch=.01); t.box((x,y-r*.86,z+r*.28),(r*1.3,r*.25,r*.16),ch=.01)
    if beard: t.lathe([(0,-r*1.0),(r*.45,-r*.6),(r*.62,0),(0,r*.2)],10,c=(x,y-r*.55,z-r*.75))
    if hair:
        for k in range(14): a=2*pi*k/14; t.lathe([(0,-r*.25),(r*.27,0),(0,r*.25)],7,c=(x+math.cos(a)*r*.82,y+math.sin(a)*r*.82+r*.08,z+r*.55))
        t.lathe([(0,0),(r*.9,0),(r*.6,r*.5),(0,r*.62)],12,c=(x,y,z+r*.75))
def arm(t,s,pts,r=.075): t.tube([(s*x,y,z) for x,y,z in pts],[r*1.15,r,r*.85,r*.7][:len(pts)],9)
def pedestal(b,w,h,txt=None,sz=.12):
    b.box((0,0,.12),(w*1.25,w*1.25,.24),P['marble3'],ch=.04); b.box((0,0,h/2+.1),(w,w,h-.2),P['marble2'],ch=.03); b.box((0,0,h-.02),(w*1.18,w*1.18,.16),P['marble'],ch=.04); b.box((0,0,.32),(w*1.1,w*1.1,.16),P['marble'],ch=.04)
    if txt: b.box((0,-w/2-.015,h*.55),(w*.88,.04,h*.5),P['bronze2'],METAL,.015); b.text(txt,sz,T(0,-w/2-.045,h*.55),P['gold'],METAL,.006)
def statue(txt,pose,h=1.5,sz=.115,seed=0):
    b=B(seed+50); pedestal(b,1.25,h,txt,sz); bm=sculpt(pose,.034,.55); b.push(T(0,0,h+.05)@Matrix.Scale(1.25,4)); b.bm(bm,P['white'],MARBLE,60); b.pop(); b.cbox((0,0,h),(1.4,1.4,h*2+2)); return b
@kit
def statue_shrug():
    def f(t):
        t.lathe([(0,0),(.42,0),(.42,.08),(0,.08)],16); robe(t,1.75); head(t,(0,-.03,1.72))
        for s in (-1,1): arm(t,s,[(.20,0,1.42),(.40,.02,1.12),(.62,-.22,1.28),(.72,-.3,1.36)]); t.box((s*.76,-.34,1.40),(.13,.18,.05),ch=.02,r=rot(0,s*.3,0))
        t.tube([(.24,-.12,1.4),(.0,-.24,1.0),(-.26,-.12,.75)],[.05,.07,.05],8)
    return statue('EPHEMEROS\nTHE UNCERTAIN\n"IT DEPENDS"',f)
@kit
def statue_point():
    def f(t):
        t.lathe([(0,0),(.42,0),(.42,.08),(0,.08)],16); robe(t,1.75,.31,11); head(t,(.02,-.03,1.73),beard=False)
        for s in (-1,1): arm(t,s,[(.20,0,1.42),(.34,-.12,1.10),(.30,-.48,1.18),(.28,-.58,1.20)]); t.box((s*.28,-.66,1.20),(.09,.16,.09),ch=.02); t.tube([(s*.28,-.70,1.21),(s*.28,-.92,1.22)],.026,7); t.tube([(s*.28,-.66,1.22),(s*.28,-.67,1.37)],.024,7)
    return statue('ALKANDROS\nHERO OF THE REPUBLIC\n"THIS GUY"',f,seed=1)
@kit
def statue_headless():
    def f(t):
        t.lathe([(0,0),(.42,0),(.42,.08),(0,.08)],16); robe(t,1.75,.31,8); t.tube([(0,-.0,1.42),(0,0,1.56)],.075,10); head(t,(.42,-.26,1.12)); 
        arm(t,1,[(.22,0,1.42),(.46,.05,1.12),(.44,-.24,.96),(.40,-.30,.95)]); arm(t,-1,[(.22,0,1.42),(.36,.03,1.1),(.40,-.08,.82),(.40,-.10,.72)])
    return statue('RESTORED 3 TIMES\nPLEASE STOP\nTOUCHING IT',f,seed=2)
@kit
def statue_feet():
    b=B(54); pedestal(b,1.4,1.5,'ZENOBIOS THE GREAT\nPHASE ONE\nOF FUNDING',.115)
    def f(t):
        for s in (-1,1): t.box((s*.2,-.10,.09),(.21,.52,.18),ch=.05,taper=.8); t.tube([(s*.2,.06,.1),(s*.2,.08,.42),(s*.2,.06,.62)],[.11,.10,.13],12); [t.lathe([(0,0),(.035,.02),(.03,.06),(0,.07)],7,c=(s*.2-.075+k*.04,-.37,.02)) for k in range(5)]
    b.push(T(0,0,1.56)@Matrix.Scale(1.35,4)); b.bm(sculpt(f,.02,.5),P['white'],MARBLE,60); b.pop(); b.cbox((0,0,1.2),(1.5,1.5,2.4)); return b
@kit
def fountain():
    b=B(60); n=8
    b.lathe([(5.6,-.3),(5.6,.18),(5.45,.22),(4.9,.22),(4.9,.36),(4.75,.40),(4.45,.40)],48,P['marble'])
    b.lathe([(4.45,.2),(4.45,.95),(4.55,1.0),(4.55,1.16),(3.85,1.16),(3.85,1.02),(3.95,.98),(3.95,.35),(0,.35)],48,P['marble'],ang=30)
    b.lathe([(4.47,.52),(4.5,.52),(4.5,.80),(4.47,.80)],48,P['teal'],PLASTER)
    for k in range(24): a=2*pi*k/24; b.lathe([(.12,0),(.09,.05),(0,.07)],8,P['gold'],METAL,c=(math.cos(a)*4.5,math.sin(a)*4.5,.66),r=RZ(a)@rot(0,pi/2,0))
    b.lathe([(3.94,.80),(0,.80)],48,P['water'],PLAIN,slot='Water')
    b.lathe([(.95,.3),(.95,.9),(.7,1.05),(.42,1.35),(.36,1.9),(.55,2.2),(.5,2.3)],24,P['marble']); 
    b.lathe([(.4,2.25),(1.1,2.45),(1.9,2.75),(2.05,2.95),(1.95,3.0),(1.7,2.86),(0,2.80)],40,P['marble'],fn=lambda a,i:1+(.035*math.cos(16*a) if 0<i<5 else 0)); b.lathe([(1.88,2.93),(0,2.93)],40,P['water'],PLAIN,slot='Water')
    b.lathe([(.5,2.7),(.32,3.0),(.22,3.5),(.36,3.7)],20,P['marble']); b.lathe([(.25,3.65),(.7,3.8),(1.0,4.0),(1.05,4.12),(.95,4.12),(0,4.02)],32,P['marble'],fn=lambda a,i:1+(.04*math.cos(12*a) if 0<i<4 else 0)); b.lathe([(.96,4.09),(0,4.09)],32,P['water'],PLAIN,slot='Water')
    # four bronze fish, one facing the wrong way
    for k in range(4):
        a=pi/4+k*pi/2; b.push(RZ(a)@T(2.55,0,.85)@(RZ(pi) if k==2 else Matrix())); b.tube([(-.5,0,.0),(-.25,0,.12),(.1,0,.42),(.35,0,.78),(.42,0,.98)],[.10,.22,.25,.17,.10],10,P['bronze'],METAL); b.add([(-.45,-.03,.05),(-.95,-.34,.45),(-.75,0,.2),(-.95,.34,.45),(-.45,.03,.05)],[(0,1,2),(2,3,4),(2,1,0),(4,3,2)],P['bronze2'],METAL); b.add([(-.1,0,.40),(-.25,0,.75),(.2,0,.80),(.25,.0,.62)],[(0,1,2,3),(3,2,1,0)],P['bronze2'],METAL)
        for s in (-1,1): b.lathe([(0,-.03),(.045,0),(0,.03)],8,P['gold'],METAL,c=(.33,s*.14,.86))
        b.pop()
    # finial: ring
    b.lathe([(.12,4.0),(.12,4.35),(.2,4.45),(.0,4.6)],12,P['gold'],METAL); b.tube([(math.cos(2*pi*i/24)*.48,0,5.05+math.sin(2*pi*i/24)*.48) for i in range(25)],.06,8,P['gold'],METAL,caps=False)
    # falling sheets of water
    for R,z0,z1,m in ((1.95,2.95,.82,1.25),(1.02,4.08,2.95,1.35)):
        b.sheet(lambda u,v:(math.cos(u*2*pi)*R*(1+(m-1)*math.sqrt(v)),math.sin(u*2*pi)*R*(1+(m-1)*math.sqrt(v)),z0+(z1-z0)*v*v),48,8,P['water'],PLAIN,slot='Fall')
        # uv: u around, v down
        n0=49*9; k=len(b.U)-1; b.U[k]=np.stack([np.arctan2(b.V[k][:,1],b.V[k][:,0])/(2*pi)*R*2,(z0-b.V[k][:,2])],1)
    b.ccyl((0,0,.6),4.6,1.2); b.ccyl((0,0,2.5),1.6,5); return b
def amphora(b,c,h=.9,col=None,band=None,r=None,seg=16):
    col=col or P['terra']; band=band or P['dark']; pr=[(.10,0),(.13,.03),(.08,.07),(.17,.18),(.30,.42),(.33,.60),(.27,.76),(.13,.86),(.11,.98),(.17,1.03),(.15,1.05),(.09,1.0),(0,.95)]
    b.push(T(*c)@(r or Matrix())@Matrix.Scale(h,4)); b.lathe(pr,seg,col,TERRA,cols=[band if i in (0,1,2,9,10) else col for i in range(13)])
    for z,q in ((.50,.325),(.66,.327)): b.lathe([(q-.01,z-.018),(q+.006,z-.018),(q+.006,z+.018),(q-.01,z+.018)],seg,band,TERRA)
    for k in range(9): a=2*pi*k/9; b.box((math.cos(a)*.335,math.sin(a)*.335,.58),(.02,.07,.07),band,TERRA,.005,r=RZ(a)@rot(.785,0,0))
    for s in (-1,1): b.tube([(s*.11,0,.94),(s*.26,0,.95),(s*.32,0,.86),(s*.25,0,.74)],.026,6,band,TERRA)
    b.pop()
@kit
def amphora_a(): b=B(); amphora(b,(0,0,0),1.0); b.ccyl((0,0,.5),.34,1.0); return b
@kit
def amphora_b(): b=B(); amphora(b,(0,0,0),1.35,P['ochre'],P['teal']); b.ccyl((0,0,.65),.45,1.3); return b
@kit
def amphora_group():
    b=B(61); amphora(b,(-.5,0,0),1.25); amphora(b,(.35,.1,0),1.0,P['ochre'],P['oxblood']); amphora(b,(.1,-.6,0),.7,P['terra2'],P['linen']); amphora(b,(-.75,-.75,.24),.8,P['terra3'],P['teal'],r=rot(pi/2*.96,0,.7)); b.cbox((-.05,-.1,.6),(1.5,1.2,1.2)); return b
@kit
def amphora_grand():
    b=B(62); pedestal(b,1.0,1.1,'NOT A\nLATRINE',.17); amphora(b,(0,0,1.12),1.5,P['terra'],P['dark'],seg=24); b.cbox((0,0,1.2),(1.1,1.1,2.6)); return b
def crate(b,c,s=.7,yaw=0,lid=True,fill=None):
    b.push(T(*c)@RZ(yaw)); h=s*.8
    for k in range(4):
        b.push(RZ(k*pi/2)); 
        for i in range(3): b.box((0,-s/2+.02,h*(i+.5)/3),(s-.05,.035,h/3-.025),J(P['wood3'],b.r,.12),WOODH,.008)
        b.box((s/2-.04,-s/2+.02,h/2),(.09,.09,h),P['wood'],WOOD,.01); b.pop()
    if lid and not fill:
        for i in range(4): b.box((-s/2+s*(i+.5)/4,0,h),(s/4-.015,s,.035),J(P['wood3'],b.r,.12),WOOD,.008)
    if fill:
        b.box((0,0,h*.7),(s*.9,s*.9,.05),grad(fill,.4),PLAIN,.01)
        for i in range(26): q=s*.085; b.lathe([(0,-q),(q*.8,-q*.5),(q,0),(q*.75,q*.6),(0,q*.85)],7,J(fill,b.r,.15),PLAIN,c=(b.r.uniform(-.36,.36)*s,b.r.uniform(-.36,.36)*s,h*.74+b.r.uniform(0,.12)*s))
    b.pop()
def sack(b,c,s=.5,col=None): b.lathe([(0,0),(s*.5,0),(s*.62,s*.3),(s*.55,s*.8),(s*.2,s*1.05),(s*.28,s*1.25),(0,s*1.2)],12,col or P['linen'],CLOTH,c=c,fn=lambda a,i:1+.06*math.sin(3*a+i)+.03*math.sin(7*a))
@kit
def crates_a():
    b=B(63); crate(b,(0,0,0),.95,.1); crate(b,(.95,-.15,0),.75,-.25,fill=P['saffron']); crate(b,(.08,.05,.77),.65,.5); sack(b,(-.8,-.2,0),.6); sack(b,(-.75,.4,0),.5,P['rope']); b.cbox((.25,0,.55),(1.9,1.0,1.1),.0); b.cbox((-.8,.1,.35),(.6,1.0,.7)); return b
@kit
def crates_b():
    b=B(64); barrel(b,0,0,0,1.2); barrel(b,.95,.1,0,1.2); barrel(b,.45,-.05,.96,1.1); crate(b,(-.9,0,0),.8,.3,fill=P['olive']); b.cbox((.1,0,.7),(2.4,.9,1.4)); return b
def stallbase(b,w,d,c1,c2):
    for sx in (-1,1):
        for sy in (-1,1): b.box((sx*w/2,sy*d/2,1.35 if sy<0 else 1.6),(.11,.11,2.7 if sy<0 else 3.2),P['wood'],WOOD,.015)
    b.box((0,-d/2,.95),(w+.3,.75,.08),P['wood3'],WOODH,.02); 
    for i in range(int(w/.25)): b.box((-w/2+.13+i*.25,-d/2-.25,.47),(.23,.04,.9),J(P['wood'],b.r,.1),WOOD,.01)
    b.box((0,-d/2-.30,.78),(w,.03,.24),c1,CLOTH,.01); n=int(w/.45)
    def f(u,v): 
        y=d/2+.25-(d+1.1)*min(v/.88,1); z=3.25-.62*min(v/.88,1)+.10*math.sin(min(v/.88,1)*pi); 
        if v>.88: z-=.26*(1 if int(u*n*2+.01)%2 else .5); y-=.02
        return ((u-.5)*(w+.7),y,z-.08*math.sin(u*pi))
    b.sheet(f,n*2,8,c1,cols=lambda u,v:c1 if int(min(u,.999)*n)%2 else c2,sway=lambda u,v:v*.35); b.cbox((0,-d/2,.75),(w+.2,.8,1.5))
@kit
def stall_fruit():
    b=B(65); w=3.4; stallbase(b,w,2.0,P['red'],P['linen'])
    for i,c in enumerate((P['saffron'],P['red'],P['olive'],P['violet'])): crate(b,(-1.27+i*.85,-1.05,.99),.72,b.r.uniform(-.08,.08),fill=c)
    crate(b,(-1.2,-1.95,0),.75,.2,fill=P['saffron']); amphora(b,(1.4,-1.8,0),.8); 
    for k in range(7): b.tube([(-1.5+k*.5,-1.0,2.35),(-1.5+k*.5,-1.02,2.1-.05*(k%3))],[.02,.07],6,P['linen'] if k%2 else P['terra3'],PLAIN)
    b.cbox((.1,-1.9,.4),(3.6,.7,.8)); return b
@kit
def stall_pallas():
    b=B(66); w=4.2; stallbase(b,w,2.4,P['teal'],P['saffron']); b.push(T(0,-1.75,2.95)); b.box((0,0,0),(3.7,.10,.62),P['wood2'],WOODH,.03); b.text("PALLAS' FINE GOODS",.27,T(0,-.06,.09),P['gold'],METAL,.01); b.text("(MOSTLY MINE)",.15,T(0,-.06,-.18),P['linen'],PLAIN,.01); b.pop()
    # shields, spears, pots, scroll rack
    for i,x in enumerate((-1.3,0,1.3)): b.lathe([(.46,0),(.42,.08),(.1,.16),(0,.18)],20,(P['bronze'],P['oxblood'],P['blue'])[i],METAL,c=(x,1.12,1.95),r=rot(pi/2)); b.lathe([(.46,.0),(.50,.0),(.50,.05),(.46,.06)],20,P['gold'],METAL,c=(x,1.12,1.95),r=rot(pi/2)); b.lathe([(.12,.14),(0,.24)],8,P['gold'],METAL,c=(x,1.12,1.95),r=rot(pi/2))
    b.box((0,1.2,1.3),(w,.06,2.4),P['wood2'],WOOD,.02); b.box((0,.95,1.05),(w-.2,.45,.05),P['wood3'],WOODH,.01)
    for i in range(6): amphora(b,(-1.7+i*.66,.95,1.08),.36,b.r.choice([P['terra'],P['ochre'],P['teal']]))
    for i in range(3): b.box((-1.4+i*.5,-1.2,1.05),(.36,.26,.12),(P['violet'],P['oxblood'],P['olive'])[i],CLOTH,.03); b.box((-1.4+i*.5,-1.2,1.16),(.33,.25,.10),(P['saffron'],P['teal'],P['linen'])[i],CLOTH,.03)
    b.lathe([(.18,0),(.2,.05),(.03,.08),(.03,.3)],10,P['gold'],METAL,c=(.45,-1.2,.99)); b.box((.45,-1.2,1.31),(.6,.03,.03),P['gold'],METAL,.005)
    for s in (-1,1): b.lathe([(0,0),(.13,.03),(.15,.07)],10,P['gold'],METAL,c=(.45+s*.28,-1.2,1.08+.03*s))
    amphora(b,(1.2,-1.2,.99),.6,P['ochre'],P['violet']); amphora(b,(1.7,-1.2,.99),.45); crate(b,(2.6,-.6,0),.8,.2); crate(b,(2.6,-.55,.65),.6,-.2,fill=P['linen']); b.cbox((2.6,-.6,.6),(.9,.9,1.2)); b.cbox((0,1.2,1.3),(w,.2,2.6)); return b
@kit
def stall_cloth():
    b=B(67); w=3.4; stallbase(b,w,2.0,P['violet'],P['linen'])
    for i in range(11): b.tube([(-1.5+i*.30,-1.35,1.05),(-1.5+i*.30,-.68,1.05)],.10,9,(P['saffron'],P['teal'],P['red'],P['linen'],P['blue'],P['olive'])[i%6],CLOTH); 
    for i in range(5): b.sheet(lambda u,v,i=i:(-1.4+i*.68+(u-.5)*.56,.98+.05*math.sin(v*4+i),2.9-1.7*v),3,7,(P['teal'],P['red'],P['saffron'],P['blue'],P['oxblood'])[i],sway=lambda u,v:v*.5)
    b.box((1.2,-1.45,1.35),(.75,.04,.5),P['wood2'],WOODH,.02,r=rot(-.2)); b.text('SALE!\nWAS 12\nNOW 14',.13,T(1.2,-1.49,1.35)@rot(-.2),P['linen'],PLAIN,.004); return b
@kit
def stage():
    b=B(68); W,D,H=9.0,6.0,1.0; b.box((0,0,H/2-.1),(W,D,H-.2+.2),P['marble2'],ch=.06); b.box((0,0,H-.02),(W+.3,D+.3,.16),P['marble'],ch=.05)
    for i in range(int(W/.3)): b.box((-W/2+.15+i*.3,0,H+.08),(.285,D,.05),J(P['wood3'],b.r,.10),WOOD,.01)
    for i in range(14): x=-W/2+.35+i*(W-.7)/13; b.lathe([(.16,0),(.12,.06),(0,.09)],10,P['gold'],METAL,c=(x,-D/2-.0,H*.5),r=rot(pi/2))
    for s in (-1,1): column(b,s*(W/2-.5),D/2-.6,5.0+H,.3,12); column(b,s*(W/2-.5),-D/2+.6,5.0+H,.3,12); b.ccyl((s*(W/2-.5),D/2-.6,3),.36,6); b.ccyl((s*(W/2-.5),-D/2+.6,3),.36,6)
    # striped canopy shell
    b.sheet(lambda u,v:((u-.5)*(W+1.0),(v-.5)*(D+1.0),6.0+1.35*math.sin(u*pi)-.35*math.sin(v*pi)+.0),18,8,P['violet'],cols=lambda u,v:P['violet'] if int(min(u,.999)*9)%2 else P['saffron'],sway=lambda u,v:.15)
    for y in (-D/2+.1,D/2-.1): b.box((0,y,6.0),(W+.4,.22,.3),P['marble'],ch=.05)
    b.box((0,-D/2-.05,6.55),(4.6,.16,1.0),P['wood2'],WOODH,.06); b.box((0,-D/2-.10,6.55),(4.3,.14,.75),P['oxblood'],WOODH,.04); b.text('LIVE: DJ ORPHEUS',.36,T(0,-D/2-.18,6.62),P['gold'],METAL,.02); b.text("DON'T LOOK BACK (AT THE DOOR FEE)",.14,T(0,-D/2-.18,6.31),P['linen'],PLAIN,.01)
    # amphora speakers: horns on their sides, stacked
    for s in (-1,1):
        for i in range(2):
            z=H+.12+i*1.05; b.push(T(s*(W/2-1.75),-D/2+1.35,z)); b.box((0,0,.5),(1.15,1.0,1.0),P['wood2'],WOOD,.05); b.box((0,-.51,.5),(1.02,.05,.88),P['bronze2'],METAL,.03)
            b.lathe([(.36,.10),(.38,.06),(.30,0),(.13,-.10),(0,-.08)],18,P['terra'],TERRA,c=(0,-.55,.5),r=rot(pi/2)); b.lathe([(.10,.05),(0,.10)],10,P['gold'],METAL,c=(0,-.50,.5),r=rot(pi/2)); b.pop()
        b.cbox((s*(W/2-1.75),-D/2+1.35,2.2),(1.2,1.1,2.4))
    # deck: altar with two bronze discs, and a lyre with too many cables
    b.push(T(0,-.6,H+.1)); b.box((0,0,.5),(2.4,.9,1.0),P['marble'],ch=.05); b.box((0,-.46,.5),(2.0,.04,.6),P['teal'],PLASTER,.02); b.box((0,0,1.03),(2.6,1.05,.12),P['bronze'],METAL,.03)
    for s in (-1,1): b.lathe([(.36,0),(.36,.04),(.12,.05),(.05,.08),(0,.08)],24,P['dark'],PLAIN,c=(s*.7,0,1.10)); b.lathe([(.14,.05),(.13,.065),(0,.065)],16,P['gold'],METAL,c=(s*.7,0,1.10))
    for k in range(5): b.box((-.2+k*.1,-.1,1.12),(.03,.22+.05*(k%2),.05),P['gold'],METAL,.005)
    b.tube([(-.45,.42,1.1),(-.62,.45,1.5),(-.42,.45,1.95),(-.55,.45,2.15)],[.05,.05,.04,.02],7,P['gold'],METAL); b.tube([(.45,.42,1.1),(.62,.45,1.5),(.42,.45,1.95),(.55,.45,2.15)],[.05,.05,.04,.02],7,P['gold'],METAL); b.box((0,.45,1.9),(1.0,.06,.07),P['gold'],METAL,.02)
    for k in range(6): b.tube([(-.25+k*.1,.45,1.1),(-.25+k*.1,.45,1.9)],.006,4,P['linen'],METAL)
    b.pop(); b.cbox((0,-.6,1.7),(2.5,1.1,1.2)); 
    for i in range(3): b.box((W/2+.25+i*.32,1.0,(H-.1)*(3-i)/4/2+.0),(.34,1.8,(H-.1)*(3-i)/4),P['marble2'],ch=.03)
    b.cbox((0,0,H/2+.04),(W+.1,D+.1,H+.1)); b.push(RZ(pi/2)); ramp(b,1.0,-W/2+.06,1.8,1.75,H+.10); b.pop(); return b
@kit
def lamp_post():
    b=B(70); b.box((0,0,.15),(.6,.6,.3),P['marble2'],ch=.05); b.lathe([(.2,.3),(.16,.45),(.07,.6),(.055,2.6),(.09,2.7),(.05,2.8),(.05,3.1)],10,P['bronze2'],METAL); b.lathe([(.1,1.4),(.13,1.47),(.1,1.54)],10,P['gold'],METAL)
    for s in (-1,1):
        b.tube([(0,0,3.0),(s*.25,0,3.25),(s*.55,0,3.2),(s*.62,0,2.98)],[.04,.035,.03,.02],7,P['bronze2'],METAL); b.lathe([(.05,-.42),(.13,-.36),(.16,-.12),(.05,-.02)],8,P['glow'],PLAIN,c=(s*.62,0,3.0),slot='Glow',par=2.2); b.lathe([(.20,-.12),(.17,-.08),(.03,.03)],8,P['bronze'],METAL,c=(s*.62,0,3.0)); b.lathe([(0,-.5),(.06,-.44),(.09,-.38)],8,P['bronze'],METAL,c=(s*.62,0,3.0))
        for k in range(4): a=k*pi/2+.4; b.tube([(s*.62+math.cos(a)*.13,math.sin(a)*.13,2.62),(s*.62+math.cos(a)*.17,math.sin(a)*.17,2.88)],.010,4,P['bronze'],METAL)
    b.lathe([(.05,3.1),(.12,3.2),(0,3.42)],8,P['gold'],METAL); b.ccyl((0,0,1.5),.22,3); return b
@kit
def banner_pole():
    b=B(71); b.lathe([(.35,0),(.35,.25),(.2,.35),(.07,.4),(.05,6.4),(.12,6.5),(0,6.8)],10,P['bronze2'],METAL); b.tube([(-.1,0,6.1),(1.3,0,6.1)],.035,6,P['bronze'],METAL)
    b.sheet(lambda u,v:(.10+u*1.1,.06*math.sin(v*5+u*2),6.05-3.6*v+(.35*(abs(u-.5)*2) if v>.99 else 0)),10,20,P['teal'],sway=lambda u,v:.2+v*.8,cols=lambda u,v:P['gold'] if (u<.1 or u>.9 or .05<v<.09 or .7<v<.74) else (P['linen'] if .22<math.hypot(u-.5,(v-.4)*3.3)<.36 else P['teal'])); b.ccyl((0,0,2),.25,4); return b
def tray(b,x,y,L): pass
@kit
def bench(): 
    b=B(72); b.box((0,0,.44),(2.0,.52,.12),P['marble'],ch=.04)
    for s in (-1,1): b.box((s*.7,0,.19),(.24,.42,.4),P['marble2'],ch=.04,taper=.85)
    b.cbox((0,0,.25),(2,.5,.5)); return b
@kit
def planter():
    b=B(73); b.lathe([(.4,0),(.62,.1),(.70,.5),(.78,.58),(.78,.68),(.62,.68),(.55,.58),(0,.58)],18,P['terra'],TERRA); b.lathe([(.69,.25),(.72,.25),(.735,.38),(.71,.38)],18,P['terra2'],TERRA); flowers(b,(0,0,.55),1.0,1.0,12,1.5); b.ccyl((0,0,.4),.75,.8); return b
@kit
def pot_tree():
    b=B(74); b.box((0,0,.4),(1.1,1.1,.8),P['marble2'],ch=.06); b.box((0,0,.78),(1.25,1.25,.14),P['marble'],ch=.04); b.tube([(0,0,.7),(.05,.02,1.3),(-.03,0,1.9),(0,0,2.4)],[.10,.08,.07,.05],8,P['wood2'],WOOD)
    leafball(b,(0,0,2.75),.85,34,'Leaf_broad',.42); 
    for i in range(12): v=Vector((b.r.gauss(0,1),b.r.gauss(0,1),b.r.gauss(0,.8))).normalized()*.86; b.lathe([(0,-.09),(.08,-.03),(.08,.03),(0,.09)],8,P['saffron'],PLAIN,c=(v.x,v.y,2.75+v.z))
    b.cbox((0,0,.5),(1.2,1.2,1.0)); return b
def leafball(b,c,R,n,slot,s,flat=1.0,col=(1,1,1),up=.35):
    c=Vector(c)
    for i in range(n):
        z=1-2*(i+.5)/n; a=i*2.39996+b.r.uniform(-.3,.3); q=math.sqrt(1-z*z); d=Vector((q*math.cos(a),q*math.sin(a),z*flat)); p=c+d*R*b.r.uniform(.72,1.0); n1=(d+Vector((b.r.uniform(-.6,.6),b.r.uniform(-.6,.6),b.r.uniform(-.2,.7)))).normalized()
        t=n1.orthogonal().normalized(); t.rotate(__import__('mathutils').Quaternion(n1,b.r.uniform(0,6.28))); u=n1.cross(t); k=s*b.r.uniform(.8,1.2); sh=.72+.28*(d.z*.5+.5); b.card(p,t*k,u*k,slot=slot,col=tuple(x*sh*b.r.uniform(.9,1.08) for x in col),nrm=lambda v,c=c:((v-c).normalized()+Vector((0,0,up))))
@kit
def signpost():
    b=B(75); b.box((0,0,.12),(.7,.7,.24),P['marble3'],ROCK,.05); b.tube([(0,0,.1),(.02,0,1.8),(0,.02,3.5)],[.10,.085,.075],8,P['wood2'],WOOD); b.lathe([(.12,3.45),(.1,3.55),(0,3.7)],8,P['gold'],METAL)
    # +y in blender = north (-Z in Godot)
    def plank(z,yaw,t,c,L=2.1): b.push(T(0,0,z)@RZ(yaw)); b.prism([(0,-.19),(L-.25,-.19),(L,0),(L-.25,.19),(0,.19)],.07,c,WOODH,.015,M=T(.05,-.12,0)); b.text(t,.19,T(L/2-.02,-.17,0),P['linen'],PLAIN,.006); b.text(t,.19,T(L/2-.02,-.07,0)@RZ(pi),P['linen'],PLAIN,.006); b.pop()
    plank(3.15,pi/2,'NORTH: SNOW, REGRET',P['blue'],2.5); plank(2.70,-pi/2,'SOUTH: OLIVES, BOARS',P['olive'],2.5); plank(2.25,pi,'TAVERN: YES',P['oxblood'],1.7); plank(1.80,0,'SEA: DOWN',P['teal'],1.6); b.ccyl((0,0,1.7),.18,3.4); return b
@kit
def laundry():
    b=B(76); L=7.0
    for z,s0 in ((0,1),): 
        b.tube([((i/12-.5)*L,0,-.55*math.sin(pi*i/12)) for i in range(13)],.012,4,P['rope'],CLOTH,caps=False)
        items=[(P['linen'],.9,.8),(P['red'],.6,.7),(P['white'],1.1,1.0),(P['blue'],.5,.6),(P['saffron'],.7,.9),(P['linen'],.5,.55)]; x=-L/2+.6
        for c,w,h in items: b.sheet(lambda u,v,x=x,w=w,h=h:(x+u*w,.03*math.sin(v*4+x),-.55*math.sin(pi*((x+u*w)/L+.5))-h*v),4,5,c,sway=lambda u,v:v*1.2); x+=w+.18
    return ('laundry',b,dict(ground=False)) and b
@kit
def cart():
    b=B(77); b.box((0,0,.75),(2.0,1.1,.10),P['wood3'],WOODH,.02)
    for s in (-1,1):
        b.box((0,s*.55,1.0),(2.0,.06,.42),P['teal'],WOODH,.02); b.lathe([(.52,-.045),(.60,-.045),(.60,.045),(.52,.045),(.52,-.045)],20,P['wood2'],WOOD,c=(.1,s*.72,.6),r=rot(pi/2)); b.lathe([(.12,-.09),(.12,.09),(0,.1)],10,P['bronze'],METAL,c=(.1,s*.72,.6),r=rot(pi/2 if s<0 else -pi/2))
        for k in range(8): a=k*pi/4; b.tube([(.1,s*.72,.6),(.1+math.cos(a)*.54,s*.72,.6+math.sin(a)*.54)],.028,5,P['wood'],WOOD,caps=False)
        b.tube([(-1.0,s*.4,.75),(-1.9,s*.38,.45),(-2.3,s*.36,.12)],.045,6,P['wood'],WOODH)
    for i in range(7): b.lathe([(0,0),(.2,.02),(.26,.16),(.2,.3),(0,.33)],10,J(P['olive'],b.r,.2),PLAIN,c=(-.7+(i%4)*.45,-.25+(i//4)*.45,.80),fn=lambda a,i:1+.05*math.cos(8*a))
    b.cbox((0,0,.6),(2.1,1.5,1.2)); return b
@kit
def well():
    b=B(78); 
    for i in range(3):
        for k in range(12): a=2*pi*(k+.5*(i%2))/12; b.box((math.cos(a)*.95,math.sin(a)*.95,.15+i*.3),(.32,.48,.29),J(P['marble3'],b.r,.1),ROCK,.05,r=RZ(a))
    b.lathe([(1.15,.88),(1.18,.95),(1.15,1.02),(.75,1.02),(.75,.88)],24,P['marble']); b.lathe([(.8,.45),(0,.45)],16,P['water'],PLAIN,slot='Water')
    for s in (-1,1): b.box((s*.95,0,1.7),(.13,.13,1.6),P['wood'],WOOD,.02)
    b.tube([(-1.05,0,2.1),(1.2,0,2.1)],.06,8,P['wood2'],WOODH)
    for s in (0,1): tiles(b,2.6,.95,.55,T(0,0,2.45)@RZ(pi*s)@T(0,-.95,0),.33,.45)
    b.ccyl((0,0,.6),1.15,1.3); return b
@kit
def pergola():
    b=B(79); L=9.0
    for i in range(4):
        for s in (-1,1): column(b,-L/2+.4+i*(L-.8)/3,s*1.7,3.0,.17,10); b.ccyl((-L/2+.4+i*(L-.8)/3,s*1.7,1.5),.24,3)
    for s in (-1,1): b.box((0,s*1.7,3.1),(L+.6,.16,.18),P['wood'],WOODH,.02)
    for i in range(12): b.box((-L/2+.2+i*(L-.4)/11,0,3.24),(.09,4.4,.13),P['wood3'],WOOD,.02)
    for i in range(110):
        x,y=b.r.uniform(-L/2,L/2),b.r.uniform(-2.2,2.2); s=b.r.uniform(.35,.6); a=b.r.uniform(0,6.3); b.card((x,y,3.4+b.r.uniform(-.2,.22)),(math.cos(a)*s,math.sin(a)*s,b.r.uniform(-.15,.15)),(-math.sin(a)*s,math.cos(a)*s,b.r.uniform(-.2,.2)),slot='Leaf_broad',nrm=lambda v:(0,0,1))
    for i in range(16):
        x,y=b.r.uniform(-L/2,L/2),b.r.uniform(-1.6,1.6)
        for k in range(9): b.lathe([(0,-.05),(.045,0),(0,.05)],6,P['violet'],PLAIN,c=(x+b.r.uniform(-.07,.07),y+b.r.uniform(-.07,.07),3.08-k*.045))
    return b
@kit
def wet_marble():
    b=B(80); b.prism([(-.4,0),(.4,0),(.28,.95),(-.28,.95)],.05,P['saffron'],WOOD,.012,M=T(0,-.18,0)@rot(-.18)); b.prism([(-.4,0),(.4,0),(.28,.95),(-.28,.95)],.05,P['saffron'],WOOD,.012,M=T(0,.18,0)@rot(.18)); b.text('CAUTION\nWET\nMARBLE',.15,T(0,-.13,.5)@rot(-.18),P['dark'],PLAIN,.006); return b
@kit
def scaffold_column():
    b=B(81); column(b,0,0,6.5,.55,14)
    for z in (2.2,4.4):
        b.box((0,0,z),(2.6,2.6,.08),P['wood3'],WOODH,.02)
    for sx in (-1,1):
        for sy in (-1,1): b.tube([(sx*1.2,sy*1.2,0),(sx*1.2,sy*1.2,5.4)],.05,6,P['wood'],WOOD)
    for z in (1.1,3.3,5.2):
        for s in (-1,1): b.tube([(-1.3,s*1.2,z),(1.3,s*1.2,z)],.04,6,P['wood'],WOODH); b.tube([(s*1.2,-1.3,z),(s*1.2,1.3,z)],.04,6,P['wood'],WOODH)
    for z in (1.5,3.0,5.0): b.lathe([(.60,z),(.64,z+.06),(.60,z+.12)],16,P['rope'],CLOTH)
    b.box((0,-1.33,1.5),(1.5,.05,.7),P['wood2'],WOODH,.02); b.text('LOAD BEARING.\nPROBABLY.',.2,T(0,-1.37,1.5),P['linen'],PLAIN,.006); b.cbox((0,0,2.5),(2.6,2.6,5)); return b
# ---------- ruins ----------
def chunk(b,c,s,col=None,kind=MARBLE):
    b.box(c,(s*b.r.uniform(.8,1.3),s*b.r.uniform(.7,1.1),s*b.r.uniform(.5,.8)),J(col or P['marble2'],b.r,.1),kind,s*.12,r=rot(b.r.uniform(-.4,.4),b.r.uniform(-.4,.4),b.r.uniform(0,3)))
@kit
def ruin_column_a(): b=B(90); column(b,0,0,9,.75,14,broken=5.6); [chunk(b,(b.r.uniform(-1.6,1.6),b.r.uniform(-1.6,1.6),.1),.4) for _ in range(5)]; b.ccyl((0,0,2.8),.95,5.6); return b
@kit
def ruin_column_b(): b=B(91); column(b,0,0,9,.75,14,broken=2.3); [chunk(b,(b.r.uniform(-1.6,1.6),b.r.uniform(-1.6,1.6),.1),.35) for _ in range(4)]; b.ccyl((0,0,1.2),.95,2.4); return b
@kit
def ruin_column_c(): b=B(92); column(b,0,0,9,.75,14); b.ccyl((0,0,4.5),.95,9); return b
@kit
def ruin_fallen():
    b=B(93); x=-3.6
    for i in range(4):
        l=1.7 if i<3 else 1.0; b.push(T(x,b.r.uniform(-.12,.12)+(.35 if i==3 else 0),.62)@RZ(b.r.uniform(-.06,.06)+(.4 if i==3 else 0))@rot(0,pi/2,0)); b.lathe([(0,0),(.66,0),(.70,.04),(.68,l-.04),(.64,l),(0,l)],42,J(P['marble'],b.r,.05),MARBLE,ang=30,fn=lambda a,i:1 if round(a*21/pi)%3==0 else .92); b.pop(); b.cbox((x+l/2,0,.55),(l,1.2,1.2)); x+=l+.22
    [chunk(b,(b.r.uniform(-4,4),b.r.choice([-1,1])*b.r.uniform(.9,1.5),.08),.35) for _ in range(6)]; return b
@kit
def ruin_wall():
    b=B(94); w=7.0; row=.55
    for i in range(7):
        q=-w/2-(.4 if i%2 else 0); lim=w/2-max(0,(i-2))*1.05-b.r.uniform(0,.5)
        while q<lim:
            l=b.r.uniform(.8,1.4); a,e=max(q,-w/2),min(q+l,lim)
            if e-a>.25: b.box(((a+e)/2,b.r.uniform(-.03,.03),row*(i+.5)-.1),(e-a-.03,.8,row-.03),J(P['marble3'],b.r,.09),MARBLE,.06,r=RZ(b.r.uniform(-.02,.02)))
            q+=l
    for i in range(34): x=b.r.uniform(-w/2,w/2*.3); z=b.r.uniform(.2,3.0); s=b.r.uniform(.25,.42); a=b.r.uniform(-.6,.6); b.card((x,-.46,z),(math.cos(a)*s,-.05,math.sin(a)*s),(-math.sin(a)*s,-.08,math.cos(a)*s),slot='Leaf_broad',nrm=lambda v:(0,-1,.4)) if z<3.4-x*.3-1.2 else None
    [chunk(b,(w/2-b.r.uniform(-.6,1.8),b.r.uniform(-1.3,1.3),.1),.5) for _ in range(6)]; b.cbox((-.9,0,1.5),(5.2,.9,3.4)); b.cbox((2.6,0,.6),(1.8,.9,1.4)); return b
@kit
def ruin_arch():
    b=B(95); 
    for s in (-1,1): ashlar(b,1.5,1.5,-.8,4.6,x=s*2.9,row=.65,lenr=(.7,1.1)); b.push(T(s*2.9,0,0)@RZ(pi/2)); ashlar(b,1.48,1.48,-.8,4.6,row=.65,lenr=(.7,1.1)); b.pop(); b.box((s*2.9,0,4.75),(1.9,1.9,.35),P['marble'],ch=.06); b.cbox((s*2.9,0,2.5),(1.6,1.6,6))
    for i in range(9):
        if i in (6,7): continue
        a0,a1=pi*i/9+.015,pi*(i+1)/9-.015; b.prism([(math.cos(a0)*2.1,4.9+math.sin(a0)*2.1),(math.cos(a0)*3.0,4.9+math.sin(a0)*3.0),(math.cos(a1)*3.0,4.9+math.sin(a1)*3.0),(math.cos(a1)*2.1,4.9+math.sin(a1)*2.1)],1.5,J(P['marble2'],b.r,.08),ch=.07) if i<6 or i==8 else None
    chunk(b,(-1.0,-1.3,.25),1.0); chunk(b,(-1.9,.9,.2),.8); chunk(b,(.8,1.9,.15),.6); b.cbox((-1.0,-1.3,.3),(1,.9,.7)); return b
@kit
def ruin_temple():
    b=B(96); W,D=16.0,22.0; b.box((0,0,.1),(W+1.4,D+1.4,.9),P['marble3'],MARBLE,.08); b.box((0,0,.55),(W,D,.5),P['marble2'],MARBLE,.08); b.cbox((0,0,.3),(W+.2,D+.2,1.0)); xs=[-6.6,-2.2,2.2,6.6]; ys=[-9.6,-4.8,0,4.8,9.6]; b.push(T(0,0,.8)); k=0
    for x in xs:
        for y in ys:
            if abs(x)>6 or abs(y)>9:
                k+=1; full=(y<-4 and x<0) or (x==-6.6 and y<1); br=None if full else (5.0,1.4,3.2,.9,2.2)[k%5]; column(b,x,y,8.0,.68,14,broken=br); b.ccyl((x,y,(8 if full else br)/2),.85,8 if full else br)
    for a,e in (((-6.6,-9.6),(-2.2,-9.6)),((-6.6,-9.6),(-6.6,-4.8)),((-6.6,-4.8),(-6.6,0))):
        c=((a[0]+e[0])/2,(a[1]+e[1])/2); L=abs(a[0]-e[0])+abs(a[1]-e[1])+1.3; yaw=0 if a[1]==e[1] else pi/2; b.box((*c,8.45),(L,1.3,.9),P['marble'],ch=.09,r=RZ(yaw)); b.box((*c,9.3),(L-.3,1.15,.8),grad(P['blue'],.9),PLASTER,.08,r=RZ(yaw)); b.box((*c,9.85),(L+.2,1.7,.3),P['marble'],ch=.07,r=RZ(yaw))
    b.pop(); [chunk(b,(b.r.uniform(-9,9),b.r.uniform(-12,12),1.0),b.r.uniform(.4,.9)) for _ in range(16)]
    b.push(T(3.5,2,1.15)@rot(.10,.05,.5)); b.box((0,0,0),(4.5,1.2,.8),P['marble'],ch=.09); b.pop(); b.cbox((3.5,2,1.2),(4.4,1.3,1.0),.5)
    for i in range(3): b.box((0,-D/2-.6-i*.3,.55-i*.2),(5,.4,.35),P['marble2'],ch=.05)
    ramp(b,0,-D/2,W,1.7,.8); b.push(RZ(pi)); ramp(b,0,-D/2,W,1.7,.8); b.pop(); b.push(RZ(pi/2)); ramp(b,0,-W/2,D,1.7,.8); b.pop(); b.push(RZ(-pi/2)); ramp(b,0,-W/2,D,1.7,.8); b.pop(); return b
@kit
def theatre():
    """half-ring of seats opening toward -y; radius 9..17"""
    b=B(97); a0,a1=.12,pi-.12
    for i in range(7):
        r0=8.5+i*1.15; z=.5*(i+1); n=18+i*2
        for k in range(n):
            if b.r.random()<.07: continue
            c0=a0+(a1-a0)*k/n+.004; c1=a0+(a1-a0)*(k+1)/n-.004; dz=b.r.uniform(-.03,.02); V=[(math.cos(a)*r,math.sin(a)*r,zz) for zz in (z-1.1,z+dz) for a,r in ((c0,r0),(c1,r0),(c1,r0+1.2),(c0,r0+1.2))]; b.add(V,[(3,2,1,0),(4,5,6,7),(1,0,4,5)[::-1],(2,1,5,6)[::-1],(3,2,6,7)[::-1],(0,3,7,4)[::-1]],J(P['marble2'],b.r,.08),MARBLE,20); 
    for i in range(7):
        r0=8.5+i*1.15; z=.5*(i+1)
        for k in range(8): a=a0+(a1-a0)*(k+.5)/8; b.cbox((math.cos(a)*(r0+.6),math.sin(a)*(r0+.6),z-.5),((r0+1.2)*(a1-a0)/8*1.02,1.2,1.0),a+pi/2)
    b.lathe([(8.4,.02),(8.4,.10),(0,.12)],40,P['marble3'],PAVE); b.box((0,-2,.5),(1.0,1.0,1.1),P['marble'],ch=.08); b.box((0,-2.53,.6),(.7,.04,.35),P['bronze2'],METAL,.01); b.text('APPLAUSE\nSTONE',.11,T(0,-2.56,.6),P['gold'],METAL,.005); b.cbox((0,-2,.5),(1,1,1.1)); return b
@kit
def colossus_legs():
    """two trunkless legs of stone, forty metres of ambition"""
    b=B(98); H=30.0
    def f(t):
        for s in (-1,1):
            x=s*4.2; hh=H if s<0 else 19.0
            t.box((x,-2.6,1.2),(4.4,10.0,2.6),ch=.8,taper=.86); [t.lathe([(0,0),(.52,.2),(.46,1.0),(0,1.25)],12,c=(x-1.65+k*.82,-7.4+abs(k-1.5)*.25,.2)) for k in range(5)]
            t.tube([(x,.4,1),(x,.6,4),(x,1.0,9),(x*.98,.7,13),(x*.95,.3,16.5),(x*.92,.5,20),(x*.85,.6,25),(x*.8,.4,H)][:8 if s<0 else 6],[2.1,1.75,2.5,2.35,2.25,2.55,3.0,3.3][:8 if s<0 else 6],22)
            t.lathe([(0,-1.5),(1.5,-.8),(1.8,.4),(1.2,1.5),(0,1.8)],14,c=(x*.95,-1.2,16.3)); 
            for z in (3.2,5.4,7.6,9.8): t.tube([(x+math.cos(2*pi*k/18)*(2.2+z*.045),.8+math.sin(2*pi*k/18)*(2.2+z*.045),z+.7*math.sin(2*pi*k/18*1+s)) for k in range(19)],.26,6)
    bm=sculpt(f,.30,.7,.35,3,1); 
    for v in bm.verts:   # broken tops
        lim=27+2.5*mnoise.noise(Vector((v.co.x*.35,v.co.y*.35,1))) if v.co.x<0 else 17.5+2.6*mnoise.noise(Vector((v.co.x*.4,v.co.y*.4,7)))
        if v.co.z>lim: v.co.z=lim+.5*mnoise.noise(v.co*.9)
    b.bm(bm,P['marble2'],MARBLE,42); b.box((0,0,-1.2),(18,17,2.8),P['marble3'],MARBLE,.3); b.box((0,-8.62,-.55),(9,.12,1.2),P['bronze2'],METAL,.04); b.text('LOOK ON MY WORKS, YE MIGHTY\n(UPPER HALF CLOSED FOR REPAIRS)',.42,T(0,-8.72,-.55),P['gold'],METAL,.02)
    b.cbox((0,0,-1.2),(18,17,2.8)); 
    for s in (-1,1): b.cbox((s*4.2,-2.4,1.2),(4.4,10,2.6)); b.ccyl((s*4.0,.7,10),2.7,20)
    return b
# ---------- camp ----------
@kit
def tent_a():
    b=B(100); L,W,H=4.6,3.8,2.7
    for s in (-1,1): b.sheet(lambda u,v,s=s:(s*W/2*v*(1+.12*v),(u-.5)*L,H*(1-v)+.0-.22*math.sin(v*pi)+.05*math.sin(u*pi*4)*v),10,7,P['linen'],sway=lambda u,v:.12*math.sin(v*pi),cols=lambda u,v:P['oxblood'] if v>.86 or abs(u-.5)<.05 else P['linen'])
    b.add([(-W/2*1.1,L/2,0),(W/2*1.1,L/2,0),(0,L/2,H)],[(0,1,2),(2,1,0)],P['linen'],CLOTH,slot='Cloth')
    for s in (-1,1): b.sheet(lambda u,v,s=s:(s*(W/2*1.1*u*(1-v)+.12+ (1-v)*u*.0+.30*(1-u)*(1-v)*2),-L/2-.25*u*(1-v),H*v),4,6,P['linen'],sway=lambda u,v:(1-v)*.4); 
    for y in (-L/2,L/2): b.tube([(0,y,0),(0,y,H+.35)],.05,7,P['wood'],WOOD)
    b.tube([(0,-L/2-.3,H+.02),(0,L/2+.3,H+.02)],.045,7,P['wood'],WOOD)
    for s in (-1,1):
        for y in (-L/2,0,L/2): b.tube([(s*W/2*1.1,y,.12),(s*(W/2+.95),y*1.1,.0)],.012,4,P['rope'],CLOTH); b.tube([(s*(W/2+.95),y*1.1,-.1),(s*(W/2+1.0),y*1.12,.22)],.03,5,P['wood2'],WOOD)
    b.box((-.9,.3,.12),(.8,2.0,.2),P['teal'],CLOTH,.06); b.box((-.9,1.1,.26),(.55,.35,.14),P['linen'],CLOTH,.05); b.cbox((0,0,1.0),(2.6,L-.2,2.4)); return b
@kit
def campfire():
    b=B(101); 
    for k in range(10): a=2*pi*k/10; chunk(b,(math.cos(a)*.72,math.sin(a)*.72,.08),.3,P['rockn'],ROCK)
    for k in range(5): a=2*pi*k/5; b.tube([(math.cos(a)*.55,math.sin(a)*.55,.05),(0,0,.42)],.065,7,P['wood2'],WOOD)
    b.lathe([(.3,.05),(.22,.16),(0,.2)],10,P['glow'],PLAIN,slot='Glow',par=3.0,fn=lambda a,i:1+.2*math.sin(5*a)); 
    for s in (-1,1): b.tube([(s*1.0,0,0),(s*.95,0,1.3)],.035,6,P['wood'],WOOD)
    b.tube([(-1.1,0,1.28),(1.1,0,1.28)],.03,6,P['iron'],METAL); b.lathe([(0,.72),(.2,.76),(.27,.92),(.22,1.08),(.25,1.1)],12,P['iron'],METAL); b.tube([(-.24,0,1.08),(0,0,1.27),(.24,0,1.08)],.012,5,P['iron'],METAL); b.cbox((0,0,.4),(1.5,1.2,.9)); return b
@kit
def log_seat(): b=B(102); b.push(T(-1.0,0,.27)@rot(0,pi/2,0)); b.lathe([(0,0),(.24,0),(.27,.05),(.25,1.0),(.27,1.95),(.24,2.0),(0,2.0)],12,P['wood2'],WOOD,fn=lambda a,i:1+.05*math.sin(5*a)); b.pop(); b.cbox((0,0,.25),(2,.5,.5)); return b
@kit
def weapon_rack():
    b=B(103); 
    for s in (-1,1): b.tube([(s*.9,.3,0),(s*.9,0,1.3)],.05,6,P['wood'],WOOD); b.tube([(s*.9,-.3,0),(s*.9,0,1.3)],.05,6,P['wood'],WOOD)
    b.tube([(-1.1,0,1.25),(1.1,0,1.25)],.05,7,P['wood2'],WOODH)
    for i in range(4): x=-.7+i*.4; b.tube([(x,-.45,0),(x,.02,2.3)],.022,6,P['wood3'],WOOD); b.push(T(x,.02,2.3)@rot(-.2)); b.lathe([(.03,0),(.07,.08),(0,.36)],6,P['bronze'],METAL); b.pop()
    b.lathe([(.5,0),(.46,.08),(.1,.17),(0,.18)],20,P['blue'],METAL,c=(.95,-.4,.52),r=rot(pi/2*.85)); b.cbox((0,0,.7),(2.2,.8,1.4)); return b
@kit
def snowman():
    b=B(104); n=lambda a,i:1+.03*math.sin(3*a+i)
    b.lathe([(0,0),(.5,.02),(.68,.3),(.66,.6),(.45,.9),(0,1.0)],20,P['snow'],SNOW,fn=n); b.lathe([(0,.8),(.4,.88),(.5,1.15),(.42,1.42),(0,1.55)],18,P['snow'],SNOW,fn=n); b.lathe([(0,1.42),(.28,1.5),(.34,1.72),(.26,1.94),(0,2.02)],16,P['snow'],SNOW,fn=n)
    b.lathe([(.36,1.72),(.37,1.85),(.28,2.03),(0,2.12)],16,P['bronze'],METAL); b.box((0,-.36,1.72),(.05,.05,.3),P['bronze'],METAL,.01)
    b.prism([(-.42,0),(.42,0),(.36,.26),(0,.40),(-.36,.26)],.07,P['red'],CLOTH,.02,M=T(0,0,2.10)@RZ(pi/2)); b.tube([(0,-.32,1.66),(.02,-.6,1.62)],[.05,.01],7,P['saffron'],PLAIN)
    for s in (-1,1): b.lathe([(0,-.03),(.035,0),(0,.03)],7,P['dark'],PLAIN,c=(s*.12,-.31,1.78)); b.tube([(s*.45,0,1.25),(s*.8,-.1,1.4),(s*1.05,-.2,1.75)],.025,5,P['wood2'],WOOD)
    b.tube([(.98,-.22,0),(1.02,-.22,2.6)],.025,6,P['wood3'],WOOD); b.lathe([(.03,2.6),(.07,2.68),(0,2.95)],6,P['bronze'],METAL,c=(1.02,-.22,0)); b.ccyl((0,0,1),.65,2.1); return b
@kit
def aetherstone():
    """original waystone: three free bronze rings around a slow teal seed, over a stepped dais"""
    b=B(110); b.lathe([(2.5,-.4),(2.5,.14),(2.4,.2),(1.95,.2),(1.95,.36),(1.87,.42),(1.4,.42),(1.4,.55),(1.32,.6),(0,.6)],8,P['marble'],ang=20); b.lathe([(2.2,.205),(2.05,.215)],32,P['gold'],METAL); b.lathe([(1.0,.61),(.9,.66),(.55,.62),(0,.62)],28,P['bronze'],METAL)
    for k in range(8): a=2*pi*k/8+pi/8; b.push(RZ(a)@T(1.62,0,.42)); b.lathe([(.1,0),(.07,.06),(0,.09)],8,P['teal'],PLAIN,slot='Glow',par=1.5); b.pop()
    for k in range(4): a=pi/2*k+pi/4; b.push(RZ(a)@T(1.75,0,.36)); b.tube([(0,0,0),(.22,0,.5),(.10,0,1.05),(-.25,0,1.45)],[.14,.12,.09,.02],8,P['bronze'],METAL); b.pop()
    b.cbox((0,0,.0),(4.4,4.4,.42)); b.cbox((0,0,.0),(4.4,4.4,.42),pi/4); b.ccyl((0,0,1.4),1.35,2.8)
    def ring(R,w,t,mark,seed):
        q=B(seed); n=64; pr=[(R-t,-w),(R,-w*.8),(R+t*.5,-w*.35),(R+t*.5,w*.35),(R,w*.8),(R-t,w),(R-t*1.4,w*.4),(R-t*1.4,-w*.4),(R-t,-w)]; q.lathe(pr,n,P['bronze'],METAL,ang=30)
        for k in range(mark): a=2*pi*k/mark; q.box((math.cos(a)*(R+t*.45),math.sin(a)*(R+t*.45),0),(t*.7,.10 if k%2 else .24,w*.55),P['gold'],METAL,.015,r=RZ(a)); q.box((math.cos(a)*(R-t*1.4),math.sin(a)*(R-t*1.4),0),(.03,.14,w*.35),P['ice'],PLAIN,.008,r=RZ(a),slot='Glow',par=1.6)
        return q
    def seed():
        q=B(5); q.lathe([(0,-.62),(.26,-.22),(.36,.05),(.24,.42),(0,.85)],6,P['ice'],ICE,ang=5,slot='Glow',par=1.0,cols=[P['teal'],P['teal'],P['ice'],P['ice'],P['snow']]); return q
    return [('base',b),('ring_a',ring(1.75,.20,.12,16,1),dict(ground=False)),('ring_b',ring(1.32,.16,.10,12,2),dict(ground=False)),('ring_c',ring(.92,.12,.08,8,3),dict(ground=False)),('seed',seed(),dict(ao=False))]
# ---------- arena ----------
@kit
def arena_pillar():
    b=B(120); r=b.r; z=-1.0
    for i in range(8): h=1.45; b.box((r.uniform(-.06,.06),r.uniform(-.06,.06),z+h/2),(2.3-.10*i,2.3-.10*i,h-.03),J(P['rockn'],r,.10),MARBLE,.10,r=RZ(r.uniform(-.05,.05))); z+=h
    for z in (2.0,5.0): b.box((0,0,z),(2.5-.05*z,2.5-.05*z,.3),P['gold'],METAL,.05)
    for k in range(4): b.push(RZ(k*pi/2)); b.box((0,-1.10,3.5),(.5,.14,1.9),P['ice'],ICE,.04,slot='Glow',par=1.1); b.pop()
    b.lathe([(.95,z-.1),(.8,z+.4),(0,z+1.7)],4,P['rockn'],MARBLE,a0=pi/4,a1=pi/4+2*pi,ang=10); b.cbox((0,0,5),(2.4,2.4,12)); return b
@kit
def arena_pillar_broken():
    b=B(121); r=b.r; z=-1.0
    for i in range(4): h=1.45; b.box((r.uniform(-.1,.1),r.uniform(-.1,.1),z+h/2),(2.3-.10*i,2.3-.10*i,h-.03),J(P['rockn'],r,.10),MARBLE,.12,r=rot(0,.0 if i<3 else .16,r.uniform(-.08,.08))); z+=h
    b.box((0,0,2.0),(2.4,2.4,.3),P['gold'],METAL,.05); b.push(T(2.6,-.8,.6)@rot(.2,.35,.5)); b.box((0,0,0),(1.9,1.8,1.4),P['rockn'],MARBLE,.14); b.pop(); b.cbox((0,0,2),(2.4,2.4,7)); b.cbox((2.6,-.8,.6),(2,1.9,1.6),.5); return b
@kit
def arena_gate():
    b=B(122); r=b.r
    for s in (-1,1):
        ashlar(b,3.2,3.0,-2,9.5,x=s*6.6,row=1.0,col=P['rockn'],lenr=(1.0,1.8)); b.push(T(s*6.6,0,0)@RZ(pi/2)); ashlar(b,2.98,3.18,-2,9.5,row=1.0,col=P['rockn'],lenr=(1.0,1.8)); b.pop(); b.box((s*6.6,0,9.7),(3.8,3.6,.5),P['rockn'],ch=.1); b.cbox((s*6.6,0,5),(3.3,3.1,14)); brazier(b,s*6.6,-2.6,0,1.5); b.ccyl((s*6.6,-2.6,1),.7,2)
    b.box((0,0,10.6),(18.0,3.0,1.5),P['rockn'],MARBLE,.14); b.box((0,0,11.6),(18.8,3.6,.5),P['rockn'],MARBLE,.10); b.text('DO NOT FEED THE COLOSSUS',.85,T(0,-1.54,10.6),P['gold'],METAL,.04)
    for s in (-1,1): b.lathe([(.9,0),(.6,.9),(0,2.2)],6,P['ice'],ICE,c=(s*7.5,0,11.8),slot='Ice',ang=5)
    for i in range(16): x=-8.4+i*1.12; l=r.uniform(.5,1.7); b.lathe([(0,-l),(.13,0)],6,P['ice'],ICE,c=(x,-1.2,9.85),slot='Ice',ang=30)
    return b
@kit
def boat():
    b=B(130); V=[];F=[]; n=9
    for i in range(n):
        t=i/(n-1); y=(t-.5)*7; w=1.25*math.sin(pi*min(1,t*.9+.05))**.6; zt=.7+.7*(abs(t-.5)*2)**2.4; V+=[(-w,y,zt),(-w*.7,y,.1),(0,y,-.25),(w*.7,y,.1),(w,y,zt)]
    for i in range(n-1):
        for k in range(4): F.append((i*5+k,i*5+k+1,(i+1)*5+k+1,(i+1)*5+k)); F.append(((i+1)*5+k,(i+1)*5+k+1,i*5+k+1,i*5+k))
    b.add(V,F,P['teal'],WOODH,50); b.tube([(0,-.3,.0),(0,-.3,6.5)],.09,7,P['wood'],WOOD); b.tube([(-2.4,-.3,5.9),(2.4,-.3,5.9)],.06,6,P['wood'],WOODH)
    b.sheet(lambda u,v:((u-.5)*4.6*(1-.12*v),-.35-.9*math.sin(v*pi)*math.sin(u*pi),5.85-4.3*v),10,8,P['linen'],sway=lambda u,v:.2*math.sin(v*pi),cols=lambda u,v:P['red'] if int(min(u,.99)*7)%2 else P['linen']); return b
@kit
def lighthouse():
    b=B(131); b.lathe([(5,-3),(4.2,1),(3.0,1.2),(2.6,8),(2.2,16),(3.0,16.6),(3.0,17.0)],28,P['white'],PLASTER,cols=[P['marble3'],P['marble3'],P['white'],P['white'],P['white'],P['marble'],P['marble']]); 
    for z in (4,9): b.lathe([(3.0-.05*z,z),(3.05-.05*z,z+.02),(2.93-.05*z,z+2),(2.88-.05*z,z+2.02)],28,P['oxblood'],PLASTER)
    b.lathe([(1.3,17),(1.3,19.4)],10,P['glow'],PLAIN,slot='Glow',par=3); b.lathe([(1.9,19.4),(1.8,19.6),(.2,21.4),(0,21.4)],14,P['terra'],TERRA); return b
if __name__=='__main__':
    a=sys.argv; main(a[a.index('--')+1:] if '--' in a else None)
