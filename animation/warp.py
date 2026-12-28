"""Weight, breath and cloth: one smooth field for the body. The stage behind her does not move."""
import numpy as np,cv2
Yg,Xg=np.mgrid[0:471,0:836].astype(np.float32)*2      # full picture 1672 x 941, half size
x=Xg-560;y=Yg;ss=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
hw=np.interp(y,[0,300,400,470,700,941],[120,130,220,285,390,410]);inn=1-ss(0,140,np.abs(x-497)-hw)
prof=np.interp(y,[0,330,460,941],[.78,.82,.95,1.15]);tm=ss(330,430,y)*(1-ss(700,941,y));wb=np.interp(y,[0,300,440,540,640,840,941],[.34,.36,.95,1.,.75,.1,0]);wb=cv2.GaussianBlur(wb.astype(np.float32),(0,0),12)
ch=np.tanh((x-497)/90)*np.exp(-((y-585)/135)**2)*inn;lag=np.clip(ss(560,900,y)*ss(110,300,np.abs(x-497))+.45*ss(600,900,y),0,1)*inn
def sig(t,p,f):  # value of a signal at any time
    return np.interp(t,np.r_[p.T,p.D],np.r_[f,f[0]],period=p.D) if getattr(p,'PER',False) else np.interp(t,p.T,f)
def field(t,p):
    out=[]
    for q in(t,t-.15):
        w=sig(q,p,p.wt);b=sig(q,p,p.br);d=sig(q,p,p.dip);out.append(((w*15*prof+b*4.6*ch/np.maximum(inn,1e-3))*inn,(w*.017*(x-497)*tm+d*3.6-b*10.5*wb)*inn))
    (a,b),(c,d)=out;return a*(1-lag)+c*lag,b*(1-lag)+d*lag
def cam(t,p,D):
    u=np.clip(t/D,0,1);u=u*u*(3-2*u) if not hasattr(p,'zoomu') else float(sig(t,p,p.zoomu));z=1.0+.115*u;W=1214/z;H=W*.75;cx=1057+sig(t,p,p.camx);cy=470.5-34*u*1.0+sig(t,p,p.camy);cy=min(max(cy,H/2),941-H/2);cx=min(cx,1672-W/2);k=1200/W;return np.array([[k,0,600-cx*k],[0,k,450-cy*k]],np.float64)
def render(img,dx,dy,C):
    """picture -> field -> camera, in one step (one interpolation, so she stays sharp)"""
    Ci=cv2.invertAffineTransform(C);X,Y=np.meshgrid(np.arange(1200,dtype=np.float32),np.arange(900,dtype=np.float32));u=(Ci[0,0]*X+Ci[0,2]).astype(np.float32);v=(Ci[1,1]*Y+Ci[1,2]).astype(np.float32)
    ddx=cv2.remap(dx.astype(np.float32),u/2,v/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ddy=cv2.remap(dy.astype(np.float32),u/2,v/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.remap(img,u-ddx,v-ddy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def point(px,py,dx,dy,C):  # where a point of the picture lands on the screen
    f=lambda a:float(cv2.remap(a.astype(np.float32),np.float32([[px/2]]),np.float32([[py/2]]),cv2.INTER_LINEAR)[0,0]);a,b=px+f(dx),py+f(dy);return C@np.array([a,b,1.])
