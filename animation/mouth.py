"""Her live mouth: a fine grid of neural mouth pictures. Opening x round-to-wide, plus closed lips (m b p) and lip on teeth (f v)."""
import sys,json;sys.path.insert(0,'/home/claude/lp')
from face import *
a=Src(cv2.imread('/home/claude/reem/src/r41.png')[:,560:1560]);m=a.m;base=m['exp']+SM*(.13*1.25)
def lips(e):
    e=e.copy();e[:,EYE+BRW]=0;return e
AAL,EE,OO,FV=lips(d(13)),lips(d(14)),lips(d(15)),lips(d(16))
GA=[0,.09,.19,.30,.42,.55,.70,.86];RW=7;bx,by,bw,bh=146,292,220,162
yy,xx=np.mgrid[0:bh,0:bw].astype(np.float32);u=(xx-bw/2)/(bw/2-3);v=(yy-bh/2)/(bh/2-3);r=(np.abs(u)**2.6+np.abs(v)**2.6)**(1/2.6);al=np.clip((1-r)/.24,0,1);al=al*al*(3-2*al)
S_=[]
for j in range(RW):
    w=-1+2*j/(RW-1)
    for A in GA:S_.append(base+AAL*A*(1-.12*max(0,w))+(OO*(-w)*(1.0-.25*A) if w<0 else EE*w*(.95-.45*A)))
S_+=[base-AAL*.10+OO*.10,base+FV*1.7+AAL*.08+SM*.4]
C=[a.go(e.astype(np.float32),m['pitch'],m['yaw'],m['roll'],m['t'])[by:by+bh,bx:bx+bw] for e in S_]
cols=len(GA);rows=-(-len(C)//cols);at=np.zeros((rows*bh,cols*bw,4),np.uint8)
for k,c in enumerate(C):at[k//cols*bh:(k//cols+1)*bh,k%cols*bw:(k%cols+1)*bw]=np.dstack([c,(al*255).round().astype(np.uint8)])
cv2.imwrite('mouth.png',at);json.dump(dict(w=bw,h=bh,x=bx,y=by,cols=cols,gridCols=len(GA),rows=RW,a=GA,press=len(GA)*RW,fv=len(GA)*RW+1),open('mouth.json','w'))
