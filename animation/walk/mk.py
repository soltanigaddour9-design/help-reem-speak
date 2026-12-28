from build2 import *
import warnings;warnings.filterwarnings('ignore')
import os
u42,m42=up(42)
C=(440,720,832,850)
A,ma=build2(u42[:941],m42,centre=C);B,mb=build2(film_up(0),m42,centre=C)
os.chdir('/home/claude/lp');from plates import lama;os.chdir('/home/claude/walk')
def fix(a):
    # between the stoles under the paper: the straight cloth from below is continued upwards
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);e=lambda y:np.interp(y,[655,700,735,800,850,1000],[582,578,572,556,541,544]).astype(np.float32)
    ys=np.where(yy<852,2*852-yy,yy);xs=437+(xx-437)*(e(ys)-437)/(e(yy)-437);q=cv2.remap(a.astype(np.float32),xs,ys,cv2.INTER_CUBIC)
    m=(ss(436,441,xx)*(1-ss(-5,0,xx-e(yy)))*(yy<852)*ss(664,674,yy)).astype(np.float32);q*=(1-.45*(1-ss(664,740,yy)))[...,None]
    b=a*(1-m[...,None])+q*m[...,None]
    y0,x0=560,300;p=b[y0:y0+512,x0:x0+512].copy();k=np.zeros((512,512),np.uint8);cv2.fillPoly(k,[np.array([[590,742],[612,770],[640,800],[655,848],[640,866],[528,866],[545,830],[560,790]],np.int32)-[x0,y0]],1)
    os.chdir('/home/claude/lp');q=lama(p.astype(np.uint8),k*255).astype(np.float32);os.chdir('/home/claude/walk');s=cv2.GaussianBlur(k.astype(np.float32),(0,0),2)[...,None];b[y0:y0+512,x0:x0+512]=p*(1-s)+q*s;return b
A=fix(A);B=fix(B)
for n,i,m in(('down',A,ma),('up',B,mb)):cv2.imwrite(f'{n}.png',np.dstack([i,m*255]).round().clip(0,255).astype(np.uint8))
v=lambda a,m:(a*m[...,None]+np.array([60,30,20])*(1-m[...,None])).clip(0,255).astype(np.uint8)
cv2.imwrite('/tmp/j2.jpg',np.hstack([v(A,ma)[500:1100,150:850],v(B,mb)[500:1100,150:850]]))
C_,mc=build2(film_up(0),m42,feet=4,centre=C);C_=fix(C_)
cv2.imwrite('stand.png',np.dstack([C_,mc*255]).round().clip(0,255).astype(np.uint8))
u41,m41=up(41);D,md=build2(film_up(372),m41,feet=4,y0=862,y1=1090,tr=(900,934),anch=([300,427,540,588,705],[309,438,519,545,652]))
cv2.imwrite('calm.png',np.dstack([D,md*255]).round().clip(0,255).astype(np.uint8))
cv2.imwrite('/tmp/j2.jpg',cv2.resize(np.hstack([v(C_,mc),v(D,md)]),None,fx=.6,fy=.6));cv2.imwrite('/tmp/j3.jpg',np.hstack([v(B,mb)[2050:2350,250:750],v(C_,mc)[2050:2350,200:800]]));cv2.imwrite('/tmp/j4.jpg',np.hstack([v(B,mb)[600:1000,250:800],v(D,md)[600:1100,150:850][:400]]))
