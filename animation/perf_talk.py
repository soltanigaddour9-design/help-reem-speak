"""A seamless 12 second loop: a calm speaker who looks at three parts of the room. Her lips are added live."""
import numpy as np
FPS=30;D=12.0;N=360;T=np.arange(N)/FPS;PER=True
rng=np.random.default_rng(5)
def spring(keys,w,z):
    K=sorted([(t+c*D,v) for c in(0,1,2) for t,v in keys]);x=K[-1][1];v=0.;out=np.zeros(3*N);j=0;tg=x;dt=1/FPS/8
    for i in range(3*N):
        for k in range(8):
            t=i/FPS+k*dt
            while j<len(K) and K[j][0]<=t:tg=K[j][1];j+=1
            v+=(w*w*(tg-x)-2*z*w*v)*dt;x+=v*dt
        out[i]=x
    return out[2*N:]
def mj(keys):
    k=np.array(sorted(keys+[(keys[0][0]+D,keys[0][1])]),float);t=np.where(T<k[0,0],T+D,T);i=np.clip(np.searchsorted(k[:,0],t,'right')-1,0,len(k)-2);u=np.clip((t-k[i,0])/(k[i+1,0]-k[i,0]),0,1);s=u**3*(10-15*u+6*u*u);return k[i,1]+(k[i+1,1]-k[i,1])*s
def pink(scale,f=1.2,seed=0):
    r=np.random.default_rng(seed);F=np.fft.rfftfreq(N,1/FPS);S=(r.normal(size=len(F))+1j*r.normal(size=len(F)))/np.maximum(F,.12)**1.0*np.exp(-(F/f)**2);S[0]=0;x=np.fft.irfft(S,N);return x/x.std()*scale
Z=np.zeros(N);h_head=h_eye=h_lip=s=sl=np.ones(N);frown=dip=lipopen=Z;smile=np.full(N,.13)
micro=[];t=.1
while t<D:micro.append((t,rng.normal(0,.9),rng.normal(0,.5)));t+=rng.uniform(.35,1.3)
gx=spring([(.1,-8),(.5,-5),(3.45,3),(3.85,0),(6.25,8),(6.7,5),(8.3,7.5),(9.55,-2),(9.95,0),(11.0,1.5)],34,.95)+spring([(a,b) for a,b,c in micro],36,1.)
gy=spring([(0,0),(3.5,1),(6.4,0),(9.6,1.2)],30,.95)+spring([(a,c) for a,b,c in micro],36,1.)
def bl(c,cl=.075,ho=.045,op=.17,a=1.):
    u=(T-c+D/2)%D-D/2;k=np.clip((u+cl)/cl,0,1);x=np.where(u<0,k*k*(3-2*k),0.);x=np.where((u>=0)&(u<ho),1.,x);q=np.clip((u-ho)/op,0,1);return a*np.where(u>=ho,(1-q)**2*(1+2*q),x)
blink=np.max([bl(.22),bl(2.35,.07,.03,.15),bl(3.6,.08,.05,.19),bl(6.42),bl(6.8,.06,.03,.13,.85),bl(8.9,.09,.05,.2),bl(9.7)],0)
br=mj([(0,.1),(1.1,.42),(2.9,-.05),(4.3,.38),(6.2,0),(7.5,.45),(9.4,-.04),(10.6,.36)])
wt=spring([(.3,-.35),(3.6,.05),(6.5,.42),(9.7,.0)],3.4,.75)+pink(.06,.7,5)
g=mj([(0,.12),(.75,1.),(1.25,.86),(1.7,1.),(2.9,.92),(3.9,.18),(4.5,.22),(5.1,.94),(5.6,.8),(6.9,.9),(8.0,.1),(8.9,.15),(9.5,.8),(10.6,.7),(11.6,.12)])
yaw=-spring([(.15,-6),(3.6,0),(6.4,6.2),(9.7,.4)],6,.78)+pink(.7,1.3,1)
pit=spring([(.7,1.8),(1.0,-.5),(1.7,2.2),(2.1,0),(5.05,2.4),(5.5,-.6),(7.0,1.6),(7.4,-.8),(9.5,2.0),(9.9,0)],10,.8)+pink(.6,1.5,2)-br*2
rol=spring([(.2,1.2),(3.6,-.6),(6.5,-2.2),(9.7,-.3)],5,.8)+pink(.5,1.1,3)-wt*.9
brow=spring([(0,2),(.8,7),(1.3,2),(5.0,8),(5.6,3),(9.5,6),(10.1,2)],11,.85)+pink(.6,.9,4)
tx=wt*.004+pink(.0016,.9,6);ty=-br*.01+pink(.0014,1.,7);trem=np.zeros((N,3));fin=np.clip(-np.abs(pink(.9,1.1,22)),-2.4,0);camx=pink(1.4,.45,20);camy=pink(1.1,.5,21);zoomu=np.full(N,.62)
