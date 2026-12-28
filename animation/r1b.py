"""Stage 1: her face and head for every frame."""
import sys,os;sys.path.insert(0,'/home/claude/lp')
from face import *;import time
FD=os.environ.get('FD','F');os.makedirs(FD,exist_ok=True)
r=lambda i:cv2.imread(f'/home/claude/reem/src/r{i}.png')[:,560:1560]
n=Src(r(42));a=Src(r(41));Q=[cv2.imread(f'P2/A{j:02d}.png').astype(np.float32) for j in range(0,33,2)];MQ=[motion(crop(q.astype(np.uint8),CX,CY,SZ)[0]) for q in Q]
def srcmix(s):
    k=s*16;i=min(int(k),15);f=k-i;o=Src.__new__(Src);o.img=(Q[i]*(1-f)+Q[i+1]*f).round().astype(np.uint8);o.c,_=crop(o.img,CX,CY,SZ);A,B_=MQ[i],MQ[i+1];o.m={q:A[q]*(1-f)+B_[q]*f for q in A};o.f=feat(o.c);m=o.m;o.xs=points(m['kp'],m['exp'],m['pitch'],m['yaw'],m['roll'],m['scale'],m['t']);return o
idx=list(range(p.N));order=[i for q in(0,4,2,6,1,5,3,7) for i in idx if i%8==q];t0=time.time();c=0
for i in order:
    fn=f'{FD}/h{i:04d}.png'
    if os.path.exists(fn):continue
    s=float(p.s[i])
    if s<=1e-4:o=n.go(*target(n,'42',i))
    elif s>=.9999:o=a.go(*target(a,'41',i))
    else:
        q=srcmix(s);o=q.go(*target(q,'41',i))
        if s<.08:
            w=s/.08;o=(n.go(*target(n,'42',i)).astype(np.float32)*(1-w)+o.astype(np.float32)*w).round().astype(np.uint8)
    cv2.imwrite(fn,o);c+=1
    if c%25==0:print(c,round((time.time()-t0)/c,2),flush=True)
