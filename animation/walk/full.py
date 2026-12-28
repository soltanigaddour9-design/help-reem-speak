"""One tall Reem: the upper body of the new film + the lower body of the full pictures, same scale and same light."""
import sys;sys.path.insert(0,'/home/claude/lp')
import cv2,numpy as np
S=1.53;R=lambda i:cv2.imread(f'/home/claude/reem/src/r{i:02d}.png').astype(np.float32);MT=lambda i:cv2.imread(f'/home/claude/reem/matte/m{i:02d}.png',0).astype(np.float32)/255
H,W=2400,1000
def low(i,dx=0,dy=0):
    M=np.array([[S,0,497-512*S+dx],[0,S,380-248*S+dy]],np.float32);return cv2.warpAffine(R(i),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(MT(i),M,(W,H))
def up(i):
    a=np.zeros((H,W,3),np.float32);a[:941]=R(i)[:,560:1560];m=np.zeros((H,W),np.float32);m[:941]=MT(i)[:,560:1560];return a,m
def solid(m,thr=.43):
    b=(m>thr).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(b);b=(l==1+np.argmax(s[1:,4])).astype(np.uint8);return b
def rows(m):
    o=m.copy()
    for r in range(m.shape[0]):
        k=np.nonzero(m[r])[0]
        if len(k):o[r,k[0]:k[-1]+1]=1
    return o
ss=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
Y=np.arange(H,dtype=np.float32)[:,None]
def grade(src,ms,dst,md,y0=560,y1=925):
    """colours of the studio picture -> colours of the stage picture, learned where both show the same cloth"""
    z=(cv2.erode(ms,np.ones((25,25)))>.5)&(cv2.erode(md,np.ones((25,25)))>.5);z[:y0]=0;z[y1:]=0;a=cv2.GaussianBlur(src,(0,0),7)[z][::23];b=cv2.GaussianBlur(dst,(0,0),7)[z][::23]
    X=np.c_[a,np.ones(len(a))];w=np.ones(len(a))
    for _ in range(6):
        K=np.linalg.lstsq(X*w[:,None],b*w[:,None],rcond=None)[0];e=np.linalg.norm(X@K-b,axis=1);w=1/np.maximum(8,e)
    return lambda im:(np.c_[im.reshape(-1,3),np.ones(im.shape[0]*im.shape[1])]@K).reshape(im.shape).astype(np.float32)
def film_up(i):
    """the picture i of the new film, without camera"""
    import os;os.chdir('/home/claude/lp');import perf as P;from body import body;from rig import PM,CX,CY,SZ;os.chdir('/home/claude/walk')
    MP=np.array([[SZ/512,0,CX-SZ/2],[0,SZ/512,CY-SZ/2]],np.float32);pm=cv2.warpAffine(PM,MP,(1000,941))[...,None];os.chdir('/home/claude/lp');b=body(float(P.s[i]),float(P.sl[i]),float(P.g[i]))[...,:3];os.chdir('/home/claude/walk');h=cv2.imread(f'/home/claude/lp/F/h{i:04d}.png').astype(np.float32);return b*(1-pm)+cv2.warpAffine(h,MP,(1000,941),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*pm
def build(upper,um,feet=2):
    L,ml=low(2);bm=rows(solid(ml));bm[2150:]=solid(ml)[2150:]            # shoes keep their own outline
    U=np.zeros((H,W,3),np.float32);U[:941]=upper;mu=np.zeros((H,W),np.uint8);mu[:941]=rows(solid(um[:941]))
    g=grade(L,bm.astype(np.float32),U,mu.astype(np.float32));G=g(L)
    if feet==4:
        L4,m4=low(4);b4=rows(solid(m4));b4[2150:]=solid(m4)[2150:];t=ss(1330,1500,Y);G=G*(1-t[...,None])+g(L4)*t[...,None];bm=np.where(Y>1415,b4,bm)
    # shoes stay white-lilac as in the stage pictures, skin a little bluer
    lum=G.mean(-1,keepdims=True);low_=ss(2140,2200,Y)[...,None];src=(L if feet==2 else L4);sh=src*np.array([.98,.90,.93])*.90;G=G*(1-low_)+np.where(src.mean(-1,keepdims=True)>60,sh,G)*low_
    # light: a little darker to the floor, pink rim on the right side, blue on the left
    G*=(1-.22*ss(1100,2300,Y))[...,None];a=cv2.GaussianBlur(bm.astype(np.float32),(0,0),1.2)
    rim=np.clip(a-np.roll(a,-9,1),0,1);rim=cv2.GaussianBlur(rim,(0,0),2.2);rl=np.clip(a-np.roll(a,8,1),0,1);rl=cv2.GaussianBlur(rl,(0,0),2.5);G+=rim[...,None]*np.array([150,45,235])*.62+rl[...,None]*np.array([190,90,50])*.28
    t=ss(815,930,Y)[...,None];o=U*(1-t)+G*t;m=np.where(Y<872,mu,bm).astype(np.float32);m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),1.3);return np.clip(o,0,255),m
