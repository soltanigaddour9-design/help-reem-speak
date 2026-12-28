"""Body = gown (neural in-betweens) + clean stoles + paper + two hands. Every value is continuous."""
import cv2,numpy as np,glob,functools
from hands import *
I=lambda f:cv2.imread(f,-1).astype(np.float32)
T42=I('t42N.png');H42=I('h42N.png');T41=I('t41.png')
K42=np.array([[540,314,420,581,693],[640,315,424,587,692],[700,323,428,582,680],[800,326,434,577,658],[941,320,438,574,664]],float)
K41=np.array([[540,300,419,590,706],[640,299,418,590,703],[700,301,420,589,700],[800,304,424,588,690],[941,300,430,587,668]],float)
edges=lambda K:np.stack([np.interp(np.arange(941),K[:,0],K[:,j]) for j in range(1,5)],1)
E42,E41=edges(K42),edges(K41)
Q=[I(f'P2/A{j:02d}.png') for j in range(0,33,2)];ARM=[I(f'M/arm{j}.png') for j in range(9)]
def fix(x):
    sk=(x[...,:3].max(-1)>62);r=np.where(sk,np.maximum(x[...,2],1.22*x[...,1]),x[...,2]);x[...,2]=np.minimum(r,255);x[...,1]=np.where(sk,np.minimum(x[...,1],.84*r),np.minimum(x[...,1],(x[...,0]+x[...,2])/2+3));a=x[...,3:]/255.;return np.dstack([x[...,:3]*a,a])   # premultiplied, no green
M1,M2,MR=[[fix(I(f'M/{n}{i:02d}.png')) for i in range(17)] for n in('l1_','l2_','r_')]
def mix(L,k):
    k=float(np.clip(k,0,len(L)-1));i=int(k);f=k-i;return L[i] if f<.01 or i+1>=len(L) else L[i]*(1-f)+L[i+1]*f
def torso(img,s):
    if s>=1:return img
    E=E42*(1-s)+E41*s;x=np.arange(1000,dtype=np.float32);out=img.copy();y0=520;acc=0
    my=np.repeat(np.arange(y0,941,dtype=np.float32)[:,None],1000,1)
    for src,Es,w in((T42,E42,1-s),(T41,E41,s)):
        if w<=0:continue
        mx=np.stack([np.interp(x,np.r_[-400,a[0]-60,a,a[3]+60,1400],np.r_[-400,b[0]-60,b,b[3]+60,1400]) for a,b in zip(E[y0:],Es[y0:])]).astype(np.float32);acc=acc+cv2.remap(src,mx,my,cv2.INTER_CUBIC)*w
    m=np.clip((x[None]-(E[y0:,0:1]-3))/5,0,1)*np.clip(((E[y0:,3:4]+3)-x[None])/5,0,1)*np.clip((my-y0)/50,0,1);m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1)[...,None];out[y0:]=out[y0:]*(1-m)+acc*m;return out
def put(bg,pm,M,persp=False):
    r=(cv2.warpPerspective if persp else cv2.warpAffine)(pm,M,(1000,941),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);return bg*(1-r[...,3:])+r[...,:3]
af=np.clip((334-np.arange(384))/40,0,1)[None,:,None]*np.clip((np.arange(561)-8)/40,0,1)[:,None,None];af=(af*af*(3-2*af)).astype(np.float32)
smst=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
def body(s,sl,g,j=(0,0,0),fin=0.):
    c=float(smst(0,.16,s));bg=torso(mix(Q,s*16),s) if c>0 else H42
    if 0<c<1:bg=H42*(1-c)+bg*c
    if g>0:bg=bg.copy();bg[380:,:384]=bg[380:,:384]*(1-af)+mix(ARM,g*8)*af
    J=np.vstack([cv2.getRotationMatrix2D((520,610+170*s),float(j[2]),1.),[0,0,1]]);J[0,2]+=j[0];J[1,2]+=j[1]
    q=lerp(P[42],P[41],s);q[:,1]+=6*np.sin(np.pi*s)
    for i,w in((42,1-s),(41,s)):
        if w<=0:continue
        H=J@cv2.getPerspectiveTransform(np.array(P[i],np.float32),q.astype(np.float32));pm=np.dstack([PAP[i][0]*PAP[i][1][...,None],PAP[i][1]]).astype(np.float32);r=cv2.warpPerspective(pm,H,(1000,941),flags=cv2.INTER_LINEAR);R=r*w if i==42 or s>=1 else R+r*w
    bg=bg*(1-R[...,3:])+R[...,:3]
    H=J@cv2.getPerspectiveTransform(np.array(P[41],np.float32),q.astype(np.float32))@np.array([[1,0,560],[0,1,690],[0,0,1.]]);bg=put(bg,mix(MR,smst(.1,.95,s)*16),H,True)
    (w0,a0),(w1,a1),(w2,a2)=W['42L'],W['41L'],W['44L']
    w=lerp(w0,w1,sl);w[0]-=8*np.sin(np.pi*sl);a=a0+(a1-a0)*sl;w=w+(np.array(w2)-w1)*g;w[0]-=14*np.sin(np.pi*g);a=a+(a2-a1)*g
    Mx=rt((90,215),w,a+45);Mx=(J@np.vstack([Mx,[0,0,1]]))[:2] if sl<1 else Mx
    sh=mix(M2,g*16+fin*min(1.,g*3)) if g>0 else mix(M1,smst(.12,.97,sl)*16-fin*.6*max(0.,1-sl*3));return put(bg,sh,Mx)
