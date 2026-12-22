import numpy as np, wave, subprocess, os, sys
SR=44100; OUT=os.path.join(os.path.dirname(__file__),'../../assets/sfx/'); rng=np.random.default_rng(7)
def T(d): return np.arange(int(SR*d))/SR
def env(t,a,d): return np.minimum(1,t/a)*np.exp(-t/d)
def noise(n): return rng.uniform(-1,1,n)
def lp(x,k):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(f/k)**4),len(x))
def hp(x,k): return x-lp(x,k)
def save(n,x,g=.8):
    x=np.atleast_2d(x); x=x/np.abs(x).max()*g; f=min(400,x.shape[1]//4); x[:,-f:]*=np.linspace(1,0,f)
    with wave.open(OUT+n+'.wav','wb') as w:
        w.setnchannels(x.shape[0]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T*32767).astype('<i2').tobytes())
def sweep(t,a,b,c=1): 
    f=a+(b-a)*(t/t[-1])**c; return np.sin(2*np.pi*np.cumsum(f)/SR)
def pluck(f,d,b=.5):
    n=int(SR*d); p=max(2,int(SR/f)); y=np.zeros(n); buf=lp(noise(p*8),f*8)[:p]
    # periodic decay with progressive smoothing
    for i in range(0,n,p):
        m=min(p,n-i); y[i:i+m]=buf[:m]; buf=(b*buf+(1-b)*np.roll(buf,1))*.996
    return y
bell=lambda f,t,d:sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*k**.7/d)/k for k in(1,2.76,5.4))
t=T(.32); save('slash',hp(noise(len(t)),1500)*np.sin(np.pi*np.minimum(1,t/.16))**2*np.exp(-t/.09)+.25*sweep(t,2600,500)*env(t,.01,.05),.5)
t=T(.4); save('whoosh',lp(noise(len(t)),1800)*np.sin(np.pi*t/.4)**2,.55)
t=T(.6); save('burst',lp(noise(len(t)),900)*env(t,.004,.14)+sweep(t,180,45)*env(t,.004,.2),.7)
t=T(.6); save('bolt',sweep(t,900,180)*env(t,.01,.16)+.4*sweep(t,1350,260)*env(t,.01,.2)+.2*hp(noise(len(t)),3000)*env(t,.01,.1),.5)
t=T(.5); save('lightning',hp(noise(len(t)),900)*(rng.random(len(t))<.4)*env(t,.002,.12)+sweep(t,120,40)*env(t,.002,.2),.6)
t=T(.6); save('dance',sum(np.sin(2*np.pi*f*t)*env(np.maximum(0,t-i*.07),.005,.12)*(t>i*.07) for i,f in enumerate((523,659,784))),.4)
t=T(1.6); save('drop',sweep(t,220,35,.4)*env(t,.005,.7)+.5*lp(noise(len(t)),1500)*env(t,.003,.2),.85)
t=T(1.5); save('dawn',.5*bell(1240,t,.5)+hp(noise(len(t)),2500)*env(t,.004,.12)+sweep(t,160,40)*env(t,.004,.3),.7)
t=T(.5); save('coin',bell(1660,t,.12)+np.where(t>.07,bell(2217,np.maximum(0,t-.07),.2),0),.4)
t=T(1.); save('buff',sum(np.sin(2*np.pi*f*t)*env(np.maximum(0,t-i*.06),.02,.35)*(t>i*.06) for i,f in enumerate((392,523,659,784))),.35)
t=T(.7); save('drink',sum(np.sin(2*np.pi*(280+i*60)*t+3*np.sin(30*t))*env(np.maximum(0,t-i*.15),.01,.05)*(t>i*.15) for i in range(3))+.2*sweep(t,300,1500)*env(np.maximum(0,t-.4),.05,.2)*(t>.4),.45)
t=T(.25); save('hurt',lp(noise(len(t)),700)*env(t,.002,.05)+sweep(t,220,90)*env(t,.002,.06),.5)
t=T(1.4); save('die',sweep(t,330,70)*env(t,.02,.5)+lp(noise(len(t)),400)*env(t,.01,.3),.5)
t=T(.7); save('kill',sweep(t,300,60)*env(t,.004,.18)+lp(noise(len(t)),1200)*env(t,.004,.12),.5)
t=T(.4); save('aggro',np.sign(sweep(t,130,190))*.3*env(t,.02,.12)+lp(noise(len(t)),600)*env(t,.02,.1),.35)
t=T(1.); save('slam',sweep(t,110,28)*env(t,.003,.35)+lp(noise(len(t)),1400)*env(t,.003,.25),.9)
t=T(2.); save('roar',lp(noise(len(t)),500)*np.sin(np.pi*t/2)**1.5*(1+.6*np.sin(2*np.pi*27*t))+.5*sweep(t,95,55)*np.sin(np.pi*t/2),.85)
t=T(1.2); save('quest',.6*bell(784,t,.4)+np.where(t>.13,bell(1175,np.maximum(0,t-.13),.6),0),.4)
t=T(2.2); save('quest_done',sum(np.where(t>i*.14,bell(f,np.maximum(0,t-i*.14),.6),0) for i,f in enumerate((587,784,988,1175))),.45)
t=T(2.6); save('level',sum(np.where(t>i*.1,bell(f,np.maximum(0,t-i*.1),.9),0) for i,f in enumerate((392,523,659,784,1047,1318)))+.6*sweep(t,60,240)*np.sin(np.pi*t/2.6),.55)
t=T(.3); save('equip',hp(noise(len(t)),2000)*env(t,.002,.03)+.6*bell(900,t,.06),.35)
t=T(1.5); save('teleport',sweep(t,200,1400)*np.sin(np.pi*t/1.5)**2+.4*sweep(t,300,2100)*np.sin(np.pi*t/1.5)**2,.4)
t=T(.08); save('click',bell(1500,t,.015),.25)
t=T(.05); save('hover',bell(2200,t,.01),.12)
t=T(2.2); save('bell',bell(523,t,.9)+.5*bell(784,t,.7),.45)
t=T(1.6); save('limit',sweep(t,90,900,2.2)*np.minimum(1,t/1.2)**2*(t<1.25)+np.where(t>1.25,.8*bell(1047,np.maximum(0,t-1.25),.4),0)+.35*hp(noise(len(t)),3000)*np.minimum(1,t/1.25)**3*(t<1.25),.6)
# ---- music: original generative lyre pieces in Greek-sounding modes, seamless loop by wrap-around tails
def song(name,bpm,root,mode,bars,dens,perc,drone,seed,prog):
    r=np.random.default_rng(seed); beat=60/bpm; n=int(SR*beat*4*bars); L=np.zeros(n);R=np.zeros(n)
    def put(x,at,p,g):
        i=(int(at*SR)+np.arange(len(x)))%n; np.add.at(L,i,x*g*(1-p)); np.add.at(R,i,x*g*p)
    note=lambda d:root*2**((mode[d%7]+12*(d//7))/12)
    motif=[int(x) for x in np.cumsum(r.choice([-2,-1,1,2,1,-1],16))]; motif=[m-min(motif)+4 for m in motif]
    motif=[min(m,15) for m in motif]; rhythm=r.random(16)<dens
    for b in range(bars):
        c=prog[b%len(prog)]; t0=b*4*beat
        tt=T(4*beat*1.25); e=np.minimum(1,tt/1.2)*np.minimum(1,(tt[-1]-tt)/1.2)
        for d,g in((0,.5),(4,.3),(2,.22)):
            f=note(c+d)/2; v=sum(np.sin(2*np.pi*f*k*tt*(1+x)+k)/k**1.6 for k in(1,2,3,4) for x in(-.0015,.0015))
            put(v*e,t0,.35+.1*d/2,drone*g)
        for k in range(8): 
            d=[0,4,7,9,7,4,2,4][k]; put(pluck(note(c+d),1.6),t0+k*beat/2,.3,.2)
        if b%8>=2:
            for k in range(8):
                j=(b%2)*8+k
                if rhythm[j]: 
                    d=motif[(j+(b//4)*3)%16]; x=pluck(note(d+(c if k%4==0 else 0)%7)*2,1.5,.6); put(x,t0+k*beat/2+r.normal(0,.006),.65,.32)
        if perc:
            for k in range(8):
                if k in((0,3,6) if perc<2 else (0,2,3,5,6)): 
                    q=T(.4); put(sweep(q,120,48)*env(q,.003,.12),t0+k*beat/2,.5,.55*min(1,perc))
                if k%2: q=T(.12); put(hp(noise(len(q)),4000)*env(q,.002,.025),t0+k*beat/2,.6,.12*perc)
    # simple stereo echo
    for dl,g in((.31,.28),(.47,.2),(.83,.12)): 
        s=int(dl*SR); L,R=L+g*np.roll(R,s),R+g*np.roll(L,s)
    x=np.stack([L,R]); x=np.tanh(x/np.abs(x).max()*1.6)*.7
    p='/tmp/m_%s.wav'%name
    with wave.open(p,'wb') as w: w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.T*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-c:a','libvorbis','-q:a','4',OUT+'music_%s.ogg'%name],check=True)
dor=[0,2,3,5,7,9,10]; phr=[0,1,4,5,7,8,10]; lyd=[0,2,4,6,7,9,11]; aeo=[0,2,3,5,7,8,10]
song('city',84,146.8,lyd,16,.55,.5,.16,3,[0,4,1,0,5,4,1,4])
song('groves',96,130.8,dor,16,.6,.9,.12,11,[0,3,0,6,0,3,4,0])
song('pass',62,110.,aeo,12,.35,0,.26,21,[0,5,3,4])
song('boss',138,98.,phr,24,.8,2,.2,33,[0,1,0,6,0,1,5,1])

pen=[0,2,4,7,9,12,14]
song('sky',104,196.0,lyd,16,.7,.7,.14,17,[0,4,5,3,0,4,1,4])
song('palace',72,92.5,phr,14,.45,.5,.28,29,[0,5,1,0,3,1,6])
song('finale',150,110.0,aeo,24,.85,2,.22,41,[0,5,2,6,0,5,3,4])
