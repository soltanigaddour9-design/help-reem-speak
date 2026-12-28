import sys,json,os;sys.path.insert(0,'/home/claude/lp')
import cv2,numpy as np
from scipy.signal import savgol_filter
F,MJ,a0,a1,per=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),len(sys.argv)>5
if not os.path.exists('ref41.png'):
    from face import *
    a=Src(cv2.imread('/home/claude/reem/src/r41.png')[:,560:1560]);m=a.m;cv2.imwrite('ref41.png',a.go(m['exp']+SM*(.13*1.25),m['pitch'],m['yaw'],m['roll'],m['t']))
ref=cv2.cvtColor(cv2.imread('ref41.png'),cv2.COLOR_BGR2GRAY);D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
msk=np.zeros((512,512),np.uint8);cv2.ellipse(msk,(253,335),(88,92),0,0,360,1,-1);msk[:262]=0;ys,xs=np.nonzero(msk[::3,::3]);ys*=3;xs*=3;P=np.stack([xs,ys],1).astype(np.float32)
H=[];er=[]
for i in range(a0,a1):
    g=cv2.cvtColor(cv2.imread(f'{F}/h{i:04d}.png'),cv2.COLOR_BGR2GRAY);f=D.calc(ref,g,None);Q=P+f[ys,xs];A,inl=cv2.estimateAffine2D(P,Q,method=cv2.RANSAC,ransacReprojThreshold=1.2);H.append(A);er.append(float(np.abs(P@A[:,:2].T+A[:,2]-Q).mean()))
H=np.array(H).reshape(len(H),6);H=savgol_filter(H,7,2,axis=0,mode='wrap' if per else 'interp').reshape(-1,2,3);print('mean error px',np.mean(er),np.max(er))
M=np.array(json.load(open(MJ)));out=M.copy();k=lambda A:np.vstack([A,[0,0,1]])
for j,i in enumerate(range(a0,a1)):out[i]=(k(M[i])@k(H[j]))[:2]
json.dump([[[round(float(v),4) for v in r] for r in m] for m in out],open(MJ.replace('_m.json','_mm.json'),'w'))
