"""Vegetation kits from scanned plants (Poly Haven, CC0): crowns are clusters of cards that show the real leaves. python3 nature3.py [names]"""
import sys, numpy as np, math, json
from glb3 import *
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
pi=math.pi; BARK=20; WOOD=3; NPZ=SRC+'npz/'; INFO={}
hx=lambda s:np.array([(lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(s[i:i+2],16)/255) for i in (0,2,4)])
def parts(model,obj=''):
    z=np.load(NPZ+model+'.npz'); r=[]
    for k in z.files:
        if k.endswith('|V') and k.startswith(obj): o,m,_=k.split('|'); r.append((o,m,z[k],z[k[:-1]+'F'],z[k[:-1]+'U']))
    return r
norm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def frame(up,view): up=norm(up); r=norm(np.cross(up,view)); f=np.cross(r,up); return np.stack([r,up,f])
class Crown:
    def __init__(s,model,obj,leaf,twigs=(),scale=1.0,seed=1,cut=None):
        s.model=model; s.R=np.random.default_rng(seed); P=[p for p in parts(model,obj)]; s.L=[p for p in P if leaf(p[1])]; s.T=[p for p in P if p[1] in twigs]; s.tex={m:load_tex(model,m) for m in {p[1] for p in s.L+s.T}}
        s.tri=[(p[2][p[3]],p[4],p[1]) for p in s.L+s.T]; s.c=np.concatenate([t[0].mean(1) for t in s.tri[:len(s.L)]]); 
        if cut is not None: s.c=s.c[cut(s.c)]
    def clusters(s,K):
        q=s.c[s.R.choice(len(s.c),min(24000,len(s.c)),replace=False)]; C,l=kmeans2(q,K,iter=8,minit='++',seed=int(s.R.integers(1e6))); r=np.array([np.percentile(np.linalg.norm(q[l==i]-C[i],axis=1),88) if (l==i).sum()>3 else 0 for i in range(K)]); n=np.bincount(l,minlength=K); ok=(r>0)&(n>=np.median(n)*.18); return C[ok],r[ok],n[ok]
    def cards(s,C,r,n,centre,px=512,k=4,grow=1.25,name=None,cols=2):
        """draw k typical clusters"""
        o=np.argsort(-n/np.maximum(r,1e-3)**2); o=o[:max(k,len(o)//3)]; pick=s.R.choice(o,k,replace=False); out=[]; trees=[cKDTree(t[0].mean(1)) for t in s.tri]
        for j in pick:
            up=norm(C[j]-centre+[0,0,.35*np.linalg.norm(C[j]-centre)]); v=norm(np.cross(up,s.R.normal(size=3))); M=frame(up,v); h=np.median(r)*grow; cd=Card(px)
            for t,kd in zip(s.tri,trees):
                ix=kd.query_ball_point(C[j],h*1.05); 
                if len(ix): P=(t[0][ix]-C[j])@M.T; cd.draw(P,t[1][ix],s.tex[t[2]],-h,-h,2*h)
            out.append(cd.done())
        return save_leaf(name,out,cols)
def crown_mesh(m,mat,C,r,uv,centre,base,R,scale=1.0,two=2,grow=1.25,hi=None,ao_r=None,flat=.0,size=None):
    """cards on the clusters: normals bulge from the crown, light falls off inside"""
    lo,hi=C[:,2].min(),C[:,2].max(); ext=np.percentile(np.linalg.norm((C-centre)/np.array([1,1,.85]),axis=1),95)
    for c,q in zip(C,r):
        out=norm(c-base+[0,0,.35*np.linalg.norm(c-base)]); h=(size or np.median(r))*grow*np.clip(q/np.median(r),.75,1.5)*R.uniform(.92,1.12); d=np.linalg.norm((c-centre)/np.array([1,1,.85]))/ext; ao=np.clip(.30+.75*d**1.5,.25,1); rnd=R.random(); v=norm(np.cross(out,R.normal(size=3)))
        for t in range(two):
            a=t*pi/two+R.uniform(-.3,.3); w=v*np.cos(a)+np.cross(out,v)*np.sin(a); up=norm(out+R.normal(size=3)*.16); M=frame(up,w); fl=1 if R.random()<.5 else -1
            nr=lambda P:norm(norm(P-centre)*.62+norm(P-c)*.40+np.array([0,0,.22])); quad(m,mat,c*scale,M[0]*h*scale*fl,M[1]*h*scale,uv[R.integers(len(uv))],lambda P:nr(P/scale),(np.clip((c[2]-lo)/(hi-lo+1e-6),0,1)*.7+.3,rnd,.0,ao))
def bark_mesh(m,npz,scale,col,ao=None,zlo=None):
    z=np.load(NPZ+npz+'.npz'); V,F=z['V']*scale,z['F']; k=np.clip(V[:,2]/max(V[:,2].max()*.25,.1),0,1); m.solid(V,F,BARK,np.outer(.72+.35*k,col),ao=np.clip(.55+.45*k,0,1))
KIT={}
def kit(f): KIT[f.__name__]=f; return f
def done(name,m,col=[],ext=None): t=m.write(name); INFO[name]=dict(col=col,tris=t); print('KIT',name,t,flush=True)
@kit
def olive():
    c=Crown('island_tree_01','',lambda m:'leaves' in m,('island_tree_01_branches',),seed=3); base=np.array([0,0,1.6]); sc=1.18
    for i,K in enumerate((190,170,210)):
        C,r,n=c.clusters(K); cen=C.mean(0)-[0,0,.4]; 
        if i==0: uv=c.cards(C,r,n,cen,name='olive',grow=1.30); 
        m=Mesh(); bark_mesh(m,'d_isl_trunk',sc,hx('8d8271')); bark_mesh(m,'d_isl_br',sc,hx('7d7263')); crown_mesh(m,'Leaf_olive',C,r,uv,cen,base,c.R,sc,grow=1.34); done(f'olive_{i}',m)
    C,r,n=c.clusters(46); m=Mesh(); z=np.load(NPZ+'d_isl_trunk.npz'); bark_mesh(m,'d_isl_trunk',sc,hx('8d8271')); crown_mesh(m,'Leaf_olive',C,r,uv,cen,base,c.R,sc,grow=1.30); done('olive_far',m)
@kit
def plane():   # broad crown, big plaza tree; two leaf tints, the material decides green or autumn
    c=Crown('jacaranda_tree','',lambda m:'leaves' in m,('jacaranda_tree_branches',),seed=5); base=np.array([0,0,6.0]); 
    for i,(K,sc) in enumerate(((330,.50),(300,.44),(260,.36))):
        C,r,n=c.clusters(K); cen=C.mean(0)-[0,0,1.5]
        if i==0: uv=c.cards(C,r,n,cen,name='plane',grow=1.25)
        m=Mesh(); bark_mesh(m,'d_jac_trunk',sc,hx('8a7f70')); bark_mesh(m,'d_jac_br',sc,hx('70675a')); crown_mesh(m,'Leaf_plane',C,r,uv,cen,base,c.R,sc,grow=1.32); done(f'plane_{i}',m)
    C,r,n=c.clusters(64); m=Mesh(); bark_mesh(m,'d_jac_br',.46,hx('70675a')); crown_mesh(m,'Leaf_plane',C,r,uv,cen,base,c.R,.46,grow=1.30); done('plane_far',m)
@kit
def broad():   # slim green tree, also the leaves for ivy, hedges and vines
    c=Crown('tree_small_02','',lambda m:'leaves' in m,('tree_small_02_branches',),seed=7); C,r,n=c.clusters(150); cen=C.mean(0)-[0,0,.3]; uv=c.cards(C,r,n,cen,name='broad',grow=1.25); m=Mesh(); sc=1.25; bark_mesh(m,'d_small_trunk',sc,hx('6b5f50')); bark_mesh(m,'d_small_br',sc,hx('5f5447')); crown_mesh(m,'Leaf_broad',C,r,uv,cen,np.array([0,0,1.5]),c.R,sc,grow=1.32); done('ash_0',m)
    C,r,n=c.clusters(40); m=Mesh(); bark_mesh(m,'d_small_trunk',sc,hx('6b5f50')); crown_mesh(m,'Leaf_broad',C,r,uv,cen,np.array([0,0,1.5]),c.R,sc,grow=1.3); done('ash_far',m)
@kit
def bushes():
    c=Crown('searsia_burchellii','searsia_burchellii_medium',lambda m:'leaves' in m,('searsia_burchellii_twigs',),seed=9); C,r,n=c.clusters(110); C0=C.copy(); cen=np.array([C[:,0].mean(),C[:,1].mean(),.4]); off=np.array([cen[0],cen[1],0]); uv=c.cards(C,r,n,cen,name='bush',grow=1.25)
    m=Mesh(); crown_mesh(m,'Leaf_bush',C-off,r,uv,cen-off,cen-off,c.R,.50,grow=1.4); done('bush_a',m)
    m=Mesh(); crown_mesh(m,'Leaf_autumn',C-off,r,uv,cen-off,cen-off,c.R,.62,grow=1.4); done('bush_autumn',m)
    d=Crown('othonna_cerarioides','othonna_cerarioides_b',lambda m:'leaves' in m,(),seed=11); C,r,n=d.clusters(70); cen=np.array([C[:,0].mean(),C[:,1].mean(),.4]); off=np.array([cen[0],cen[1],0]); uv2=d.cards(C,r,n,cen,name='shrub',grow=1.3); m=Mesh(); crown_mesh(m,'Leaf_shrub',C-off,r,uv2,cen-off,cen-off,d.R,.72,grow=1.4); done('bush_b',m)
def conifer(seed,H,Rr,uv,far=False):
    R=np.random.default_rng(seed); m=Mesh(); V,F=tube([(0,0,-.3),(0,0,H*.3),(.04,.02,H*.7),(0,0,H*.98)],[Rr*.075+.05,Rr*.06+.03,Rr*.03,.015],6 if far else 9); m.solid(V,F,BARK,hx('5a4a3c'),ao=np.full(len(V),.8)); L=int(H/ (1.0 if far else .52)); cen=np.array([0,0,H*.40])
    for i in range(L):
        t=(i+.5)/L; z=H*(.10+.86*t); q=Rr*(1-t)**.80+.20; n=max(4,round((4.5 if far else 7)*(1-.35*t)))
        for k in range(n):
            a=2*pi*(k+.5*(i%2))/n+R.uniform(-.3,.3); l=q*R.uniform(.80,1.18); dr=-.36+.55*t+R.uniform(-.08,.08); d=norm(np.array([math.cos(a),math.sin(a),dr])); s=np.array([-math.sin(a),math.cos(a),0]); s=s*math.cos(.5*R.uniform(-1,1))+np.array([0,0,1])*math.sin(.35*R.uniform(-1,1)); c=np.array([0,0,z])+d*l*.52; w=l*(.62 if far else .52); u=norm(np.array([d[0]*.5,d[1]*.5,1.0])); ao=.45+.5*t
            u0,v0,u1,v1=uv[R.integers(len(uv))]; P=np.array([c-d*l*.55-s*w,c-d*l*.55+s*w,c+d*l*.55+s*w,c+d*l*.55-s*w]); P[2:,2]-=l*.10; N=np.array([norm(u*.9-s*.35),norm(u*.9+s*.35),norm(u*.6+s*.4+d*.5),norm(u*.6-s*.4+d*.5)]); m.add('Leaf_pine',P,N,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],[(.45+.55*t,R.random(),.3,ao*.6)]*2+[(.45+.55*t,R.random(),.0,min(1,ao+.3))]*2,[(0,1,2),(0,2,3)])
    for a in (0,pi/2): quad(m,'Leaf_pine',np.array([0,0,H*.97]),np.array([math.cos(a),math.sin(a),0])*.42,np.array([0,0,.75]),uv[0],lambda P:norm(P-cen),(1,.5,0,1))
    return m
@kit
def pines():
    P=[p for p in parts('fir_sapling','fir_sapling_a')]+[]; tex={p[1]:load_tex('fir_sapling',p[1]) for p in P}; out=[]
    for j,(o,rot) in enumerate((('fir_sapling_a',.4),('fir_sapling_a',2.3),('fir_sapling_b',1.2),('fir_sapling_b',3.6))):   # a whole sapling seen from the side stands in for one bough
        Q=parts('fir_sapling',o); al=np.concatenate([q[2] for q in Q]); z0,z1=al[:,2].min(),al[:,2].max(); h=(z1-z0)/2*1.02; M=frame(np.array([0,0,1.]),np.array([math.cos(rot),math.sin(rot),0])); cd=Card(512)
        for q in Q: T=(q[2]-[0,0,(z0+z1)/2])@M.T; cd.draw(T[q[3]],q[4],tex[q[1]],-h,-h,2*h)
        out.append(cd.done())
    uv=save_leaf('pine',out)
    for n,(s,H,Rr) in dict(pine_0=(220,11.,2.7),pine_1=(221,8.,2.3),pine_2=(222,14.,3.1)).items(): done(n,conifer(s,H,Rr,uv))
    done('pine_far',conifer(220,11.,2.8,uv,True))
@kit
def cypress():
    """dense dark flames: cards from young pine shoots"""
    Q=[]; out=[]; R=np.random.default_rng(4)
    for j,o in enumerate(('pine_sapling_small_a','pine_sapling_small_b','pine_sapling_small_c','pine_sapling_small_a')):
        Q=parts('pine_sapling_small',o); al=np.concatenate([q[2] for q in Q]); z0,z1=al[:,2].min(),al[:,2].max(); h=(z1-z0)/2; cd=Card(512); M=frame(np.array([0,0,1.]),np.array([math.cos(j*1.3),math.sin(j*1.3),0]))
        for q in Q:
            for dx,dz,sc in ((0,0,1),(-.26,-.16,.8),(.27,-.22,.78),(.02,-.40,.9),(-.12,.12,.7),(.13,.02,.75),(-.38,-.42,.6),(.38,-.45,.6)): T=((q[2]-[0,0,(z0+z1)/2])@M.T)*[1.15*sc,sc,.6]+[dx*h*1.6,dz*h,dx*.1]; cd.draw(T[q[3]],q[4],load_tex('pine_sapling_small',q[1]),-h,-h,2*h)
        out.append(cd.done())
    uv=save_leaf('cypress',out)
    def tree(seed,H,far=False):
        R=np.random.default_rng(seed); m=Mesh(); V,F=tube([(0,0,-.2),(0,0,1.3),(0,0,H*.8)],[.17,.13,.04],7); m.solid(V,F,BARK,hx('6a5a4a'),ao=np.full(len(V),.6)); n=26 if far else 120; rz=lambda t:1.0*(math.sin(pi*min(1,.12+t*.88))**.7)*(1-.30*t)+.03
        for i in range(n):
            t=(i+.5)/n; z=.35+t*(H-1.0); a=i*2.39996+R.uniform(-.2,.2); s=(.95 if far else .58)*(1-.30*t)*R.uniform(.85,1.2); q=rz(t)*R.uniform(.45,.80); d=np.array([math.cos(a),math.sin(a),0]); c=d*q+[0,0,z]; up=norm(np.array([d[0]*.20,d[1]*.20,1.])); sd=norm(np.cross(up,d)); quad(m,'Leaf_cypress',c,sd*s*.85,up*s*1.35,uv[R.integers(4)],lambda P:norm(np.array([P[:,0],P[:,1],np.full(4,.30)]).T),(.35+.65*t,R.random(),.6,.55+.45*min(1,q/rz(t)/.8)))
        for a in (0,pi/2): quad(m,'Leaf_cypress',np.array([0,0,H-.35]),np.array([math.cos(a),math.sin(a),0])*.28,np.array([0,0,.65]),uv[0],lambda P:norm(np.array([P[:,0],P[:,1],np.full(4,.6)]).T),(1,.5,.5,1))
        return m
    done('cypress_0',tree(1,9.5)); done('cypress_1',tree(2,7.2)); done('cypress_far',tree(3,9.2,True))
# ---------------------------------------------------------------- small things
def side(objs,px=512,w=None,tile=1,rs=(0.,),recol=None):
    """side view of several plants standing next to each other: [(model,obj,x,scale,turn)]"""
    cd=Card(px); w=w or 1.0
    for model,obj,x,sc,turn in objs:
        for q in parts(model,obj):
            c,s=math.cos(turn),math.sin(turn); T=np.stack([q[2][:,0]*c-q[2][:,1]*s,q[2][:,2],-(q[2][:,0]*s+q[2][:,1]*c)],1); T=T-[np.median(T[:,0]),max(T[:,1].min(),-.02),0]; T=T*sc+[x,0,np.random.default_rng(int(abs(x)*1e4)).uniform(-.2,.2)]; cd.draw(T[q[3]],q[4],load_tex(model,q[1]),-w/2,-.012*w,w)
    return cd
def grass_cards():
    R=np.random.default_rng(12); out=[]; A=['large_a','large_b','large_c','mid_a','mid_b','mid_c']; T=['tall_a','tall_b','tall_c']; B=['a','b','c','d','e']
    for k in range(4):
        L=[]
        if k<2:   # thick meadow tufts
            for i in range(15): x=R.normal(0,.155); L.append(('grass_medium_01','grass_medium_01_'+A[R.integers(6)],x,R.uniform(.9,1.9)*(1.15-abs(x)*1.4),R.uniform(0,6)))
            for i in range(9): x=R.normal(0,.12); L.append(('grass_medium_01','grass_medium_01_'+T[R.integers(3)],x,R.uniform(1.0,1.75),R.uniform(0,6)))
        else:   # wilder, drier, longer
            for i in range(9): x=R.normal(0,.12); L.append(('grass_medium_02','grass_medium_02_'+B[R.integers(5)],x,R.uniform(1.0,1.7),R.uniform(0,6)))
            for i in range(8): x=R.normal(0,.16); L.append(('grass_medium_01','grass_medium_01_'+A[R.integers(6)],x,R.uniform(.8,1.4),R.uniform(0,6)))
        out.append(side(L,512,.60).done())
    even=[]
    for c,nr in out:   # every card equally bright, the shader gives the colour
        L_=(c[...,:3]**2.2)@np.array([.3,.6,.1]); m_=c[...,3]>.3; k_=.17/L_[m_].mean(); g_=np.clip(L_*k_,.035,.55)[...,None]; rgb=np.clip((c[...,:3]**2.2)*k_,0,1)*.6+g_*.4; c=c.copy(); c[...,:3]=np.clip(rgb,0,1)**(1/2.2); c[...,3]=np.clip(c[...,3]/1.35*1.1,0,1); even.append((c,nr))
    return save_leaf('grass',even)
@kit
def grass():
    uv=grass_cards()
    for name,n,w,h,seed in (('grass_clump',4,.46,.46,1),('grass_far',2,.72,.56,2)):
        R=np.random.default_rng(seed); m=Mesh()
        for k in range(n): a=pi*k/n+R.uniform(-.25,.25); r=np.array([math.cos(a),math.sin(a),0]); o=np.array([R.uniform(-.10,.10),R.uniform(-.10,.10),0]); f=np.cross(r,[0,0,1])*R.uniform(-.16,.16); u0,v0,u1,v1=uv[(k+seed)%4]; V=np.array([o-r*w,o+r*w,o+r*w+[0,0,h*2]+f,o-r*w+[0,0,h*2]+f]); V[:,2]-=.03; g=R.random(); m.add('Grass',V,[0,0,1],[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],[(0,g,0),(0,g,0),(1,g,0),(1,g,0)],[(0,1,2),(0,2,3)])
        done(name,m)
def flowercard(kind,seed,px=512,w=.62):
    """stems, leaves and blossoms of our own, drawn as geometry"""
    R=np.random.default_rng(seed); cd=Card(px); T=[];C=[]
    def tri(a,b,c,col): T.append((a,b,c)); C.append(np.sqrt(np.clip(col,0,1)))
    def ribbon(p,wd,col):
        for i in range(len(p)-1): a,b=p[i],p[i+1]; s=np.array([wd*(1-i/len(p)*.5),0,0]); tri(a-s,a+s,b+s,col); tri(a-s,b+s,b-s,col)
    P=dict(poppy=(15,hx('b3190b'),4,.036),daisy=(24,hx('e6e2d6'),13,.019),lavender=(34,hx('5b4a86'),0,.012),heather=(46,hx('7a3f63'),0,.010),wild=(20,hx('d6a21c'),8,.017))[kind]
    for i in range(P[0]*3):   # leaves at the foot
        x=R.normal(0,w*.20); h=R.uniform(.06,.20); l=R.normal(0,.05); g=hx('4c5a26')*R.uniform(.6,1.2); ribbon([np.array([x,0,R.uniform(-.1,.1)]),np.array([x+l*.4,h*.6,0]),np.array([x+l,h,0])],.006,g)
    for i in range(P[0]):
        x=R.normal(0,w*.20); H=R.uniform(.22,.50)*(1 if kind!='heather' else .75); l=R.normal(0,.07); z=R.uniform(-.1,.1); top=np.array([x+l,H,z]); g=hx('56632c')*R.uniform(.7,1.1); ribbon([np.array([x,0,z]),np.array([x+l*.25,H*.5,z]),top],.0028,g); col=P[1]*R.uniform(.75,1.15)
        if P[2]:
            n=P[2]; r=P[3]*R.uniform(.8,1.2); tilt=R.uniform(.25,1.0); e1=np.array([1,0,.0]); e2=np.array([0,tilt,math.sqrt(1-min(tilt*tilt,.99))]); wd=1.15 if kind=='poppy' else .30
            for k in range(n):
                a=2*pi*k/n+R.uniform(-.1,.1); d=e1*math.cos(a)+e2*math.sin(a); s=-e1*math.sin(a)+e2*math.cos(a); q=[top+d*r*.10+[0,0,.002],top+d*r*.55+s*r*wd*.55,top+d*r+s*r*wd*.30,top+d*r-s*r*wd*.30,top+d*r*.55-s*r*wd*.55]; sh=col*R.uniform(.75,1.1)
                for j in range(1,4): tri(q[0],q[j],q[j+1],sh)
            c=hx('1d1710') if kind=='poppy' else hx('c98d10'); r2=r*(.24 if kind!='daisy' else .33)
            for k in range(8): a,b=2*pi*k/8,2*pi*(k+1)/8; tri(top+[0,0,.03],top+(e1*math.cos(a)+e2*math.sin(a))*r2+[0,0,.03],top+(e1*math.cos(b)+e2*math.sin(b))*r2+[0,0,.03],c)
        else:
            for j in range(26 if kind=='lavender' else 20):
                t=j/26; y=H*(.60+.42*t) if kind=='lavender' else H*(.35+.65*t); q=np.array([x+l*(y/H)**2+R.normal(0,.008*(1.2-t)),y,z+.01]); s=P[3]*R.uniform(.5,1.0)*(1.2-t*.6); c=col*R.uniform(.6,1.5); tri(q+[-s,-s*.6,0],q+[s,-s*.6,0],q+[0,s,0],c); tri(q+[-s,s*.4,0],q+[0,-s,0],q+[s,s*.4,0],c)
    cd.draw(np.array(T),np.array(C),None,-w/2,-.005,w); return cd.done()
@kit
def flowers():
    for k,sd in (('poppy',3),('daisy',4),('lavender',5),('heather',6),('wild',7)):
        uv=save_leaf(k,[flowercard(k,sd*10+j) for j in range(4)]); m=Mesh(); R=np.random.default_rng(sd); w=.34; h=.34
        for q in range(5): a=pi*q/5+R.uniform(-.2,.2); r=np.array([math.cos(a),math.sin(a),0]); quad(m,'Leaf_'+k,np.array([R.uniform(-.16,.16),R.uniform(-.16,.16),h-.02]),r*w,np.array([R.uniform(-.05,.05),R.uniform(-.05,.05),h]),uv[q%4],lambda P:norm(np.array([P[:,0]*.4,P[:,1]*.4,np.ones(4)]).T),(.9,R.random(),.0,.9))
        done(k,m)
@kit
def ferns():
    for i,o in enumerate(('fern_02_a','fern_02_d')):
        m=Mesh(); tex=load_tex('fern_02','fern_02'); p=parts('fern_02',o)[0]; V=p[2]-[p[2][:,0].mean(),p[2][:,1].mean(),0]; T=V[p[3]].reshape(-1,3); U=p[4].reshape(-1,2); m.add('Leaf_fern',T*1.5,norm(np.stack([T[:,0],T[:,1],np.full(len(T),.35)],1)),np.stack([U[:,0],1-U[:,1]],1),(.8,.5+.3*i,.0,.9),np.arange(len(T)).reshape(-1,3)); done(f'fern_{i}',m)
    a=load_tex('fern_02','fern_02'); Image.fromarray(a,'RGBA').save(OUT+'leaf_fern.png'); Image.fromarray(np.full((8,8,4),[128,128,255,255],np.uint8),'RGBA').save(OUT+'leaf_fern_n.png')
@kit
def palms():
    """date palms: fronds of real leaflets drawn once, bent along the rib"""
    out=[]; R=np.random.default_rng(8)
    for j in range(2):
        cd=Card(1024,2); T=[];C=[]; L=1.0
        for i in range(74):
            t=.04+.95*i/74; 
            for s in (-1,1):
                y=t*L; l=.235*math.sin(pi*min(1,.10+t*.86))**.6*R.uniform(.85,1.08); a=.95-.45*t+R.uniform(-.09,.09); p=np.array([0,y,0]); e=p+np.array([s*math.sin(a)*l,math.cos(a)*l,-.05*R.random()]); w=.0085; m_=(p+e)/2+np.array([0,-.004,.01]); d=norm(e-p); q=np.array([-d[1],d[0],0])*w; col=np.sqrt(hx('5f6b2a')*R.uniform(.65,1.25)*(1 if R.random()>.12 else 1.6)*np.array([1,1,.8])); T+= [(p-q*.6,p+q*.6,m_+q),(p-q*.6,m_+q,m_-q),(m_-q,m_+q,e)]; C+=[col,col,col*.92]
        for i in range(20): a,b=i/20,(i+1)/20; wa,wb=.011*(1-a)+.002,.011*(1-b)+.002; col=np.sqrt(hx('8a7a42')); T+=[((-wa,a,.03),(wa,a,.03),(wb,b,.03)),((-wa,a,.03),(wb,b,.03),(-wb,b,.03))]; C+=[col,col]
        cd.draw(np.array(T,float),np.array(C),None,-.5,0,1.0); out.append(cd.done())
    uv=save_leaf('palm',out)
    def palm(seed,H,lean,n=30,far=False):
        R=np.random.default_rng(seed); m=Mesh(); a0=R.uniform(0,6.3); pts=[np.array([math.cos(a0)*lean*(t**1.7),math.sin(a0)*lean*(t**1.7),-.3+t*(H+.3)]) for t in np.linspace(0,1,5 if far else 14)]; V,F=tube(pts,[.20+.10*(1-t)**6-.03*t for t in np.linspace(0,1,len(pts))],6 if far else 11,(None if far else lambda a,i:1+.05*(i%2))); zz=np.linspace(0,1,len(pts)).repeat(6 if far else 11); m.solid(V,F,BARK,np.outer(.8+.3*zz,hx('8a7a66')),ao=np.clip(.6+.4*zz,0,1)); top=pts[-1]
        for i in range(n):
            a=i*2.39996; t=i/n; el=1.25-1.75*t**.9+R.uniform(-.1,.1); L=R.uniform(2.5,3.2)*(.8 if t<.15 else 1); seg=3 if far else 6; w=L*.23; d=np.array([math.cos(a),math.sin(a),0]); s=np.array([-math.sin(a),math.cos(a),0]); p=top.copy(); an=el; P=[]; u0,v0,u1,v1=uv[i%2]; xs=(u0*.5+u1*.5-.25*(u1-u0)*2*.96,u0*.5+u1*.5+.25*(u1-u0)*2*.96)
            for k in range(seg+1): P.append((p.copy(),d*math.cos(an)+np.array([0,0,1])*math.sin(an))); p=p+(d*math.cos(an)+np.array([0,0,1])*math.sin(an))*L/seg; an-=(.95+.35*t)/seg
            VV=[];NN=[];UU=[];CC=[];FF=[]
            for k,(q,dr) in enumerate(P):
                nn=norm(np.cross(s,dr)); nn=nn if nn[2]>0 else -nn; vv=v1+(v0-v1)*k/seg; fold=.34*w*2
                for x,off,hh in ((xs[0],-1,-1),((xs[0]+xs[1])/2,0,0),(xs[1],1,-1)): VV.append(q+s*off*w*2*.92-nn*(fold if hh else 0)*.55); NN.append(norm(nn+s*off*.5+norm(q-top+[0,0,.5])*.4)); UU.append((x,vv)); CC.append((.55+.45*(1-t),R.random()*.3+.35*(t>.8),.2,.55+.45*min(1,k/2)))
                if k: b=(k-1)*3; FF+=[(b,b+1,b+4),(b,b+4,b+3),(b+1,b+2,b+5),(b+1,b+5,b+4)]
            m.add('Leaf_palm',VV,NN,UU,CC,FF)
        for i in range(0 if far else 26): a=R.uniform(0,6.3); e=R.uniform(-1.4,-.6); d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]); V,F=tube([top-[0,0,.15],top+d*.35,top+d*.55-[0,0,.15]],[.05,.035,.02],4); m.solid(V,F,WOOD,hx('7a6a48'),ao=np.full(len(V),.6))
        return m
    for n,(s,H,l) in dict(palm_0=(1,7.5,1.4),palm_1=(2,5.6,.8),palm_2=(3,9.2,2.2)).items(): done(n,palm(s,H,l))
    done('palm_far',palm(1,7.5,1.4,16,True)); done('palm_young',palm(5,.35,.0,13))
@kit
def ivy():
    """wall growth and hanging greens, used by the houses: one tall patch, one low mat, one hedge"""
    R=np.random.default_rng(3); uv=[((i%2)/2+.002,(i//2)/2+.002,(i%2+1)/2-.002,(i//2+1)/2-.002) for i in range(4)]
    for name,w,h,n in (('ivy_wall',2.6,4.6,120),('ivy_low',3.0,1.3,60)):
        m=Mesh()
        for i in range(n): z=h*R.random()**1.35; x=R.normal(0,w*.20*(1.15-.55*z/h)); s=R.uniform(.20,.36); a=R.uniform(-.9,.9); t=R.uniform(-.35,.35); y=-R.uniform(.02,.16); quad(m,'Leaf_ivy',np.array([x,y,z+.05]),np.array([math.cos(a),-t*.6,math.sin(a)])*s,np.array([-math.sin(a),-.30,math.cos(a)])*s,uv[R.integers(4)],lambda P:norm(np.stack([(P[:,0]-x)*1.2,np.full(4,-1.0),np.full(4,.45)],1)),(.5+.5*z/h,R.random(),.4,.55+.45*R.random()))
        done(name,m)
if __name__=='__main__':
    a=sys.argv[1:] or list(KIT); p=HERE+'/out3/nature.json'; old=json.load(open(p)) if os.path.exists(p) else {}
    for k in a: KIT[k]()
    old.update(INFO); json.dump(old,open(p,'w'))
