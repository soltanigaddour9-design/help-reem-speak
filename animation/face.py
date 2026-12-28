from rig import *
import importlib,os
p=importlib.import_module(os.environ.get('PERF','perf'))
EYE=[11,13,15,16,18];BRW=[1,2];LIP=[6,12,14,17,19,20]
d=lambda i,j=8:(B[i]['exp']-B[j]['exp'])
def only(e,idx):
    o=np.zeros_like(e);o[:,idx]=e[:,idx];return o
SHUT=only(d(17),EYE)*1.45;AA=d(13);SM=d(45,41)*1.7;SM2=d(18)*.8
def gaze(x,y):
    e=np.zeros((1,21,3),np.float32);e[0,11,0]+=x*(.0007 if x>0 else .001);e[0,15,0]+=x*(.001 if x>0 else .0007);e[0,11,1]-=y*.001;e[0,15,1]-=y*.001;k=-y/2
    for i,c in((11,-.001),(13,.0003),(15,-.001),(16,.0003),(1,-.00025),(2,.00025)):e[0,i,1]+=k*c
    return e
def brow(k):
    e=np.zeros((1,21,3),np.float32)
    if k>0:e[0,1,1]+=k*.001;e[0,2,1]-=k*.001
    else:e[0,1,0]-=k*.001;e[0,2,0]+=k*.001;e[0,1,1]+=k*.0003;e[0,2,1]-=k*.0003
    return e
NEU=pickle.load(open('/home/claude/lp/n42.pkl','rb'))[2]
def target(src,kind,i):
    m=src.m;h,he,hl=p.h_head[i],p.h_eye[i],p.h_lip[i]
    if kind=='42':
        e0,(e1,p1,y1,r1,t1)=m['exp'],NEU;w=np.full((1,21,1),h,np.float32);w[:,EYE]=he;w[:,LIP]=hl;w[:,BRW]=.5*h+.5*he
        e=e0+w*(e1-e0);P=m['pitch']+h*(p1-m['pitch']);Y=m['yaw']+h*(y1-m['yaw']);R=m['roll']+h*(r1-m['roll']);t=m['t']+h*(t1-m['t'])
        lid=np.clip(1-(1-he)*.55,0,1)
    else:e,P,Y,R,t=m['exp'],m['pitch'],m['yaw'],m['roll'],m['t'];lid=1.
    sm=float(p.smile[i]);e=e+SHUT*float(p.blink[i])*lid+gaze(float(p.gx[i]),float(p.gy[i]))*(1-.7*float(p.blink[i]))+brow(float(p.brow[i]))+brow(-float(p.frown[i])*(.55 if kind=='42' else 1.))+AA*float(p.lipopen[i])
    e=e+SM*min(1.,sm*1.25)+SM2*max(0.,(sm-.45)/.55)**1.3
    t=t.copy();t[0,0]+=p.tx[i];t[0,1]+=p.ty[i];return e,P+p.pit[i],Y+p.yaw[i],R+p.rol[i],t
