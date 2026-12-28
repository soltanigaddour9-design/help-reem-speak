"""From the end of the walk (whole body, stage) to the talking Reem (medium shot): one real camera move, she stays alive.
The figure, the back wall and the floor are three planes; the floor is solved from the other two, so her shoes never slide."""
import os,sys;sys.path.insert(0,'/home/claude/lp');sys.path.insert(0,'/home/claude/walk');os.chdir('/home/claude/lp')
import cv2,numpy as np,importlib
import warp as w,perf as P
from body import body
from rig import PM,CX,CY,SZ
ss=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(v,np.float32)-a)/(b-a),0,1))
OW=int(os.environ.get('OW',1600));OH=OW*9//16;K=1920/OW;NJ=96                              # 3.2 s
S0=800/2205;FX,FY=1010.,1015.;TX=lambda s:FX-497*s           # tall picture -> wide stage picture
B42=cv2.imread('/home/claude/reem/src/r42.png').astype(np.float32);B41=cv2.imread('/home/claude/reem/src/r41.png').astype(np.float32)
PADR=760;pad=lambda g,m:cv2.copyMakeBorder(g,0,0,0,PADR,m)
soft=lambda g:np.concatenate([g[:,:1672],cv2.GaussianBlur(g[:,1672:],(0,0),9)],1)
def wide_line():
    W=cv2.imread('/home/claude/walk/stage_clean.png').astype(np.float32);p=[]
    for x in range(420,1915,15):c=W[250:760,x];p.append((x,250+int((c[:,2]-c[:,1]).argmax())))
    p=np.array(p,float);f=np.polyfit(p[:,0],p[:,1],4);return lambda x:np.polyval(f,np.clip(x,420,1915))
def close_line():
    g=cv2.imread('/home/claude/lp/bg42.png').astype(np.float32);q=[]
    for x in list(range(20,740,20))+list(range(1220,1670,20)):
        c=g[200:720,x];z=np.clip(c[:,2]-c[:,1]-40,0,None);q.append((x,200+(z*np.arange(520)).sum()/max(z.sum(),1)))
    q=np.array(q);f=np.polyfit(q[:,0],q[:,1],3);sl=np.polyval(np.polyder(f),1640.);print('slope',sl,'fit error',np.abs(np.polyval(f,q[:,0])-q[:,1]).max());return lambda x:np.where(np.asarray(x)<1660,np.polyval(f,np.clip(x,20,1660)),np.polyval(f,1660.)+sl*(np.asarray(x)-1660)),sl
CL,SL=close_line();WL=wide_line()
def ext(g):  # the close stage a little wider on the right: the pink line simply goes on
    e=pad(g,cv2.BORDER_REPLICATE);yy,xx=np.mgrid[0:941,0:1672+PADR].astype(np.float32);k=np.clip(xx-1660,0,None);q=cv2.remap(g,np.minimum(xx,1660),yy-k*float(SL),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);f=ss(1652,1664,xx)[...,None];return q*f+e*(1-f)
G41,G42=[ext(cv2.imread(f'/home/claude/lp/bg4{k}.png').astype(np.float32)) for k in(1,2)]
SD=np.load('/home/claude/lp/sdf.npz');MP=np.array([[SZ/512,0,CX-SZ/2],[0,SZ/512,CY-SZ/2]],np.float32);pm=cv2.warpAffine(PM,MP,(1000,941))[...,None]
STAND=cv2.imread('/home/claude/walk/stand.png',-1).astype(np.float32);H=2400
Y=np.arange(H,dtype=np.float32)[:,None]
def pic(i):
    """the new film, picture i, before the camera (1672 x 941) and its outline"""
    t=i/30;KK=[0] if (abs(P.s[min(i+1,P.N-1)]-P.s[max(i-1,0)])<.012 and abs(P.g[min(i+1,P.N-1)]-P.g[max(i-1,0)])<.03) else [-.33,0,.33];b=0
    for k in KK:
        q=lambda a:float(np.interp(i+k*.8,np.arange(P.N),a));tr=P.trem[i];b=b+body(q(P.s),q(P.sl),q(P.g),(tr[0]*.75,tr[1]*.75,tr[2]*.22),float(P.fin[i]))/len(KK)
    h=cv2.imread(f'/home/claude/lp/F/h{i:04d}.png').astype(np.float32);b=b*(1-pm)+cv2.warpAffine(h,MP,(1000,941),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*pm
    s=float(P.s[i]);full=(B42*(1-s)+B41*s);e=np.clip(np.minimum(np.arange(1000),999-np.arange(1000))/30,0,1)[None,:,None];full[:,560:1560]=full[:,560:1560]*(1-e)+b*e
    g=float(P.g[i]);sd=SD['s42']*(1-s)+SD['s41']*s;sd=sd+(SD['s44']-SD['s41'])*g;return full,np.clip((sd+5)/4,0,1),(G42*(1-s)+G41*s)
def cam16(t):
    C=w.cam(t,P,P.D);k=C[0,0]*1080/900;ox=C[0,2]*1.2+240;oy=C[1,2]*1.2;return k,ox,oy    # picture -> 1920 x 1080
gx,gy=np.meshgrid((np.arange(OW,dtype=np.float32)+.5)*K-.5,(np.arange(OH,dtype=np.float32)+.5)*K-.5)
def film(i):
    full,ma,G=pic(i);t=i/30;k,ox,oy=cam16(t);dx,dy=w.field(t,P);u=((gx-ox)/k).astype(np.float32);v=((gy-oy)/k).astype(np.float32)
    m=lambda a:cv2.remap(a.astype(np.float32),u/2,v/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    four=cv2.remap(np.dstack([full,ma]).astype(np.float32),u-m(dx),v-m(dy),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT);a=np.clip(four[...,3:],0,1);return four[...,:3]*a+cv2.remap(G,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*(1-a)
# ---- the push in
def stage_bg():
    import frames as f
    e=np.zeros((2400,1000,4),np.uint8);r=cv2.imread('/home/claude/walk/stand.png',-1);r2=r.copy();cv2.imwrite('/tmp/_f.png',r2)
    a=f.put(f.BG,'/tmp/_f.png',x=FX,feet=FY,light=1.04,soles=((315,2245,64),(633,2245,64)),bare=True);return a
def line_fit():
    # pink line of the wide stage and of the close stage: same slope, so one scale and one shift bring them together
    W=cv2.imread('/home/claude/walk/stage_clean.png').astype(np.float32);p=[]
    for x in range(420,1900,40):
        c=W[250:760,x];q=c[:,2]-c[:,1];y=int(q.argmax());p.append((x,250+y))
    q=[];k,ox,oy=cam16(NJ/30)
    for x in list(range(150,700,40))+list(range(1240,1660,40)):
        c=G42[200:720,x];z=np.clip(c[:,2]-c[:,1]-40,0,None);q.append((x*k+ox,(200+(z*np.arange(520)).sum()/max(z.sum(),1))*k+oy))
    p=np.array(p,float);q=np.array(q);best=None
    for z in np.arange(1.35,2.3,.01):
        for tx in np.arange(-1800,400,10):
            yy=np.interp(q[:,0],p[:,0]*z+tx,p[:,1]*z,left=np.nan,right=np.nan);g=~np.isnan(yy)
            if g.sum()<len(q)*.7:continue
            d=q[g,1]-yy[g];ty=np.median(d);e=np.abs(d-ty).mean()
            if best is None or e<best[0]:best=(e,z,tx,ty,g.mean())
    return best

ZW,WX,WY=1.82,-1150.,-510.63                                  # wide wall -> close wall
ZB=1.471                                                      # distance of the wall, her distance is 1
RIM=ss(780,905,Y)
def tall(i):
    """whole body with the living upper part of the film"""
    full,ma,G=pic(i);U=np.zeros((H,1000,3),np.float32);U[:941]=full[:,560:1560];m=STAND[...,3]/255;m=m.copy();q=ma[:,560:1560];m[:850]=q[:850]
    t=np.broadcast_to(RIM,(H,1000)).copy();yy,xx=np.mgrid[0:H,0:1000].astype(np.float32);t=np.maximum(t,cv2.GaussianBlur(((yy>676)&(yy<960)&(xx>434)&(xx<np.interp(yy,[655,700,735,800,850],[582,582,588,640,655]))).astype(np.float32),(0,0),4));o=U*(1-t[...,None])+STAND[...,:3]*t[...,None];return o,m
WIDE=None
def ease(p):  # slow start, slow end, no jerk
    return p*p*p*(p*(6*p-15)+10)
def push(i):
    global WIDE
    if WIDE is None:WIDE=stage_bg()
    t=i/30;e=float(ease(min(1,i/(NJ-1))));k,ox,oy=cam16(t);s1=k;s=np.exp(np.log(S0)*(1-e)+np.log(s1)*e);r=s/S0
    # a point of her (between the eyes and the paper) travels in a straight line from the wide to the close picture
    py=430.;wx,wy=FX,FY-(2255-py)*S0;cx1,cy1=(560+497)*k+ox,py*k+oy;g=(r-1)/(s1/S0-1) if s1!=S0 else e;g=float(np.clip(g,0,1));lam=g*(s1/S0)/r   # camera path: linear in depth
    lx=wx*(1-lam)+cx1*lam;ly=wy*(1-lam)+cy1*lam
    fx=lambda x:lx+(x-497)*s;fy=lambda y:ly+(y-py)*s
    z=np.exp(np.log(ZW)*np.log(r)/np.log(s1/S0));lw=(z-1)/(ZW-1)*ZW/z;w0=(1010,590);X1=(w0[0]*ZW+WX,w0[1]*ZW+WY);X0=(cam16(t)[1]-cam16(NJ/30)[1]);bx=w0[0]*(1-lw)+(X1[0]+X0)*lw;by=w0[1]*(1-lw)+X1[1]*lw
    # wall
    X=gx.astype(np.float32);Yy=gy.astype(np.float32);u=(X-bx)/z+w0[0];v=(Yy-by)/z+w0[1]
    kn,on,pn=cam16(NJ/30);ux=u[0].astype(np.float64);cl=(CL((ux*ZW+WX-on)/kn)*kn+pn-WY)/ZW;v=v+((WL(ux)-cl)*float(ss(.05,.62,e)))[None]*(1-ss(690,850,v))   # the thin pink line turns into the soft one
    # floor: the plane that joins her shoes and the foot of the wall
    HZ=612.
    if r>1.0005:
        d=ZB*(r-z)/(ZB*r-z);F=r*(1-d);yf=fy(2255.);yb=by+(886-590)*z;A=1/(1-d)-1/(ZB-d);Gh=(yf-yb)/A;hz=yf-Gh/(1-d)
        f403=FY-HZ;ybase=by+(886-590)*z
        # columns: x' = c + F*(Xw - dx)/(Z-d) with Xw=(x-960)*Z
        xf=fx(497.);a1=F*(FX-960)/(1-d);a2=F*(1010-960)*ZB/(ZB-d);xb=bx;M=np.array([[1,-F/(1-d)],[1,-F/(ZB-d)]]);c,dx_=np.linalg.solve(M,np.array([xf-a1,xb-a2]))
        Zp=Gh/np.maximum(Yy-hz,1e-3);Z=np.clip(Zp+d,.62,1.6);vf=HZ+f403/Z;Xw=(X-c)*(Z-d)/F+dx_;uf=Xw/Z+960;fl=vf>=886+0*X
        fl=(Yy>ybase)&(Yy>hz+1);u=np.where(fl,uf,u);v=np.where(fl,vf,v)
    bg=cv2.remap(WIDE,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    bl=7.5*e**1.3
    if bl>.3:bg=cv2.GaussianBlur(bg,(0,0),bl)
    full,ma,G=pic(i);qx=(X-bx)/z+w0[0];qy=(Yy-by)/z+w0[1];kn,on,pn=cam16(NJ/30);uu=((qx*ZW+WX-on)/kn).astype(np.float32);vv=((qy*ZW+WY-pn)/kn).astype(np.float32);cb=cv2.remap(G,uu,vv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);x=float(ss(.45,1,e));bg=bg*(1-x)+cb*x
    # her
    T,m=tall(i);dx,dy=w.field(t,P);ax=((X-lx)/s+497).astype(np.float32);ay=((Yy-ly)/s+py).astype(np.float32)
    n=lambda a:cv2.remap(a.astype(np.float32),(ax+560)/2,np.minimum(ay,940)/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*np.where(ay>940,np.exp(-(np.maximum(ay,940)-940)/260),1)
    sc=1/(s/K*1.0);T4=np.dstack([T*m[...,None],m]);T4=cv2.GaussianBlur(T4,(0,0),.42*sc) if sc>1.15 else T4
    f=cv2.remap(T4,ax-n(dx),ay-n(dy),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT);a=np.clip(f[...,3:],0,1);o=bg*(1-a)+f[...,:3]
    q=float(ss(.97,1,e))
    if q>0:o=o*(1-q)+film(i)*q
    return o
if __name__=='__main__':
    import subprocess
    if len(sys.argv)>1 and sys.argv[1]!='all':
        R=[cv2.resize(push(int(i)) if int(i)<NJ else film(int(i)),(800,450),interpolation=cv2.INTER_AREA) for i in sys.argv[1].split(',')]
        if len(R)%2:R.append(R[-1]*0)
        cv2.imwrite('/tmp/j.jpg',np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]));sys.exit()
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{OW}x{OH}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-color_primaries','bt709','-color_trc','iec61966-2-1','-colorspace','bt709','/home/claude/walk/join.mp4'],stdin=subprocess.PIPE)
    for i in range(P.N):
        ff.stdin.write((push(i) if i<NJ else film(i)).clip(0,255).round().astype(np.uint8).tobytes())
        if i%30==0:print(i,flush=True)
    ff.stdin.close();ff.wait()
