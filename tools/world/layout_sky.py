"""The Hesperid Skylands. python3 layout_sky.py   North (-Z) is the way forward: arrival, Nephele, the meadow isles, the ruined stage."""
from maplib import *
M=Map('skylands',-200,-290,401,561,5); M.start(); R=M.R
# ---------------- islands: name, x, z, top, radius
for a in (('arrival',0,226,57,18,11,.3,1.5),('nephele',0,112,46,58,12,.5,.9),('falls',-112,58,54,36,13,1.3,1.0),('grove',114,46,43,41,14,1.4,.9),('meadow',2,-22,56,43,15,1.5,.95),('bells',-98,-72,66,33,16,.8,1.1),('foxes',100,-76,62,32,17,1.2,1.1),('backstage',0,-122,69,25,18,.5,1.2),('stage',0,-214,79,41,19,.0,.9),('hunt',158,-24,60,33,21,.0,1.3)): M.island(*a[:6],amp=a[6],depth=a[7])
IS={}
for n,par,deg,r,sd in (('i_shrine','nephele',164,8.5,31),('i_grove','grove',-38,8,32),('i_bells','bells',200,8,33),('i_high','foxes',222,7.5,34)):   # a double jump away, both ways
    P=M.isl[par]; th=math.radians(deg); q=float(P['rim'](th))+4.4+r*1.04; x,z=P['x']+math.cos(th)*q,P['z']+math.sin(th)*q; y=P['y']-.8; M.island(n,x,z,y,r,sd,amp=.15,depth=1.6); IS[n]=(x,z)
    e=(P['x']+math.cos(th)*(float(P['rim'](th))-3),P['z']+math.sin(th)*(float(P['rim'](th))-3)); M.level(e[0],e[1],3,P['y'],6); M.OB.append((*e,2,2,0))
M.sp[...,3]=1
gone=lambda e:(None,1); keep=lambda n,k,q:(lambda e:(k,q) if M.Q.random()<n else (None,1))
for a in ('cloud_0','cloud_1','cloud_2','sky_balloon'): M.RN[a]=gone
M.RN.update(sakura_0=lambda e:(('olive_2',1.0) if M.Q.random()<.45 else (('ash_0',.95) if M.Q.random()<.5 else ('rock_l0',.5))),sakura_1=lambda e:(('olive_0',1.0) if M.Q.random()<.5 else ('rock_l1',.45)),sakura_2=lambda e:(('ash_0',.85) if M.Q.random()<.5 else ('bush_autumn',1.2)),bush_pink=lambda e:(M.Q.choice(['heather','bush_autumn','heather','rock_flat']),1.0),lavender=lambda e:('heather',1.1),daisy=lambda e:(M.Q.choice(['heather','fern_0','wild','heather']),1.0),poppy=lambda e:('heather',1.0),cypress_1=lambda e:('pine_1',.8),pinwheel=lambda e:('menhir_0',1.0),speaker_tower=lambda e:('wind_horn',1.0),ruin_column_c=lambda e:('ruin_column_c',1) if e[2]>-170 else ('menhir_1',1.6))
B=M.bridge
b1=B('arrival','nephele',7,.6); b2=B('nephele','falls',6,2.0); b3=B('nephele','grove',6,2.4); b4=B('nephele','meadow',7,2.4); b5=B('falls','bells',6,2.4); b6=B('grove','foxes',6,2.6); b7=B('meadow','bells',6,2.2); b8=B('meadow','foxes',6,2.2); b9=B('meadow','backstage',7,1.6); b10=B('backstage','stage',8,1.4); b11=B('foxes','hunt',6,.8); M.level(158,-24,26,60.0,4); M.OB.append((158,-24,25,25,0))
# the arrival isle is a terrace that leans toward the view
k=ss(212,234,M.Z)*(M.Z>190)*(M.H>VOID+1); M.H=M.H+6.0*k
# ---------------- paths
I_=M.isl; M.level(0,-214,33,79,4); M.level(0,116,26,46.0,10)
M.road('r_arrival',[(0,238),(0,226),b1[0]],5); 
def ring(cx,cz,r,a0,a1,n=9): return [(cx+math.cos(a0+(a1-a0)*i/n)*r,cz+math.sin(a0+(a1-a0)*i/n)*r) for i in range(n+1)]
TX,TZ=0,100                                  # the great cherry tree
ang=lambda p:math.atan2(p[1]-TZ,p[0]-TX)
M.road('r_village_w',[b1[1],(-3,146)]+ring(TX,TZ,31,1.75,3.05)+[(-33,96),b2[0]],5); M.road('r_village_e',[b1[1],(3,146)]+ring(TX,TZ,31,1.39,.15)+[(33,98),b3[0]],5)
M.road('r_village_n',[b2[0],(-31,92)]+ring(TX,TZ,31,3.3,4.55)+[b4[0]],5); M.road('r_village_n2',[b3[0],(31,92)]+ring(TX,TZ,31,-.15,-1.4)+[b4[0]],5)
M.road('r_falls',[b2[1],(-96,62),(-108,46),b5[0]],5); M.road('r_grove',[b3[1],(100,50),(112,34),(110,16),b6[0]],5); M.road('r_meadow',[b4[1],(4,-4),(0,-30),(1,-50),b9[0]],5.5); M.road('r_meadow_w',[(2,-26),(-20,-38),b7[0]],5); M.road('r_meadow_e',[(2,-26),(24,-40),b8[0]],5)
M.road('r_bells',[b5[1],(-98,-62),(-88,-68),b7[1]],5); M.road('r_foxes',[b6[1],(100,-64),(88,-66),b8[1]],5); M.road('r_backstage',[b9[1],(0,-122),b10[0]],6); M.road('r_stage',[b10[1],(0,-192),(0,-204)],7)
pl=np.hypot(M.X-0,M.Z-147); M.sp[...,0]=np.maximum(M.sp[...,0],ss(9.5,8,pl+M.j1*.3)); M.sp[...,0]=np.maximum(M.sp[...,0],ss(34,33,np.hypot(M.X,M.Z+214))); M.sp[...,0]=np.maximum(M.sp[...,0],ss(5.8,4.8,np.hypot(M.X,M.Z-233)))
# ---------------- water
M.pond(-122,66,8.5,'falls',2.7,4.4,70); M.pond(-128,40,4.5,'falls',3.75,3.0,60); M.pond(33,128,5.0,'nephele',.62,3.2,70); M.pond(128,62,6.5,'grove',.55,3.6,64); M.pond(-14,-4,5.0,'meadow',2.55,3.2,60)
# ---------------- Nephele
M.put('great_sakura',TX,TZ,.3,1.25,ob=(30,30)); 
for i in range(10): a=i*.628; M.lamp(TX+math.cos(a)*17,TZ+math.sin(a)*17,8,1.8,18,'p' if i%2 else 'w')
S=dict(nephele=(13.5,150,yawto(13.5,150,2,146)),aello=(-14,-124,yawto(-14,-124,0,-122)))
for k,(x,z,y) in S.items(): M.put('aetherstone',x,z,y,ob=(6,6)); M.lamp(x,z,3,1.6,12,'t')
M.put('wind_shrine',-40,124,yawto(-40,124,-24,120),ob=(11,9)); M.lamp(-38,123,4,1.8,12,'t'); PX,PZ=-46.5,127.5
hs=[('neph_a',-15,157,None),('neph_b',25,146,None),('neph_c',-26,140,None),('neph_b',-44,104,None),('neph_a',-40,84,None),('neph_c',-22,68,None),('neph_a',24,68,None),('neph_b',41,82,None),('neph_c',44,112,None),('neph_a',16,60,None)]
for k,x,z,_ in hs:
    a=math.atan2(z-TZ,x-TX); t=(TX+math.cos(a)*31,TZ+math.sin(a)*31); w=dict(neph_a=8,neph_b=9,neph_c=7.4)[k]
    if M.free((x,z,w/2,w/2,0),0): y=yawto(x,z,*t); M.put(k,x,z,y,ob=(w,w)); M.lamp(x+math.sin(y)*(w/2+.4),z+math.cos(y)*(w/2+.4),2.6,1.0,8)
    else: print('house blocked',k,x,z)
M.put('stall_sky',13,138.5,yawto(13,138.5,2,146),ob=(5,4)); M.lamp(11.5,139.5,2.8,1.4,8,'p'); M.put('windmill',47,96,yawto(47,96,30,100),1.0,ob=(7,7)); M.put('windmill',-8,-50,.6,1.1,ob=(8,8)); M.put('windmill',-120,-58,1.2,.9,ob=(7,7))
for x,z in ((-6.5,140.5),(7.4,152.5),(-9,150),(-5.5,235),(5.5,235)): M.put('sky_lamp',x,z,yawto(x,z,0,146),ob=(1,1)); M.lamp(x,z,3.2,1.3,10,'w')
for n in ('r_village_w','r_village_e','r_village_n','r_village_n2','r_falls','r_grove','r_meadow','r_bells','r_foxes'):
    p=M.roads[n]['p']
    for i in range(9,len(p)-8,14):
        t=p[min(i+1,len(p)-1)]-p[i]; t=t/(np.hypot(*t)+1e-6); sg=1 if (i//14)%2 else -1; x,z=p[i]+np.array([-t[1],t[0]])*sg*3.6
        if M.free((x,z,.5,.5,0),.1) and M.at(M.edge,x,z)>1.5 and M.rd(x,z)>.7: M.put('sky_lamp',x,z,math.atan2(-t[1]*-sg,t[0]*-sg),ob=(1,1)); M.lamp(x,z,3.2,1.2,9,'w')
# ---------------- arrival: the frame of the first picture
M.put('sakura_1',-13,230,.4,1.15,ob=(4,4)); M.put('sakura_0',13.5,235,2.0,1.05,ob=(4,4)); M.put('ruin_column_c',11,221,1.0,.6,ob=(3,3)); M.put('ruin_column_b',-10,217,1.0,.9,ob=(3,3)); M.put('sign_sky',5.6,219,.25,ob=(2,1)); 
# ---------------- the isles
M.put('great_bell',-108,-84,yawto(-108,-84,-94,-66),ob=(10,8)); M.put('tent_a',-84,-90,yawto(-84,-90,-92,-80),ob=(5.6,5)); M.put('campfire',-90,-84,0,ob=(2.4,2.4)); M.lamp(-90,-84,1.2,2.4,12,'f'); M.put('log_seat',-87.2,-83.2,1.3,ob=(2,1)); M.put('crates_a',-80.5,-84,.6,ob=(2.6,2))
for x,z,k,y in ((92,-92,'ruin_arch',.3),(112,-60,'ruin_column_b',1),(117,-86,'ruin_column_a',2),(84,-86,'ruin_fallen',.6),(-124,26,'ruin_column_b',.2),(-88,82,'ruin_column_a',1.0),(26,4,'ruin_wall',.7),(-30,-22,'ruin_column_a',.5),(16,-128,'ruin_column_b',.4),(-8,-138,'ruin_column_a',.9)): M.put(k,x,z,y,dy=-.1,ob=(5,4) if 'column' not in k else (3,3))
for x,z,y in ((-22,-14,.4),(24,-20,1.4),(10,-52,2.2),(94,58,.3),(-92,40,.9)): M.put('pinwheel',x,z,y,ob=(1.4,1.4))
# ---------------- the stage
M.put('stage_aello',0,-240,0,y=79,ob=(40,14)); 
for i in range(9):
    a=math.radians(-8+i*24.5); x,z=math.cos(a)*35.2,-214+math.sin(a)*35.2
    if abs(x)>7 or z<-214: M.put('speaker_tower' if i%2==0 else 'ruin_column_c',x,z,yawto(x,z,0,-214),1.0 if i%2==0 else .9,y=79,ob=(4,4)); M.lamp(x*.93,-214+(z+214)*.93,4,1.6,13,'v' if i%2 else 't')
for i in range(40):
    a=2*pi*i/40; x,z=math.cos(a)*33.6,-214+math.sin(a)*33.6
    if not(z>-214 and abs(x)<4.6): M.walls.append([round(x,2),80,round(z,2),round(math.atan2(math.cos(a),math.sin(a)),4),6,5.5])
# ---------------- monsters (kept clear of trees)
SP=[('paper_wasp',-104,74,10,4,10),('paper_wasp',-118,46,9,4,10),('sakura_treant',122,42,12,3,11),('sakura_treant',98,64,10,2,11),('cloud_ray',18,-14,11,3,12),('cloud_ray',-16,-28,11,3,12),('paper_wasp',-104,-56,8,3,13),('storm_fox',108,-84,10,3,13),('storm_fox',94,-62,9,3,14),('storm_fox',7,-122,8,2,14),('aello',0,-216,1,1,15)]
spd=lambda x,z:min(math.hypot(x-s[1],z-s[2])-s[3]*.8 for s in SP); near=lambda n,x,z:math.hypot(x-I_[n]['x'],z-I_[n]['z'])<I_[n]['r']*1.1
Vv=lambda x,z:math.hypot(x-TX,z-TZ)>20 or not near('nephele',x,z)
nst=lambda x,z:not near('stage',x,z) and not near('arrival',x,z)
print('sakura grove',M.scatter(26,['sakura_0','sakura_1','sakura_2'],lambda x,z:near('grove',x,z) and spd(x,z)>-1.5,2.6,(.95,1.35),road=2.4))
print('sakura',M.scatter(34,['sakura_0','sakura_1','sakura_2'],lambda x,z:nst(x,z) and Vv(x,z) and spd(x,z)>0,2.6,(.8,1.15),road=2.4))
print('green',M.scatter(22,['olive_0','olive_1','cypress_1'],lambda x,z:nst(x,z) and not near('grove',x,z) and Vv(x,z) and spd(x,z)>0,2.2,(.8,1.05),road=2.0))
M.scatter(130,['bush_a','bush_pink','bush_b','bush_pink'],lambda x,z:nst(x,z) and spd(x,z)>-3 and M.at(M.edge,x,z)<16,1.0,(.7,1.2))
ff=M.field(6,33); fk=M.field(22,34)
for ks,lo,hi in ((['lavender'],-9,-.3),(['poppy','daisy','daisy'],-.3,.5),(['daisy'],.5,9)): M.scatter(300,ks,lambda x,z:not near('stage',x,z) and M.at(ff,x,z)>.35 and lo<M.at(fk,x,z)<hi,.35,(.85,1.4),ob=False,road=.4)
M.scatter(60,['rock_s0','rock_s1'],lambda x,z:not near('stage',x,z) and M.at(M.edge,x,z)<6,.6,(.6,1.3),ob=False); M.scatter(16,['rock_m0','rock_m1'],lambda x,z:nst(x,z) and spd(x,z)>0 and M.at(M.edge,x,z)<7,1.6,(.6,.95),dy=-.3)
# ---------------- air: clouds between and below the isles, small rocks, balloons
g=np.random.default_rng(8)
for i in range(46):
    a=g.uniform(0,6.28); q=g.uniform(70,330); x,z=math.cos(a)*q*.9,-20+math.sin(a)*q; y=g.uniform(-14,34) if M.at(M.edge,x,z)<0 else g.uniform(-20,4); M.put(f'cloud_{i%3}',x,z,g.uniform(0,6.28),g.uniform(1.0,2.6)*(1.5 if q>200 else 1),y=y)
for x,z,y,k in ((-60,190,30,1.5),(64,176,26,1.8),(-150,120,38,1.6),(160,110,30,2.0),(70,-20,40,1.3),(-60,-10,38,1.5),(-50,-150,64,1.8),(62,-170,72,1.6)): M.put('cloud_0',x,z,x*.1,k,y=y)
for i in range(26):
    a=g.uniform(0,6.28); I0=I_[list(I_)[i%9]]; q=I0['r']*g.uniform(1.15,1.5); x,z=I0['x']+math.cos(a)*q,I0['z']+math.sin(a)*q
    if M.at(M.edge,x,z)<0 and all(math.hypot(x-(b[0]+(b[3]-b[0])*t),z-(b[1]+(b[4]-b[1])*t))>9 for b in M.bridges for t in (0,.25,.5,.75,1)): M.put('isle_bit',x,z,g.uniform(0,6),g.uniform(.6,1.5),y=I0['y']+g.uniform(-12,5))
for x,z,y,k in ((-34,176,58,1.0),(58,140,74,1.2),(150,90,70,1.1),(-150,10,86,1.0),(48,30,82,.9)): M.put('sky_balloon',x,z,x*.3,k,y=y)
# ---------------- markers
N=M.mark; N('PlayerSpawn','player_spawn',0,233,pi,{}); N('Entry_arrival','map_entry',0,233,pi,dict(entry_id='arrival')); N('Entry_shrine','map_entry',-42,131.5,.9,dict(entry_id='shrine'))
N('Portal_home','portal',0,239.5,pi,dict(to_map='akropolis',to_marker='temple')); N('Portal_palace','portal',PX,PZ,yawto(PX,PZ,-40,124)+.0,dict(to_map='eclipse_palace',to_marker='arrival'))
for k,x,z,tx,tz in (('elder_nimbus',-5.2,142.5,0,152),('trader_zephyra',10.6,140.2,2,147),('bellringer_io',-33.2,120.6,-24,121),('rival_kassandros_sky',-95,-70,-90,-60),('lykos_sky',-87.4,-86.4,-92,-78)): N('Npc_'+k,'npc_spawn',x,z,yawto(x,z,tx,tz),dict(npc_id=k))
for i,(k,x,z,q,c,l) in enumerate(SP): N(f'Spawn_{i:02d}_{k}','monster_spawn',x,z,0 if k!='aello' else 0,dict(monster_id=k,count=c,radius=float(q),level=l))
for k,(x,z,y) in S.items(): N('Stone_'+k,'aetherstone',x,z,y,dict(stone_id=k))
for k,x,z,q in (('nephele_tree',0,125,12),('wind_shrine',-34,122,9),('aello_stage',0,-184,14),('great_bell',-100,-74,10),('waterfall',-108,62,10)): N('Landmark_'+k,'landmark',x,z,0,dict(landmark_id=k,radius=float(q)))
M.spread('Bell','object_spawn',[(-34.5,129),(-94,30),(112,72),(28,2),(-112,-94)],lambda i:dict(object_id='wind_bell',count=1,radius=0.0)); M.spread('Shard','object_spawn',[(9,227),(-34,60),(140,30),(-26,-50),(118,-94),(*IS['i_high'],0,0)],lambda i:dict(object_id='star_shard',count=1,radius=0.0,**(dict(jump=True) if i==5 else {}))); M.spread('Bento','object_spawn',[(36,60),(88,34),(-130,54),(-34,-8)],lambda i:dict(object_id='cherry_bento',count=1,radius=0.0))
CH=[('tree',12,86,.4,0),('falls',-136,60,1.4,1),('grove',146,58,-1.6,0),('meadow',38,-34,-1.4,0),('i_shrine',*IS['i_shrine'],1.6,1),('i_grove',*IS['i_grove'],-2.0,2),('i_bells',*IS['i_bells'],1.2,2),('stage',21,-192,-2.6,2)]
for k,x,z,y,t in CH:
    if not k.startswith('i_') and k!='stage': x,z=M.snap(x,z,.8)
    N('Chest_'+k,'chest_spawn',x,z,y,dict(chest_id='sky_'+k,tier=t,**(dict(jump=True) if k.startswith('i_') else {})))
# community: seats round the elder tree and by the shrine, the hunting crag
N('Hunt_sky','hunt_spot',158,-24,yawto(158,-24,125,-50),dict(hunt_id='hunt_sky',radius=25.0))
for a in (62,118,200,340):
    x,z=TX+math.cos(math.radians(a))*22.5,TZ+math.sin(math.radians(a))*22.5
    if M.free((x,z,1.2,.6,0),.1): M.seat(x,z,math.atan2(math.cos(math.radians(a)),math.sin(math.radians(a))))
for x,z,n in ((3.5,143.5,3),(-9.5,146.5,4)): M.ring_of(x,z,n)
for x,z,tx,tz in ((-33.5,126.5,-40,124),(-3,152.8,0,120),(4,156.5,0,120)): M.soc('stand',x,z,yawto(x,z,tx,tz))
for i in range(14):   # old stones round the hunting ground
    a=2*pi*i/14; x,z=158+math.cos(a)*29.3,-24+math.sin(a)*29.3
    if M.free((x,z,1,1,0),0) or i%1==0:
        if math.hypot(x-b11[1][0],z-b11[1][1])>7: M.put('menhir_1' if i%3 else 'wind_horn',x,z,yawto(x,z,158,-24),1.0 if i%3 else .72,dy=-.1)
M.extra=dict(tree=[TX,TZ],stage=[0,-214,79],arena=[0,-214,26,1]); M.isle_meshes(); M.save('skylands.gd','skylands.tscn')
sh=np.where(M.H>VOID+1,1,0)[...,None]; C=np.array([150,190,230])*np.ones((M.NZ,M.NX,3)); 
for i,cc in enumerate(((225,212,205),(200,170,130),(240,245,252),(130,190,90))): C=np.where(sh>0,C*(1-M.sp[...,i:i+1])+np.array(cc)*M.sp[...,i:i+1],C)
im=Image.fromarray(np.clip(C,0,255).astype(np.uint8)).resize((M.NX*2,M.NZ*2)); from PIL import ImageDraw; d=ImageDraw.Draw(im); q=lambda x,z:(2*(x-M.X0),2*(z-M.Z0))
for o in M.OB: d.polygon([q(a,b) for a,b in M.corners(o)],outline=(70,40,60))
for s in SP: a=q(s[1]-s[3],s[2]-s[3]); b=q(s[1]+s[3],s[2]+s[3]); d.ellipse([*a,*b],outline=(255,0,0))
im.save('/tmp/sky.png')
