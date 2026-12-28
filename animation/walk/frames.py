from stage import *
BG=cv2.imread('/home/claude/walk/stage.png').astype(np.float32);yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
fl=ss(882,900,yy)[...,None];BG=BG*(1-fl*.34);BG[...,:]=np.where(BG>200,200+(BG-200)*.4,BG)
FEET=2255.;CX=497.   # sole line and middle of her body in the tall picture
def put(bg,png,x,feet,light=1.,tint=(1,1,1),curtain=False,soles=((400,2215,62),(545,2250,66)),bare=False):
    r=cv2.imread(png,-1).astype(np.float32);s=(feet-HZ)/(1015-HZ)*800/2205;M=np.array([[s,0,x-CX*s],[0,s,feet-FEET*s]],np.float32)
    k=max(1.,1/s);src=cv2.GaussianBlur(r,(0,0),.42*k);im=cv2.warpAffine(src[...,:3],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(src[...,3],M,(W,H))/255
    im=im*light*np.array(tint)
    o=bg.copy();g=s/.363
    # reflection on the polished floor
    R=np.array([[s,0,x-CX*s],[0,-s,feet+FEET*s-2*g]],np.float32);ri=cv2.warpAffine(src[...,:3],R,(W,H),flags=cv2.INTER_LINEAR);ra=cv2.warpAffine(src[...,3],R,(W,H))/255
    ri=cv2.blur(cv2.GaussianBlur(ri*ra[...,None],(0,0),3*g),(3,int(23*g)|1));ra=cv2.blur(cv2.GaussianBlur(ra,(0,0),3*g),(3,int(23*g)|1));f=(.30*np.exp(-np.clip(yy-feet,0,None)/(70*g))*(yy>feet-40*g))[...,None]*ss(884,900,yy)[...,None]
    o=o*(1-ra[...,None]*f)+ri*f
    # soft shadow of the gown, then the dark contact line under every shoe
    e=lambda cx,cy,rx,ry,p=1.:np.exp(-(((xx-cx)/rx)**2+((yy-cy)/ry)**2)**p)
    F=ss(884,900,yy);sh=.62*e(x-6*g,feet-8*g,150*g,17*g)+.30*e(x-60*g,feet+6*g,235*g,26*g)
    c=np.zeros((H,W),np.float32)
    for sx,sy,w in soles:
        px=x+(sx-CX)*s;py=feet+(sy-FEET)*s;c=np.maximum(c,.92*e(px,py+1.5*g,w*s*1.12,5.2*g,1.6));sh=np.maximum(sh,.7*e(px,py+2*g,w*s*1.9,11*g))
    q=1-np.clip(np.maximum(sh,c),0,.94)*F;o*=q[...,None]**np.array([.86,1,1])
    if bare:return o
    o=o*(1-a[...,None])+im*a[...,None]
    if curtain:
        cm=1-ss(398,406,xx+1.5*np.sin(yy/47));lo=(yy<908).astype(np.float32);cm=cm*cv2.GaussianBlur(lo,(0,0),2);o=o*(1-cm[...,None])+bg*cm[...,None]
        sd=np.exp(-np.clip(xx-402,0,None)/34)*(xx>=402)*a*.55;o*=(1-sd)[...,None]
    return o
fin=lambda o:np.clip(o+np.random.default_rng(5).normal(0,1.2,(H,W,1)),0,255).astype(np.uint8)
if __name__=='__main__':
    P1=dict(x=449,feet=905,light=.72,tint=(1.12,.98,.92),curtain=True);P2=dict(x=1010,feet=1015,light=1.04)
    cv2.imwrite('A_start.png',fin(put(BG,'down.png',**P1)));cv2.imwrite('B_centre.png',fin(put(BG,'up.png',**P2)));cv2.imwrite('stage_clean.png',fin(BG));S4=((315,2245,64),(633,2245,64));cv2.imwrite('C_stand.png',fin(put(BG,'stand.png',soles=S4,**P2)));cv2.imwrite('D_calm.png',fin(put(BG,'calm.png',soles=S4,**P2)))
    cv2.imwrite('/tmp/j.jpg',cv2.resize(np.vstack([cv2.imread('A_start.png'),cv2.imread('B_centre.png')]),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
