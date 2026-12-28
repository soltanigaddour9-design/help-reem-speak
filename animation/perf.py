"""The 20 second performance. Every value is a physical signal: springs, breath, eyes first, head after."""
import numpy as np,json,pickle
FPS=30;D=20.0;N=int(FPS*D);T=np.arange(N)/FPS;SUB=8;dt=1/FPS/SUB
rng=np.random.default_rng(11)
A0,B0=12.95,15.62   # start of the two parts of her line
def spring(keys,w,z,x0=None):
    """keys: [(time,target)], w = speed, z = damping (under 1 = a small natural overshoot)"""
    keys=sorted(keys);x=keys[0][1] if x0 is None else x0;v=0.;out=np.zeros(N);j=0;tg=keys[0][1]
    for i in range(N):
        for k in range(SUB):
            t=i/FPS+k*dt
            while j<len(keys) and keys[j][0]<=t:tg=keys[j][1];j+=1
            a=w*w*(tg-x)-2*z*w*v;v+=a*dt;x+=v*dt
        out[i]=x
    return out
def mj(keys):
    """smooth minimum jerk between points (time,value)"""
    k=np.array(sorted(keys),float);i=np.clip(np.searchsorted(k[:,0],T,'right')-1,0,len(k)-2);u=np.clip((T-k[i,0])/(k[i+1,0]-k[i,0]),0,1);s=u**3*(10-15*u+6*u*u);return k[i,1]+(k[i+1,1]-k[i,1])*s
def pink(scale,f=1.2,seed=0):
    r=np.random.default_rng(seed);n=N+200;F=np.fft.rfftfreq(n,1/FPS);S=(r.normal(size=len(F))+1j*r.normal(size=len(F)))/np.maximum(F,.12)**1.1*(F<f*2.2)*np.exp(-(F/f)**2);S[0]=0;x=np.fft.irfft(S,n)[100:100+N];return x/x.std()*scale
conf=mj([(0,.12),(6,.10),(9,.32),(11.2,.55),(12.6,.72),(14.5,.8),(17,.9),(20,.97)])   # confidence 0..1
tense=1-conf
# --- eyes and head
h_head=spring([(0,.60),(1.25,.68),(2.0,.55),(3.42,-.10),(4.1,.02),(5.2,-.04),(8.0,.10),(9.0,.02),(9.92,-.07),(10.08,1.03),(10.9,1.0)],7.2,.74)
h_eye=spring([(0,.80),(.55,.95),(1.35,.55),(1.72,.9),(2.35,.5),(3.2,-.05),(4.6,.12),(5.0,0),(9.2,.80),(9.6,.72),(10.1,1.0)],26,.9)
h_lip=mj([(0,.1),(6.3,.05),(8.0,.45),(9.2,.55),(10.8,.95),(20,1)])
micro=np.zeros((N,2));t=.2
while t<D:
    i=int(t*FPS);micro[i:]=rng.normal(0,1,2)*[.95,.55]*(1+.5*tense[min(i,N-1)]);t+=rng.uniform(.28,1.25)
gx=spring([(0,2),(.55,9),(1.05,-3),(1.72,-10),(2.35,3),(3.2,0),(4.3,2.5),(5.1,-1.5),(9.2,0),(10.2,-1),(11.35,3),(12.3,0),(12.85,-8),(13.35,-5.5),(14.45,0),(15.35,7),(15.8,5),(16.9,0),(18.3,8),(18.75,5.5)],34,.95)+micro[:,0]
gy=spring([(0,0),(9.2,5),(10.1,1.5),(11,0),(13.9,1),(14.5,0),(17.6,-1),(18.3,0)],30,.95)+micro[:,1]
def bl(c,cl=.075,ho=.045,op=.17,a=1.):
    x=np.zeros(N);u=T-c;k=np.clip((u+cl)/cl,0,1);x=np.where(u<0,k*k*(3-2*k),x);x=np.where((u>=0)&(u<ho),1,x);q=np.clip((u-ho)/op,0,1);return a*np.where(u>=ho,(1-q)**2*(1+2*q),x)
blink=np.zeros(N)
for b in[(.42,),(1.62,),(1.98,.07,.03,.14,.9),(3.12,.09,.05,.2,.9),(5.62,.08,.04,.18,.6),(10.02,.08,.05,.18),(11.3,),(12.78,.07,.04,.16),(14.62,.12,.07,.27,1.),(16.86,.08,.05,.19),(18.24,.07,.04,.16),(19.35,.08,.04,.18)]:blink=np.maximum(blink,bl(*b))
blink=np.maximum(blink,mj([(0,0),(6.9,0),(7.35,1),(8.45,1),(9.05,0),(20,0)]))   # eyes closed in the deep breath
# --- breath: quick and shallow, then one deep breath, then calm
br=np.zeros(N);ph=0.
q=mj([(0,0),(.5,.30),(1.15,-.02),(1.7,.36),(2.4,0),(3.0,.24),(3.75,-.04),(4.4,.34),(5.2,.02),(5.75,.22),(6.35,-.10),(8.02,1.0),(8.26,1.0),(10.1,-.16),(11.0,.10),(11.9,-.05),(12.42,.0),(12.86,.52),(14.4,.0),(15.18,.02),(15.56,.36),(17.0,-.08),(18.5,.34),(20.2,-.05)]);br=q
lipopen=mj([(0,0),(6.4,0),(6.9,.05),(7.8,.03),(8.35,.02),(8.7,.13),(9.6,.07),(10.4,.0),(12.4,0),(12.74,.17),(12.95,0),(15.2,0),(15.44,.10),(15.6,0),(20,0)])
# --- weight and shoulders
wt=spring([(0,-.62),(1.5,-.50),(2.6,-.72),(4.45,-.86),(4.78,.92),(6.4,.74),(9.4,.80),(11.0,.10),(13.0,-.28),(14.6,-.12),(15.7,.30),(17.5,.12),(19,.2)],4.1,.72)+pink(.07,.8,5)*(.5+tense)
dip=np.exp(-((T-5.12)/.27)**2)      # the body goes a little down while the weight crosses
s=mj([(0,0),(10.98,0),(12.02,1),(20,1)]);sl=mj([(0,0),(11.06,0),(12.14,1),(20,1)])
g=mj([(0,0),(12.72,0),(13.42,1),(13.80,.90),(14.02,1.),(15.7,.93),(16.35,1.0),(17.55,0.),(20,0)])
# --- head turns
yaw=spring([(0,2.2),(.62,4.2),(1.82,-3.4),(2.5,.6),(3.4,0),(4.9,1.2),(10.0,-.4),(11.42,1.2),(12.4,0),(12.95,-6.2),(14.5,-.6),(15.42,5.6),(16.95,1.0),(18.38,5.0)],6.4,.78)*-1+pink(.45,1.3,1)
pit=spring([(0,0),(10.4,0),(12.5,0),(13.18,2.4),(13.5,-.6),(13.98,3.0),(14.35,.5),(14.7,0),(15.7,1.0),(16.05,-2.4),(16.75,-1.0),(17.5,.6),(18.0,2.2),(18.45,.4)],10,.8)+pink(.42,1.4,2)-br*2.3
rol=spring([(0,-.6),(3.4,.5),(4.9,-1.8),(6.4,-1.2),(10.1,-.3),(13.0,1.4),(14.5,-.4),(15.6,-3.0),(17.2,-1.2),(18.5,-2.6)],5,.8)+pink(.38,1.1,3)-wt*.9
brow=spring([(0,0),(9.25,3),(10.6,0),(13.12,5),(13.5,1.5),(13.9,8.5),(14.45,2),(15.62,3),(16.05,11),(16.85,3),(17.6,4)],11,.85)+pink(.5,.9,4)
frown=mj([(0,3.5),(2.2,6),(6.5,4.5),(8.2,1.5),(9.8,2.0),(11.2,0),(20,0)])
smile=mj([(0,0),(10.9,0),(12.3,.13),(16.75,.13),(18.0,.92),(19,1.),(20,.97)])
tx=wt*.004+pink(.0016,.9,6);ty=-br*.010+pink(.0014,1.,7)
trem=np.stack([pink(1,6,8),pink(1,6,9),pink(1,6,10)],1)*(tense**1.5)[:,None]
camx=pink(1.6,.55,20);camy=pink(1.3,.6,21);fin=np.clip(-np.abs(pink(.9,1.1,22)),-2.4,0)
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as P
    f,a=P.subplots(6,1,figsize=(15,13),sharex=True)
    for ax,L in zip(a,[('h_head','h_eye','blink'),('gx','gy'),('br','wt','dip'),('yaw','pit','rol'),('s','sl','g','smile','conf'),('brow','frown')]):
        for n in L:ax.plot(T,globals()[n],label=n)
        ax.legend(loc='upper left');ax.grid(alpha=.3)
    P.tight_layout();P.savefig('/tmp/perf.png',dpi=60)
