import cv2,numpy as np
from plates import SRC
from polys import *
rng=np.random.default_rng(3)
S={i:SRC(i).astype(np.float32) for i in(41,42,44)}
C={'42L':[(362,650),(345,660),(334,700),(333,760),(345,792),(372,784),(390,765),(390,725)],'41L':[(262,796),(246,802),(236,818),(232,860),(240,905),(258,925),(285,922),(303,902),(308,880),(290,868)],
'44L':[(178,668),(168,680),(162,702),(165,742),(178,790),(205,800),(232,782),(243,735),(235,722)],'42R':[(655,658),(672,690),(670,760),(655,802),(638,797),(618,762),(612,725)],'41R':[(742,826),(760,850),(760,900),(745,935),(720,935),(700,900)]}
A={k:np.maximum(fill(H[k],feather=.9),fill(C[k],feather=5) if k in C else 0).astype(np.float32)/255 for k in H if k!='44R'}
W={'42L':((374,712),-69.),'41L':((262,842),-19.),'44L':((192,712),-38.)}  # wrist and direction of the hand
# paper: smooth colour from the visible part
def paper(i):
    q=fill(P[i])/255.;hm=np.maximum(fill(H[f'{i}L']),fill(H['41R' if i!=42 else '42R']))/255.
    v=(cv2.erode(q,np.ones((23,23)))>.99)&(cv2.dilate(hm.astype(np.float32),np.ones((25,25)))<.01);y,x=np.nonzero(v);f=lambda x,y:np.stack([np.ones_like(x),x,y,x*y,x*x,y*y],-1)
    c=np.array(P[i]).mean(0);X=f((x-c[0])/100.,(y-c[1])/100.);K=np.linalg.lstsq(X,S[i][y,x],rcond=None)[0];yy,xx=np.mgrid[0:941,0:1000].astype(float);xx=np.clip((xx-c[0])/100.,-1.1,1.1);yy=np.clip((yy-c[1])/100.,-.7,.7)
    full=(f(xx,yy)@K).astype(np.float32)+cv2.GaussianBlur(rng.normal(0,2.2,(941,1000,1)).astype(np.float32),(0,0),.7)[...,None]
    w=cv2.GaussianBlur(v.astype(np.float32),(0,0),4)[...,None];return full*(1-w)+S[i]*w,q.astype(np.float32)
PAP={i:paper(i) for i in(41,42)}
def rt(w0,w1,a):  # rotate by a degrees about w0, then put w0 on w1
    M=cv2.getRotationMatrix2D((float(w0[0]),float(w0[1])),-a,1.);M[0,2]+=w1[0]-w0[0];M[1,2]+=w1[1]-w0[1];return M
def over(bg,rgb,a,M,persp=False):
    f=cv2.warpPerspective if persp else cv2.warpAffine;r=f(rgb,M,(1000,941),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);m=f(a,M,(1000,941),flags=cv2.INTER_LINEAR)[...,None];return bg*(1-m)+r*m
lerp=lambda a,b,s:np.array(a,float)*(1-s)+np.array(b,float)*s
def left(bg,a,b,s,bulge=0.):
    (wa,da),(wb,db)=W[a],W[b];w=lerp(wa,wb,s);w[0]-=bulge*np.sin(np.pi*s);d=da+(db-da)*s
    return over(bg,S[int(a[:2])],A[a],rt(wa,w,d-da)),over(bg,S[int(b[:2])],A[b],rt(wb,w,d-db)),w
def right(bg,s):
    q=lerp(P[42],P[41],s);q[:,1]+=6*np.sin(np.pi*s);H2=cv2.getPerspectiveTransform(np.array(P[42],np.float32),q.astype(np.float32));H1=cv2.getPerspectiveTransform(np.array(P[41],np.float32),q.astype(np.float32))
    U=over(bg,PAP[42][0],PAP[42][1],H2,1);U=over(U,S[42],A['42R'],H2,1);V=over(bg,PAP[41][0],PAP[41][1],H1,1);V=over(V,S[41],A['41R'],H1,1);return U,V,q
