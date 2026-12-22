"""The Akropolis score. One hand-written theme (A and B part), re-harmonised for every place. python3 tools/audio/score.py [name]"""
import numpy as np, wave, subprocess, os, sys, re
SR=44100; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/sfx/'); rng=np.random.default_rng(3)
N={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def mid(s): m=re.match(r'([A-G]#?)(\d)',s); return N[m[1]]+12*(int(m[2])+1)
hz=lambda m:440*2**((m-69)/12)
A="""D5:2 B4:1 D5:1 A5:2 G5:1 F#5:1 | E5:3 C#5:1 E5:2 A5:2 | F#5:2 E5:1 C#5:1 A4:2 C#5:2 | D5:6 r:1 A4:1 |
B4:2 D5:1 B4:1 G5:2 F#5:1 D5:1 | E5:2 F#5:1 G5:1 F#5:2 E5:2 | F#5:3 D5:1 A4:2 D5:2 | E5:1 D5:5 r:2"""
B="""A5:2 B5:1 A5:1 G5:2 D5:2 | A5:2 C#6:1 B5:1 A5:2 E5:2 | F#5:1 A5:1 C#6:2 B5:2 A5:2 | B5:4 A5:1 F#5:1 D5:2 |
G5:2 A5:1 B5:1 D6:2 B5:2 | C#6:2 B5:1 A5:1 E5:2 A5:2 | B5:3 A5:1 F#5:2 A5:2 | A5:6 r:2"""
def tune(s): 
    o=[];t=0
    for w in s.replace('|',' ').split():
        n,d=w.split(':'); d=int(d)
        if n!='r': o.append((t,mid(n),d))
        t+=d
    return o
CH={'G':[43,59,62,67],'A':[45,61,64,69],'F#m':[42,57,61,66],'Bm':[47,59,62,66],'D':[38,57,62,66],'Em':[40,59,64,67],'F#':[42,58,61,66],'Gm7':[43,58,62,65],'Asus':[45,59,64,69],'Cmaj':[36,55,60,64],'B':[47,59,63,66]}
ROYAL=['G','A','F#m','Bm','G','A','D','D']; CHOR=['G','A','F#m','Bm','G','A','Bm','Asus']; DARK=['Bm','G','D','A','Bm','G','Em','F#']; DARKB=['G','A','Bm','Bm','Em','F#','Bm','F#']; DREAM=['G','D','Em','A','G','D','G','A']
def env(n,a,d,s,r):
    e=np.ones(n); a=max(1,int(a*SR)); e[:a]=np.linspace(0,1,a)[:n]; t=np.arange(n)/SR; e*=s+(1-s)*np.exp(-t/d); r=min(n,int(r*SR)); e[-r:]*=np.linspace(1,0,r); return e
def saw(f,t,k=14): 
    k=max(1,min(k,int(9000/f))); return sum(np.sin(2*np.pi*f*i*t)/i for i in range(1,k+1))*.6
_c={}
def note(inst,m,sec):
    key=(inst,m,round(sec,3))
    if key in _c: return _c[key]
    f=hz(m); n=int(SR*(sec+{'pluck':.9,'piano':1.2,'bell':1.6,'pad':.5,'str':.35}.get(inst,.08))); t=np.arange(n)/SR
    if inst=='lead': v=1+.0045*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.25); p=np.cumsum(f*v)/SR; x=sum(np.sin(2*np.pi*p*i)/i**1.15 for i in range(1,min(12,int(8000/f))+1))+.35*sum(np.sin(2*np.pi*p*1.005*i)/i for i in (1,3,5)); x*=env(n,.012,.35,.62,.07)
    elif inst=='flute': v=1+.006*np.sin(2*np.pi*5*t)*np.minimum(1,t/.3); p=np.cumsum(f*v)/SR; x=np.sin(2*np.pi*p)+.28*np.sin(4*np.pi*p)+.08*np.sin(6*np.pi*p)+.05*rng.normal(0,1,n)*np.exp(-t/.05); x*=env(n,.05,.5,.8,.1)
    elif inst=='piano': x=sum(np.sin(2*np.pi*f*i*(1+.0004*i*i)*t)*np.exp(-t*(1.6+i*1.1))/i**1.25 for i in range(1,min(9,int(9000/f))+1)); x*=env(n,.003,9,1,.1)
    elif inst=='pluck': x=sum(np.sin(2*np.pi*f*i*t)*np.exp(-t*(3+i*2.4))/i for i in range(1,min(10,int(9000/f))+1)); x*=env(n,.002,9,1,.05)
    elif inst=='bell': x=sum(np.sin(2*np.pi*f*i*t)*np.exp(-t*d)*g for i,d,g in((1,2.2,1),(2.76,4,.5),(5.4,7,.25))); x*=env(n,.002,9,1,.1)
    elif inst=='pad': x=sum(saw(f*d,t,6) for d in(.996,1,1.0045))*env(n,.35,9,1,.45)*.4
    elif inst=='str': x=sum(saw(f*d*(1),t,10) for d in(.997,1.003))*env(n,.09,1.2,.75,.3)*.55
    elif inst=='bass': x=np.tanh(1.6*(np.sin(2*np.pi*f*t)+.5*saw(f,t,7)))*env(n,.004,.28,.55,.04)
    elif inst=='gtr': x=np.tanh(3.2*(saw(f,t,10)+saw(f*1.498,t,8)+.5*saw(f*2.003,t,5)))*env(n,.004,.5,.7,.03)*.5
    _c[key]=x; return x
T_=lambda d:np.arange(int(SR*d))/SR
def hp(x,k): X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X*(f/k)**2/(1+(f/k)**2),len(x))
def drum(k):
    if ('d',k) in _c: return _c['d',k]
    if k=='k': t=T_(.32); x=np.sin(2*np.pi*np.cumsum(46+130*np.exp(-t/.03))/SR)*np.exp(-t/.11)*1.3
    if k=='s': t=T_(.26); x=.8*hp(rng.normal(0,.5,len(t)),1400)*np.exp(-t/.075)+.7*np.sin(2*np.pi*190*t)*np.exp(-t/.05)
    if k=='h': t=T_(.07); x=hp(rng.normal(0,.4,len(t)),7500)*np.exp(-t/.018)
    if k=='o': t=T_(.35); x=hp(rng.normal(0,.35,len(t)),6500)*np.exp(-t/.11)
    if k=='c': t=T_(1.8); x=hp(rng.normal(0,.45,len(t)),3500)*np.exp(-t/.5)
    if k=='t': t=T_(.4); x=np.sin(2*np.pi*np.cumsum(80+90*np.exp(-t/.05))/SR)*np.exp(-t/.13)
    if k=='w': t=T_(.06); x=np.sin(2*np.pi*1900*t)*np.exp(-t/.012)*.6
    _c['d',k]=x; return x
BEATS={'rock':{'k':[0,3,8,10],'s':[4,12],'h':range(0,16,2)},'drive':{'k':[0,2,6,8,10,14],'s':[4,12],'h':range(0,16,2),'o':[14]},'soft':{'k':[0,10],'w':[4,12],'h':range(2,16,4)},'march':{'t':[0,6,8,14],'s':[4,12,13,15]},'none':{}}
class Song:
    def __init__(s,bpm,bars,beats=4): s.e=60/bpm/2; s.per=beats*2; s.n=int(SR*s.e*s.per*bars); s.L=np.zeros(s.n); s.R=np.zeros(s.n); s.W=np.zeros(s.n)
    def put(s,x,t,g,pan=.5,wet=.25):
        i=(int(t*SR)+np.arange(len(x)))%s.n; np.add.at(s.L,i,x*g*np.sqrt(1-pan)*1.4); np.add.at(s.R,i,x*g*np.sqrt(pan)*1.4); np.add.at(s.W,i,x*g*wet)
    def mel(s,inst,tn,bar,g,tr=0,pan=.5,wet=.35,stretch=1):
        for t,m,d in tn: s.put(note(inst,m+tr,d*s.e*stretch*.96),(bar*s.per+t*stretch)*s.e+rng.normal(0,.003),g,pan,wet)
    def chords(s,prog,bar,style,g,tr=0):
        for b,c in enumerate(prog):
            r,*u=[x+tr for x in CH[c]]; t0=(bar+b)*s.per*s.e; full=s.per*s.e
            if style=='pad': [s.put(note('pad',m,full),t0,g,.2+.3*i,.5) for i,m in enumerate(u)]
            if style=='str': [s.put(note('str',m+12,full*.98),t0,g,.25+.25*i,.5) for i,m in enumerate(u)]
            if style=='arp': [s.put(note('pluck',(u+[u[0]+12])[[0,1,2,3,2,1,2,1][k%8]]+12,s.e),t0+k*s.e,g,.7,.35) for k in range(s.per)]
            if style=='piano':
                for k in range(0,s.per,2): [s.put(note('piano',m,s.e*2),t0+k*s.e+i*.006,g*(1 if k%4==0 else .7),.35,.3) for i,m in enumerate(u)]
                s.put(note('piano',r,full),t0,g*1.3,.4,.3)
            if style=='bass8': [s.put(note('bass',r-(0 if r>43 else 0)+(12 if k%8==7 else 0),s.e*.9),t0+k*s.e,g,.5,.03) for k in range(s.per)]
            if style=='bass2': [s.put(note('bass',r,s.e*3.6),t0+k*s.e,g,.5,.05) for k in range(0,s.per,4)]
            if style=='gtr': [s.put(note('gtr',r+12,s.e*l),t0+k*s.e,g,p,.1) for k,l in((0,2.8),(3,2.8),(6,1.8)) for p in(.12,.88)]
            if style=='waltz':
                s.put(note('bass',r,s.e*2),t0,g*1.2,.5,.1); [s.put(note('pluck',m+12,s.e*1.5),t0+k*s.e,g,.6,.4) for k in(2,4) for m in u]
            if style=='bells': [s.put(note('bell',u[i%3]+24,s.e),t0+k*s.e,g*(.7+.3*rng.random()),.2+.6*rng.random(),.7) for i,k in enumerate(range(0,s.per,3))]
    def beat(s,name,bar,bars,g=.5,fill=True):
        for b in range(bars):
            for k,ps in BEATS[name].items():
                for p in ps: s.put(drum(k),((bar+b)*s.per+p/2)*s.e,g*{'k':1.1,'s':.8,'h':.35,'o':.35,'w':.5,'t':1}[k],{'h':.62,'o':.62,'t':.4}.get(k,.5),.08)
            if fill and b%8==7: [s.put(drum('t' if q%2 else 's'),((bar+b)*s.per+(10+q)/2)*s.e,g*.6,.3+.1*q,.15) for q in range(5)]
        if bars: s.put(drum('c'),bar*s.per*s.e,g*.5,.5,.4)
    def out(s,name,room=1.4,drive=1.3):
        t=T_(room*2.2); ir=[hp(rng.normal(0,1,len(t)),250)*np.exp(-t/(room*.42)) for _ in range(2)]
        for ch,i in((s.L,ir[0]),(s.R,ir[1])):
            i=i/np.sqrt((i**2).sum()); ch+=.75*np.fft.irfft(np.fft.rfft(s.W)*np.fft.rfft(i[:s.n],s.n),s.n)
        x=np.stack([s.L,s.R]); x=np.tanh(x/np.percentile(np.abs(x),99.7)*drive*.75)*.5; p='/tmp/m_%s.wav'%name
        with wave.open(p,'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.T*32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-c:a','libvorbis','-q:a','4',OUT+'music_%s.ogg'%name],check=True); _c.clear(); print(name,round(s.n/SR),'s')
a,b=tune(A),tune(B); half=lambda t:[(x*1,m,d) for x,m,d in t]
def title():
    s=Song(152,40)
    s.chords(ROYAL,0,'piano',.22); s.chords(ROYAL,0,'pad',.10); s.mel('piano',a,0,.42)
    for r0 in(8,24):
        s.beat('rock' if r0==8 else 'drive',r0,16,.55); s.chords(ROYAL,r0,'gtr',.15); s.chords(ROYAL,r0,'bass8',.34); s.chords(ROYAL,r0,'arp',.09); s.mel('lead',a,r0,.26); s.mel('str',a,r0,.10,12)
        s.chords(CHOR,r0+8,'gtr',.17); s.chords(CHOR,r0+8,'bass8',.36); s.chords(CHOR,r0+8,'str',.12); s.mel('lead',b,r0+8,.30); s.mel('bell',b,r0+8,.07,12)
    s.out('title')
def city():
    s=Song(104,32)
    for r0,m,i in((0,a,'flute'),(8,a,'flute'),(16,b,'flute'),(24,a,'piano')):
        p=CHOR if m is b else ROYAL; s.chords(p,r0,'piano',.17); s.chords(p,r0,'bass2',.22); s.beat('soft',r0,8,.30,False)
        if r0: s.chords(p,r0,'arp',.09)
        if r0>8: s.chords(p,r0,'str',.07)
        s.mel(i,m,r0,.34 if i=='flute' else .4,-12 if m is b else 0)
    s.out('city',1.2)
def groves():
    s=Song(124,32)
    for r0,m in((0,None),(8,a),(16,b),(24,a)):
        p=CHOR if m is b else ROYAL; s.chords(p,r0,'arp',.15,-2); s.chords(p,r0,'bass2',.28,-2); s.beat('soft' if r0<8 else 'rock',r0,8,.32); s.chords(p,r0,'pad',.08,-2)
        if m: s.mel('flute' if r0==8 else 'lead',m,r0,.30 if r0==8 else .20,-2); s.mel('str',m,r0,.09,-2)
    s.out('groves')
def pass_():
    s=Song(76,16)
    for r0,m in((0,a),(8,b)): s.chords(DREAM,r0,'pad',.13,-3); s.chords(DREAM,r0,'bells',.07,-3); s.mel('piano',m,r0,.34,-3-(12 if m is b else 0),wet=.7); s.chords(DREAM,r0,'bass2',.15,-3)
    s.out('pass',2.6,1.1)
def sky():
    s=Song(116,32)
    for r0,m,i in((0,None,''),(8,a,'bell'),(16,b,'lead'),(24,a,'flute')):
        p=DREAM if r0<16 else (CHOR if m is b else ROYAL); s.chords(p,r0,'arp',.14,2); s.chords(p,r0,'pad',.12,2); s.chords(p,r0,'bells',.05,2)
        if r0: s.beat('soft' if r0==8 else 'rock',r0,8,.33); s.chords(p,r0,'bass2',.27,2)
        if m: s.mel(i,m,r0,{'bell':.2,'lead':.22,'flute':.32}[i],2,wet=.6); s.chords(p,r0,'str',.07,2)
    s.out('sky',2.0)
def boss():
    s=Song(168,32)
    for r0,m,p in((0,None,DARK),(8,a,DARK),(16,b,DARKB),(24,a,DARK)):
        s.beat('drive',r0,8,.6); s.chords(p,r0,'gtr',.20); s.chords(p,r0,'bass8',.40); s.chords(p,r0,'str',.10)
        if m: s.mel('lead',m,r0,.26); s.mel('str',m,r0,.14,-12)
        else: s.chords(p,r0,'arp',.14)
    s.out('boss',.9,1.6)
def palace():
    s=Song(132,32,3)
    w=[(t*3/4,m,d*3/4) for t,m,d in a]; w2=[(t*3/4,m,d*3/4) for t,m,d in b]
    for r0,m in((0,None),(8,w),(16,w2),(24,w)):
        p=DARK if m is not w2 else DARKB; s.chords(p,r0,'waltz',.17,-4); s.chords(p,r0,'pad',.12,-4); s.chords(p,r0,'bells',.05,-4)
        if m: s.mel('piano' if r0!=16 else 'str',m,r0,.36 if r0!=16 else .22,-4,wet=.7)
    s.out('palace',3.0,1.15)
def finale():
    s=Song(176,48)
    for r0,m,p,big in((0,None,DARK,0),(8,a,DARK,0),(16,b,DARKB,1),(24,a,DARK,1),(32,b,CHOR,2),(40,a,ROYAL,2)):
        s.beat('drive',r0,8,.6); s.chords(p,r0,'gtr',.19); s.chords(p,r0,'bass8',.38); s.chords(p,r0,'str',.13); 
        if big: s.chords(p,r0,'arp',.10); s.chords(p,r0,'bells',.05)
        if m: s.mel('lead',m,r0,.27); s.mel('str',m,r0,.16,12 if big==2 else -12); 
        if big==2: s.mel('bell',m,r0,.09,12)
    s.out('finale',1.3,1.55)
ALL=dict(title=title,city=city,groves=groves,sky=sky,boss=boss,palace=palace,finale=finale); ALL['pass']=pass_
for k in (sys.argv[1:] or ALL): ALL[k]()
