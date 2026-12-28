from full import *
def edges(m):
    e=np.full((H,2),np.nan,np.float32)
    for r in range(H):
        k=np.nonzero(m[r])[0]
        if len(k)>20:e[r]=k[0],k[-1]
    return e
def smooth(v,s=9):
    x=np.arange(len(v));o=v.copy()
    for c in range(2):
        g=~np.isnan(v[:,c]);o[:,c]=np.interp(x,x[g],v[g,c])
    return cv2.GaussianBlur(o,(1,0),0,sigmaX=.01,sigmaY=s) if False else np.stack([np.convolve(np.pad(o[:,c],40,'edge'),np.exp(-.5*(np.arange(-40,41)/s)**2)/np.exp(-.5*(np.arange(-40,41)/s)**2).sum(),'valid') for c in range(2)],1).astype(np.float32)
GR=[None]
PS={2:[(340,2191),(438,2188),(452,2230),(453,2260),(440,2278),(400,2281),(355,2276),(342,2260),(340,2220)],-2:[(466,2150),(543,2135),(552,2170),(586,2241),(600,2265),(600,2295),(585,2310),(550,2315),(505,2305),(482,2285),(472,2240),(463,2180)],
4:[(278,2210),(360,2210),(368,2250),(367,2285),(358,2305),(320,2313),(275,2312),(260,2295),(258,2265),(268,2235)],-4:[(588,2205),(670,2205),(685,2245),(690,2275),(685,2300),(660,2312),(610,2312),(585,2300),(580,2270),(585,2235)]}
def shoes(m,im,k,y=2150):
    # the dark cloth, plus a clean outline drawn around every shoe
    o=m.copy();o[y:]=(m[y:]>0)&(im[y:].max(-1)<62);o=cv2.morphologyEx(o,cv2.MORPH_OPEN,np.ones((9,9)));o=solid(o.astype(np.float32));p=np.zeros_like(o)
    for q in(k,-k):cv2.fillPoly(p,[np.array(PS[q],np.int32)],1)
    p=(cv2.GaussianBlur(p.astype(np.float32),(0,0),5)>.5).astype(np.uint8);return o|p
def fit(im,m,el,ef,ya,yb):
    X=np.tile(np.arange(W,dtype=np.float32),(H,1));mx=X.copy();t=ss(ya,yb,Y)[:,0]
    for r in range(ya-60,yb+1):
        a,b=ef[r];A,B=el[r]*(1-t[r])+ef[r]*t[r];mx[r]=np.interp(X[r],[A-200,A,B,B+200],[a-200,a,b,b+200])
    my=np.tile(Y,(1,W));return cv2.remap(im,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),(cv2.remap(m.astype(np.float32),mx,my,cv2.INTER_LINEAR)>.5).astype(np.uint8)
def build2(upper,um,feet=2,y0=840,y1=1060,hem=None,centre=None,tr=(790,915),anch=None):
    L,ml=low(2);bm=rows(solid(ml));sh=shoes(solid(ml),L,2)
    U=np.zeros((H,W,3),np.float32);U[:941]=upper;mu=np.zeros((H,W),np.uint8);mu[:941]=rows(solid(um[:941]))
    if GR[0] is None:GR[0]=grade(L,bm.astype(np.float32),U,mu.astype(np.float32))
    if feet!=2:
        L4,m4=low(feet);L4m=rows(solid(m4));s4=shoes(solid(m4),L4,4);L4,L4m=fit(L4,L4m,smooth(edges(bm)),smooth(edges(L4m)),1300,1750);t=ss(1330,1480,Y);L=L*(1-t[...,None])+L4*t[...,None];bm=np.where(Y>1405,L4m,bm);sh=s4
    # rows of the lower picture follow the outline of the upper one, then slowly return to their own
    eu=smooth(edges(mu)[:900]);el=smooth(edges(bm));last=eu[868:].mean(0) if False else eu[866]
    t=ss(y0,y1,Y)[:,0];tgt=el.copy()
    for r in range(H):
        u=eu[min(r,866)] if r<867 else last+(eu[866]-eu[806])/60*(r-866)*np.exp(-(r-866)/90)
        tgt[r]=u*(1-t[r])+el[r]*t[r] if r>=y0-60 else (eu[r] if r<900 else el[r])
    X=np.tile(np.arange(W,dtype=np.float32),(H,1));mx=X.copy()
    for r in range(700,max(int(y1),tr[1]+262 if anch else 0)+2):
        a,b=el[r];A,B=tgt[r];c=(a+b)/2;C=c
        inn=170 # the middle (stoles, abaya) stays, only the sleeves move
        if anch:
            u=ss(tr[1],tr[1]+260,r);pu=[i*(1-u)+j*u for i,j in zip(*anch)];mx[r]=np.interp(X[r],[A-200,A,*pu,B,B+200],[a-200,a,*anch[1],b,b+200])
        else:mx[r]=np.interp(X[r],[A-200,A,C-inn,C+inn,B,B+200],[a-200,a,c-inn,c+inn,b,b+200])
    my=np.tile(Y,(1,W));Lw=cv2.remap(L,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);bw=cv2.remap(bm.astype(np.float32),mx,my,cv2.INTER_LINEAR)
    G=GR[0](Lw);l_=ss(2130,2190,Y)[...,None];sk=Lw*np.array([.98,.90,.93])*.90;G=np.maximum(G,0);dark=Lw.max(-1,keepdims=True)
    G=np.where(dark<34,np.minimum(G,Lw*np.array([1.02,.82,.9])),G);G=cv2.GaussianBlur(G,(0,0),.5)
    G=G*(1-l_)+np.where(Lw.mean(-1,keepdims=True)>60,sk,G)*l_;G*=(1-.20*ss(1100,2300,Y))[...,None]
    tt=ss(tr[0],tr[1],Y)
    if centre is not None:                                    # in the middle the lower picture starts earlier
        cx0,cx1,cy0,cy1=centre;c=ss(cx0-30,cx0+10,np.arange(W)[None])*(1-ss(cx1-10,cx1+30,np.arange(W)[None]));tt=np.maximum(tt,c*ss(cy0,cy1,Y))
    o=U*(1-tt[...,None])+G*tt[...,None];hard=np.where(Y<(tr[0]+tr[1])//2,mu,bw>.5).astype(np.uint8);hard[2150:]=sh[2150:];hard=(cv2.GaussianBlur(hard.astype(np.float32),(0,0),2.2)>.5).astype(np.float32)
    a=cv2.GaussianBlur(cv2.erode(hard,np.ones((3,3))),(0,0),1.2);w=ss(860,960,Y)
    d=cv2.distanceTransform(np.pad(hard,1).astype(np.uint8),2,5)[1:-1,1:-1];gx=cv2.GaussianBlur(hard,(0,0),6);gx=cv2.Sobel(gx,5,1,0);r_=np.clip(-gx*3.2,0,1)*np.exp(-d/5.5);l=np.clip(gx*3.2,0,1)*np.exp(-d/6);n=cv2.resize(np.random.default_rng(3).random((120,1)).astype(np.float32),(1,H),interpolation=cv2.INTER_CUBIC)*.5+.6
    o+=(r_*w*n)[...,None]*np.array([140,45,225])*.8+(l*w)[...,None]*np.array([170,80,45])*.35
    return np.clip(o,0,255),a
