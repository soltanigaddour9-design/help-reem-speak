import sys;sys.path.insert(0,'/home/claude/lp')
from lp import *;from polys import *;import pickle
CX,CY,SZ=497,212,470
B=pickle.load(open('/home/claude/lp/ref.pkl','rb'))
_y,_x=np.mgrid[0:512,0:512].astype(np.float32);_d=np.minimum(np.minimum(_x,511-_x),np.minimum(_y+60,511-_y))
PM=np.clip((_d-6)/44,0,1);PM=(PM*PM*(3-2*PM)).astype(np.float32)
def paste(img,o):
    M=np.array([[SZ/512,0,CX-SZ/2],[0,SZ/512,CY-SZ/2]],np.float32);h,w=img.shape[:2]
    a=cv2.warpAffine(o,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);m=cv2.warpAffine(PM,M,(w,h),flags=cv2.INTER_LINEAR)[...,None];return (img*(1-m)+a*m).round().clip(0,255).astype(np.uint8)
class Src:
    def __init__(s,img):s.img=img;s.c,_=crop(img,CX,CY,SZ);s.m=motion(s.c);s.f=feat(s.c);m=s.m;s.xs=points(m['kp'],m['exp'],m['pitch'],m['yaw'],m['roll'],m['scale'],m['t'])
    def go(s,e,p,y,r,t,sc=None,st=1.):
        m=s.m;xd=points(m['kp'],e,p,y,r,m['scale'] if sc is None else sc,t);z=stitch(s.xs,xd);return genf(s.f,s.xs,xd+(z-xd)*st)
