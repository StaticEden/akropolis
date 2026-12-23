"""The Eclipse Palace. python3 layout_palace.py   South to north: gate, ink garden, clock hall, throne."""
from maplib import *
M=Map('eclipse_palace',-110,-250,221,461,9); M.start(); R=M.R; GZ,HZ,TZ=46,-74,-190
for a in (('gate',0,146,40,31,41,.0,1.3),('garden',0,GZ,42,54,42,.35,1.0),('hall',0,HZ,47,45,43,.0,1.1),('throne',0,TZ,57,42,44,.0,1.2),('seat',0,TZ-60,58,19,45,.0,1.5)): 
    if a[4]: M.island(*a[:6],amp=a[6],depth=a[7])
for a in ('cloud_0','cloud_1','cloud_2'): M.RN[a]=lambda e:(None,1)
M.RN.update(sakura_0=lambda e:('ghost_2',1.0),sakura_1=lambda e:('ghost_2',.9),sakura_2=lambda e:('ghost_2',1.05),bush_pink=lambda e:('bush_ghost',1),bush_b=lambda e:('bush_ghost',.8),daisy=lambda e:('fern_0',1.2) if M.Q.random()<.5 else ('lavender',1),king_w=lambda e:('king',1),king_b=lambda e:('king',1),knight_w=lambda e:('knight',1),knight_b=lambda e:('lion',1)); [M.COL.update({k_:dict(col=M.COL['plinth']['col'])}) for k_ in ('king','knight','lion')]
M.sp[...,3]=1; I_=M.isl; IS={}
for n,par,deg,r,sd in (('i_east','garden',-18,8,51),('i_west','hall',188,8,52)):
    P=I_[par]; th=math.radians(deg); q=float(P['rim'](th))+4.4+r*1.04; x,z=P['x']+math.cos(th)*q,P['z']+math.sin(th)*q; M.island(n,x,z,P['y']-.8,r,sd,amp=.1,depth=1.6); IS[n]=(x,z); e=(P['x']+math.cos(th)*(float(P['rim'](th))-3),P['z']+math.sin(th)*(float(P['rim'](th))-3)); M.level(e[0],e[1],3,P['y'],6); M.OB.append((*e,2,2,0))
B=lambda a,b,ar,w=7: M.bridge(a,b,w,ar,kit='pal_bridge_seg')
b1=B('gate','garden',.6); b2=B('garden','hall',1.0); b3=B('hall','throne',.4)
M.level(0,146,24,40,6); M.level(0,HZ,40,47,5); M.level(0,TZ,34,57,5); M.level(0,GZ,15,42,6)
# ---------------- paving: chessboards, garden walks
pv=M.sp[...,0]; H_=lambda x,z:np.hypot(M.X-x,M.Z-z)
pv[:]=np.maximum.reduce([ss(26,25,H_(0,146)),ss(15,14,H_(0,GZ)),ss(41.5,40.5,H_(0,HZ)),ss(36,35,H_(0,TZ))])
def walk(n,p,w): M.road(n,p,w,kind=0)
walk('r_gate',[(0,164),(0,146),b1[0]],7); walk('r_garden_s',[b1[1],(0,GZ+26),(0,GZ+9)],7); walk('r_garden_n',[(0,GZ-9),(0,GZ-26),b2[0]],7); walk('r_garden_w',[(-9,GZ),(-24,GZ+4),(-36,GZ-6)],5); walk('r_garden_e',[(9,GZ),(24,GZ-4),(36,GZ+6)],5)
walk('r_garden_wn',[(-36,GZ-6),(-26,GZ-26),(-8,GZ-36),b2[0]],5); walk('r_garden_es',[(36,GZ+6),(27,GZ+24),(10,GZ+36),b1[1]],5); walk('r_hall',[b2[1],(0,-50),(0,HZ),(0,-104),b3[0]],8); walk('r_throne',[b3[1],(0,-156),(0,-166)],8)
M.road('r_center',[(0,GZ+9),(9,GZ),(0,GZ-9)],4,kind=0)
# ---------------- ink
M.pond(-20,GZ+24,5.5,'garden',2.45,3.4,60); M.pond(24,GZ-24,6.0,'garden',-.72,3.6,60)
# ---------------- the gate
M.put('palace_gate',0,127,0,ob=(38,8)); M.put('yard_hand',-15,150,.7,ob=(4.5,4.5)); M.put('scaffold_column',14.5,149,.3,ob=(3,3)); M.put('king_b',-8,140,.0,ob=(3,3)); M.put('king_w',8,140,0,ob=(3,3)); S=(11,158,yawto(11,158,0,152)); M.put('aetherstone',*S,ob=(6,6)); M.lamp(11,158,3,1.6,12,'t')
for s in (-1,1):
    for x,z in ((22.8,128),(24.5,136)): M.put('palace_wall',s*x,z,s*(-pi/2 if False else pi/2)+(0 if z<130 else s*.25),1.0,ob=(8,2)) if z>130 else None
SP=[('eclipse_knight',-26,GZ+4,9,3,16),('ink_wraith',28,GZ+2,9,3,16),('eclipse_knight',14,GZ-32,8,2,17),('ink_wraith',-14,GZ-31,8,3,17),('clock_jester',0,-58,9,3,17),('clock_jester',0,-80,9,3,18),('eclipse_knight',-8,-98,7,2,18),('ink_wraith',9,-98,7,3,18),('mnemon',0,TZ,1,1,20)]
spd=lambda x,z:min(math.hypot(x-s[1],z-s[2])-s[3]*.7 for s in SP); gd=lambda x,z:math.hypot(x,z-GZ)<56
# ---------------- garden
M.put('sundial',0,GZ,0,ob=(13.4,13.4))
for i in range(8):
    a=i*pi/4+pi/8; x,z=math.cos(a)*12.6,GZ+math.sin(a)*12.6; M.put('pal_lamp',x,z,0,ob=(1.2,1.2)); M.lamp(x,z,4.1,1.5,11,'v')
ch=[('knight_w',-6.5,GZ+27),('knight_b',6.5,GZ+27),('king_b',-6.5,GZ-26),('king_w',6.5,GZ-26),('knight_b',-31,GZ+12),('king_w',-39,GZ+4),('knight_w',31,GZ-12),('king_b',40,GZ-3),('knight_w',-20,GZ-38),('knight_b',17,GZ+40)]
for k,x,z in ch:
    if M.free((x,z,1.6,1.6,0),.2): M.put(k,x,z,yawto(x,z,0,GZ),ob=(3.2,3.2))
for n,sd in (('r_garden_s',5.6),('r_garden_n',5.6),('r_garden_w',4.6),('r_garden_e',4.6),('r_garden_wn',4.6),('r_garden_es',4.6)):
    p=M.roads[n]['p']
    for i in range(6,len(p)-6,7):
        t=p[i+1]-p[i]; t=t/(np.hypot(*t)+1e-6)
        for sg in (-1,1):
            x,z=p[i]+np.array([-t[1],t[0]])*sg*sd; yw=math.atan2(-t[1],t[0])
            if M.free((x,z,2.7,.7,yw),.15) and spd(x,z)>0 and M.at(M.edge,x,z)>2.5 and all(np.hypot(r['p'][:,0]-u,r['p'][:,1]-v).min()>r['w']/2+1.1 for r in M.roads.values() for u,v in ((x,z),(x+t[0]*2.6,z+t[1]*2.6),(x-t[0]*2.6,z-t[1]*2.6))): M.put('hedge',x,z,yw,ob=(5.4,1.4))
for i in range(12):
    a=2*pi*(i+.5)/12; 
    if abs(math.cos(a))<.42: continue
    q=float(I_['garden']['rim'](a))-3.2; x,z=math.cos(a)*q,GZ+math.sin(a)*q; y=math.atan2(-math.cos(a),-math.sin(a))
    if M.free((x,z,4,1,y),0) and not (math.sin(a)>-.45 and math.sin(a)<-.15 and math.cos(a)>0): M.put('palace_wall',x,z,y,ob=(8,2))
print('trees',M.scatter(20,['sakura_0','sakura_2','sakura_1'],lambda x,z:gd(x,z) and spd(x,z)>-1,2.4,(.75,1.0),road=1.6),M.scatter(14,['cypress_0','cypress_1'],lambda x,z:gd(x,z) and spd(x,z)>-2,1.2,(.8,1.05),road=1.0),M.scatter(40,['bush_b','bush_pink'],lambda x,z:gd(x,z) and spd(x,z)>-4,1.0,(.7,1.1)),M.scatter(260,['daisy','lavender'],lambda x,z:gd(x,z),.35,(.8,1.3),ob=False,road=.3))
# ---------------- clock hall
hy=47.0
for i in range(7):
    z=-43-10.4*i
    for s in (-1,1): M.put('hall_column',s*13,z,0,y=hy,ob=(3,3)); M.lamp(s*11.4,z,5,1.3,12,'v' if i%2 else 'p')
    M.put('hall_rib',0,z,0,y=hy+13.6)
for i in range(6):
    z=-48.2-10.4*i
    for s in (-1,1): M.put('hall_window',s*19.5,z,-s*pi/2,y=hy,ob=(9,2)); M.lamp(s*17,z,6,1.5,13,'v' if s>0 else 'p')
for x,z,y,k,sp in ((-17,-38.5,8,1.15,1),(17,-38.5,9.5,.9,-1),(-17.5,-110.5,9,1.1,-1),(17.5,-110.5,8,1.25,1),(-12.5,-111.5,15.5,.7,1),(12.5,-111.5,15.0,.75,-1),(-24,-60,14,1.3,1),(24,-82,15,1.5,-1)): M.put('gear',x,z,0 if abs(x)<20 else pi/2,k,y=hy+y,sx=1.0)
for i in range(3): M.put('pendulum',(-4.5,4.5,-4.5)[i],-53.4-20.8*i,0,.95,y=hy+21.6)
for x,z,k in ((-15.8,-52,'statue_headless'),(15.8,-62,'statue_shrug'),(-15.8,-84,'statue_point'),(15.8,-94,'statue_feet')): M.put(k,x,z,yawto(x,z,0,z),y=hy,ob=(1.8,1.8))
M.put('palace_gate',0,-111.5,0,.56,y=hy,ob=(21,4)); M.lamp(0,-109,6,1.8,13,'f')
# ---------------- throne
M.put('throne',0,TZ-60,0,1.7,y=58,ob=(34,20))
for i in range(12):
    a=math.radians(-62+i*304/11+90-90) if False else math.radians(118+i*304/11); x,z=math.sin(a+pi/2)*0+math.cos(a)*34.6,TZ+math.sin(a)*34.6
    if z<TZ-26 and abs(x)<9: continue
    M.put('hall_column',x,z,0,.82,y=57,ob=(3,3)); M.lamp(x*.94,TZ+(z-TZ)*.94,4.5,1.6,13,'p' if i%2 else 'v')
for i in range(40):
    a=2*pi*i/40; x,z=math.cos(a)*33,TZ+math.sin(a)*33
    if not(z>TZ and abs(x)<5.2): M.walls.append([round(x,2),58,round(z,2),round(math.atan2(math.cos(a),math.sin(a)),4),6,5.4])
# ---------------- air
g=np.random.default_rng(4)
for i in range(44):
    a=g.uniform(0,6.28); q=g.uniform(60,210); x,z=math.cos(a)*q*.8,-20+math.sin(a)*q*1.15
    if M.at(M.edge,x,z)<0 and all(math.hypot(x-(b[0]+(b[3]-b[0])*t),z-(b[1]+(b[4]-b[1])*t))>11 for b in M.bridges for t in (0,.5,1)) : M.put('isle_bit',x,z,g.uniform(0,6),g.uniform(.7,2.6),y=g.uniform(18,74))
for i in range(26): a=g.uniform(0,6.28); q=g.uniform(90,300); M.put(f'cloud_{i%3}',math.cos(a)*q,-20+math.sin(a)*q,g.uniform(0,6.28),(k:=g.uniform(1.2,2.6)),y=24-11*k-g.uniform(0,12))
# ---------------- markers
N=M.mark; N('PlayerSpawn','player_spawn',0,164,pi,{}); N('Entry_arrival','map_entry',0,164,pi,dict(entry_id='arrival')); N('Portal_home','portal',0,170.5,pi,dict(to_map='skylands',to_marker='shrine'))
N('Npc_theano_end','npc_spawn',-4.6,150,yawto(-4.6,150,0,160),dict(npc_id='theano_end')); N('Npc_rival_kassandros_end','npc_spawn',5.0,-108,yawto(5,-108,0,-100),dict(npc_id='rival_kassandros_end')); N('Stone_palace','aetherstone',*S,dict(stone_id='palace'))
for i,(k,x,z,q,c,l) in enumerate(SP): N(f'Spawn_{i:02d}_{k}','monster_spawn',x,z,0,dict(monster_id=k,count=c,radius=float(q),level=l))
for k,x,z,q in (('palace_gate',0,133,10),('sundial',0,GZ+11,10),('clock_hall',0,-46,10),('throne',0,-150,14),('throne_door',0,-105,6)): N('Landmark_'+k,'landmark',x,z,0,dict(landmark_id=k,radius=float(q)))
M.spread('Seal','object_spawn',[(-40,GZ-4),(38,GZ+12),(-4,GZ-40)],lambda i:dict(object_id='ink_seal',count=1,radius=0.0)); M.spread('Shard','object_spawn',[(-19,156),(14,GZ+30),(-16,-70),(24,TZ+18,0,0)],lambda i:dict(object_id='star_shard',count=1,radius=0.0))
for k,x,z,y,t in (('gate',18,150,-1.6,1),('garden_w',-34,GZ-22,.8,1),('garden_e',*IS['i_east'],-1.6,2),('hall',*IS['i_west'],1.6,2),('hall_n',15.6,-104,-1.6,1),('throne',-23,TZ+15,1.8,2)):
    if k not in('garden_e','hall','throne'): x,z=M.snap(x,z,.8)
    N('Chest_'+k,'chest_spawn',x,z,y,dict(chest_id='pal_'+k,tier=t,**(dict(jump=True) if k in('garden_e','hall') else {})))
for x,z,y in ((-13,157,yawto(-13,157,0,150)),(12.5,150.5,yawto(12.5,150.5,0,146))): M.seat(x,z,y)
M.ring_of(4.5,155,3); M.ring_of(-6,143.5,3)
M.extra=dict(arena=[0,TZ,30,1]); M.isle_meshes(); M.save('eclipse_palace.gd','eclipse_palace.tscn')
C=np.array([60,40,90])*np.ones((M.NZ,M.NX,3)); sh=(M.H>VOID+1)[...,None]
for i,cc in enumerate(((235,228,240),(200,170,130),(240,245,252),(150,130,210))): C=np.where(sh,C*(1-M.sp[...,i:i+1])+np.array(cc)*M.sp[...,i:i+1],C)
im=Image.fromarray(np.clip(C,0,255).astype(np.uint8)).resize((M.NX*3,M.NZ*3)); from PIL import ImageDraw; d=ImageDraw.Draw(im); q=lambda x,z:(3*(x-M.X0),3*(z-M.Z0))
for o in M.OB: d.polygon([q(a,b) for a,b in M.corners(o)],outline=(255,140,60))
for s in SP: d.ellipse([*q(s[1]-s[3],s[2]-s[3]),*q(s[1]+s[3],s[2]+s[3])],outline=(255,0,0))
im.crop((0,120,663,1300)).save('/tmp/pal.png')
