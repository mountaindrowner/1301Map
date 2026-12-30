import numpy as np,subprocess,soundfile as sf
from scipy.signal import butter,sosfilt,iirpeak,lfilter
sr=48000;BAR=1.6;B=.4;N=24;rng=np.random.default_rng(3)
def load(cmd,ch=2):return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,ch).astype(float)
m=load("ffmpeg -v error -i dl/music.mp3 -ac 2 -ar 48000 -f f32le -".split())
n=lambda s:int(round(s*sr));g=lambda d:10**(d/20)
L=n(N*BAR);out=np.zeros((L,2));fx=np.zeros((L,2));vo=np.zeros(L);dry=np.zeros(L)
def flt(x,kind,fc,o=2):return sosfilt(butter(o,fc,kind,fs=sr,output='sos'),x,axis=0)
def mega(x,drive=5):
    x=flt(x,'bandpass',[480,3600],4)
    for f,q,a in [(950,3,1.0),(1750,4,1.3),(2900,5,.8)]:
        b_,a_=iirpeak(f,q,fs=sr);x=x+a*lfilter(b_,a_,x,axis=0)
    x=x/(np.abs(x).max()+1e-9);x=np.tanh(drive*x+.25)-np.tanh(.25)       # horn driver breaking up
    return flt(x,'bandpass',[420,4300],3)
def put(dst,srcbar,bars,gain):
    a=m[n(srcbar*BAR):n((srcbar+bars)*BAR)].copy()*gain;f=n(.004);a[:f]*=np.linspace(0,1,f)[:,None];a[-f:]*=np.linspace(1,0,f)[:,None]
    i=n(dst*BAR);out[i:i+len(a)]+=a[:L-i]
put(0,4,4,g(4));put(4,8,13,1);put(17,6,2,g(3));put(19,20,5,1)
# intro beat comes out of the megaphone too, opens to full range on the drop
i=n(4*BAR);intro=out[:i].copy();mg=mega(intro,3.5);mg*=np.sqrt((intro**2).mean()/(mg**2).mean())*1.05;out[:i]=mg+.16*intro
# ---- voice: (src start,src end,target beat,tempo,megaphone?)
V=[(.22,.94,0,1,1),(.93,1.62,2,1,1),(1.82,2.45,4,1,1),(2.46,3.52,6,1.3,1),(3.66,4.26,8,1.45,1),(4.49,5.36,9,1.35,1),(5.50,6.32,10.5,1.35,1),
(6.64,7.03,12,1,1),(7.10,7.74,13,1.2,1),(7.93,8.82,14,1.05,1),(9.02,9.82,20,1,1),(9.82,10.42,22,1,1),(10.54,11.24,24,1,1),(11.33,12.05,26,1,1),
(12.36,13.10,28,1.2,1),(13.32,14.06,29.5,1.2,1),(14.36,15.02,31,1.2,1),(15.10,17.90,32,1.2,1),(17.98,20.14,38,1.32,1),(20.22,20.70,42,1,1),(20.76,21.19,43,1.05,1),(21.22,21.88,44,1,1),
(21.96,23.52,48,1,1),(23.58,25.18,52,1,1),(25.26,26.72,56,1.2,1),(26.76,27.32,59,1.2,1),(27.42,28.46,60,1.25,1),(28.54,29.50,62,1.2,1),(29.58,30.80,64,1.2,1),
(31.02,33.20,68,1,0),(33.39,34.34,74,.92,0),(34.70,36.76,76,1.3,1),(36.79,37.49,80,1,1),(37.50,38.62,82,1.1,1),(38.68,39.06,84,1,1),(39.08,39.41,85,1,1),(39.42,39.96,86,1,1),(39.98,40.88,88,1,1)]
for s,e,b,t,mg in V:
    x=load(["ffmpeg","-v","error","-ss",str(s),"-t",str(e-s),"-i","dl/v1.mp3","-af",f"atempo={t}","-ac","1","-ar","48000","-f","f32le","-"],1)[:,0].copy()
    f=n(.006);x[:f]*=np.linspace(0,1,f);x[-f*3:]*=np.linspace(1,0,f*3)
    k=np.abs(x)>.02*np.abs(x).max()+1e-6;x*=.12/np.sqrt((x[k]**2).mean())
    x*={12:1.9,13:1.15,74:1.35,68:1.2}.get(b,1);j=max(0,n(b*B-{9:.08,14:.1,29.5:.06,85:.05,12:.03,88:.03}.get(b,0)));x=x[:L-j];(vo if mg else dry)[j:j+len(x)]+=x
env=flt(np.abs(vo+dry),'lowpass',9,1);env=np.clip(env/.05,0,1)
v=mega(vo,7);v*=.185/np.sqrt((v[np.abs(vo)>.01]**2).mean())
hiss=flt(rng.normal(size=L),'bandpass',[900,3500])*.012*env                                     # open-mic hiss
v=v+hiss
def d(x,s,a):
    y=np.zeros_like(x);k=n(s);y[k:]=x[:-k]*a;return y
echo=lambda x,s,a:flt(d(x,s,a),'lowpass',2600)
VL=v+echo(v,.093,.24)+echo(v,.2,.13);VR=v+echo(v,.117,.24)+echo(v,.3,.09)                    # street slap-back
q=flt(dry,'highpass',90);q*=.2/np.sqrt((q[np.abs(dry)>.01]**2).mean());rev=sum(echo(q,s,a) for s,a in[(.05,.12),(.11,.1),(.19,.07),(.31,.05)])
# ---- hits
def add(t,x,g_=1,pan=0):
    i=n(t);x=x[:L-i];fx[i:i+len(x),0]+=x*g_*(1-max(0,pan));fx[i:i+len(x),1]+=x*g_*(1+min(0,pan))
def impact(dd=.55,deep=48):
    t=np.arange(n(dd))/sr;ph=2*np.pi*np.cumsum(deep+150*np.exp(-t*38))/sr
    return np.tanh(2.2*np.sin(ph)*np.exp(-t*7))*.8+flt(rng.normal(size=len(t)),'bandpass',[900,6000])*np.exp(-t*55)*.4
def snap():
    t=np.arange(n(.07))/sr;c=flt(rng.normal(size=len(t)),'highpass',2500);return c*(np.exp(-t*160)+.6*np.exp(-np.maximum(0,t-.028)*200)*(t>.028))*.35
def key():
    t=np.arange(n(.05))/sr;return (flt(rng.normal(size=len(t)),'bandpass',[1500,7000])*np.exp(-t*190)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*120))*.5
def riser(dd):t=np.arange(n(dd))/sr;return flt(rng.normal(size=len(t)),'bandpass',[600,7000])*(t/dd)**3*.4
def subdrop(dd=1.5):t=np.arange(n(dd))/sr;return np.sin(2*np.pi*np.cumsum(28+50*np.exp(-t*2.2))/sr)*np.exp(-t*2.2)*.8
def squeal(dd=.32):t=np.arange(n(dd))/sr;return np.sin(2*np.pi*(2350*t+90*t**2))*np.minimum(1,t/.12)*np.exp(-np.maximum(0,t-.2)*30)*.1
b=lambda x:x*B
for k in (0,2,4,6,8,9,10.5,12,13):add(b(k),impact(),.4 if k!=12 else .3)
add(0,squeal(.26),.8)
for k in range(6):add(b(14.25+k*.25),key(),.75)
add(b(15.75),key(),1.2);add(b(14.6),riser(.56),.5);add(b(16),subdrop(),.4)
for k in range(8):add(b(16+k*.5),snap(),.7,(-1)**k*.4)
for k in range(12):add(b(20+k*.5),snap(),.85,(-1)**k*.35)
for k in range(8):add(b(26+k*.25),snap(),.75,(-1)**k*.35)
for k in (28,29.5,31,32,38,40.5,43,44,52,56,59,66,76,80,82,84,85,86):add(b(k),impact(.4),.3)
add(b(46.5),riser(.6),.45);add(b(48),subdrop(),.4);add(b(74),subdrop(.8),.3);add(b(75),riser(.4),.4);add(b(87),riser(.4),.4);add(b(88),subdrop(1.8),.5)
duck=1-.42*env;mix=out*duck[:,None]*.86+fx*.9
mix[:,0]+=VL+q+rev;mix[:,1]+=VR+q+rev
f=n(.6);mix[-f:]*=np.linspace(1,0,f)[:,None]**1.5
sf.write("mix_raw.wav",np.tanh(mix*.95)*.95,sr);sf.write("vo_only.wav",np.clip(np.stack([VL+q,VR+q],1),-1,1),sr)
