"""Hand shapes between two photos, made once in the hand's own space. Green background gives a clean outline."""
import cv2,numpy as np,os
from hands import *
from film_t import mid
G=np.array([0,200,0],np.float32);W0,H0=300,300
def canon(k,d,anchor,ang):  # wrist to anchor, hand direction to ang
    (w,a)=W[k];M=rt(w,anchor,ang-a);bg=np.ones((941,1000,3),np.float32)*G
    return over(bg,S[d],A[k],M)[:H0,:W0]
def seq(a,b,name,n=16):
    os.makedirs('M',exist_ok=True);L={0:a,n:b};st=n//2
    while st:
        for i in range(st,n,2*st):L[i]=mid(L[i-st].clip(0,255).round().astype(np.uint8),L[i+st].clip(0,255).round().astype(np.uint8),.5).astype(np.float32)
        st//=2
    for i in range(n+1):
        x=L[i].astype(np.float32);k=np.maximum(x[...,0],x[...,2]);al=1-np.clip((x[...,1]-k-6)/170,0,1);al=np.clip((al-.04)/.9,0,1);x[...,1]=np.minimum(x[...,1],k*1.0+4)
        rgb=np.where(al[...,None]>.02,(x-0)/1.,x);cv2.imwrite(f'M/{name}{i:02d}.png',np.dstack([rgb.clip(0,255),al*255]).round().astype(np.uint8))
if __name__=='__main__':
    an=(90,215);seq(canon('42L',42,an,-45),canon('41L',41,an,-45),'l1_');seq(canon('41L',41,an,-45),canon('44L',44,an,-45),'l2_')
    # right hand in the space of the paper of picture 41
    q=np.array(P[41],np.float32);H2=cv2.getPerspectiveTransform(np.array(P[42],np.float32),q);bg=np.ones((941,1000,3),np.float32)*G
    u=over(bg,S[42],A['42R'],H2,1);v=over(bg,S[41],A['41R'],np.eye(3),1);off=(560,660)
    print('right hand box',off);seq(u[641:941,560:860],v[641:941,560:860],'r_')
    R=[]
    for n in('l1_','l2_','r_'):R.append(np.hstack([(lambda z:(z[...,:3]*(z[...,3:]/255.)+90*(1-z[...,3:]/255.)))(cv2.imread(f'M/{n}{i:02d}.png',-1).astype(np.float32)) for i in(0,2,4,6,8,10,12,14,16)]))
    cv2.imwrite('/tmp/m.jpg',np.vstack(R))
